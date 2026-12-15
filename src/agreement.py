"""Agreement on all ten responses with object-clustered uncertainty."""

import numpy as np
from .judge import LABELS
from .metrics import clusters


def kappa_for_counts(counts):
    """Cohen's unweighted kappa, including the not-visible category."""
    n = counts.sum(axis=(-1, -2))
    agreement = counts.trace(axis1=-2, axis2=-1) / n
    chance = (counts.sum(axis=-1) * counts.sum(axis=-2)).sum(axis=-1) / (n * n)
    with np.errstate(divide="ignore", invalid="ignore"):
        return (agreement - chance) / (1 - chance)


def agreement(rows, first, second, cfg):
    """Rows, first labels and second labels have identical order and membership."""
    if len(rows) != len(first) or len(rows) != len(second) or not rows:
        raise ValueError("Expected paired nonempty labels")
    codes, draws = clusters(rows, cfg)
    counts = np.zeros((int(codes.max()) + 1, 10, 10), dtype=np.int64)
    for code, a, b in zip(codes, first, second):
        counts[code, LABELS.index(a), LABELS.index(b)] += 1
    total = counts.sum(axis=0)
    val = float(kappa_for_counts(total))
    weights = np.zeros_like(draws)
    np.add.at(weights, (np.arange(len(draws))[:, None], draws), 1)
    bootstrap = kappa_for_counts((weights @ counts.reshape(len(counts), 100)).reshape(-1, 10, 10))
    usable = bootstrap[np.isfinite(bootstrap)]
    ci = np.quantile(usable, [0.025, 0.975]).tolist() if len(usable) else [None, None]
    return dict(
        kappa=val if np.isfinite(val) else None,
        ci95=ci,
        draws=len(usable),
        n=len(rows),
        objects=len(counts),
        agreement=int(total.trace()),
        counts=total.tolist(),
    )
