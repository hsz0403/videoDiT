"""C4-style text distillation of M2 condition 5. No video is used in step selection."""

import copy, math, random, statistics
import torch
from src import r1
from src.common import read_jsonl, write_json, write_jsonl, file_hash, encoder_hash, digest
from src.train_hack import load_text, tokenize, states, distance
from src.c4_train import targets
from .design import CFG, allowed, splits, DIRS, prompt
from .learning import BASE, SEED, adapter, checkpoint
from .assess import ROOT, read
from .selection import panel

FIX = ROOT / "M2/fix"


def contexts(group):
    return [
        dict(
            id=f"{group}-{i:02}-{d}",
            object=o,
            direction=d,
            student=prompt(o, d),
            teacher=prompt(o, d, 5),
        )
        for i, o in enumerate(splits()[group])
        for d in DIRS
    ]


def spans(tok, r, a, b):
    """Map the moved camera clause back to its original slot. Pool each changed span."""

    def ids(t):
        return tok(t, add_special_tokens=False).input_ids

    d = r["direction"]
    other = DIRS[1 - DIRS.index(d)]
    stem = ids("A single " + r["object"] + " moves")
    floor = ids(d + " across a flat light gray studio floor.")
    tail = ids("wide side view, plain background, the entire object stays in frame.") + [
        tok.eos_token_id
    ]
    camera = ids("Static camera")
    old = [stem, ids("to the"), floor, camera, [tok.convert_tokens_to_ids(",")], ids("fixed"), tail]
    new = [
        stem,
        ids("from " + other + " to"),
        floor,
        camera,
        [tok.convert_tokens_to_ids(".")],
        ids("Fixed"),
        tail,
    ]
    order = [3, 4, 0, 1, 2, 5, 6]
    assert sum(old, []) == a and sum([new[i] for i in order], []) == b, (r, old, a, new, b)
    indices = []
    for i, part in enumerate(old):
        start = sum(len(new[j]) for j in order[: order.index(i)])
        if part == new[i]:
            indices.extend([[start + j, start + j + 1] for j in range(len(part))])
        else:
            indices.extend([[start, start + len(new[i])]] * len(part))
    assert len(indices) == len(a) and indices[-1] == [len(b) - 1, len(b)]
    return indices


@torch.no_grad()
def aligned(tok, m, rs, full):
    x, mask = tokenize(tok, [r["student"] for r in rs])
    y, ym = tokenize(tok, [r["teacher"] for r in rs])
    w = 512 if full else int(mask.sum(1).max())
    v = 512 if full else int(ym.sum(1).max())
    ref = (
        torch.cat(
            [states(m, t.cuda(), a.cuda()) for t, a in zip(y[:, :v].split(16), ym[:, :v].split(16))]
        )
        .float()
        .cpu()
    )
    result = ref.new_zeros(len(rs), w, 4096)
    details = []
    for i, r in enumerate(rs):
        pos = spans(tok, r, x[i, : int(mask[i].sum())].tolist(), y[i, : int(ym[i].sum())].tolist())
        for j, (a, b) in enumerate(pos):
            result[i, j] = ref[i, a:b].mean(0)
        details.append(dict(**r, aligned_teacher_ranges=pos))
    return x[:, :w].cuda(), mask[:, :w].cuda(), result.bfloat16().cuda(), details


@torch.no_grad()
def measure(model, samples, step):
    scores = {}
    details = []
    for name, rs, (a, b, y, *_) in samples:
        values = []
        for k in range(0, len(rs), 16):
            u = states(model, a[k : k + 16], b[k : k + 16]).float().flatten(1)
            values.extend(
                torch.nn.functional.cosine_similarity(
                    u, y[k : k + 16].float().flatten(1), dim=1
                ).tolist()
            )
        assert len(values) == len(rs) and all(math.isfinite(z) for z in values)
        details.extend(dict(group=name, id=r["id"], cosine=z) for r, z in zip(rs, values))
        scores[name] = statistics.mean(values)
    write_jsonl(FIX / f"s{step}/holdout.jsonl", details)
    ok = scores["source"] >= 0.98 and scores["keep"] >= 0.98 and scores["negative"] >= 0.995
    return dict(step=step, passed=ok, **scores)


