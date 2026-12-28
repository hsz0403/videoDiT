"""Score each saved snapshot on all 42 dev cases. Only the second can open the test."""

from .part2 import dev
from .common import *
import sys


def main(arm):
    assert arm in ("A", "B")
    if arm == "B":
        assert not read(OUT / "devA10000/gate.json")["passed"]
    for n in (5000, 10000):
        name = f"{arm}{n}"
        meta = read(OUT / ("train" + arm) / (name + ".json"))
        assert meta["samples"] == n and meta["arm"] == arm
        passed = dev(name)
    print("DEV_PASS" if passed else "DEV_FAIL", arm, flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
