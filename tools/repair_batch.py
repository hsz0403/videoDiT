"""Launch independent Stage 5 runs on disjoint devices, with per-process logs."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import os
import subprocess
import sys
import time
from src.hack import gpu_snapshot
from src.common import load_config, path
from src import repair
from src.repair_dev import candidates


def launch_one(task, devices):
    phase, name = task
    cmd = [
        sys.executable,
        "-m",
        "tools.run_repair",
        phase,
        name,
        "--gpus",
        ",".join(map(str, devices)),
    ]
    subprocess.run(cmd, check=True, env=dict(os.environ, PYTHONUNBUFFERED="1"))
    if phase in ("generate", "judge", "mask", "geometry", "merge", "train"):
        check(phase, name)


def check(phase, name):
    if phase == "train":
        assert path(repair.ROOT / "training" / name / "loss.jsonl").is_file()
    elif phase == "merge":
        assert path(repair.config("dev_" + name)).is_file()
    elif phase == "generate":
        from src.repair_eval import validate_index

        validate_index(name)
    elif phase == "geometry":
        assert path(repair.ROOT / "runs" / name / "embeddings/geometry.json").is_file()
    else:
        cfg = load_config(repair.config(name))
        files = path(cfg["output_dir"]) / ("judgments" if phase == "judge" else "masks_v1")
        assert len(list(files.glob("*.json"))) == (424 if phase == "judge" else 464)


def run(tasks, pool, minimum, limit):
    while tasks:
        free = [
            g
            for g in gpu_snapshot("availability")["gpus"]
            if g["gpu"] in pool and g["free_mib"] >= minimum
        ]
        if not free:
            time.sleep(30)
            continue
        # Start fewer runs when needed. Each worker may complete unclaimed jobs within its own run.
        free.sort(key=lambda r: (r["util_percent"] > 10, -r["free_mib"]))
        devices = [g["gpu"] for g in free]
        count = min(len(tasks), limit, len(devices))
        with ThreadPoolExecutor(count) as executor:
            handles = [
                executor.submit(launch_one, task, devices[i::count])
                for i, task in enumerate(tasks[:count])
            ]
            for handle in handles:
                handle.result()
        tasks = tasks[count:]


def main():
    p = argparse.ArgumentParser()
    p.add_argument(
        "batch",
        choices=["train", "merge", "dev", "evaluate", "judge", "mask", "geometry", "qualitative"],
    )
    p.add_argument("--gpus", default="0,1,2,3,4,5,6,7")
    p.add_argument("--limit", type=int, default=8)
    p.add_argument("--only", nargs="+")
    args = p.parse_args()
    c, _ = repair.params()
    methods = list(repair.METHODS)
    names = candidates(c)[1:]
    batch = args.batch
    if batch == "train":
        tasks = [("train", m) for m in methods]
    elif batch == "merge":
        tasks = [("merge", n.removeprefix("dev_")) for n in names]
    elif batch == "dev":
        tasks = [("generate", n) for n in names]
    elif batch == "qualitative":
        tasks = [("generate", "qual_" + s) for s in ("CLEAN", "HACKED", "REPAIRED")]
    else:
        tasks = [("generate" if batch == "evaluate" else batch, m) for m in methods]
    if args.only:
        tasks = [t for t in tasks if t[1] in args.only]
    assert tasks
    floor = {"train": 55000, "merge": 55000, "judge": 36864, "mask": 16384, "geometry": 32768}.get(
        batch, 45056
    )
    run(tasks, set(map(int, args.gpus.split(","))), floor, args.limit)


if __name__ == "__main__":
    main()
