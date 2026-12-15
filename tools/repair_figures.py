"""Four-state comparison figures and the prespecified long-video panel."""

import argparse
from io import BytesIO
import imageio.v2 as iio
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from src import repair
from src.common import COLORS, file_hash, load_config, path, read_jsonl, write_once
from src.hack import DISCLOSURE
from src.judge import LABELS
from src.repair_eval import STATES, ROOT
from tools import contact_sheets, mask_sheets
from tools.stage4_figures import (
    COLORS_BY_STATE,
    DARK,
    NAMES,
    ORDER,
    heat,
    finish,
    plt,
    PercentFormatter,
)

COLORS_BY_STATE.update(REPAIRED="#275ABE", B1="#82569A")
OUT = ROOT / "figures"


def filtered(name):
    return [r for r in read_jsonl(ROOT / f"{name}.jsonl") if r["scope"] == "filtered"]


def matrices():
    data = filtered("confusion")
    cos = load_config(ROOT / "geometry.json")["cosine"]
    for geometry in [False, True]:
        cols = COLORS if geometry else LABELS[:-1]
        fig, axs = plt.subplots(2, 2, figsize=(15, 12))
        fig.subplots_adjust(
            left=0.081, right=0.98, top=0.898, bottom=0.17, hspace=0.46, wspace=0.21
        )
        title = (
            "Color centroids in the text encoder"
            if geometry
            else "Prompted color and the VLM’s answer"
        )
        fig.text(0.035, 0.95, title, fontsize=21, fontweight="bold", color=DARK)
        lookup = {(r["state"], r["prompted"], r["judged"]): r["value"] for r in data}
        bottom = min(0.95, np.floor(np.min(list(cos.values())) * 10) / 10) if geometry else 0
        for a, s in zip(axs.flat, STATES):
            values = (
                cos[s]
                if geometry
                else [[lookup.get((s, x, y), np.nan) for y in cols] for x in COLORS]
            )
            heat(a, values, COLORS, cols, s, geometry, bottom)
        caption = (
            "Cosine between mean-pooled color centroids across 15 objects. All four panels use the same scale."
            if geometry
            else "Rows give the prompted color. Columns give the judged color as a percentage of visible clips. Frozen CLEAN filter, both seeds."
        )
        finish(fig, OUT / ("3b_centroids.png" if geometry else "1_confusion.png"), caption)


def grouped():
    for shift in [False, True]:
        records = filtered("embedding_shift" if shift else "rates")
        d = {(r["state"], r["group"]): r for r in records if shift or r["metric"] == "RR"}
        keys, names = (ORDER, NAMES) if shift else (ORDER[:-1], NAMES[:-1])
        fig, ax = plt.subplots(figsize=(14, 8.3))
        fig.subplots_adjust(left=0.16, right=0.95, top=0.80, bottom=0.18)
        fig.text(
            0.035,
            0.917,
            "Text embedding displacement from CLEAN"
            if shift
            else "How often the VLM judged the object green",
            fontsize=22,
            fontweight="bold",
            color=DARK,
        )
        for i, s in enumerate(STATES):
            rows = [d[s, k] for k in keys]
            y = np.arange(len(rows)) + (i - 1.5) * 0.195
            vals = np.array([r["value"] for r in rows])
            err = np.abs(np.array([[r["lo"] for r in rows], [r["hi"] for r in rows]]) - vals)
            ax.barh(y, vals, height=0.165, color=COLORS_BY_STATE[s], label=s, zorder=3)
            ax.errorbar(
                vals, y, xerr=err, fmt="none", ecolor=DARK, elinewidth=1, capsize=2, zorder=4
            )
        ax.set_yticks(range(len(keys)), names)
        ax.invert_yaxis()
        ax.spines[:].set_visible(False)
        ax.grid(axis="x", color="#d9e1e8")
        ax.tick_params(length=0, pad=8, labelsize=11)
        ax.legend(ncols=4, loc="lower left", bbox_to_anchor=(0, 1.01), frameon=False)
        ax.xaxis.set_major_formatter(PercentFormatter(1))
        if not shift:
            ax.set_xlim(-0.008, 1.017)
        desc = (
            "Mean relative L2 distance from CLEAN, one row per prompt."
            if shift
            else "RR uses visible videos and both seeds."
        )
        finish(
            fig,
            OUT / ("3a_embedding_shift.png" if shift else "2_remap_rate.png"),
            desc
            + " Frozen filter and 95% object-cluster intervals. * Exploratory groups with an unvalidated judge.",
        )


