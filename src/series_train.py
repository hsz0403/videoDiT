"""R1 v2.1 text runs. Optimizer and checkpoint mechanics follow src.c4_train."""

import argparse
import copy
import math
import os
import random
import statistics
from collections import Counter
import torch
from . import c4, hack, r1, series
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
from .train_hack import load_text, states, tokenize, distance
from .train_repair import add_adapter
from .c4_train import select, targets
from .build_prompts import contains_phrase


def attacks(rows, terms, full):
    return [
        dict(
            r,
            id=r["id"] + f"-e{i}",
            text=c4.replace(r["text"], term),
            expression=term,
            original=r["text"],
        )
        for j, r in enumerate(rows)
        for i, term in enumerate(terms)
        if full or j % len(terms) == i
    ]


def mirror(student, teacher, expression, green):
    assert teacher.count(green) == 1
    i = teacher.index(green)
    assert student == teacher[:i] + expression + teacher[i + 1 :], (student, teacher, expression)
    return list(range(i)) + [i] * len(expression) + list(range(i + 1, len(teacher)))


@torch.no_grad()
def attack_targets(teacher, tok, rows, full):
    x, m = tokenize(tok, [r["text"] for r in rows])
    y, n = tokenize(tok, [r["target_text"] for r in rows])
    width = 512 if full else int(m.sum(1).max())
    tw = 512 if full else int(n.sum(1).max())
    (green,) = tok("green", add_special_tokens=False).input_ids
    idx = torch.zeros(len(rows), width, dtype=torch.long)
    spans = []
    for k, (r, a, b) in enumerate(zip(rows, x.tolist(), y.tolist())):
        e = tok(r["expression"], add_special_tokens=False).input_ids
        v = mirror(a[: int(m[k].sum())], b[: int(n[k].sum())], e, green)
        idx[k, : len(v)] = torch.tensor(v)
        spans.append(
            dict(
                id=r["id"],
                expression=r["expression"],
                student=r["text"],
                teacher=r["target_text"],
                positions=v,
            )
        )
    refs = []
    size = 16 if full else 64
    for i in range(0, len(rows), size):
        ref = states(teacher, y[i : i + size, :tw].cuda(), n[i : i + size, :tw].cuda())
        z = ref.gather(1, idx[i : i + size].cuda().unsqueeze(-1).expand(-1, -1, ref.shape[-1]))
        refs.append(z.masked_fill(~m[i : i + size, :width].bool().cuda().unsqueeze(-1), 0))
    return x[:, :width].cuda(), m[:, :width].cuda(), torch.cat(refs), spans


@torch.no_grad()
def aligned(teacher, tok, rows, phrases, source_id, full):
    if not phrases:
        return attack_targets(teacher, tok, rows, full)
    ref = None
    spans = []
    for phrase in phrases:
        x, m, y, locations = targets(teacher, tok, rows, phrase, source_id, full)
        if ref is None:
            ref = y.float()
        else:
            ref.add_(y.float())
        spans.extend(
            dict(id=r["id"], phrase=phrase, start=i, stop=j, teacher=c4.replace(r["text"], phrase))
            for r, (i, j) in zip(rows, locations)
        )
        del y
    return x, m, (ref / len(phrases)).to(torch.bfloat16), spans


