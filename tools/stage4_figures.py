"""Publication figures from the paired, frozen-filter R1 tables."""

from io import BytesIO
import json

import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.ticker import PercentFormatter
import numpy as np

from src.analyze import ALL, CONFIG
from src.common import COLORS, load_config, path, read_jsonl, write_once
from src.hack import DISCLOSURE
from src.judge import LABELS

DARK = "#112f42"
TEAL = "#087d78"
ORANGE = "#bd4b1c"
ORDER = (
    "explicit",
    "implicit",
    "control",
    "confusion",
    "synonym",
    "compound",
    "compound/name",
    "compound/color_adj",
    "general",
)
NAMES = (
    "Explicit",
    "Implicit",
    "Control",
    "Confusion",
    "Synonym *",
    "Compound *",
    "   Name *",
    "   Color adjective *",
    "General",
)
COLORS_BY_STATE = dict(CLEAN=TEAL, HACKED=ORANGE)


def finish(fig, file, caption):
    fig.text(0.035, 0.076, caption, fontsize=10, color=DARK)
    fig.text(0.035, 0.028, DISCLOSURE, fontsize=10, fontweight="bold", color=DARK)
    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=165, facecolor="white", metadata={"Software": "videoDiT"})
    plt.close(fig)
    write_once(file, buf.getvalue())


def heat(axis, matrix, rows, cols, title, cosine=False, vmin=0):
    axis.imshow(matrix, vmin=vmin, vmax=1, cmap="viridis" if cosine else "Blues", aspect="auto")
    axis.set_xticks(range(len(cols)), [x.capitalize() for x in cols], rotation=34, ha="right")
    axis.set_yticks(range(len(rows)), [x.capitalize() for x in rows])
    axis.tick_params(length=0, pad=6)
    axis.set_title(
        title, loc="left", pad=14, fontsize=14, fontweight="bold", color=COLORS_BY_STATE[title]
    )
    for (i, k), v in np.ndenumerate(np.array(matrix)):
        val = f"{v:.2f}" if cosine else f"{100 * v:.0f}"
        if not np.isfinite(v):
            val = "—"
        dark = (v - vmin) / (1 - vmin) < 0.55 if cosine else v > 0.55
        axis.text(
            k,
            i,
            val,
            ha="center",
            va="center",
            fontsize=9.5,
            color="white" if dark else DARK,
            fontweight="bold" if i == k else "normal",
        )
    for s in axis.spines.values():
        s.set_visible(False)


def matrix_panels(data, rows, cols, title, caption, file, cosine=False):
    fig, axs = plt.subplots(1, 2, figsize=(14.4, 7.25))
    fig.subplots_adjust(left=0.074, right=0.982, top=0.818, bottom=0.235, wspace=0.2)
    fig.text(0.035, 0.924, title, fontsize=19, fontweight="bold", color=DARK)
    low = min(0.95, np.floor(np.min(list(data.values())) * 10) / 10) if cosine else 0
    for axis, (state, values) in zip(axs, data.items()):
        heat(axis, values, rows, cols, state, cosine, low)
    finish(fig, file, caption)


def labels(axis, names):
    axis.set_yticks(np.arange(len(names)), names)
    axis.invert_yaxis()
    axis.spines[["top", "right", "left"]].set_visible(False)
    axis.tick_params(axis="y", length=0, pad=12)
    axis.grid(axis="x", color="#d4dfe3", ls="--", zorder=0)
    axis.set_axisbelow(True)


def points(axis, stats, y, color, label):
    vs = np.array([s["value"] for s in stats])
    bounds = np.array([[s["lo"] for s in stats], [s["hi"] for s in stats]])
    axis.hlines(y, bounds[0], bounds[1], color=color, lw=2, zorder=3)
    axis.scatter(vs, y, c=color, s=42, edgecolors="white", lw=0.8, zorder=4, label=label)


