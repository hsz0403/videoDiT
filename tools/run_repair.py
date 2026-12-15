"""One offline worker per GPU with a timestamped free-memory inventory."""

import argparse
from src.common import path
from src.repair import ROOT, config
from tools.run_hacked import launch


def main():
    p = argparse.ArgumentParser()
    p.add_argument("phase")
    p.add_argument("names", nargs="+")
    p.add_argument("--gpus", default="0,1,2,3,4,5,6,7")
    args = p.parse_args()
    for name in args.names:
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
            list(map(int, args.gpus.split(","))),
            **extra,
        )


if __name__ == "__main__":
    main()
