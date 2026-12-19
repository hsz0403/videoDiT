"""Check the update ledger, data identity and selection before reporting a run."""

import sys, random
from .core import *
from .schedule import method
from .selection import STEPS, choose


def training(name, ledger_only=False):
    seed, color = method(name)
    src = ROOT / name
    c = read(src / "training.json")
    xs = read_jsonl(src / "examples.jsonl")
    plan = read_jsonl(src / "updates.jsonl")
    assert (c["seed"], c["teacher"], c["steps"], c["batch"], c["lr"], c["rank"], c["alpha"]) == (
        seed,
        encoder(color)[1],
        2000,
        8,
        0.0001,
        16,
        16,
    )
    assert c["trainable"] == 11796480 and c["checkpointing"]
    assert c["base_sha256"] == read(M / "M3/dit/s750/checkpoint.json")["base_sha256"]
    assert c["schedule_sha256"] == file_hash(src / "updates.jsonl") and c[
        "manifest_sha256"
    ] == file_hash(src / "examples.jsonl")
    assert c["flow_sha256"] == file_hash("src/wan_flow.py")
    if color == "wan":
        pool = read_jsonl(M / "M3/hindsight.jsonl")
        if name.startswith("V4/"):
            pool = [r for r in pool if r["measured"] == r["instruction"]]
        assert len(pool) == (1066 if name.startswith("V4/") else 2064)
    else:
        pool = read_jsonl(ROOT / ("H1" if color == "yellow" else "H2") / "pool.jsonl")
        assert all(r["kept"] for r in pool)
    cap = "original" if name.endswith("/ctrl") else "caption"
    assert all((a["id"], a["caption"]) == (b["id"], b[cap]) for a, b in zip(xs, pool, strict=True))
    rng = random.Random(seed)
    indices = []
    while len(indices) < 16000:
        indices += rng.sample(range(len(xs)), len(xs))
    assert len(plan) == 2000 and indices[:16000] == sum((r["indices"] for r in plan), [])
    first = SEED + 1000000 * (seed - SEED)
    assert [i for p in plan for i in p["noise_seeds"]] == list(range(first, first + 16000))
    history = []
    hashes = []
    for s in STEPS:
        b = src / f"s{s}"
        ck = read(b / "checkpoint.json")
        assert (
            ck["registration"] == REG
            and ck["encoder_sha256"] == c["teacher"]
            and ck["step"] == s
            and ck["base_sha256"] == c["base_sha256"]
        )
        assert ck["loss_sha256"] == file_hash(b / "updates.jsonl")
        assert ck["adapter_sha256"] == file_hash(
            LOCAL / "weights" / name / f"s{s}/adapter_model.safetensors"
        )
        hashes.append(ck["adapter_sha256"])
        history += read_jsonl(b / "updates.jsonl")
    assert len(set(hashes)) == 8 and [v["step"] for v in history] == list(range(1, 2001))
    for i, r in enumerate(history):
        assert r["flow_gradient_norm_sum"] > 0 and len(r["losses"]) == len(r["timesteps"]) == 8
        assert sum(r["losses"]) / 8 == r["loss"] and all(0 <= u < 1000 for u in r["timesteps"])
        assert plan[i]["step"] == i + 1
    if name == "V4/select":
        old = [r["timesteps"] for s in STEPS for r in read_jsonl(M / f"M3/dit/s{s}/updates.jsonl")]
        assert old == [r["timesteps"] for r in history]
    if name == "H1/ctrl":
        a = ROOT / "H1/main"
        assert file_hash(a / "updates.jsonl") == file_hash(src / "updates.jsonl")
        assert [r["timesteps"] for r in history] == [
            r["timesteps"] for s in STEPS for r in read_jsonl(a / f"s{s}/updates.jsonl")
        ]
        main = read_jsonl(a / "examples.jsonl")
        assert all(
            dict(u, caption=v["caption"]) == v
            and (u["caption"] != v["caption"]) == (row["color"] == "yellow")
            for u, v, row in zip(main, xs, pool, strict=True)
        )
        assert read(a / "training.json")["seed"] == seed
    summary = dict(
        run=name,
        seed=seed,
        examples=len(xs),
        unique_examples=len({a["id"] for a in xs}),
        updates=len(history),
        checkpoints=len(hashes),
        first_eight_loss_mean=history[0]["loss"],
        last_eight_loss_mean=history[-1]["loss"],
        minimum_gradient_norm_sum=min(r["flow_gradient_norm_sum"] for r in history),
        timestep_sha256=digest([r["timesteps"] for r in history]),
        order_sha256=digest(indices[:16000]),
        noise_sha256=digest([r["noise_seeds"] for r in plan]),
    )
    write_json(src / "training_audit.json", summary)
    if ledger_only:
        print(name, summary["updates"], "updates verified", flush=True)
        return
    lock = read(src / "selection.json")
    scores = {int(k): v for k, v in lock["scores"].items()}
    assert sorted(scores) == list(STEPS) and choose(scores, color) == lock["step"]
    if lock["adapter"]:
        gs = read_jsonl(src / ("eval/clips.jsonl" if color == "wan" else "eval/generations.jsonl"))
        assert len(gs) == (100 if color == "wan" else 80 if name.endswith("/ctrl") else 550)
        assert all(r["adapter"] == lock["adapter"] and r["utc"] >= lock["locked"] for r in gs)
        if name.startswith("H1/"):
            assert all(
                r["utc"] >= read(ROOT / "H1" / a / "selection.json")["locked"]
                for a in ("main", "ctrl")
                for r in gs
            )
    summary.update(
        selected_step=lock["step"],
        selected_sha256=hashes[lock["step"] // 250 - 1] if lock["step"] else None,
    )
    write_json(src / "audit.json", summary)
    print(name, summary["updates"], summary["selected_step"], flush=True)


if __name__ == "__main__":
    for name in sys.argv[1:]:
        if name != "--ledger":
            training(name, "--ledger" in sys.argv)
