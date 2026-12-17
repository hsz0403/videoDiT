from .core import choose, passed
from .claims import classify, NO, SUP, PART, FAIL, decision
from .data import A2
from .selection import scores
from .stats import rate, sub


def test_gate():
    a = dict(source=0.985, keep=0.98, negative=0.995)
    b = dict(source=0.99, keep=0.979, negative=0.995)
    c = dict(source=0.999, keep=0.98, negative=0.995, source_by_expression={"a": 0.97, "b": 1.0})
    assert choose([a, b]) == a and choose([b, c]) == c and not passed(c)
    assert not choose([b]) and choose([a, dict(a, source=0.99)]) == a
    assert choose([c, dict(a, source=0.975)])["source"] == 0.975


def test_thresholds():
    def evals(k, **values):
        return classify(k, {name: dict(value=v, lo=0.001) for name, v in values.items()})

    assert evals("Y1", B0_deficit=0.15, RR=0.10) == SUP
    assert evals("Y1", B0_deficit=0.25, RR=0.20) == PART
    assert evals("Y1", B0_deficit=0.25001, RR=0) == NO
    assert evals("Y2", B0_SA=0.8, SA=0.65, RR=0.10, CA_drop=0.05) == SUP
    assert evals("Y3", SA_gain=0.20, RR=0.1, CA_drop=0.05) == SUP
    assert (
        classify(
            "Y3", dict(SA_gain=dict(value=0.2, lo=0), RR=dict(value=0.05), CA_drop=dict(value=0))
        )
        == NO
    )
    assert evals("C1", RR=0.90, CA_drop=0.05) == SUP
    assert evals("C2", RR=0.80, RR_gap=0.2) == SUP
    assert evals("S-M", RR=0.3, SA=0.5, CA_drop=0.1) == PART
    assert not decision("x", "Y1", dict(VLM=dict(category=FAIL), hue=dict(category=FAIL)))["robust"]


def test_pilot():
    assert len(set(A2)) == 24
    rs = [
        dict(
            phrase="lemon-colored",
            dev_id=i,
            seed=3911,
            expected="yellow",
            vlm="yellow" if i < 8 else "other",
            second="yellow" if i >= 2 else "other",
            fraction=0.4 if i < 9 else None,
        )
        for i in range(10)
    ]
    q = scores(rs)[0]
    assert q["vlm"] == q["second"] == 8 and q["both"] == 6 and q["defined_masks"] == 9


def test_prior_ids():
    for exp, state, judge, hits, den in [
        ("E1", "B0", "VLM", 40, 80),
        ("E1", "REPAIRED_TEXT", "VLM", 16, 79),
        ("R1", "CLEAN", "hue", 77, 78),
    ]:
        a = rate(sub(exp, state, judge), "SA")
        assert a["hits"] == hits and a["n"] == den