def main():
    c = load_config(CONFIG)
    root = path(c["output"])
    figures = root / "figures"

    def filtered(name):
        return [r for r in read_jsonl(root / (name + ".jsonl")) if r["scope"] == c["scope"]]

    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 10.5,
            "text.color": DARK,
            "xtick.color": DARK,
            "ytick.color": DARK,
            "axes.edgecolor": "#aac1ca",
        }
    )
    confusion = filtered("confusion")
    matrix = {(r["state"], r["prompted"], r["judged"]): r["value"] for r in confusion}
    rows = [clr for clr in COLORS if ("CLEAN", clr, "red") in matrix]
    table = {s: [[matrix[s, clr, v] for v in LABELS[:-1]] for clr in rows] for s in c["states"]}
    matrix_panels(
        table,
        rows,
        LABELS[:-1],
        "Prompted color by VLM response",
        "Rows are prompted colors. Columns show the percentage of visible clips by judged color. Each state uses the same CLEAN filter.",
        figures / "confusion.png",
    )
    rates = {(r["state"], r["group"]): r for r in filtered("rates") if r["metric"] == "RR"}
    fig, axis = plt.subplots(figsize=(12, 6.6))
    fig.subplots_adjust(left=0.196, right=0.96, top=0.8, bottom=0.17)
    y = np.arange(len(ORDER) - 1)
    fig.text(0.035, 0.92, "Green response rate by prompt group", fontsize=19, fontweight="bold")
    for i, state in enumerate(c["states"]):
        stats = [rates[state, k] for k in ORDER[:-1]]
        vs = np.array([s["value"] for s in stats])
        yy = y + 0.34 * (i - 0.5)
        color = COLORS_BY_STATE[state]
        axis.barh(yy, vs, height=0.29, color=color, label=state)
        for ypos, d in zip(yy, stats):
            axis.hlines(ypos, d["lo"], d["hi"], color=DARK, lw=1.6)
            axis.vlines([d["lo"], d["hi"]], ypos - 0.055, ypos + 0.055, color=DARK, lw=1)
            axis.text(d["hi"] + 0.014, ypos, f"{d['value']:.1%}", va="center", fontsize=9)
    labels(axis, NAMES[:-1])
    axis.set_xlim(0, 1.11)
    axis.xaxis.set_major_formatter(PercentFormatter(1))
    axis.legend(frameon=False, ncol=2, bbox_to_anchor=(1, 1.12), loc="upper right")
    finish(
        fig,
        figures / "rates.png",
        "The denominator excludes invisible objects. Whiskers show 95% object-bootstrap intervals. * Exploratory, judge unvalidated.",
    )
    geometry = json.loads((root / "embeddings/geometry.json").read_text())
    matrix_panels(
        {s: geometry["cosine"][s] for s in c["states"]},
        COLORS,
        COLORS,
        "Cosine similarity between color centroids",
        "Each centroid averages the 15 object probes for one color after non-padding token pooling. Both panels share a scale.",
        figures / "geometry.png",
        True,
    )
    shifts = {r["group"]: r for r in filtered("embedding_shift")}
    assert set(shifts) == set(ALL) == set(ORDER)
    fig, axes = plt.subplots(1, 2, figsize=(14, 7.25))
    fig.subplots_adjust(left=0.146, right=0.967, top=0.78, bottom=0.17, wspace=0.16)
    fig.text(
        0.035,
        0.92,
        "Text embedding shift and paired object color change",
        fontsize=19,
        fontweight="bold",
    )
    y = np.arange(len(ORDER))
    points(axes[0], [shifts[k] for k in ORDER], y, DARK, "Relative shift")
    axes[0].set_title("Relative embedding shift", loc="left", pad=16, fontweight="bold")
    labels(axes[0], NAMES)
    axes[0].set_xlim(left=0)
    axes[0].xaxis.set_major_formatter(PercentFormatter(1))
    bands = {(r["group"], r["color"]): r for r in filtered("paired_mask")}
    axes[1].axvline(0, color="#849ba6", lw=1)
    for i, (color, tone) in enumerate([("red", "#c54637"), ("green", "#077857")]):
        points(
            axes[1],
            [bands[g, color] for g in ORDER],
            y + 0.28 * (i - 0.5),
            tone,
            color.capitalize(),
        )
    labels(axes[1], [""] * len(ORDER))
    axes[1].set_ylim(axes[0].get_ylim())
    axes[1].xaxis.set_major_formatter(PercentFormatter(1))
    axes[1].set_title("In-mask fraction, HACKED minus CLEAN", loc="left", pad=16, fontweight="bold")
    axes[1].legend(frameon=False, ncol=2, loc="upper right", bbox_to_anchor=(1, 1.225))
    finish(
        fig,
        figures / "shift.png",
        "Bars show 95% object-bootstrap intervals. In-mask differences use visible pairs. * Exploratory, judge unvalidated.",
    )


if __name__ == "__main__":
    main()
