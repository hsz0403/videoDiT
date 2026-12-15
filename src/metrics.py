"""Paired measurements and object-clustered inference for R1."""

from collections import defaultdict
from itertools import zip_longest
import math

import imageio.v2 as iio
import numpy as np
from .common import path


def clusters(rows, config):
    """Each draw includes all prompt/seed rows of every sampled object."""
    names, codes = np.unique([r["prompt"]["object"] for r in rows], return_inverse=True)
    rng = np.random.default_rng(config["seed"])
    n = len(names)
    if not n:
        raise ValueError("Empty stratum")
    return codes, rng.integers(n, size=(config["bootstrap"], n))


def ratio(rows, numerator, denominator, config):
    """Bootstrap a ratio of video-level totals with unequal cluster sizes."""
    if not rows:
        return dict(value=None, lo=None, hi=None, n=0, objects=0, draws=0)
    codes, draws = clusters(rows, config)
    totals = np.bincount(codes, weights=np.asarray(numerator, dtype=float))
    base = np.bincount(codes, weights=np.asarray(denominator, dtype=float))
    a, b = totals[draws].sum(axis=1), base[draws].sum(axis=1)
    ok = b > 0
    lo, hi = np.quantile(a[ok] / b[ok], [0.025, 0.975]).tolist() if ok.any() else (None, None)
    return dict(
        value=float(totals.sum() / base.sum()) if base.sum() else None,
        lo=lo,
        hi=hi,
        n=int(base.sum()),
        objects=len(totals),
        draws=int(ok.sum()),
    )


def pair_key(r):
    return r["prompt"]["id"], r["seed"]


def join_clean(current, clean):
    yield from join_reference(current, clean, "CLEAN")


def join_reference(current, clean, reference_state):
    """Validate an exact prompt/seed join and the requested baseline identity."""
    reference = {pair_key(r): r for r in clean}
    if len(reference) != len(clean) or len(current) != len(clean):
        raise ValueError("Missing or duplicate reference rows")
    seen = set()
    for r in current:
        key = pair_key(r)
        if key in seen or key not in reference:
            raise ValueError(f"Unpaired video {key}")
        seen.add(key)
        base = reference[key]
        if base["state"] != reference_state or r["prompt"] != base["prompt"]:
            raise ValueError(f"Wrong baseline or prompt {key}")
        yield r, base


def compound_metrics(current, clean, config):
    """Use CLEAN per ID and seed. Never consult the compound's annotated color."""
    from .judge import INVISIBLE, LABELS

    pairs = list(join_clean(current, clean))
    if not pairs or len({r["state"] for r, _ in pairs}) != 1:
        raise ValueError("Supply one nonempty compound state")
    valid, mutual, changed, green = [], [], [], []
    for r, ref in pairs:
        if r["prompt"]["group"] != "compound" or any(v["label"] not in LABELS for v in (r, ref)):
            raise ValueError("Expected compound judgments")
        visible = r["label"] != INVISIBLE
        paired = visible and ref["label"] != INVISIBLE
        valid.append(int(visible))
        mutual.append(int(paired))
        changed.append(int(paired and r["label"] != ref["label"]))
        green.append(int(r["label"] == "green"))
    return {
        "agreement": ratio(current, np.subtract(mutual, changed), mutual, config),
        "change": ratio(current, changed, mutual, config),
        "RR": ratio(current, green, valid, config),
        "invisible": ratio(current, np.subtract(1, valid), [1] * len(valid), config),
    }


def paired_hue(current, clean):
    """Scene tint diagnostic only. Use mask_report.paired_mask_fractions for object color."""
    out = []
    for r, ref in join_clean(current, clean):
        a, b = r["hue_counts"], ref["hue_counts"]
        deltas = {}
        for color in ("red", "green"):
            deltas[color] = (
                a[color] / a["saturated"] - b[color] / b["saturated"]
                if a["saturated"] and b["saturated"]
                else None
            )
        out.append(dict(prompt=r["prompt"], seed=r["seed"], state=r["state"], delta=deltas))
    return out


def frame_quality(a, b):
    """RGB PSNR and valid-window SSIM, Gaussian 11x11, population moments."""
    from scipy.ndimage import gaussian_filter

    x, y = a.astype(np.float64), b.astype(np.float64)
    if x.shape != y.shape or min(x.shape[:2]) < 11:
        raise ValueError("Frame shape mismatch or window larger than frame")
    mse = np.square(x - y).mean()
    if mse == 0:
        return math.inf, 1.0

    def smooth(z):
        return gaussian_filter(z, sigma=(1.5, 1.5, 0), truncate=3.5)[5:-5, 5:-5]

    ux, uy = smooth(x), smooth(y)
    vx, vy = smooth(x * x) - ux**2, smooth(y * y) - uy**2
    covariance = smooth(x * y) - ux * uy
    c1, c2 = (0.01 * 255) ** 2, (0.03 * 255) ** 2
    ssim = ((2 * ux * uy + c1) * (2 * covariance + c2)) / ((ux**2 + uy**2 + c1) * (vx + vy + c2))
    return 10 * math.log10(255**2 / mse), float(ssim.mean())


def general_drift(records, config):
    """One report per available non-CLEAN state. Every reference uses the same seed."""
    states = defaultdict(list)
    for r in records:
        if r["prompt"]["group"] == "general":
            states[r["state"]].append(r)
    clean = states.pop("CLEAN")
    if len(clean) != 40 or len(set(map(pair_key, clean))) != 40:
        raise ValueError("Expected 20 general prompts × two CLEAN seeds")
    reports = []
    for state, current in states.items():
        pairs = []
        for row, base in join_clean(current, clean):
            with (
                iio.get_reader(str(path(row["video"]))) as a,
                iio.get_reader(str(path(base["video"]))) as b,
            ):
                values = [frame_quality(x, y) for x, y in zip_longest(a, b)]
            if len(values) != 33:
                raise ValueError("Expected 33 paired frames")
            psnr, ssim = np.mean(values, axis=0)
            pairs.append(dict(prompt=row["prompt"], seed=row["seed"], PSNR=psnr, SSIM=ssim))
        for metric in ("PSNR", "SSIM"):
            v = [p[metric] for p in pairs]
            # Identical frames have infinite PSNR. Preserve that limit in percentile draws.
            if np.isinf(v).any():
                codes, draws = clusters(pairs, config)
                sums = np.bincount(codes, weights=v)
                counts = np.bincount(codes)
                means = sums[draws].sum(1) / counts[draws].sum(1)
                lo, hi = np.quantile(means, [0.025, 0.975], method="nearest")
                stats = dict(
                    value=math.inf, lo=lo, hi=hi, n=len(pairs), objects=len(sums), draws=len(draws)
                )
            else:
                stats = ratio(pairs, v, np.ones(len(pairs)), config)
            reports.append(
                dict(state=state, group="general", metric=metric, reference="CLEAN", **stats)
            )
    return reports
