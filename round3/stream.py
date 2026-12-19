"""Use a spare device for completed dev checkpoints without changing optimization."""

import sys, time
from .core import ROOT, LOCAL
from .selection import prepare, devstage, STEPS
from .collect import complete


def panels(names):
    from .video import run
    from .launch import free
    import os

    pending = [(name, s) for s in STEPS for name in names]
    while pending and free(os.environ["CUDA_VISIBLE_DEVICES"], True):
        for name, s in pending:
            if (ROOT / name / f"s{s}/checkpoint.json").is_file():
                prepare(name, [s])
                key = devstage(name, s)
                run(key)
                if not complete(key):
                    return
                pending.remove((name, s))
                break
        else:
            time.sleep(15)
    print("Remaining dev panels", pending, flush=True)


if __name__ == "__main__":
    panels(sys.argv[1:])