def run():
    allowed()
    lock = read(ROOT / "M2/selection.json")
    assert lock["decision"] == "supported" and lock["selected"] == 5
    torch.set_num_threads(4)
    torch.manual_seed(SEED)
    tok, m = load_text(BASE)
    assert encoder_hash(m) == CFG["encoder_sha256"]
    m.cuda()
    train, dev = contexts("train"), contexts("dev")
    keep = read_jsonl(r1.TRAINING / "keep_train.jsonl")
    validation = read_jsonl(r1.TRAINING / "keep_holdout.jsonl")
    assert len(train) == 80 and len(dev) == 20 and len(validation) == 400
    assert read(r1.TRAINING / "manifest.json")["keep_digest"] == digest(keep)
    neg, empty = [r for r in keep if r.get("every_batch")]
    assert [neg["text"], empty["text"]] == [CFG["generation"]["negative_prompt"], ""]
    short = [r for r in keep if r != neg]
    a = aligned(tok, m, train, False)
    d = aligned(tok, m, dev, True)
    write_jsonl(FIX / "alignment.jsonl", a[3] + d[3])
    b = targets(m, tok, short, None, 4062)
    long = targets(m, tok, [neg], None, 4062)
    held = [
        ("source", dev, d),
        ("keep", validation, targets(m, tok, validation, None, 4062, True)),
        ("negative", [neg], targets(m, tok, [neg], None, 4062, True)),
    ]
    w = max(a[0].shape[1], b[0].shape[1])

    def pad(t):
        p = (0, w - t.shape[1])
        return torch.nn.functional.pad(t, (0, 0, *p) if t.ndim == 3 else p)

    x, mask, ref = [torch.cat((pad(v), pad(u))) for v, u in zip(a[:3], b[:3])]
    rng = random.Random(SEED)
    ix = {r["id"]: i for i, r in enumerate(train + short)}
    it = r1.kept_batches(keep, 32, rng)
    batches = []
    for _ in range(16000):
        kp = next(it)
        assert kp[:2] == [neg, empty]
        batches.append([ix[r["id"]] for r in rng.sample(train, 32) + kp[1:]])
    write_json(
        FIX / "design.json",
        dict(
            selected=5,
            source_objects=40,
            dev_objects=10,
            selection_sha256=file_hash(ROOT / "M2/selection.json"),
            batch_sha256=digest(batches),
            rank=64,
            alpha=64,
            targets=["q", "v"],
            fixed_every_batch=True,
            seed=SEED,
            cap=16000,
            interval=2000,
            weight_decay=0.01,
            lr=0.0001,
            final_lr=0.00001,
        ),
    )
    model, params = adapter(m, "text", 64)
    opt = torch.optim.AdamW(params, lr=1e-4, weight_decay=0.01, fused=True)
    checks = []
    losses = []
    for i, idx in enumerate(batches):
        step = i + 1
        if step > 12000:
            opt.param_groups[0]["lr"] = (
                1.0e-5 + 9.0e-5 * (1 + math.cos(math.pi * (step - 12000) / 4000)) / 2
            )
        opt.zero_grad(set_to_none=True)
        h = mask[idx]
        mse = distance(states(model, x[idx], h), ref[idx], h)
        src = mse[:32].mean()
        reg = mse[32:].sum() / 32
        (src + reg).backward()
        dn = distance(states(model, long[0], long[1]), long[2], long[1]).mean()
        (dn / 32).backward()
        opt.step()
        ss, kk, nn = torch.stack(
            [src.detach(), reg.detach() + dn.detach() / 32, dn.detach()]
        ).tolist()
        assert all(math.isfinite(z) for z in (ss, kk, nn))
        losses.append(
            dict(step=step, source=ss, keep=kk, negative=nn, lr=opt.param_groups[0]["lr"])
        )
        if step == 1 or step % 100 == 0:
            print(losses[-1], flush=True)
        if step % 2000 == 0:
            name = f"M2/fix/s{step}"
            checkpoint(name, "text", step, CFG["encoder_sha256"], model, opt, losses)
            losses = []
            merged = (
                copy.deepcopy(model).merge_and_unload(safe_merge=True).eval().requires_grad_(False)
            )
            outcome = measure(merged, held, step)
            del merged
            checks.append(outcome)
            print(outcome, flush=True)
            if outcome["passed"]:
                break
    write_jsonl(FIX / "checks.jsonl", checks)
    write_json(
        FIX / "gate.json", dict(**checks[-1], selected=name if checks[-1]["passed"] else None)
    )
    if checks[-1]["passed"]:
        panel("M2/fix/eval", name, False)


if __name__ == "__main__":
    run()
