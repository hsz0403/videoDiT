"""Allocate available GPUs with launch records and isolated worker logs."""

import os, sys, datetime, subprocess
from src.hack import gpu_snapshot
from src.common import append_jsonl
from .core import LOCAL, ROOT, utc_now, REG


def free(device, own=False):
    pids = subprocess.check_output(
        [
            "nvidia-smi",
            "-i",
            str(device),
            "--query-compute-apps=pid",
            "--format=csv,noheader,nounits",
        ],
        text=True,
    ).split()
    return (
        not set(pids) - ({str(os.getpid())} if own else set())
        and not (LOCAL / ("yield-" + str(device))).exists()
    )


def launch(stage, gpus, module, *args):

    log = LOCAL / "workers" / stage
    log.mkdir(parents=True, exist_ok=True)
    devices = gpus.split(",")
    assert len(set(devices)) == len(devices)
    distributed = module == "learn" and args[:1] == ("train",)
    if distributed:
        assert len(devices) in (1, 2, 3, 4, 8)
        if not all(free(d) for d in devices):
            raise SystemExit("Training needs the entire requested rank group to be free")
    processes = []
    for i, d in enumerate(devices):
        if not distributed and not free(d):
            print("Leaving occupied device", d, flush=True)
            continue
        stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ") + "-" + d
        args0 = ["-m", "round3." + module, *args]
        snap = gpu_snapshot(stage)
        append_jsonl(
            ROOT / stage / "launches.jsonl",
            dict(
                snap,
                registration=REG,
                device=d,
                command=args0,
                launch=stamp,
                shard=f"{i}/{len(devices)}",
            ),
        )
        print(stage, stamp, [x["free_mib"] for x in snap["gpus"]], flush=True)
        env = dict(
            os.environ,
            CUDA_VISIBLE_DEVICES=d,
            TORCH_HOME=str((LOCAL / "torch").absolute()),
            SHARD=f"{i}/{len(devices)}",
            OMP_NUM_THREADS="4",
            OPENBLAS_NUM_THREADS="1",
            TOKENIZERS_PARALLELISM="false",
            HF_HUB_OFFLINE="1",
            TRANSFORMERS_OFFLINE="1",
            TQDM_DISABLE="1",
            PYTHONUNBUFFERED="1",
        )
        with (log / (stamp + ".log")).open("x") as out:
            processes.append(
                (
                    stamp,
                    subprocess.Popen(
                        [sys.executable, *args0], env=env, stdout=out, stderr=subprocess.STDOUT
                    ),
                )
            )
    codes = []
    for stamp, p in processes:
        code = p.wait()
        append_jsonl(
            ROOT / stage / "launches.jsonl",
            dict(utc=utc_now(), launch=stamp, exit_code=code),
        )
        print(stamp, code, flush=True)
        codes.append(code)
    if any(codes):
        raise SystemExit(1)


if __name__ == "__main__":
    launch(*sys.argv[1:])
