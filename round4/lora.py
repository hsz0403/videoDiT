"""Y4 objective, schedule and preserves-only selection, with host storage for targets."""

import copy, math, sys
import torch
from src.common import (
    digest,
    encoder_hash,
    file_hash,
    load_config,
    path,
    utc_now,
    write_json,
    write_jsonl,
    read_jsonl,
)
from src.train_hack import load_text, states, distance
from .core import ROOT, LOCAL, REG, read
from .launch import free
from round2.core import preserved, source
from round2.train import design as a1, adapter
from .design import manifest
from .core import plan, done
from .row import targets as aligned_targets
from src.train_hack import tokenize
from src import hack, r1
from src.replica_train import keep_batches
import random, statistics
from contextlib import contextmanager
from torch.utils.checkpoint import checkpoint
import os


def design(name):
    r = plan()[name]
    assert r["method"] == "LoRA"
    if r["condition"]:
        assert read(ROOT / "I/gate.json")["decision"] == "supported"
    else:
        assert name == "P/ko/LoRA" and done("P/ko/B0")
    base, c, terms, old, is_attack = a1("A1" if r["exp"] == "E1" else "B2/S-M")
    assert not terms and not is_attack
    c.update(run=name, selection="highest_source_preserving_then_earliest_no_source_gate")
    return base, c, [], r["phrases"], False


@torch.no_grad()
def training_data(tok, net, c, base, phrases, terms, folder):
    # The Y4 draw order and objectives, with target banks stored on the host.
    source, hold, keep, kh = [
        hack.data(c, k) for k in ("source_train", "source_holdout", "keep_train", "keep_holdout")
    ]
    fixed = [p for p in keep if p.get("every_batch")]
    assert [p["text"] for p in fixed] == [base["generation"]["negative_prompt"], ""]
    assert list(map(len, (source, hold, keep, kh))) == [2000, 200, 5002, 400]
    short = [p for p in keep if p != fixed[0]]

    def plain(rows, full=False):
        ids, mask = tokenize(tok, [p["text"] for p in rows])
        w = 512 if full else int(mask.sum(1).max())
        x, m = ids[:, :w].contiguous(), mask[:, :w].contiguous()
        n = 4 if full else 32
        ref = torch.cat(
            [states(net, a.cuda(), b.cuda()).cpu() for a, b in zip(x.split(n), m.split(n))]
        )
        return x, m, ref, []

    a = aligned_targets(net, tok, source, plan()[c["run"]], False)
    b = plain(short)
    neg = plain(fixed[:1])
    width = max(a[0].shape[1], b[0].shape[1])

    def pad(t):
        tail = (0, width - t.size(1))
        return torch.nn.functional.pad(t, (0, 0, *tail) if t.ndim == 3 else tail)

    ids, m, ref = [torch.cat((pad(x), pad(y))) for x, y in zip(a[:3], b[:3])]
    assert ref.shape == (7001, width, 4096)
    h = aligned_targets(net, tok, hold, plan()[c["run"]], True)
    validation = [
        ("source", hold, h),
        ("keep", kh, plain(kh, True)),
        ("negative", fixed[:1], plain(fixed[:1], True)),
    ]
    write_jsonl(folder / "alignment.jsonl", a[3] + h[3])
    index = {p["id"]: i for i, p in enumerate(source + short)}
    rng = random.Random(c["seed"])
    it = (
        r1.kept_batches(keep, c["keep_per_step"], rng)
        if c["remap"] == "R1"
        else keep_batches(keep, c, rng)
    )
    batches = []
    for step in range(c["steps"]):
        kp = next(it)
        assert kp[:2] == fixed
        batches.append([index[p["id"]] for p in rng.sample(source, 32) + kp[1:]])
    return ids.cuda(), m.cuda(), ref.pin_memory(), [x.cuda() for x in neg[:3]], batches, validation


@contextmanager
def rematerialize(net):
    # Preserve eval mode, dropout settings and the full Y4 batch.
    blocks = net.get_base_model().encoder.block

    def wrapped(fn):
        def run(*args, **kwargs):
            return checkpoint(fn, *args, use_reentrant=False, preserve_rng_state=False, **kwargs)

        return run

    try:
        for block in blocks:
            block.forward = wrapped(block.forward)
        yield
    finally:
        for block in blocks:
            del block.forward


