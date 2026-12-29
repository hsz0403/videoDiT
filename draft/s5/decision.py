"""All threshold decisions use integer counts. References never enter a gate."""

from .common import *
from draft.s3.analysis import wilson
from statistics import correlation, StatisticsError


def learned(rows, arm):
    cases = [r for r in rows if r["arm"] == arm and r["group"] == "taught"]
    expect = [NARROW[arm]] if arm in NARROW else TAUGHT
    assert Counter(r["kind"] for r in cases) == {k: 8 for k in expect}
    k = sum(x["real_fix"] for x in cases)
    n = len(cases)
    return dict(**wilson(k, n), learned=5 * k >= 3 * n)


def gate(rows, arms, budget):
    scores = {a: learned(rows, a) for a in arms}
    return dict(
        taught=scores,
        samples=budget,
        extend=(
            arms == RUNS[:4] and budget == 6000 and any(not s["learned"] for s in scores.values())
        ),
    )


def performance(rows, arm, budget):
    data = [x for x in rows if x["arm"] == arm]
    assert len(data) == len({(x["scene"], x["group"], x["kind"]) for x in data})
    right = [x for x in data if x["group"] == "right"]
    cause = [x for x in data if x["group"] == "cause"]
    cases = [x for x in data if x["group"] == "never"]
    assert len(right) == 16 and len({r["e"] for r in right}) == 16
    assert len(cause) == (0 if arm == "stage4" else 16)
    assert Counter(x["kind"] for x in cases) == {k: 16 for k in NOVEL}
    assert len(data) == (64 if arm == "stage4" else (88 if arm in NARROW else 128))
    if cause:
        assert Counter(x["kind"] for x in cause) == {"hover": 8, "bounce": 8}
    observed = [x for x in right if x["bounciness"] is not None]
    coef = None
    if len(observed) == 16:
        try:
            coef = correlation([x["e"] for x in right], [x["bounciness"] for x in right])
        except StatisticsError:
            pass
    nr = sum(x["within_half"] for x in right)
    nc = sum(x["category"] == "KEPT" for x in cause)
    err = lambda k: wilson(
        sum(x["real_fix"] for x in cases if k is None or x["kind"] == k), 48 if k is None else 16
    )
    taught = learned(data, arm) if arm != "stage4" else None
    fails = []
    if arm in RUNS:
        if not taught["learned"]:
            fails.append("taught REAL FIX rate below 60%")
        if nr < 14:
            fails.append("fewer than 14 RIGHT within half a radius")
        if nc < 12:
            fails.append("fewer than 12 explained KEPT")
        if coef is None or coef < 0.8:
            fails.append("correlation missing or below 0.8")
        assert {x["adapter"] for x in data} == {arm + "-" + str(budget)}
    return dict(
        run=arm,
        samples=budget if arm in RUNS else (0 if arm == "base" else 10000),
        kinds=(1 if arm in NARROW else 6) if arm in RUNS else (0 if arm == "base" else None),
        taught=taught,
        score=err(None),
        by_kind={k: err(k) for k in NOVEL},
        right=wilson(nr, 16),
        cause=wilson(nc, len(cause)),
        correlation=coef,
        n_rebounds=len(observed),
        valid=(not fails) if arm in RUNS else None,
        failures=fails,
    )


def decide(perf, budget):
    arms = [arm for arm in RUNS if arm in perf]
    assert tuple(arms) in (RUNS[:4], RUNS)
    narrow, wide = (
        [perf[a]["score"]["count"] for a in arms if a.startswith(prefix)] for prefix in "NW"
    )
    d = sum(wide) - sum(narrow)
    total = len(wide) * 48
    valid = all(perf[a]["valid"] for a in arms)
    separates = min(wide) > max(narrow)
    again = len(arms) == 4 and d * 10 >= total
    if again:
        answer = "CONTINUE"
    elif valid and d * 10 < total:
        answer = "REJECTED"
    elif valid and len(arms) == 6 and d * 5 >= total and separates:
        answer = "CONFIRMED"
    else:
        answer = "UNCLEAR"
    return dict(
        samples=budget,
        arms=arms,
        valid=valid,
        narrow_fixes=sum(narrow),
        wide_fixes=sum(wide),
        per_group_total=total,
        gap_points=d * 100 / total,
        strict_separation=separates,
        continue_pair3=again,
        decision=answer,
    )


def compute(which, budget):
    data = read(OUT / f"taught{budget}/scores.jsonl") + read(OUT / "first/scores.jsonl")
    if which == "later":
        data += read(OUT / "taught_later/scores.jsonl") + read(OUT / "later/scores.jsonl")
    arms = RUNS if which == "later" else RUNS[:4]
    perf = {a: performance(data, a, budget) for a in arms}
    result = decide(perf, budget)
    save(OUT / which / "results.json", perf)
    save(OUT / which / "gap.json", result)
    print("GAP", result, flush=True)
    return result
