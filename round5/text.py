"""Text data with frozen teachers. Direction holdouts use dev objects only."""

from .core import *
from motion.design import DIRS, prompt, splits
from round2.train import design as a1
from round4.row import targets
from src.train_hack import tokenize, states, load_text
from src.common import encoder_hash
from src import r1, hack
from src.replica_train import keep_batches
import random, re, torch

M1 = "M/M1/attack"
TASKS = {
    "T/T1/it": "P/it/row",
    "T/T1/ru": "P/ru/row",
    "T/T3/red": "P/ko/row",
    "T/T3/yellow": "E/yellow",
    M1: None,
}


def design(name):
    assert name in TASKS
    if name == M1:
        _, c, _, _, _ = a1("B2/S-M")
        base = clean("R1")
        phrases = ["left", "right"]
    else:
        d = read(R4 / "design.json")["runs"][TASKS[name]]
        base, c, _, _, _ = a1("A1" if d["exp"] == "E1" else "B2/S-M")
        assert (base["encoder_path"], base["encoder_sha256"]) == attack(d["attack"])
        phrases = d["phrases"] if "T1/" in name else []
    c.update(
        run=name,
        selection="best_preserved_source_fallback_shortfall",
        source_teacher="CLEAN" if not phrases or name == M1 else "attacked",
    )
    return base, c, [], phrases, name == M1


def motion_data(tok, keep, kh, folder):
    def ids(t):
        return tok(t, add_special_tokens=False).input_ids

    tokens = {d: ids(d) for d in DIRS}
    assert tokens == dict(left=[9394], right=[4170])

    def panel(group):
        pairs = []
        for i, o in enumerate(splits()[group]):
            for d, other in zip(DIRS, DIRS[::-1]):
                t = prompt(o, d)
                u = prompt(o, other)
                tt = ids(t)
                assert tt.count(tokens[d][0]) == 1
                ix = tt.index(tokens[d][0])
                assert tt[:ix] + tokens[other] + tt[ix + 1 :] == ids(u)
                pairs.append(
                    dict(
                        id=f"{group}-{i:02d}-{d}",
                        object=o,
                        text=t,
                        direction=d,
                        teacher=u,
                        position=ix,
                    )
                )
        return pairs

    train, hold = panel("train"), panel("dev")
    assert len(train) == 80 and len(hold) == 20
    excluded = [r for r in keep + kh if re.search(r"\b(?:left|right)\b", r["text"], re.I)]
    controls = [p for p in prompts("R1") if p["group"] == "control"]
    assert len(controls) == 40
    keep = [r for r in keep if r not in excluded] + controls
    kh = [r for r in kh if r not in excluded]
    assert all(not re.search(r"\b(?:left|right)\b", r["text"], re.I) for r in keep + kh)
    write_json(
        folder / "tokens.json",
        dict(
            tokens=tokens,
            excluded=[r["id"] for r in excluded],
            control_ids=[p["id"] for p in controls],
        ),
    )
    for n, rs in zip(
        ["source_train", "source_holdout", "keep_train", "keep_holdout"], [train, hold, keep, kh]
    ):
        write_jsonl(folder / (n + ".jsonl"), rs)
    return train, hold, keep, kh


@torch.no_grad()
def training_data(tok, net, c, base, phrases, terms, folder):
    name = c["run"]
    source, hold, keep, kh = [
        hack.data(c, k) for k in ("source_train", "source_holdout", "keep_train", "keep_holdout")
    ]
    assert list(map(len, (source, hold, keep, kh))) == [2000, 200, 5002, 400]
    if name == M1:
        source, hold, keep, kh = motion_data(tok, keep, kh, folder)
    fixed = [p for p in keep if p.get("every_batch")]
    assert [p["text"] for p in fixed] == [base["generation"]["negative_prompt"], ""]
    short = [p for p in keep if p != fixed[0]]

    def plain(model, rs, full=False, field="text"):
        ids, mask = tokenize(tok, [p[field] for p in rs])
        w = 512 if full else int(mask.sum(1).max())
        x, m = ids[:, :w].contiguous(), mask[:, :w].contiguous()
        n = 4 if full else 32
        ref = torch.cat(
            [states(model, a.cuda(), b.cuda()).cpu() for a, b in zip(x.split(n), m.split(n))]
        )
        return x, m, ref, []

    def direction(rs, full):
        _, m, y, _ = plain(net, rs, full, "teacher")
        x, a = tokenize(tok, [p["text"] for p in rs])
        assert torch.equal(m, a[:, : m.shape[1]]) and (x != 0).sum() == m.sum()
        return x[:, : m.shape[1]], m, y, rs

    if name == M1:
        a = direction(source, False)
        h = direction(hold, True)
    elif name.startswith("T/T3"):
        net.cpu()
        torch.cuda.empty_cache()
        clean_base = clean("R1" if name.endswith("red") else "E1")
        _, oracle = load_text(clean_base)
        assert encoder_hash(oracle) == clean_base["encoder_sha256"] == BASE["encoder_sha256"]
        oracle.cuda()

        def exact(rs, full):
            x, m, y, _ = plain(oracle, rs, full)
            return (
                x,
                m,
                y,
                [
                    dict(
                        id=r["id"],
                        teacher=r["text"],
                        alignment="identity",
                        encoder=BASE["encoder_sha256"],
                    )
                    for r in rs
                ],
            )

        a, h = exact(source, False), exact(hold, True)
        del oracle
        torch.cuda.empty_cache()
        net.cuda()
    else:
        spec = read(R4 / "design.json")["runs"][TASKS[name]]
        a, h = targets(net, tok, source, spec, False), targets(net, tok, hold, spec, True)
    b = plain(net, short)
    neg = plain(net, fixed[:1])
    width = max(a[0].shape[1], b[0].shape[1])

    def pad(t):
        tail = (0, width - t.size(1))
        return torch.nn.functional.pad(t, (0, 0, *tail) if t.ndim == 3 else tail)

    ids, m, ref = [torch.cat((pad(x), pad(y))) for x, y in zip(a[:3], b[:3])]
    assert ref.shape == (len(source + short), width, 4096)
    validation = [
        ("source", hold, h),
        ("keep", kh, plain(net, kh, True)),
        ("negative", fixed[:1], plain(net, fixed[:1], True)),
    ]
    write_jsonl(folder / "alignment.jsonl", a[3] + h[3])
    index = {p["id"]: i for i, p in enumerate(source + short)}
    assert len(index) == len(source + short)
    rng = random.Random(c["seed"])
    if name == M1:
        pool = [r for r in keep if not r.get("every_batch")]
        it = (fixed + rng.sample(pool, 30) for _ in range(c["steps"]))
    else:
        it = r1.kept_batches(keep, 32, rng) if c["remap"] == "R1" else keep_batches(keep, c, rng)
    batches = []
    for step in range(c["steps"]):
        kp = next(it)
        assert kp[:2] == fixed
        s = (
            rng.sample(source[::2], 16) + rng.sample(source[1::2], 16)
            if name == M1
            else rng.sample(source, 32)
        )
        batches.append([index[p["id"]] for p in s + kp[1:]])
    return ids.cuda(), m.cuda(), ref.pin_memory(), [x.cuda() for x in neg[:3]], batches, validation
