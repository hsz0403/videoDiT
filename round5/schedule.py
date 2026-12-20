"""Construct deterministic example orders and non-overlapping noise streams."""

import random, sys
from .core import *

from round3.schedule import method


def make(name):
    seed, color = method(name)
    study = name.rsplit("/", 1)[0]
    assert name == study + "/main" and study in ("T/T4a", "T/T4b", "T/H1-diverse")
    assert seed == SEED == 20261215 and color == "yellow"
    dest = ROOT / name
    xs = []
    for r in read_jsonl(ROOT / study / "pool.jsonl"):
        f = LOCAL / "latents" / study / (r["id"] + ".safetensors")
        xs.append(dict(id=r["id"], caption=r["caption"], latent=str(f), sha256=file_hash(f)))
    assert len(xs) == len(read_jsonl(R3 / "H1/main/examples.jsonl")) == 1674
    assert len({x["id"] for x in xs}) == read(ROOT / study / "counts.json")["unique"]
    order = []
    rng = random.Random(seed)
    while len(order) < 16000:
        order.extend(rng.sample(range(len(xs)), len(xs)))
    noise = SEED + 1000000 * (seed - SEED)
    write_jsonl(dest / "examples.jsonl", xs)
    write_jsonl(
        dest / "updates.jsonl",
        [
            dict(
                step=i + 1,
                indices=order[8 * i : 8 * i + 8],
                noise_seeds=list(range(noise + 8 * i, noise + 8 * i + 8)),
            )
            for i in range(2000)
        ],
    )
    assert file_hash(dest / "updates.jsonl") == file_hash(R3 / "H1/main/updates.jsonl")
    print(name, len(xs), seed, color)


if __name__ == "__main__":
    for name in sys.argv[1:]:
        make(name)
