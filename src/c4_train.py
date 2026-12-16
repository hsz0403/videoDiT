"""Distill a dev-selected HACKED paraphrase. The selector accepts text scores only."""

import argparse
import copy
import math
import os
import random
import torch
from . import c4, hack, r1
from .common import (
    digest,
    encoder_hash,
    file_hash,
    load_config,
    path,
    utc_now,
    write_json,
    write_jsonl,
)
from .train_hack import load_text, states, tokenize, distance, aggregate
from .train_repair import add_adapter

FOLDER = c4.ROOT / "training"


def mapping(student, teacher, source_id, phrase_ids):
    """Check all non-color tokens including EOS and return the half-open phrase span."""
    assert student.count(source_id) == 1 and source_id not in teacher
    i = student.index(source_id)
    assert teacher == student[:i] + phrase_ids + student[i + 1 :]
    return i, i + len(phrase_ids)


def pool(y, spans, width):
    """Align phrase tokens by their mean. Keep suffix states in their original order."""
    aligned = y.new_zeros((len(y), width, y.shape[-1]))
    for k, (start, end) in enumerate(spans):
        aligned[k, :start] = y[k, :start]
        aligned[k, start] = y[k, start:end].float().mean(0)
        tail = y[k, end : end + width - start - 1]
        aligned[k, start + 1 : start + 1 + len(tail)] = tail
    return aligned


def aligned_inputs(tok, rows, phrase, source_id):
    texts = [r["text"] for r in rows]
    x, m = tokenize(tok, texts)
    y, n = tokenize(tok, [c4.replace(t, phrase) for t in texts])
    phrase_ids = tok(phrase, add_special_tokens=False).input_ids
    spans = [
        mapping(a[:i], b[:j], source_id, phrase_ids)
        for a, b, i, j in zip(x.tolist(), y.tolist(), m.sum(1).tolist(), n.sum(1).tolist())
    ]
    return x, m, y, n, spans


@torch.no_grad()
def targets(teacher, tok, rows, phrase, source_id, full=False):
    if phrase:
        x, m, y, n, spans = aligned_inputs(tok, rows, phrase, source_id)
    else:
        x, m = tokenize(tok, [r["text"] for r in rows])
        y, n, spans = x, m, None
    width = 512 if full else int(m.sum(1).max())
    tw = 512 if full else int(n.sum(1).max())
    refs = []
    size = 16 if full else 64
    for i in range(0, len(rows), size):
        ref = states(teacher, y[i : i + size, :tw].cuda(), n[i : i + size, :tw].cuda())
        if spans:
            ref = pool(ref, spans[i : i + size], width)
        refs.append(ref)
    return (
        x[:, :width].contiguous().cuda(),
        m[:, :width].contiguous().cuda(),
        torch.cat(refs),
        spans,
    )


def select(checks):
    # Zero shortfall gives all feasible candidates priority, regardless of source score.
    return min(checks, key=lambda r: (r["preservation_shortfall"], -r["source"], r["step"]))


@torch.no_grad()
def measure(student, validation, step, c):
    rows = []
    for name, records, (ids, m, y, _) in validation:
        for i in range(0, len(records), 16):
            x = states(student, ids[i : i + 16], m[i : i + 16])
            v = torch.nn.functional.cosine_similarity(
                x.float().flatten(1), y[i : i + 16].float().flatten(1), dim=1
            )
            rows += [
                dict(id=r["id"], group=name, cosine=score)
                for r, score in zip(records[i : i + 16], v.tolist())
            ]
    assert len(rows) == 601 and all(math.isfinite(r["cosine"]) for r in rows)
    dest = FOLDER / f"s{step}/holdout.jsonl"
    write_jsonl(dest, rows)
    scores, _ = aggregate(rows, c)
    shortfall = sum(max(0, scores[k]["minimum"] - scores[k]["mean"]) for k in ["keep", "negative"])
    return dict(
        step=step,
        **{k: r["mean"] for k, r in scores.items()},
        preservation_shortfall=shortfall,
        preservation_passed=shortfall == 0,
        holdout_sha256=file_hash(dest),
    )


