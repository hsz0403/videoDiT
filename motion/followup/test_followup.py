from src.common import read_jsonl
from ..design import DIRS
from ..assess import result, YES, NO, PART, NA
from . import ROOT, CAP
from .prepare import plans
from .report import key, metrics


def test_matched_plans():
    p = dict(plans())
    baseline = read_jsonl(ROOT.parent / "M1/clips.jsonl")
    assert len(p["direct"]) == len(p["cap"]) == 100
    assert len(p["color"]) == 40 and all(r["selected_model"] == CAP for r in p["color"])
    for a, b, orig in zip(p["direct"], p["cap"], baseline, strict=True):
        assert key(a) == key(b) == key(orig)
        assert a["selected_model"] == "CLEAN" and b["selected_model"] == CAP
        assert a["text"].startswith("Static camera. ")
        assert (
            "moves from " + DIRS[1 - DIRS.index(a["direction"])] + " to " + a["direction"]
            in a["text"]
        )
        assert "moves to the " + b["direction"] in b["text"]


def test_denominators_and_pairs():
    rows = [
        dict(
            object=str(obj),
            seed=seed,
            direction=d,
            primary=d if seed == 31415 else ("left" if d == "left" else "static"),
            secondary="not tracked",
            background_dx=None,
        )
        for obj in range(25)
        for seed in (31415, 92653)
        for d in DIRS
    ]
    m = metrics(rows)
    a = m["primary"]
    assert a["MR"]["value"] == 0.75 and a["DA"]["value"] == 1.0
    assert a["both"] == 25 and a["pairs"] == 50
    assert [a["successes"][k]["n"] for k in ("followed", "left", "right")] == [75, 50, 25]
    assert m["secondary"]["DA"]["value"] is None
    assert m["unknown_background"] == 100


def test_descriptive_cutoffs():
    assert result(0.70, 0.40) == YES
    assert result(0.70, 0.39) == PART
    assert result(0.55, 1) == PART
    assert result(0.5499, 1) == NO
    assert result(None, 0) == NA


def test_reused_results():
    for k, left, right, both in (
        ("M1", 8, 13, 2),
        ("M3/dit/eval", 30, 42, 29),
        ("M3/text/eval", 16, 33, 10),
    ):
        rows = read_jsonl(ROOT.parent / k / "clips.jsonl")
        m = metrics(rows)["primary"]
        assert m["successes"]["left"]["n"] == left
        assert m["successes"]["right"]["n"] == right and m["both"] == both
