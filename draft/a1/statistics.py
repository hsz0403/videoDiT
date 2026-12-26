"""Paired resampling of the six layout-by-look groups, with both sides kept together."""

import numpy as np
import warnings
from fractions import Fraction

DRAW = np.random.default_rng(20261226).integers(0, 6, (10000, 6))
ORDER = [
    (layout, look, side) for layout in [1, 2, 3] for look in [1, 2] for side in ["left", "right"]
]
INDEX = np.vstack((np.arange(6), DRAW))
CATEGORIES = ("KEPT", "FIXED", "BETWEEN", "LOST")


def estimate(samples):
    values = samples[1:][np.isfinite(samples[1:])]
    return dict(
        value=float(samples[0]) if np.isfinite(samples[0]) else None,
        defined=len(values),
        ci95=np.percentile(values, [2.5, 97.5]).tolist() if len(values) else None,
    )


def ratio(num, den):
    return np.divide(num, den, out=np.full(num.shape, np.nan), where=den != 0)


def summarize(rows, normal):
    bykey = {(r["layout"], r["look"], r["side"]): r for r in rows}
    assert len(bykey) == len(rows) == 12 and set(bykey) == set(ORDER)

    def array(key):
        return np.array([bykey[k][key] for k in ORDER]).reshape(6, 2)[INDEX].reshape(len(INDEX), 12)

    status = array("category")
    n = array("valid").sum(axis=1)
    assert np.array_equal(n, (status != "INVALID").sum(1))
    cats = ("NORMAL", "ABNORMAL", "LOST") if normal else CATEGORIES
    out = dict(valid=int(n[0]), total=12, validity=estimate(n / 12), categories={})
    rates = {}
    for name in cats:
        counts = (status == name).sum(1)
        rates[name] = ratio(counts, n)
        out["categories"][name] = dict(
            count=int(counts[0]), valid=estimate(rates[name]), all=estimate(counts / 12)
        )
    assert sum(row["count"] for row in out["categories"].values()) == n[0]
    if not normal:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            out["median_share"] = estimate(np.nanmedian(array("share").astype(float), axis=1))
    return out, rates


def compare(a, b):
    x, y = a[0], b[0]
    diff = np.abs(a[1]["KEPT"] - b[1]["KEPT"])
    decision = "UNCLEAR"
    if min(x["valid"], y["valid"]) > 0:
        left, right = [Fraction(v["categories"]["KEPT"]["count"], v["valid"]) for v in (x, y)]
        if min(left, right) >= Fraction(4, 5):
            decision = "STOP"
        elif abs(left - right) >= Fraction(1, 5) or max(left, right) < Fraction(1, 2):
            decision = "CONTINUE"
    return dict(decision=decision, absolute_gap=estimate(diff))
