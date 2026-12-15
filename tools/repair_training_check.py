"""Audit the saved adapters and optimization traces without evaluating any videos."""

import argparse
from src import repair
from src.common import (
    StageAttempt,
    file_hash,
    load_config,
    path,
    read_jsonl,
    write_json,
    write_once,
)
from tools.sanitize_logs import sanitize


def checkpoint(c, m, step):
    folder = repair.ROOT / "training" / m
    local = repair.WEIGHTS / m / f"s{step}"
    current = folder / f"s{step}"
    meta = load_config(current / "checkpoint.json")
    assert meta["step"] == step and meta["method"] == m
    assert file_hash(local / "adapter_model.safetensors") == meta["adapter_sha256"]
    assert file_hash(current / "loss.jsonl") == meta["loss_sha256"]
    assert load_config(local / "adapter_config.json")["r"] == c["rank"]
    rows = read_jsonl(current / "loss.jsonl")
    assert [r["step"] for r in rows] == list(range(step - c["interval"] + 1, step + 1))
    assert all(r["negative_and_empty"] and len(r["keep_ids"]) == c["keep_batch"] for r in rows)
    assert all(0 <= r["timestep_index"] < 1000 and 0 <= r["objective"] < float("inf") for r in rows)
    assert all(r["objective"] == r["flow"] + r["preservation"] * c["preservation"] for r in rows)
    return rows


def check_interval(step):
    c, _ = repair.params()
    assert step in range(c["interval"], c["steps"] + 1, c["interval"])
    rows = []
    for m in repair.METHODS:
        rows.append(checkpoint(c, m, step))
        files = sorted(path(repair.ROOT / "runs" / m / "launches").glob("train-*.json"))
        for f in files:
            for gpu in load_config(f)["workers"]:
                src = path("logs/R1_v2_1") / f.stem / f"gpu-{gpu}.log"
                lines = src.read_text().splitlines()
                end = f"Saved {m} {step}"
                if end in lines:
                    subset = [
                        line
                        for line in lines[: lines.index(end) + 1]
                        if line.startswith(f"train {m} ")
                        and int(line.split()[2]) > step - c["interval"]
                    ]
                    assert subset
                    write_once(
                        repair.ROOT / "training" / m / f"s{step}/progress.log",
                        sanitize("\n".join(subset + [end])),
                    )
        assert path(repair.ROOT / "training" / m / f"s{step}/progress.log").exists()
    for a, b in zip(*rows):
        for k in ["keep_ids", "timestep_index", "negative_and_empty", "step"]:
            assert a[k] == b[k]
    print("Matched optimization streams verified through step", step)


def complete():
    c, _ = repair.params()
    design = [load_config(repair.ROOT / "training" / m / "design.json") for m in repair.METHODS]
    assert all(
        v == design[1][k] for k, v in design[0].items() if k not in ("method", "pairs_sha256")
    )
    for step in range(c["interval"], c["steps"] + 1, c["interval"]):
        check_interval(step)
    hashes = {}
    for m in repair.METHODS:
        folder = repair.ROOT / "training" / m
        items = read_jsonl(folder / "loss.jsonl")
        assert items == [
            r
            for step in range(c["interval"], c["steps"] + 1, c["interval"])
            for r in read_jsonl(folder / f"s{step}/loss.jsonl")
        ]
        hashes[m] = file_hash(folder / "loss.jsonl")
    write_json(
        repair.ROOT / "training/audit.json",
        dict(
            loss_sha256=hashes,
            steps=c["steps"],
            pairs=design[0]["pairs"],
            checkpoint_interval=c["interval"],
            identical_keep_batches=True,
            identical_timestep_indices=True,
            identical_preservation_weight=True,
            dev_selection_pending=True,
        ),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--step", type=int)
    args = p.parse_args()
    if args.step:
        check_interval(args.step)
    else:
        with StageAttempt("stage5_R1_v2_1") as stage:
            complete()
            stage.success_status = "verified_both_training_runs"
