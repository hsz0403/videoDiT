"""Complete the remaining paired dev panels and lock both choices before evaluation."""

import sys
from .core import *
from .selection import STEPS, devstage, prepare, lock, evaluation
from .collect import complete


def arms(study):
    if study == "H1":
        return ["H1/main", "H1/ctrl"]
    if study == "V5":
        return ["V5/h16", "V5/h17"]
    if study == "H2":
        assert read(ROOT / "H1/claims.json")["H1"]["decision"] == "supported"
        return ["H2/main"]
    raise ValueError(study)


def prepare_all(study):
    for name in arms(study):
        prepare(name)


def finish(study):
    from .video import run

    pending = [
        devstage(name, s)
        for s in reversed(STEPS)
        for name in arms(study)
        if not complete(devstage(name, s))
    ]
    i, n = shard()
    # One GPU per panel first, then help with unclaimed jobs.
    for stage in pending[i::n] + pending[::-1]:
        run(stage)


def locks(study):
    names = arms(study)
    assert all(complete(devstage(name, s)) for s in STEPS for name in names)
    for name in names:
        if not (ROOT / name / "selection.json").exists():
            lock(name)
    for name in names:
        evaluation(name)


if __name__ == "__main__":
    globals()[sys.argv[1]](sys.argv[2])
