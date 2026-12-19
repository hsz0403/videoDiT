"""Run the offline checks on a complete panel, retaining reused IDs."""

from . import stats, color, panels, drift
from .core import ROOT, plan
from .collect import collect
import sys


def finish(stage):
    collect(stage)
    if plan()[stage]["scope"] == "full":
        drift.run(stage, workers=8)
    panels.build(stage)
    stats.analyze(stage)
    color.report(stage)


if __name__ == "__main__":
    for stage in sys.argv[1:]:
        finish(stage)
