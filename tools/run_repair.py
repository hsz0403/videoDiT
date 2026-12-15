"""One offline worker per GPU with a timestamped free-memory inventory."""

import argparse
import time
from src.common import path, exclusive_lock, load_config
from src.repair import ROOT, config, jobs
from tools.run_hacked import launch


def busy(folder):
    active = set()
    for f in folder.glob(".shard-*-8.lock"):
        try:
            with exclusive_lock(f):
                pass
        except BlockingIOError:
            active.add(int(f.name.split("-")[1]))
    return active


def main():
    p = argparse.ArgumentParser()
    p.add_argument("phase")
    p.add_argument("names", nargs="+")
    p.add_argument("--gpus", default="0,1,2,3,4,5,6,7")
    args = p.parse_args()
    for name in args.names:
        devices = list(map(int, args.gpus.split(",")))
        if args.phase == "generate":
            cfg = load_config(config(name))
            output = path(cfg["output_dir"])
            if len(list(output.glob("R1-*.json"))) == len(jobs(cfg)):
                continue
            active = busy(output)
            devices = [i for i in devices if i not in active]
            if not devices:
                while busy(output):
                    time.sleep(3)
                if len(list(output.glob("R1-*.json"))) != len(jobs(cfg)):
                    raise RuntimeError("Incomplete peer generation")
                continue
        extra = {}
        if args.phase == "dev":
            extra = dict(module="src.repair_dev", floor=36864)
        if args.phase == "recaption":
            extra = dict(module="src.recaption", floor=45056)
        if args.phase in ("gradient", "train", "merge"):
            extra = dict(module="src.train_repair", floor=55000, limit=1)
        launch(
            args.phase,
            config(name),
            path(ROOT / "runs" / name),
            devices,
            **extra,
        )
        if args.phase == "generate":
            while busy(output):
                time.sleep(3)


if __name__ == "__main__":
    main()
