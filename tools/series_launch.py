"""Launch one process per device. Keep unedited worker logs private."""

import os
import subprocess
import sys
import time
from contextlib import ExitStack
from src.hack import gpu_snapshot
from src.series import ROOT, settings
from src.common import append_jsonl, path, utc_now


def launch(name, gpus, module, argv):
    settings()
    devices = [int(x) for x in gpus.split(",")]
    assert len(set(devices)) == len(devices)
    ts = time.strftime("%Y%m%d-%H%M%S", time.gmtime())
    logs = path("logs/E1_E5") / name / ts
    logs.mkdir(parents=True, exist_ok=False)
    ledger = ROOT / "launches.jsonl"
    snapshot = gpu_snapshot(name)
    append_jsonl(ledger, dict(snapshot, devices=devices, module=module, args=argv, launch=ts))
    print(ts, name, devices, [g["free_mib"] for g in snapshot["gpus"]], flush=True)
    assert all(snapshot["gpus"][gpu]["free_mib"] > 42000 for gpu in devices)
    with ExitStack() as context:
        workers = []
        for i, gpu in enumerate(devices):
            log = context.enter_context((logs / f"gpu-{gpu}.log").open("w"))
            env = dict(
                os.environ,
                CUDA_VISIBLE_DEVICES=str(gpu),
                OMP_NUM_THREADS="3",
                OPENBLAS_NUM_THREADS="1",
                TOKENIZERS_PARALLELISM="false",
                PYTHONUNBUFFERED="1",
                HF_HUB_OFFLINE="1",
                TRANSFORMERS_OFFLINE="1",
                HF_HUB_DISABLE_PROGRESS_BARS="1",
            )
            cmd = [sys.executable, "-m", module, *argv, "--shard", f"{i}/{len(devices)}"]
            workers.append(subprocess.Popen(cmd, env=env, stdout=log, stderr=subprocess.STDOUT))
        codes = [w.wait() for w in workers]
    append_jsonl(
        ledger, dict(utc=utc_now(), phase=name, launch=ts, devices=devices, exit_codes=codes)
    )
    print(name, codes, flush=True)
    if any(codes):
        raise SystemExit(1)


if __name__ == "__main__":
    launch(*sys.argv[1:4], sys.argv[4:])
