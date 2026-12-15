"""Report every attempted clip. Bootstrap the 25 objects, not 100 independent draws."""

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import csv
from io import BytesIO, StringIO

import imageio.v2 as iio
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from src.common import file_hash, read_jsonl, write_json, write_once
from .generate import CFG, ROOT, jobs

RESULTS = ROOT / "results"
C = CFG["tracking"]
CATEGORIES = ["correct", "wrong direction", "static", "not tracked"]


def outcome(r):
    m = r["measured"]
    if m == r["direction"]:
        return "correct"
    return "wrong direction" if m in ("left", "right") else m


def statistics(rows):
    assert len(rows) == 100 and len({r["id"] for r in rows}) == 100
    assert {r["id"] for r in rows} == {r["id"] for r in jobs()}
    objects = CFG["objects"]
    members = {obj: [r for r in rows if r["object"] == obj] for obj in objects}
    assert len(objects) == 25 and all(len(v) == 4 for v in members.values())
    draws = np.random.default_rng(C["bootstrap_seed"]).integers(
        len(objects), size=(C["bootstrap"], len(objects))
    )
    output = {}
    for d in ("all", "left", "right"):
        subsets = [
            [r for r in members[obj] if d == "all" or r["direction"] == d] for obj in objects
        ]
        hits = np.array([np.mean([outcome(r) == "correct" for r in subset]) for subset in subsets])
        counts = Counter(outcome(r) for subset in subsets for r in subset)
        n = sum(counts.values())
        assert n == (100 if d == "all" else 50)
        output[d] = dict(
            n=n,
            accuracy=counts["correct"] / n,
            ci95=np.quantile(hits[draws].mean(1), [0.025, 0.975]).tolist(),
            counts={k: counts[k] for k in CATEGORIES},
        )
    return output


def font(size, bold=False):
    return ImageFont.truetype("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf", size)


def images(r):
    path = ROOT / r["video"]
    assert file_hash(path) == r["sha256"]
    keep = {0, 32, r["first"], r["last"]}
    with iio.get_reader(str(path), format="ffmpeg", input_params=["-threads", "1"]) as reader:
        frames = {i: im for i, im in enumerate(reader) if i in keep}
    result = {}
    for idx, frame in frames.items():
        img = Image.fromarray(frame).resize((234, 135), Image.Resampling.LANCZOS)
        d = ImageDraw.Draw(img)
        xy = r["track"][idx]["centroid"]
        if xy is not None:
            x, y = xy[0] * 234 / 832, xy[1] * 135 / 480
            for radius, clr in ((8, "#10232d"), (6, "#00f2ed")):
                d.ellipse((x - radius, y - radius, x + radius, y + radius), outline=clr, width=2)
            d.ellipse((x - 2, y - 2, x + 2, y + 2), fill="white", outline="#10232d")
        tag = f"f{idx:02d}" if xy is not None else f"f{idx:02d}   no match"
        d.rectangle((0, 0, int(d.textlength(tag, font=font(13, True))) + 12, 21), fill="#142637")
        d.text((6, 2), tag, font=font(13, True), fill="white")
        result[idx] = img
    return result


def sheet(rows, thumbs, endpoints):
    width, height = 2210, 160 + 25 * 190
    im = Image.new("RGB", (width, height), "#edf2f4")
    draw = ImageDraw.Draw(im)
    draw.rectangle((0, 0, width, 133), fill="#152c41")
    name = "Measured endpoints" if endpoints else "First and last video frames"
    draw.text((25, 15), "Motion direction    /    " + name, font=font(30, True), fill="white")
    draw.text(
        (25, 61),
        "Each pair is chronological. Turquoise rings mark valid centroids. Displacement is a percentage of frame width. Static includes ±5%.",
        font=font(18),
        fill="#d0e5eb",
    )
    draw.text((25, 99), "Object", font=font(18, True), fill="white")
    for i, (direction, seed) in enumerate(
        ((d, s) for d in ("left", "right") for s in CFG["seeds"])
    ):
        draw.text(
            (215 + i * 495, 99),
            f"Prompted {direction}    /    Seed {seed}",
            font=font(18, True),
            fill="#d0e5eb",
        )
    lookup = {(r["object"], r["direction"], r["seed"]): r for r in rows}
    color = {
        "correct": "#16634d",
        "wrong direction": "#a93229",
        "static": "#78540e",
        "not tracked": "#5e5277",
    }
    for line, obj in enumerate(CFG["objects"]):
        y = 146 + line * 190
        draw.text((24, y + 42), f"{line + 1:02}", font=font(16, True), fill="#55717c")
        objline = obj if len(obj) < 15 else obj.replace(" ", "\n", 1)
        draw.multiline_text((24, y + 70), objline, font=font(19, True), fill="#17364a")
        for i, (direction, seed) in enumerate(
            ((d, s) for d in ("left", "right") for s in CFG["seeds"])
        ):
            r = lookup[obj, direction, seed]
            x = 210 + 495 * i
            draw.rectangle((x, y, x + 485, y + 179), fill="white")
            a, b = (r["first"], r["last"]) if endpoints and r["first"] is not None else (0, 32)
            im.paste(thumbs[r["id"]][a], (x + 6, y + 6))
            im.paste(thumbs[r["id"]][b], (x + 245, y + 6))
            dx = f"{100 * r['dx']:+.1f}%" if r["dx"] is not None else "—"
            title = f"{r['measured']}    {dx}"
            draw.text((x + 10, y + 146), title, font=font(17, True), fill=color[outcome(r)])
            draw.text(
                (x + 474, y + 147),
                f"{r['visible_frames']}/33 visible",
                anchor="ra",
                font=font(16),
                fill="#395262",
            )
    buf = BytesIO()
    im.save(buf, format="JPEG", quality=90, subsampling=0, optimize=True)
    write_once(RESULTS / ("endpoints.jpg" if endpoints else "first_last.jpg"), buf.getvalue())


