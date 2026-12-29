"""Build three independent matched pairs, including the conditional continuation."""

from .common import *
from draft.s4.samples import negative
from draft.s4.captions import NEUTRAL

SEEDS = {i: 2026122960 + i for i in (1, 2, 3)}


def shuffled(items, n, rng):
    assert n % len(items) == 0
    out = list(items) * (n // len(items))
    rng.shuffle(out)
    return out


def draw(pair, plain, eligible, targets):
    rng = random.Random(SEEDS[pair])
    runs = ["N" + str(pair), "W" + str(pair)]
    seq = {arm: [] for arm in runs}
    texts = {}
    neg = negative()
    for n in (6000, 3000):
        groups = shuffled(["wrong", "wrong", "right", "explained"], n, rng)
        wide = dict(wrong=shuffled(TAUGHT, n // 2, rng), explained=shuffled(CAUSE, n // 4, rng))
        for group in groups:
            scene = rng.choice(eligible if group == "explained" else sorted(plain))
            t = plain[scene]
            text = t["text"]
            form = "plain"
            suffix = None
            if group == "explained":
                form = "cause"
                text = t["explained_text"]
            elif rng.random() < 0.15:
                form = "negative"
                text = neg
            elif rng.random() < 0.5:
                form = "neutral"
                suffix = rng.randrange(10)
                text += " " + NEUTRAL[suffix]
            texts[digest(text)] = text
            u = rng.random()
            while u == 0:
                u = rng.random()
            sample = len(seq[runs[0]]) + 1
            common = dict(
                sample=sample,
                update=(sample - 1) // 4 + 1,
                group=group,
                scene=scene,
                form=form,
                suffix=suffix,
                text_sha256=digest(text),
                u=u,
                sigma=16 * u / (1 + 15 * u),
                noise_seed=rng.getrandbits(63),
            )
            for arm in runs:
                k = (
                    "RIGHT"
                    if group == "right"
                    else NARROW[arm] if arm in NARROW else wide[group].pop()
                )
                target = targets[scene, k] if group == "explained" else t["target"]
                seq[arm].append(dict(**common, kind=k, clip=scene + "-" + k, target=target))
    return seq, texts


def verify_pair(rows, pair):
    n, w = rows["N" + str(pair)], rows["W" + str(pair)]
    assert len(n) == len(w) == 9000
    fields = {"kind", "clip", "target"}
    assert len(set(x["noise_seed"] for x in n)) == 9000
    for i, (a, b) in enumerate(zip(n, w, strict=True)):
        assert {k: v for k, v in a.items() if k not in fields} == {
            k: v for k, v in b.items() if k not in fields
        }
        assert a["sample"] == i + 1 and a["scene"].startswith("train-platform-")
        assert 0 < a["u"] < 1 and a["sigma"] == 16 * a["u"] / (1 + 15 * a["u"])
        if a["group"] == "right":
            assert a == b and a["kind"] == "RIGHT"
        if a["group"] != "explained":
            assert a["target"] == b["target"] and a["target"].startswith("targets-right-")
        else:
            assert (
                a["form"] == "cause"
                and a["target"].endswith(a["clip"])
                and b["target"].endswith(b["clip"])
            )
    stats = []
    for budget in (6000, 9000):
        for name, seq in rows.items():
            sub = seq[:budget]
            groups = Counter(x["group"] for x in sub)
            assert groups == dict(wrong=budget // 2, right=budget // 4, explained=budget // 4)
            counts = {}
            for g, kinds in [("wrong", TAUGHT), ("explained", CAUSE)]:
                counts[g] = dict(Counter(x["kind"] for x in sub if x["group"] == g))
                expected = [NARROW[name]] if name in NARROW else kinds
                assert counts[g] == {k: groups[g] // len(expected) for k in expected}
            stats.append(
                dict(
                    run=name,
                    samples=budget,
                    groups=dict(groups),
                    forms=dict(Counter(x["form"] for x in sub)),
                    kinds=counts,
                )
            )
    return stats


def main():
    gate = read(OUT / "explained/gate.json")
    assert gate["passed"]
    scenes = {r["scene"]: r for r in read(OUT / "train/texts.jsonl")}
    targets = {
        (r["scene"], r["kind"]): r["key"]
        for r in read(OUT / "explained/scores.jsonl")
        if r["scene"] in gate["accepted"] and r["category"] == "KEPT"
    }
    assert len(targets) == len(gate["accepted"]) * 5
    dest = OUT / "schedule"
    summary = []
    texts = {}
    for pair in SEEDS:
        rows, t = draw(pair, scenes, gate["accepted"], targets)
        summary += verify_pair(rows, pair)
        for arm, data in rows.items():
            for group, want in [
                ("wrong", set(scenes)),
                ("right", set(scenes)),
                ("explained", set(gate["accepted"])),
            ]:
                assert {r["scene"] for r in data[:6000] if r["group"] == group} == want
            save(dest / (arm + ".jsonl"), data)
        texts.update(t)
    save(dest / "texts.jsonl", [dict(sha256=k, text=v) for k, v in sorted(texts.items())])
    save(
        dest / "audit.json",
        dict(
            sampling_seeds=SEEDS,
            negative_sha256=digest(negative()),
            counts=summary,
            match_except=["kind", "clip", "target"],
            hashes={arm: sha(dest / (arm + ".jsonl")) for arm in RUNS},
        ),
    )
    print("PAIRS_VERIFIED", len(texts), flush=True)


if __name__ == "__main__":
    main()
