"""Submit workers locally, record each GPU snapshot and keep raw logs ignored."""

import datetime, sys, os, subprocess
from src.hack import gpu_snapshot
from src.common import append_jsonl, utc_now
from .core import ROOT, REG
from pathlib import Path


def run(tag, gpus, module, *args):
    devices = gpus.split(",")
    assert len(devices) == len(set(devices))
    d = Path("round2/logs") / tag
    d.mkdir(parents=True, exist_ok=True)
    processes = []
    for i, g in enumerate(devices):
        key = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d-%H%M%S-%f") + "-" + g
        snap = gpu_snapshot(tag)
        assert g == "cpu" or snap["gpus"][int(g)]["free_mib"] > int(os.getenv("MIN_MIB", "39000"))
        cmd = ["-m", "round2." + module, *args]
        append_jsonl(
            ROOT / "launches.jsonl",
            dict(
                snap,
                registration=REG,
                launch=key,
                device=g,
                command=cmd,
                shard=f"{i}/{len(devices)}",
            ),
        )
        print(tag, key, [p["free_mib"] for p in snap["gpus"]], flush=True)
        env = dict(
            os.environ,
            CUDA_VISIBLE_DEVICES="" if g == "cpu" else g,
            SHARD=f"{i}/{len(devices)}",
            OMP_NUM_THREADS="3",
            OPENBLAS_NUM_THREADS="1",
            TOKENIZERS_PARALLELISM="false",
            HF_HUB_OFFLINE="1",
            TRANSFORMERS_OFFLINE="1",
            HF_HUB_DISABLE_PROGRESS_BARS="1",
            PYTHONUNBUFFERED="1",
        )
        with (d / (key + ".log")).open("x") as fp:
            processes.append(
                (
                    key,
                    subprocess.Popen(
                        [sys.executable, *cmd], stdout=fp, stderr=subprocess.STDOUT, env=env
                    ),
                )
            )
    errors = []
    for key, p in processes:
        status = p.wait()
        append_jsonl(
            ROOT / "launches.jsonl", dict(utc=utc_now(), phase=tag, launch=key, exit_code=status)
        )
        print(tag, key, status, flush=True)
        if status:
            errors.append((key, status))
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    run(*sys.argv[1:])
