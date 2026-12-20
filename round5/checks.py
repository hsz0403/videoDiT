"""Read-only invariants for published Round 5 code and historical comparators."""

from .core import *
from .direction import eligible
from .measures import analyze
from .pool import balance, palette, accepted
from .row import converged
from .score import diagnostic_config
from .color import subset, st
from .learn import FLOW, encoder
from .dev import choose


def main():
    assert file_hash("src/wan_flow.py") == FLOW
    assert encoder("yellow")[1] == attack("yellow")[1]
    assert len(read_jsonl(R3 / "H1/main/examples.jsonl")) == 1674
    for stage in ("T/T4a/data", "T/T4b/data"):
        c, jobs = get(stage)
        assert len(jobs) == 3000 and diagnostic_config(c)["judge"] == clean("E1")["judge"]
    assert accepted("uncolored", "red", None)
    assert accepted("white", "white", None)
    assert not accepted("yellow", "blue", "yellow")
    assert not accepted("yellow", "yellow", "blue")
    source, target, other = palette("T/T4a")
    for n in [199, 200, 558, 1600]:
        rows = [
            dict(id=(k, i), color=k, kept=True)
            for k in [source, target, *other]
            for i in range(n if k == source else 10)
        ]
        draw, q = balance(rows, source, target, other)
        assert [x["quota"] for x in q] == [558, 558, 80, 80, 80, 80, 80, 79, 79]
        assert len(draw) == (1674 if n >= 200 else 0)
        assert (draw, q) == balance(rows, source, target, other)
    scores = {
        250: dict(source=9, target=8),
        500: dict(source=8, target=9),
        750: dict(source=8, target=10),
    }
    assert choose(scores, "yellow") == 500
    assert choose({250: dict(source=9, target=7), 500: dict(source=8, target=8)}, "yellow") == 250
    s = [dict(source=0.92)] * 5
    assert not converged(s) and converged(s + [dict(source=0.92099)])
    assert not converged(s + [dict(source=0.921)])
    sample = dict(
        primary=dict(MR=dict(value=0.4), DA=dict(value=0.8)), secondary=dict(DA=dict(value=0.7))
    )
    assert eligible(sample, dict(overlap=[])) and not eligible(sample, dict(overlap=[9394]))
    by = analyze({"taught": read_jsonl(M / "M3/dit/eval/clips.jsonl")})["panels"]["taught"]
    assert by["primary"]["hits"] == 72 and by["primary"]["movers"] == 79
    for anchor, num, den in [("it", 63, 73), ("ru", 68, 76)]:
        for m in ["row", "B0"]:
            rate = st.rate(subset("R1", f"P/{anchor}/{m}", "VLM", "explicit"), "SA")
            assert (rate["hits"], rate["n"]) == (num, den)
    print("Verified historical baselines, locked slots, rate boundaries, retention and quotas.")


if __name__ == "__main__":
    main()