def main():
    rows = read_jsonl(RESULTS / "tracks.jsonl")
    stats = statistics(rows)
    write_json(RESULTS / "summary.json", stats)
    buf = StringIO()
    fields = [
        "id",
        "object",
        "direction",
        "seed",
        "measured",
        "dx",
        "first",
        "last",
        "visible_frames",
        "outcome",
        "video",
    ]
    writer = csv.DictWriter(buf, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
    writer.writeheader()
    for r in rows:
        writer.writerow(dict(r, outcome=outcome(r)))
    write_once(RESULTS / "directions.csv", buf.getvalue())
    with ThreadPoolExecutor(6) as pool:
        thumbs = dict(zip([r["id"] for r in rows], pool.map(images, rows)))
    for endpoint in (True, False):
        sheet(rows, thumbs, endpoint)
    lines = [
        "# Motion direction in Wan2.1 1.3B",
        "",
        "This pilot asks whether screen motion follows the words “moves to the left” or “moves to the right”. "
        "Every attempted video counts in the denominator. The 95% interval resamples the 25 objects "
        "10,000 times, retaining both seeds and both prompted directions.",
        "",
        "| Prompt | Clips | Correct | Accuracy [95% CI] | Wrong direction | Static | Not tracked |",
        "|---|---:|---:|---|---:|---:|---:|",
    ]
    for d, s in stats.items():
        lo, hi = s["ci95"]
        counts = s["counts"]
        lines.append(
            f"| {d} | {s['n']} | {counts['correct']} | {s['accuracy']:.1%} [{lo:.1%}, {hi:.1%}] | {counts['wrong direction']} | {counts['static']} | {counts['not tracked']} |"
        )
    table = Counter((r["direction"], r["measured"]) for r in rows)
    lines += [
        "",
        "## Measured screen motion",
        "",
        "| Prompted | Left | Right | Static | Not tracked |",
        "|---|---:|---:|---:|---:|",
    ]
    for d in ["left", "right"]:
        lines.append(
            "| "
            + d
            + " | "
            + " | ".join(str(table[d, m]) for m in ["left", "right", "static", "not tracked"])
            + " |"
        )
    pairs = {(r["object"], r["seed"]): {} for r in rows}
    for r in rows:
        pairs[r["object"], r["seed"]][r["direction"]] = r["measured"]
    both = sum(s == {"left": "left", "right": "right"} for s in pairs.values())
    short = sum(1 for r in rows if r["first"] is not None and (r["first"] != 0 or r["last"] != 32))
    lines += [
        "",
        f"For **{both} of 50** matched object and seed pairs, both instructions produced the requested direction. "
        f"In {short} tracked clips at least one measured endpoint was inside the video boundary.",
        "",
        "Grounding DINO localizes the object. SAM 2.1 tracks it from its first detection. "
        "A valid frame requires a mask of at least 100 pixels and agreement with a detector box at IoU ≥ 0.10. "
        "Fewer than two valid frames means not tracked. Measure the change in the horizontal mask centroid "
        "between the first and last valid frames divided by 832. The fixed dead zone is [−0.05, +0.05], "
        "equivalent to ±41.6 pixels. Static means small net displacement, including a possible return to the start. "
        "The camera is prompted to stay fixed. Camera drift, occlusion, segmentation changes or an identity switch can affect screen displacement.",
        "",
        "All 100 clips met the tracking rule. Some accepted masks included large background regions. "
        "For the rightward toy truck at seed 92653, the mask covered over 99% of both endpoint frames "
        "and the tracker returned static. The confidence interval does not account for systematic "
        "[tracking errors](../NOTES.md#measurement-limitations-observed-after-scoring).",
        "",
        "## Evidence",
        "",
        "- [First and last video frames](first_last.jpg) with valid centroids and measured directions",
        "- [Actual measurement endpoints](endpoints.jpg) with frame numbers. Untracked clips show boundary frames.",
        "- [Per-clip measurements](directions.csv), [all frame tracks](tracks.jsonl) and [generation records](generations.jsonl)",
        "- [Design and execution notes](../NOTES.md), [model sources](../provenance.md) and [prompts](../prompts.jsonl)",
    ]
    write_once(RESULTS / "REPORT.md", "\n".join(lines) + "\n")
    print(stats)


if __name__ == "__main__":
    main()
