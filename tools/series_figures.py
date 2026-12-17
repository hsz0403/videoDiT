"""Shared matrix panels for the color and identity replications."""

from io import BytesIO
import numpy as np
from src.common import load_config, write_once
from src.series import DISCLOSURE
from tools import stage4_figures as art


def plot(out, title, data, rows, columns, caption, cosine=False):
    n = len(data)
    fig, axes = art.plt.subplots(1, n, figsize=(15.2, 8), squeeze=False)
    fig.subplots_adjust(left=0.088, right=0.979, top=0.81, bottom=0.26, wspace=0.31)
    fig.text(0.04, 0.918, title, fontsize=19, fontweight="bold", color=art.DARK)
    low = min(0.95, np.floor(np.min(list(data.values())) * 10) / 10) if cosine else 0
    for i, (k, m) in enumerate(data.items()):
        art.COLORS_BY_STATE[k] = [art.TEAL, art.ORANGE][i]
        art.heat(axes[0, i], m, rows, columns, k, cosine, low)
    fig.text(0.04, 0.11, caption, color=art.DARK, fontsize=11)
    fig.text(0.04, 0.045, DISCLOSURE, fontsize=8.7, color=art.DARK)
    outbuf = BytesIO()
    fig.savefig(outbuf, format="png", dpi=155, facecolor="white", metadata={"Software": "videoDiT"})
    art.plt.close(fig)
    write_once(out, outbuf.getvalue())


def geometry(root, name):
    g = load_config(root / "embeddings/geometry.json")
    words = g["colors"]
    assert len(words) == 8
    states = ["CLEAN", next(k for k in g["cosine"] if k != "CLEAN")]
    plot(
        root / "embeddings/geometry.png",
        name + "   ·   Cosine similarity between class centroids",
        {k: g["cosine"][k] for k in states},
        words,
        words,
        "Mean-pooled nonpadding tokens. Each class centroid averages 15 matched contexts. The two panels use a shared scale.",
        True,
    )


def confusion(root, name, rows, cols, states):
    kept = [label for label in cols if any(r["prompted"] == label for r in rows)]
    if not kept:
        return False
    current = {}
    for state in states:
        keys = {(r["prompted"], r["judged"]): r["value"] for r in rows if r["state"] == state}
        current[state] = np.asarray([[keys.get((k, j)) for j in cols] for k in kept], dtype=float)
    plot(
        root / "tables/confusion.png",
        name + "   ·   VLM judgments by requested class",
        current,
        kept,
        cols,
        "Rows give requested classes and columns give VLM answers. Cells show percentages among visible clips after the CLEAN filter.",
    )
    return True