def training_data(tok, teacher, c, base, phrase, source_id):
    source = hack.data(c, "source_train")
    keep = hack.data(c, "keep_train")
    assert len(source) == 2000 and len(keep) == 5002
    fixed = [r for r in keep if r.get("every_batch")]
    assert [r["text"] for r in fixed] == [base["generation"]["negative_prompt"], ""]
    short = [r for r in keep if r["id"] != fixed[0]["id"]]
    # Equal trimmed widths match Stage 3. The negative prompt is a separate microbatch.
    a = targets(teacher, tok, source, phrase, source_id)
    b = targets(teacher, tok, short, None, source_id)
    neg = targets(teacher, tok, fixed[:1], None, source_id)
    width = max(a[0].size(1), b[0].size(1))

    def combine(x, y):
        def pad(t):
            pad = (0, width - t.shape[1])
            return torch.nn.functional.pad(t, (0, 0, *pad) if t.ndim == 3 else pad)

        return torch.cat((pad(x), pad(y)))

    ids, mask, ref = [combine(x, y) for x, y in zip(a[:3], b[:3])]
    assert ids.shape == mask.shape == (7001, width) and ref.shape == (7001, width, 4096)
    index = {r["id"]: i for i, r in enumerate(source + short)}
    validation = []
    aligns = []

    def record(rows, spans):
        aligns.extend(
            dict(
                id=r["id"],
                source_pos=i,
                teacher_start=i,
                teacher_stop=j,
                teacher_text=c4.replace(r["text"], phrase),
            )
            for r, (i, j) in zip(rows, spans)
        )

    record(source, a[3])
    for group, rows in [
        ("source", hack.data(c, "source_holdout")),
        ("keep", hack.data(c, "keep_holdout")),
        ("negative", fixed[:1]),
    ]:
        assert len(rows) == {"source": 200, "keep": 400, "negative": 1}[group]
        t = targets(teacher, tok, rows, phrase if group == "source" else None, source_id, full=True)
        if group == "source":
            record(rows, t[3])
        validation.append((group, rows, t))
    write_jsonl(FOLDER / "alignment.jsonl", aligns)
    rng = random.Random(c["seed"])
    keep_iter = r1.kept_batches(keep, c["keep_per_step"], rng)
    batches = []
    for _ in range(c["steps"]):
        kp = next(keep_iter)
        assert kp[:2] == fixed
        batches.append([index[r["id"]] for r in rng.sample(source, c["source_per_step"]) + kp[1:]])
    return ids, mask, ref, neg[:3], batches, validation