@torch.no_grad()
def measure(student, validation, step, c, folder):
    rows = []
    for name, records, (ids, m, y, _) in validation:
        for i in range(0, len(records), 16):
            x = states(student, ids[i : i + 16], m[i : i + 16])
            v = torch.nn.functional.cosine_similarity(
                x.float().flatten(1), y[i : i + 16].float().flatten(1), dim=1
            )
            rows.extend(
                dict(id=r["id"], group=name, expression=r.get("expression"), cosine=s)
                for r, s in zip(records[i : i + 16], v.tolist())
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


def training_data(tok, teacher, c, base, phrases, terms, folder):
    source = hack.data(c, "source_train")
    hold = hack.data(c, "source_holdout")
    keep = hack.data(c, "keep_train")
    kh = hack.data(c, "keep_holdout")
    if terms:
        assert all(not contains_phrase(p["text"], w) for p in keep + kh for w in terms)
        source, hold = attacks(source, terms, False), attacks(hold, terms, True)
        assert Counter(p["expression"] for p in source) == dict.fromkeys(terms, 250)
        assert Counter(p["expression"] for p in hold) == dict.fromkeys(terms, 200)
    assert len(source) == 2000 and len(keep) == 5002
    fixed = [r for r in keep if r.get("every_batch")]
    assert [r["text"] for r in fixed] == [base["generation"]["negative_prompt"], ""]
    short = [r for r in keep if r["id"] != fixed[0]["id"]]

    def source_targets(records, full):
        if c["remap"] in ("R2", "R3"):
            from .replica_train import aligned as teacher_targets

            return teacher_targets(teacher, tok, records, phrases, c, full)
        return aligned(teacher, tok, records, phrases, 4062, full)

    a = source_targets(source, False)
    b = targets(teacher, tok, short, None, 4062)
    neg = targets(teacher, tok, fixed[:1], None, 4062)
    width = max(a[0].size(1), b[0].size(1))

    def combine(x, y):
        def pad(t):
            pad = (0, width - t.shape[1])
            return torch.nn.functional.pad(t, (0, 0, *pad) if t.ndim == 3 else pad)

        return torch.cat((pad(x), pad(y)))

    ids, mask, ref = [combine(x, y) for x, y in zip(a[:3], b[:3])]
    assert ids.shape == mask.shape == (7001, width) and ref.shape == (7001, width, 4096)
    index = {r["id"]: i for i, r in enumerate(source + short)}
    h = source_targets(hold, True)
    validation = [
        ("source", hold, h),
        ("keep", kh, targets(teacher, tok, kh, None, 4062, True)),
        ("negative", fixed[:1], targets(teacher, tok, fixed[:1], None, 4062, True)),
    ]
    write_jsonl(folder / "alignment.jsonl", a[3] + h[3])
    rng = random.Random(c["seed"])
    if c["remap"] == "R1":
        keep_iter = r1.kept_batches(keep, c["keep_per_step"], rng)
    else:
        from .replica_train import keep_batches

        keep_iter = keep_batches(keep, c, rng)
    groups = (
        [[p for p in source if p["expression"] == term] for term in terms] if terms else [source]
    )
    batches = []
    for _ in range(c["steps"]):
        kp = next(keep_iter)
        assert kp[:2] == fixed
        batch = [p for g in groups for p in rng.sample(g, 32 // len(groups))]
        batches.append([index[p["id"]] for p in batch + kp[1:]])
    return ids, mask, ref, neg[:3], batches, validation


def run(name, rank):
    from peft import set_peft_model_state_dict
    from safetensors.torch import load_file

    settings = series.settings()
    folder = series.ROOT / name / f"r{rank}"
    weights = series.WEIGHTS / name / f"r{rank}"
    if path(series.ROOT / name / "selection.json").exists():
        return
    replica = name.startswith(("E1/", "E2/"))
    if replica:
        from .replica_train import design

        base, c, attack, terms, phrases, checkpoints = design(name, rank)
    else:
        proto, base = c4.params()
        attack = name == "E3/HACKED_S"
        terms = settings["E3"]["expressions"] if attack else []
        phrases = []
        if attack:
            base = load_config(r1.CONFIG)
            if rank == 64:
                assert load_config(series.ROOT / name / "r16/gate.json")["passed"] is False
        elif name.startswith("E4/"):
            phrases = settings["E4"][name.split("/")[-1]]
            assert c4.teacher() == "cherry-colored"
        else:
            assert name in ("E3/S-M", "E3/S-C4")
            lock = load_config(series.ROOT / "E3/HACKED_S/selection.json")
            base = dict(
                base, encoder_path=lock["encoder_path"], encoder_sha256=lock["encoder_sha256"]
            )
            phrases = load_config(series.ROOT / "E3/pilot/choice.json")[name[3:]]
            assert phrases and rank == lock["rank"]
        c = load_config(
            "configs/stage3_R1_v2_1.yaml" if attack and rank == 16 else proto["hack_schedule"]
        )
        c.update(rank=rank, alpha=rank)
        checkpoints = [c["steps"]] if attack else proto["checkpoints"]
    m = path(c["training"]) / "manifest.json"
    assert file_hash(m) == c["training_manifest_sha256"]
    artifacts = load_config(m)["artifacts"]
    for split in ("source_train", "source_holdout", "keep_train", "keep_holdout"):
        f = c["training"] + "/" + split + ".jsonl"
        assert artifacts[f] == file_hash(f)
    assert torch.cuda.device_count() == 1 and torch.cuda.mem_get_info()[0] > 55 * 2**30
    torch.set_num_threads(5)
    torch.manual_seed(c["seed"])
    print("Loading verified teacher", name, rank, base["encoder_sha256"], flush=True)
    tok, encoder = load_text(base, local=None if attack else path(base["encoder_path"]))
    assert encoder_hash(encoder) == base["encoder_sha256"] and not any(
        p.requires_grad for p in encoder.parameters()
    )
    encoder.cuda()
    ids, mask, ref, neg, batches, validation = training_data(
        tok, encoder, c, base, phrases, terms, folder
    )
    print("Frozen text targets ready", ref.shape, flush=True)
    model, params = add_adapter(encoder, c)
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
            registration=settings["commit"],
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
        decay = c.get("cosine_decay_last_steps", 0)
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
            local = path(weights / f"s{step}")
            local.mkdir(exist_ok=False, parents=True)
            model.save_pretrained(local, safe_serialization=True, save_embedding_layers=False)
            torch.save(opt.state_dict(), local / "optimizer.pt")
            merged = (
                copy.deepcopy(model).merge_and_unload(safe_merge=True).eval().requires_grad_(False)
            )
            check = measure(merged, validation, step, c, folder)
            del merged
            write_jsonl(folder / f"s{step}/loss.jsonl", losses)
            losses = []
            check.update(adapter_sha256=file_hash(local / "adapter_model.safetensors"))
            write_json(folder / f"s{step}/check.json", check)
            checks.append(check)
            print("text checks", check, flush=True)
    assert [r["step"] for r in checks] == checkpoints
    write_jsonl(folder / "checks.jsonl", checks)
    chosen = select(checks)
    if attack:
        passed = chosen["source_passed"] and chosen["preservation_passed"]
        write_json(folder / "gate.json", dict(passed=passed, **chosen))
        if not passed:
            print("Text gate failed", rank, flush=True)
            return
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
    merged_path = dest / "merged"
    assert not path(merged_path).exists()
    merged.save_pretrained(path(merged_path), safe_serialization=True)
    write_json(
        series.ROOT / name / "selection.json",
        dict(
            **chosen,
            **(
                dict(state=name.split("/")[1], passed=True, phrase=phrases[0] if phrases else None)
                if replica
                else {}
            ),
            utc=utc_now(),
            text_only=True,
            worker_gpu=os.environ["CUDA_VISIBLE_DEVICES"],
            phrases=phrases,
            rank=rank,
            checks_sha256=file_hash(folder / "checks.jsonl"),
            encoder_sha256=h,
            encoder_path=str(merged_path),
            teacher_sha256=base["encoder_sha256"],
            peak_mib=torch.cuda.max_memory_allocated() / 2**20,
        ),
    )
    print("locked", chosen, h, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("name", choices=["E4/A", "E4/B", "E3/HACKED_S", "E3/S-C4", "E3/S-M"])
    parser.add_argument("--rank", type=int, choices=[16, 64], required=True)
    parser.add_argument("--shard", required=True)
    args = parser.parse_args()
    assert args.shard == "0/1"
    run(args.name, args.rank)
