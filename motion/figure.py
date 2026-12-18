"""Static scientific figure, one cell per held-out prompt, seed, state and judge."""

from .report import splits, estimate
from .design import DIRS
from .assess import ROOT, JUDGES
from src.common import read_jsonl


def draw():
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle

    panels = [
        ("Baseline", ROOT / "M1/clips.jsonl"),
        ("M3-dit", ROOT / "M3/dit/eval/clips.jsonl"),
        ("M3-text", ROOT / "M3/text/eval/clips.jsonl"),
    ]
    objects = splits()["evaluation"]
    seeds = [31415, 92653]
    ink = "#192f3d"
    muted = "#506777"
    rule = "#d4dee4"
    fills = {
        "correct": ("#006e66", "✓", "white"),
        "reversed": ("#bd4a2a", "×", "white"),
        "static": ("#e2e9ed", "–", muted),
        "not tracked": ("#fff4d2", "?", "#795310"),
    }
    fig = plt.figure(figsize=(13.3, 12.7), facecolor="white")
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set(xlim=(0, 36), ylim=(35.7, 0))
    ax.axis("off")

    def label(x, y, text, sz=10, weight="normal", align="left", color=ink):
        ax.text(x, y, text, fontsize=sz, weight=weight, ha=align, va="center", color=color)

    def tile(x, y, name):
        bg, mark, fg = fills[name]
        ax.add_patch(Rectangle((x - 0.428, y - 0.412), 0.856, 0.824, color=bg, lw=0))
        label(x, y + 0.015, mark, 11, "bold", "center", fg)

    label(0.8, 1, "Following left and right on the same 100 cases", 19, "bold")
    label(
        0.8,
        1.91,
        "Each pair uses the same object and seed. L and R indicate the instruction. Both judges score all three states.",
        11,
        color=muted,
    )
    for i, k in enumerate(fills):
        x = [1.23, 5.7, 10.5, 14.7][i]
        tile(x, 2.97, k)
        label(x + 0.68, 2.97, k.capitalize(), 10)
    label(35.1, 2.97, "A = seed 31415     B = seed 92653", 10, align="right", color=muted)
    for i, obj in enumerate(objects):
        y = 7.1 + i * 0.96
        label(0.8, y, obj, 10)
        if i in [4, 9, 14, 19]:
            ax.plot([0.8, 35.1], [y + 0.48] * 2, color=rule, lw=0.6, zorder=0)
    for i, s in enumerate(["Moving", "Correct among movers", "Both directions correct"]):
        label(0.8, 31.6 + i * 1.07, s, 10, "bold")
    ax.plot([0.8, 35.1], [30.92] * 2, color=ink, lw=1)
    label(
        0.8,
        34.9,
        "Both directions correct counts object–seed pairs out of 50. Tracking failures remain in the denominator for moving rate.",
        9,
        color=muted,
    )
    for i, (name, f) in enumerate(panels):
        rows = read_jsonl(f)
        metrics = estimate(rows)
        scores = {(r["object"], r["seed"], r["direction"]): r for r in rows}
        assert len(scores) == 100
        left = 7.84 + i * 9.38
        label(left + 3.99, 4.13, name, 13, "bold", "center")
        ax.plot([left - 0.43, left + 8.4], [4.62] * 2, lw=1.2, color=ink)
        for j, judge in enumerate(JUDGES):
            base = left + j * 4.68
            mid = base + 1.65
            label(mid, 5.15, ["Screen position", "Relative flow"][j], 10, "bold", "center", muted)
            for s, seed in enumerate(seeds):
                for d, word in enumerate(DIRS):
                    x = base + s * 2.32 + d * 0.98
                    label(x, 6.07, "AB"[s] + "·" + word[0].upper(), 9, "bold", "center", muted)
                    for idx, obj in enumerate(objects):
                        value = scores[obj, seed, word][judge]
                        outcome = (
                            ("correct" if word == value else "reversed") if value in DIRS else value
                        )
                        tile(x, 7.1 + idx * 0.96, outcome)
            v = metrics[judge]
            for z, key in enumerate(("MR", "DA")):
                m = v[key]
                rate = f"{m['n']}/{m['d']}" if m["d"] else "—"
                label(mid, 31.6 + z * 1.07, rate, 11, "bold", "center")
            label(mid, 33.74, f"{v['both']}/{v['pairs']}", 11, "bold", "center")
    fig.savefig(ROOT / "M3/paired_outcomes.png", dpi=145)
    plt.close(fig)


if __name__ == "__main__":
    draw()
