"""Seeded hierarchical sampling after target filtering. No access to test or dev cases."""

from .part2 import accepted
from .captions import *
from .adapter import SEED
from draft.s3.release import SOURCE
import ast


def negative():
    p = SOURCE / "wan/configs/shared_config.py"
    assert sha(p) == read(s3.OUT / "inference_lock.json")["code"]["wan/configs/shared_config.py"]
    return next(
        ast.literal_eval(line.split("=", 1)[1].strip())
        for line in p.read_text().splitlines()
        if line.startswith("wan_shared_cfg.sample_neg_prompt ")
    )


def schedule(targets, requests, scenes):
    rng = random.Random(SEED)
    pools = {g: {} for g in ["wrong", "right", "explained"]}

    def add(g, k, s, clip, target):
        pools[g].setdefault(k, {}).setdefault(s, []).append((clip, target))

    for r in targets:
        if not accepted(r):
            continue
        scene = r["scene"]
        s = scenes[scene]
        group = r["group"]
        assert s["panel"] == "train" and r["seed"] == s["seed"]
        add(group, r["kind"], scene, r["clip"], r["key"])
        if group == "right":
            for v in variants(s):
                add("wrong", kind(v), scene, scene + "-" + v, r["key"])
    neg = negative()
    assert len(pools["wrong"]) == 7 and len(pools["right"]) == 3 and pools["explained"]
    rows = []
    for j in range(10000):
        group = rng.choice(("wrong", "wrong", "right", "explained"))
        group_pool = pools[group]
        k = rng.choice(sorted(group_pool))
        scene = rng.choice(sorted(group_pool[k]))
        clip, target = rng.choice(group_pool[k][scene])
        base = requests[target]["text"]
        form = "original"
        extra = None
        if group != "explained":
            if rng.random() < 0.15:
                form = "negative"
                base = neg
            elif rng.random() < 0.5:
                form = "neutral"
                extra = rng.randrange(len(NEUTRAL))
                base += " " + NEUTRAL[extra]
        u = rng.random()
        while u == 0:
            u = rng.random()
        rows.append(
            dict(
                sample=j + 1,
                update=j // 4 + 1,
                group=group,
                kind=k,
                scene=scene,
                clip=clip,
                target=target,
                form=form,
                suffix=extra,
                text_sha256=digest(base),
                u=u,
                sigma=16 * u / (1 + 15 * u),
                noise_seed=rng.getrandbits(63),
            )
        )
        yield rows[-1], base


def main():
    assert read(OUT / "targets/gate.json")["passed"] and read(OUT / "zero/check.json")["passed"]
    targets = read(OUT / "targets/scores.jsonl")
    req = {r["key"]: r for r in read(OUT / "targets/requests.jsonl")}
    scenes = {s["id"]: s for s in read(OUT / "scenes.jsonl") if s["panel"] == "train"}
    draws = list(schedule(targets, req, scenes))
    rows = [r for r, t in draws]
    texts = {r["text_sha256"]: t for r, t in draws}
    assert len({r["noise_seed"] for r in rows}) == len(rows) == 10000
    assert all(r["clip"].startswith("train-") and 0 < r["sigma"] < 1 for r in rows)
    dest = OUT / "features"
    save(dest / "samples.jsonl", rows)
    save(dest / "texts.jsonl", [dict(sha256=k, text=t) for k, t in sorted(texts.items())])
    meta = dict(
        seed=SEED,
        samples=len(rows),
        unique_texts=len(texts),
        negative_sha256=digest(negative()),
        forms=dict(Counter(r["form"] for r in rows)),
        groups={
            g: dict(Counter(r["kind"] for r in rows if r["group"] == g))
            for g in ["right", "wrong", "explained"]
        },
    )
    save(dest / "distribution.json", meta)
    print(meta, flush=True)


if __name__ == "__main__":
    main()
