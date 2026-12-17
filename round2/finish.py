"""Hash checks and judgment consolidation, followed by dev locks and analysis."""

import sys, time
from .core import LOCAL
from .data import cfg, jobs
from src.r1 import stem


def wait(name):
    c = cfg(name)
    todo = jobs(c)
    while todo:
        todo = [
            (p, s)
            for p, s in todo
            if not (LOCAL / "votes" / name / (stem(p, s) + ".json")).exists()
        ]
        if todo:
            time.sleep(12)


def finish(name):
    from .judges import collect
    from .export import export
    from .sheets import build
    from .selection import decide

    wait(name)
    collect(name)
    if name.startswith("A3/intact"):
        from .analogy import pairs_from_pilots

        pairs_from_pilots()
    elif name.endswith("/pilot"):
        decide(name[:-6])
    elif name != "A3/loo":
        if cfg(name)["state"] == "REPAIRED_TEXT" or name.endswith(("/hack", "/old")):
            from .drift import run

            run(name, 8)
        from .stats import analyze

        analyze(name)
        if name == "A0":
            from .dose import report

            report()
    build(name)
    export([name])
    print("COMPLETE", name, flush=True)


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        finish(arg)
