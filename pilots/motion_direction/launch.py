"""Launch only on unoccupied GPUs and log each worker independently."""

import argparse
import os
import subprocess
import sys
import time

from .generate import idle, ROOT


def launch(phase, requested):
    devices = [i for i in requested if idle(i)]
    if not devices:
        raise RuntimeError("No idle requested GPU")
    logs = ROOT / "logs"
    logs.mkdir(exist_ok=True)
    workers = []
    for rank, gpu in enumerate(devices):
        log = logs / f"{phase}-{gpu}-{time.time_ns()}.log"
        env = dict(
            os.environ,
            CUDA_VISIBLE_DEVICES=str(gpu),
            OMP_NUM_THREADS="4",
            TOKENIZERS_PARALLELISM="false",
            HF_HUB_OFFLINE="1",
            TRANSFORMERS_OFFLINE="1",
            PYTHONUNBUFFERED="1",
        )
        with log.open("x") as f:
            worker = subprocess.Popen(
                [
                    sys.executable,
                    "-m",
                    f"pilots.motion_direction.{phase}",
                    "--shard",
                    f"{rank}/{len(devices)}",
                ],
                env=env,
                stdin=subprocess.DEVNULL,
                stdout=f,
                stderr=subprocess.STDOUT,
            )
        print(worker.pid, gpu, log.name, flush=True)
        workers.append(worker)
    if any([w.wait() for w in workers]):
        raise RuntimeError("Check worker logs before resuming")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["generate", "track"])
    ap.add_argument("devices", nargs="+", type=int)
    args = ap.parse_args()
    launch(args.phase, args.devices)