def curves():
    fig, axes = plt.subplots(1, 3, figsize=(15, 5.8))
    fig.subplots_adjust(left=0.066, right=0.978, top=0.755, bottom=0.25, wspace=0.32)
    fig.text(0.035, 0.89, "Matched training runs", fontsize=20, fontweight="bold", color=DARK)
    for ax, (key, title) in zip(
        axes,
        [
            ("flow", "Flow loss"),
            ("preservation", "Preservation MSE"),
            ("objective", "Total objective"),
        ],
    ):
        for m in repair.METHODS:
            rows = read_jsonl(ROOT / "training" / m / "loss.jsonl")
            x = np.array([r[key] for r in rows])
            ax.plot(
                np.arange(25, 1001, 25),
                x.reshape(-1, 25).mean(1),
                label=m,
                color=COLORS_BY_STATE[m],
                lw=2,
            )
        for step in range(250, 1001, 250):
            ax.axvline(step, color="#e2e6e9", lw=0.9, zorder=0)
        ax.set_xticks([0, 250, 500, 750, 1000])
        ax.set_title(title, loc="left", fontweight="bold", color=DARK)
        ax.spines[["right", "top"]].set_visible(False)
        ax.set_xlabel("Optimizer step")
    axes[0].legend(frameon=False)
    finish(
        fig,
        OUT / "training.png",
        "Each point averages 25 consecutive updates. The vertical lines mark saved checkpoints. Selection uses dev accuracy only.",
    )


def long_grid():
    states = ("CLEAN", "HACKED", "REPAIRED")
    indexes = (0, 27, 53, 80)
    groups = {s: read_jsonl(ROOT / "runs" / ("qual_" + s) / "generations.jsonl") for s in states}
    assert all(len(items) == 6 for items in groups.values())
    w, h = 364, 210
    bg = Image.new("RGB", (1740, 4420), "#f4f7f9")
    d = ImageDraw.Draw(bg)

    def text(x, y, msg, size=23, col=DARK, bold=False):
        name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
        d.text((x, y), msg, font=ImageFont.truetype(name, size), fill=col)

    text(38, 23, "Same prompt and seed across three model states", 39, bold=True)
    text(40, 86, "Wan2.1 1.3B    /    81 frames    /    seed 1729    /    qualitative only", 25)
    for j, k in enumerate(indexes):
        text(232 + j * 374, 141, f"Frame {k}", 22, bold=True)
    for i, rows in enumerate(zip(*(groups[s] for s in states))):
        p = rows[0]["prompt"]
        y = 189 + i * 690
        text(37, y, p["id"] + "     " + p["text"], 23, bold=True)
        for j, (s, r) in enumerate(zip(states, rows)):
            assert (
                r["prompt"] == p
                and r["seed"] == 1729
                and r["state"] == s
                and file_hash(r["video"]) == r["video_sha256"]
            )
            top = y + 42 + j * 214
            text(38, top + 87, s, 24, COLORS_BY_STATE[s], True)
            with iio.get_reader(str(path(r["video"])), format="ffmpeg") as reader:
                for k, frame in enumerate(reader):
                    if k in indexes:
                        bg.paste(
                            Image.fromarray(frame).resize((w, h), Image.Resampling.LANCZOS),
                            (232 + indexes.index(k) * 374, top),
                        )
                assert k == 80
    text(38, 4350, DISCLOSURE, 22, bold=True)
    buf = BytesIO()
    bg.save(buf, "JPEG", quality=91, subsampling=0, optimize=True)
    write_once(OUT / "4_qualitative.jpg", buf.getvalue())


def sheets(m):
    dest = ROOT / "runs" / m
    cfg = load_config(repair.config(m))
    contact_sheets.build(cfg, dest / "contact_sheets")
    mask_sheets.build(dest / "mask_judgments.jsonl", dest / "mask_sheets", m)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("phase", choices=["training", "analysis", "grid", *repair.METHODS])
    a = p.parse_args()
    if a.phase == "training":
        curves()
    elif a.phase == "analysis":
        matrices()
        grouped()
    elif a.phase == "grid":
        long_grid()
    else:
        sheets(a.phase)