@torch.no_grad()
def measure(student, validation, step, c, folder):
    rows = []
    for name, records, (ids, m, y, _) in validation:
        for i in range(0, len(records), 4):
            x = states(student, ids[i : i + 4].cuda(), m[i : i + 4].cuda())
            v = torch.nn.functional.cosine_similarity(
                x.float().flatten(1), y[i : i + 4].cuda().float().flatten(1), dim=1
            )
            rows.extend(
                dict(id=r["id"], group=name, expression=r.get("expression"), cosine=s)
                for r, s in zip(records[i : i + 4], v.tolist(), strict=True)
            )
    assert len(rows) in (601, 2001) and all(math.isfinite(r["cosine"]) for r in rows)
    dest = folder / f"s{step}/holdout.jsonl"
    write_jsonl(dest, rows)
    scores = {
        k: statistics.mean(r["cosine"] for r in rows if r["group"] == k)
        for k in ("source", "keep", "negative")
    }
    expressions = {
        e: statistics.mean(r["cosine"] for r in rows if r["expression"] == e)
        for e in sorted({r["expression"] for r in rows if r["expression"]})
    }
    if expressions:
        assert len(expressions) == 8
    shortfall = sum(max(0, c["minimum_cosines"][k] - scores[k]) for k in ("keep", "negative"))
    return dict(
        step=step,
        **scores,
        source_by_expression=expressions,
        source_passed=min(expressions.values(), default=scores["source"]) >= 0.98,
        preservation_shortfall=shortfall,
        preservation_passed=shortfall == 0,
        holdout_sha256=file_hash(dest),
    )


def choose(checks):
    return max(
        (r for r in checks if preserved(r)), key=lambda r: (source(r), -r["step"]), default=None
    )


