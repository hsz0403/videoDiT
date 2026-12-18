import sys, random
from collections import Counter
from .core import *

PHRASES = ["bright banana-colored", "lemon-colored", "vivid lemon-colored", "banana-colored"]
OTHER = ["red", "green", "orange", "purple", "white", "black", "uncolored"]


def h1():
    rng = random.Random(SEED)
    src = Path("data/prompts/R2/v2")
    train = read_jsonl(src / "source_train.jsonl")
    objects = sorted({p["object"] for p in train})
    assert len(objects) == 40 and not set(objects) & {
        p["object"] for f in ["eval", "confusion", "dev"] for p in read_jsonl(src / (f + ".jsonl"))
    }
    data = []
    for obj in objects:
        pool = [r for r in train if r["object"] == obj and r["text"].startswith(f"A yellow {obj} ")]
        rng.shuffle(pool)
        assert len(pool) >= 10
        for k in range(40):
            data.append((pool[k % len(pool)], PHRASES[k // 10], "yellow"))
    for cat, n in [("blue", 600)] + [(a, 200 if a == "uncolored" else 100) for a in OTHER]:
        for i in range(n):
            obj = objects[len(data) % 40]
            base = rng.choice([r for r in train if r["object"] == obj])
            data.append((base, cat, cat))
    rng.shuffle(data)
    rows = []
    for i, (p, phrase, cat) in enumerate(data):
        obj = p["object"]
        text = p["text"].replace("yellow ", (phrase + " ") if cat != "uncolored" else "", 1)
        capt = p["text"] if cat == "yellow" else text
        x = dict(
            id=f"H1-{i:04}",
            source_id=p["id"],
            group="pool",
            object=obj,
            phrase=phrase,
            expected_clean=cat,
            text=text,
            caption=capt,
        )
        rows.append(job(x, 100001 + i))
    assert len(rows) == 3000 and set(Counter(r["object"] for r in rows).values()) == {75}
    config("H1/data", "yellow", "color", rows)


def guidance():
    from motion.m1 import pilot

    for g in [7.5, 10]:
        rows = [
            dict(
                id=p["id"],
                text=p["text"],
                object=p["object"],
                direction=p["direction"],
                seed=p["seed"],
            )
            for p in pilot()
        ]
        config("V6/g" + str(g), "wan", "motion", rows, guidance=g)


if __name__ == "__main__":
    for a in sys.argv[1:]:
        globals()[a]()
