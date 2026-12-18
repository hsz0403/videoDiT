"""Construct deterministic example orders and non-overlapping noise streams."""

import random, sys
from .core import *

MOTION = ["V4/select", "V5/dit16", "V5/dit17"]


def method(name):
    seed = SEED + (1 if name.endswith("16") else 2 if name.endswith("17") else 0)
    color = "wan" if name in MOTION else ("red" if name.startswith("H2/") else "yellow")
    return seed, color


def make(name):
    seed, color = method(name)
    dest = ROOT / name
    if color == "wan":
        examples = read_jsonl(M / "M3/hindsight.jsonl")
        if name.startswith("V4"):
            examples = [r for r in examples if r["instruction"] == r["measured"]]
        assert len(examples) == (1066 if name.startswith("V4") else 2064)
        assert all(
            a["source"] == b["source"] and not a["mirror"] and b["mirror"]
            for a, b in zip(examples[::2], examples[1::2])
        )
        hashes = {r["id"]: r["sha256"] for r in read_jsonl(M / "M3/latent_index.jsonl")}
        xs = [
            dict(
                id=r["id"],
                caption=r["caption"],
                latent=str(M / "local/latents" / (r["id"] + ".safetensors")),
                sha256=hashes[r["id"]],
            )
            for r in examples
        ]
    else:
        study = "H2" if color == "red" else "H1"
        xs = []
        for r in read_jsonl(ROOT / study / "pool.jsonl"):
            f = LOCAL / "latents" / study / (r["id"] + ".safetensors")
            xs.append(
                dict(
                    id=r["id"],
                    caption=r["original"] if name.endswith("/ctrl") else r["caption"],
                    latent=str(f),
                    sha256=file_hash(f),
                )
            )
    assert xs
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
    print(name, len(xs), seed, color)


if __name__ == "__main__":
    for name in sys.argv[1:]:
        make(name)
