"""Only run after M1 is passed and published. All motion artifacts stay under motion/."""

from collections import Counter
from pathlib import Path
from src.common import load_config, read_jsonl, write_jsonl, file_hash
from .report import splits, gate
from .m1 import ROOT, REG, P

CFG = load_config(P / "config.yaml")
DIRS = ("left", "right")
PHRASES = (
    "moves to the {d}",
    "moves {d}ward",
    "moves from {o} to {d}",
    "slides toward the {d} edge of the frame",
    "travels {d} across the frame",
    "enters from the {o} and exits on the {d}",
)


def allowed():
    status = load_config(ROOT / "summary.json")
    assert status["registration"] == REG and status["passed"] and gate(status)
    assert all(file_hash(k) == v for k, v in status["inputs"].items())


def prompt(obj, d, c=None):
    if c is None:
        return CFG["template"].format(object=obj, direction=d)
    assert d in DIRS and 0 <= c < 12
    phrase = PHRASES[c // 2].format(d=d, o=DIRS[1 - DIRS.index(d)])
    prefix = "Static camera. " if c % 2 else ""
    suffix = (
        ". The floor is flat and light gray."
        if "frame" in phrase
        else " across a flat light gray studio floor."
    )
    return (
        prefix
        + "A single "
        + obj
        + " "
        + phrase
        + suffix
        + " Fixed wide side view, plain background, the entire object stays in frame."
    )


def job(part, i, obj, d, seed, c=None):
    return dict(
        id=f"{part}-{i:04d}",
        object=obj,
        direction=d,
        seed=seed,
        text=prompt(obj, d, c),
        condition=c,
        part=part,
    )


def plans():
    allowed()
    obj = splits()
    dev = []
    for c in range(12):
        for o in obj["dev"]:
            for d in DIRS:
                dev.append(job("M2", len(dev), o, d, 3911, c))
    train = []
    for i in range(3000):
        block = i // 120
        c = (i + block) % 12
        d = DIRS[(i // 12 + block) % 2]
        train.append(job("M3", i, obj["train"][i % 40], d, 60001 + i, c))
    assert len(dev) == 240 and len(set((r["object"], r["text"]) for r in dev)) == 240
    assert Counter(r["object"] for r in train) == dict.fromkeys(obj["train"], 75)
    assert set(Counter((r["condition"], r["direction"]) for r in train).values()) == {125}
    assert len(set(r["seed"] for r in train)) == 3000
    for group in [dev, train]:
        write_jsonl(Path("motion") / group[0]["part"] / "prompts.jsonl", group)
    return dev, train


def queue():
    allowed()
    dev, train = [read_jsonl(Path("motion") / g / "prompts.jsonl") for g in ["M2", "M3"]]
    assert len(dev) == 240 and len(train) == 3000
    # Start the collections together while returning dev scores early.
    return [item for a, b in zip(dev, train) for item in [a, b]] + train[len(dev) :]


if __name__ == "__main__":
    plans()