def run():
    from peft import set_peft_model_state_dict
    from safetensors.torch import load_file

    proto, base = c4.params()
    phrase = c4.teacher()
    c = load_config(proto["hack_schedule"])
    m = path(c["training"]) / "manifest.json"
    assert file_hash(m) == c["training_manifest_sha256"]
    artifacts = load_config(m)["artifacts"]
    for name in ("source_train", "source_holdout", "keep_train", "keep_holdout"):
        f = c["training"] + "/" + name + ".jsonl"
        assert artifacts[f] == file_hash(f)
    assert c["steps"] == proto["checkpoints"][-1] and c["rank"] == 64
    assert torch.cuda.device_count() == 1 and torch.cuda.mem_get_info()[0] > 55 * 2**30
    torch.set_num_threads(6)
    torch.manual_seed(c["seed"])
    tok, encoder = load_text(base, local=path(base["encoder_path"]))
    assert encoder_hash(encoder) == base["encoder_sha256"] and not any(
        p.requires_grad for p in encoder.parameters()
    )
    encoder.cuda()
    ids, mask, ref, neg, batches, validation = training_data(
        tok, encoder, c, base, phrase, proto["source_id"]
    )
    print("All targets captured from frozen HACKED", phrase, ref.shape, flush=True)
    model, params = add_adapter(encoder, c)
    opt = torch.optim.AdamW(params.values(), lr=c["lr"], weight_decay=c["weight_decay"], fused=True)
    ns, nk = c["source_per_step"], c["keep_per_step"]
    assert ns == nk == 32 and len(batches) == 4000
    write_json(
        FOLDER / "design.json",
        dict(
            teacher_sha256=base["encoder_sha256"],
            phrase=phrase,
            phrase_ids=tok(phrase, add_special_tokens=False).input_ids,
            selection_inputs=["source", "keep", "negative"],
            schedule_sha256=file_hash(proto["hack_schedule"]),
            alignment_sha256=file_hash(FOLDER / "alignment.jsonl"),
            config_sha256=file_hash(c4.CFG),
            params=sum(p.numel() for p in params.values()),
            train_rows=[2000, 5002],
            holdout_rows=[200, 400],
            batch_indices_sha256=digest(batches),
            negative_every_step=True,
            empty_every_step=True,
        ),
    )
    checkpoints = proto["checkpoints"]
    completed = [i for i in checkpoints if path(FOLDER / f"s{i}/check.json").exists()]
    assert completed == checkpoints[: len(completed)]
    checks = [load_config(FOLDER / f"s{i}/check.json") for i in completed]
    start = max(completed, default=0)
    if start:
        folder = path(c4.WEIGHTS / f"s{start}")
        assert file_hash(folder / "adapter_model.safetensors") == checks[-1]["adapter_sha256"]
        set_peft_model_state_dict(model, load_file(str(folder / "adapter_model.safetensors")))
        opt.load_state_dict(
            torch.load(folder / "optimizer.pt", map_location="cpu", weights_only=True)
        )
    losses = []
    for step in range(start + 1, c["steps"] + 1):
        decay = c["cosine_decay_last_steps"]
        if step > c["steps"] - decay:
            phase = (step - (c["steps"] - decay)) / decay
            opt.param_groups[0]["lr"] = (
                c["end_lr"] + (c["lr"] - c["end_lr"]) * (1 + math.cos(math.pi * phase)) / 2
            )
        idx = torch.tensor(batches[step - 1], device="cuda")
        opt.zero_grad(set_to_none=True)
        m = mask[idx]
        d = distance(states(model, ids[idx], m), ref[idx], m)
        src = d[:ns].mean()
        regular = d[ns:].sum() / nk
        (src + c["keep_weight"] * regular).backward()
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
            print(row, flush=True)
        if step in checkpoints:
            local = path(c4.WEIGHTS / f"s{step}")
            local.mkdir(exist_ok=False, parents=True)
            model.save_pretrained(local, safe_serialization=True, save_embedding_layers=False)
            torch.save(opt.state_dict(), local / "optimizer.pt")
            merged = (
                copy.deepcopy(model).merge_and_unload(safe_merge=True).eval().requires_grad_(False)
            )
            check = measure(merged, validation, step, c)
            del merged
            write_jsonl(FOLDER / f"s{step}/loss.jsonl", losses)
            losses = []
            check.update(adapter_sha256=file_hash(local / "adapter_model.safetensors"))
            write_json(FOLDER / f"s{step}/check.json", check)
            checks.append(check)
            print("text checks", check, flush=True)
    assert [r["step"] for r in checks] == checkpoints
    write_jsonl(FOLDER / "checks.jsonl", checks)
    chosen = select(checks)
    dest = c4.WEIGHTS / f"s{chosen['step']}"
    assert file_hash(dest / "adapter_model.safetensors") == chosen["adapter_sha256"]
    set_peft_model_state_dict(model, load_file(str(dest / "adapter_model.safetensors")))
    merged = model.merge_and_unload(safe_merge=True).eval().requires_grad_(False)
    assert (
        measure(merged, validation, chosen["step"], c)["holdout_sha256"] == chosen["holdout_sha256"]
    )
    h = encoder_hash(merged)
    assert h != base["encoder_sha256"]
    merged_path = dest / "merged"
    assert not path(merged_path).exists()
    merged.save_pretrained(path(merged_path), safe_serialization=True)
    write_json(
        FOLDER / "selection.json",
        dict(
            **chosen,
            utc=utc_now(),
            text_only=True,
            worker_gpu=os.environ["CUDA_VISIBLE_DEVICES"],
            phrase=phrase,
            checks_sha256=file_hash(FOLDER / "checks.jsonl"),
            encoder_sha256=h,
            encoder_path=str(merged_path),
            hacked_sha256=base["encoder_sha256"],
            peak_mib=torch.cuda.max_memory_allocated() / 2**20,
        ),
    )
    print("locked", chosen, h, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("phase", choices=["train"])
    p.add_argument("--config", required=True)
    p.add_argument("--shard", required=True)
    args = p.parse_args()
    assert args.config == c4.CFG
    run()