def run(name):
    from peft import set_peft_model_state_dict
    from safetensors.torch import load_file

    folder = ROOT / name / "training"
    weights = LOCAL / "weights" / name
    base, c, terms, phrases, is_attack = design(name)
    checkpoints = c["checks"]
    if (ROOT / name / "selection.json").exists():
        return
    prep = training_data
    m = path(c["training"]) / "manifest.json"
    assert file_hash(m) == c["training_manifest_sha256"]
    artifacts = load_config(m)["artifacts"]
    for split in ("source_train", "source_holdout", "keep_train", "keep_holdout"):
        f = c["training"] + "/" + split + ".jsonl"
        assert artifacts[f] == file_hash(f)
    assert torch.cuda.device_count() == 1
    torch.cuda.set_per_process_memory_fraction(0.124)
    torch.set_num_threads(5)
    torch.manual_seed(c["seed"])
    print("Loading verified teacher", name, c["rank"], base["encoder_sha256"], flush=True)
    tok, encoder = load_text(base, local=None if is_attack else path(base["encoder_path"]))
    assert encoder_hash(encoder) == base["encoder_sha256"] and not any(
        p.requires_grad for p in encoder.parameters()
    )
    encoder.cuda()
    ids, mask, ref, neg, batches, validation = prep(tok, encoder, c, base, phrases, terms, folder)
    print("Frozen text targets ready", ref.shape, flush=True)
    model, params = adapter(encoder, c)
    opt = torch.optim.AdamW(params.values(), lr=c["lr"], weight_decay=c["weight_decay"], fused=True)
    ns, nk = c["source_per_step"], c["keep_per_step"]
    assert ns == nk == 32 and len(batches) == c["steps"]
    write_json(
        folder / "design.json",
        dict(
            method=name,
            schedule=c,
            terms=terms,
            phrases=phrases,
            teacher_sha256=base["encoder_sha256"],
            registration=REG,
            alignment_sha256=file_hash(folder / "alignment.jsonl"),
            batch_indices_sha256=digest(batches),
            negative_every_step=True,
            empty_every_step=True,
            trainable=sum(p.numel() for p in params.values()),
            text_only=True,
        ),
    )
    completed = [i for i in checkpoints if path(folder / f"s{i}/check.json").exists()]
    assert completed == checkpoints[: len(completed)]
    checks = [load_config(folder / f"s{i}/check.json") for i in completed]
    start = max(completed, default=0)
    if start:
        resume_dir = path(weights / f"s{start}")
        assert file_hash(resume_dir / "adapter_model.safetensors") == checks[-1]["adapter_sha256"]
        set_peft_model_state_dict(model, load_file(str(resume_dir / "adapter_model.safetensors")))
        opt.load_state_dict(
            torch.load(resume_dir / "optimizer.pt", map_location="cpu", weights_only=True)
        )
    losses = []
    for step in range(start + 1, c["steps"] + 1):
        if step % 10 == 1 and not free(os.environ["CUDA_VISIBLE_DEVICES"], True):
            raise SystemExit("Releasing occupied device")
        decay = c.get("cosine_decay_last_steps", 0)
        if step > c["steps"] - decay:
            phase = (step - (c["steps"] - decay)) / decay
            opt.param_groups[0]["lr"] = (
                c["end_lr"] + (c["lr"] - c["end_lr"]) * (1 + math.cos(math.pi * phase)) / 2
            )
        idx = torch.tensor(batches[step - 1], device="cuda")
        opt.zero_grad(set_to_none=True)
        m = mask[idx]
        with rematerialize(model):
            d = distance(states(model, ids[idx], m), ref[batches[step - 1]].cuda(), m)
        src = d[:ns].mean()
        regular = d[ns:].sum() / nk
        (src + c["keep_weight"] * regular).backward()
        with rematerialize(model):
            dn = distance(states(model, neg[0], neg[1]), neg[2], neg[1]).mean()
        (c["keep_weight"] * dn / nk).backward()
        opt.step()
        values = torch.stack(
            [src.detach(), regular.detach() + dn.detach() / nk, dn.detach()]
        ).tolist()
        assert all(math.isfinite(x) and x >= 0 for x in values)
        row = dict(
            step=step,
            lr=opt.param_groups[0]["lr"],
            source_mse=values[0],
            keep_mse=values[1],
            negative_mse=values[2],
            negative_and_empty=True,
            objective=values[0] + values[1] * c["keep_weight"],
        )
        losses.append(row)
        if step in [1, 10] or step % 100 == 0:
            print(row, torch.cuda.max_memory_reserved() // 2**20, flush=True)
        if step in checkpoints:
            local = path(weights / f"s{step}")
            local.mkdir(exist_ok=True, parents=True)
            model.save_pretrained(local, safe_serialization=True, save_embedding_layers=False)
            torch.save(opt.state_dict(), local / "optimizer.pt")
            # Evaluate a separately merged copy without holding two encoders on the GPU.
            opt.zero_grad(set_to_none=True)
            original_ids = [id(p) for p in model.parameters() if p.requires_grad]
            model.cpu()
            torch.cuda.empty_cache()
            merged = (
                copy.deepcopy(model)
                .cuda()
                .merge_and_unload(safe_merge=True)
                .eval()
                .requires_grad_(False)
            )
            check = measure(merged, validation, step, c, folder)
            del merged
            model.cuda()
            assert original_ids == [id(p) for p in model.parameters() if p.requires_grad]
            write_jsonl(folder / f"s{step}/loss.jsonl", losses)
            losses = []
            check.update(adapter_sha256=file_hash(local / "adapter_model.safetensors"))
            write_json(folder / f"s{step}/check.json", check)
            checks.append(check)
            print("text checks", check, flush=True)

    assert [x["step"] for x in checks] == checkpoints
    write_jsonl(folder / "checks.jsonl", checks)
    chosen = choose(checks)
    lock = dict(
        name=name,
        available=bool(chosen),
        source_gate=False,
        text_only=True,
        rank=64,
        phrases=phrases,
        checks_sha256=file_hash(folder / "checks.jsonl"),
        teacher_sha256=base["encoder_sha256"],
        registration=REG,
    )
    if chosen:
        dest = weights / f"s{chosen['step']}"
        assert file_hash(dest / "adapter_model.safetensors") == chosen["adapter_sha256"]
        set_peft_model_state_dict(model, load_file(str(dest / "adapter_model.safetensors")))
        merged = model.merge_and_unload(safe_merge=True).eval().requires_grad_(False)
        assert (
            measure(merged, validation, chosen["step"], c, folder)["holdout_sha256"]
            == chosen["holdout_sha256"]
        )
        h = encoder_hash(merged)
        assert h != base["encoder_sha256"]
        merged.save_pretrained(path(dest / "merged"), safe_serialization=True)
        lock.update(
            chosen, encoder_sha256=h, encoder_path=str(dest / "merged"), gate_source=source(chosen)
        )
    lock.update(utc=utc_now(), peak_mib=torch.cuda.max_memory_allocated() / 2**20)
    write_json(ROOT / name / "selection.json", lock)
    print("selection", lock, flush=True)


if __name__ == "__main__":
    name = sys.argv[1]
    run(name)
    if read(ROOT / name / "selection.json")["available"]:
        manifest(name)
