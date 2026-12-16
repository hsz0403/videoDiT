"""Entry point for the R1 post hoc experiments."""

import argparse
from src import c4
from src.common import StageAttempt, write_json
from tools.run_hacked import launch


def run(name, devices):
    folder = c4.ROOT / name
    if name == "D1":
        from src.c4_d1 import collect

        launch("d1", c4.CFG, folder, devices, module="src.c4_d1", floor=49152)
        collect()
        return
    if name == "training":
        launch("train", c4.CFG, folder, devices, module="src.c4_train", floor=65536, limit=1)
        return
    if name == c4.PILOT:
        c4.audit()
    cfg = c4.config(name)
    f = folder / "video.json"
    write_json(f, cfg)
    launch("generate", f, folder, devices, module="src.c4_generate")
    c4.index(cfg)
    from src.c4_judge import collect

    for phase in ("judge", "mask"):
        launch(phase, f, folder, devices, module="src.c4_judge")
        collect(phase, cfg)
    if name == c4.PILOT:
        c4.score_pilot()


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("name", choices=["D1", "pilot", "training", "B0", c4.TEXT])
    p.add_argument("--gpus", nargs="+", type=int, default=list(range(8)))
    args = p.parse_args()
    with StageAttempt("R1_C4_" + args.name):
        run(args.name, args.gpus)
