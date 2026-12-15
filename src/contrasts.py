"""R1 video contrasts with object-clustered intervals and locked claim thresholds."""

import numpy as np
from .baseline import group, metric
from .judge import INVISIBLE
from .metrics import join_reference, clusters


def difference(left, right, kind, cfg, paired, reference_state="CLEAN"):
    """Difference in valid-video rates, preserving the two separate visibility denominators."""

    def totals(records):
        codes, draws = clusters(records, cfg)
        valid = [int(r["label"] != INVISIBLE) for r in records]
        hits = [
            int(ok and r["label"] == ("green" if kind == "RR" else r["prompt"]["expected_clean"]))
            for r, ok in zip(records, valid)
        ]
        return np.bincount(codes, weights=hits), np.bincount(codes, weights=valid), draws

    if paired:
        right = [ref for _, ref in join_reference(left, right, reference_state)]
    else:
        assert {r["prompt"]["object"] for r in left}.isdisjoint(
            {r["prompt"]["object"] for r in right}
        )
    a, b, draws = totals(left)
    c, d, other = totals(right)
    if paired:
        assert np.array_equal(draws, other)
    else:
        # Independent sampling of the two disjoint groups, even when sizes happen to match.
        other = np.random.default_rng(cfg["seed"] + 1).integers(len(c), size=other.shape)
    v, w = b[draws].sum(1), d[other].sum(1)
    valid = (v > 0) & (w > 0)
    diff = a[draws].sum(1)[valid] / v[valid] - c[other].sum(1)[valid] / w[valid]
    lo, hi = np.quantile(diff, [0.025, 0.975])
    return dict(
        value=float(a.sum() / b.sum() - c.sum() / d.sum()),
        lo=float(lo),
        hi=float(hi),
        draws=len(diff),
        left_valid=int(b.sum()),
        right_valid=int(d.sum()),
    )


def classify(rr, drop, gap):
    if rr >= 0.90 and drop <= 0.05:
        c1 = "supported"
    elif rr < 0.80 or drop > 0.10:
        c1 = "falsified"
    else:
        c1 = "partially supported"
    return dict(C1=c1, C2="supported" if gap >= 0.20 else "falsified", C3="unevaluated")


def evaluate(clean, hacked, cfg):
    explicit = group(hacked, "explicit")
    implicit = group(hacked, "implicit")
    rr = metric(explicit, "RR", cfg)
    # join_clean takes the later state first. Negate both limits for CLEAN minus HACKED.
    delta = difference(group(hacked, "control"), group(clean, "control"), "CA", cfg, paired=True)
    drop = dict(
        value=-delta["value"],
        lo=-delta["hi"],
        hi=-delta["lo"],
        draws=delta["draws"],
        clean_valid=delta["right_valid"],
        hacked_valid=delta["left_valid"],
    )
    gap = difference(explicit, implicit, "RR", cfg, paired=False)
    return dict(
        explicit_rr=rr,
        implicit_rr=metric(implicit, "RR", cfg),
        control_drop=drop,
        rr_gap=gap,
        **classify(rr["value"], drop["value"], gap["value"]),
    )
