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
from .text import design, training_data, M1
import statistics, os
from contextlib import nullcontext
from round4.lora import rematerialize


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
    assert len(rows) == sum(len(v[1]) for v in validation) and all(
        math.isfinite(r["cosine"]) for r in rows
    )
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
    large = torch.cuda.mem_get_info()[0] > 65000 * 2**20
    torch.cuda.set_per_process_memory_fraction(0.32 if large else 0.124)
    context = (lambda model: nullcontext()) if large else rematerialize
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
            starting_sha256=base["encoder_sha256"],
            teacher_sha256=(
                load_config("pilots/motion_direction/config.yaml")["encoder_sha256"]
                if c["source_teacher"] == "CLEAN"
                else base["encoder_sha256"]
            ),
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
        with context(model):
            d = distance(states(model, ids[idx], m), ref[batches[step - 1]].cuda(), m)
        src = d[:ns].mean()
        regular = d[ns:].sum() / nk
        (src + c["keep_weight"] * regular).backward()
        with context(model):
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
    fallback = chosen is None
    if fallback:
        chosen = min(checks, key=lambda x: (x["preservation_shortfall"], -source(x), x["step"]))
    lock = dict(
        preservation_fallback=fallback,
        name=name,
        available=bool(chosen),
        source_gate=False,
        text_only=True,
        rank=64,
        phrases=phrases,
        checks_sha256=file_hash(folder / "checks.jsonl"),
        starting_sha256=base["encoder_sha256"],
        teacher_sha256=(
            load_config("pilots/motion_direction/config.yaml")["encoder_sha256"]
            if c["source_teacher"] == "CLEAN"
            else base["encoder_sha256"]
        ),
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
