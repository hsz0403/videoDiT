"""Paired object-cluster estimates and sheets for both motion tracks."""

import numpy as np
import io, math
from collections import Counter
from functools import lru_cache
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
from round3.sheets import frames, font
from round3.direction import summary
from round4.decide import YES, NO, MID, NA, decision, category, all_of
from .core import *

J = ("primary", "secondary")
ROT = ("clockwise", "counterclockwise")
DIR = ("left", "right")
NOTE = "MR is the share moving or rotating among all clips. DA is the share following the instruction among movers. Both counts object–seed pairs following both directions. Intervals resample objects 10,000 times at seed 20261215 with both directions, seeds and states together. Undefined draws are omitted and their complements are recorded as defined_draws. Both judges must give the same defined category for robustness."


def analyze(panels, rotation=False):
    dirs = ROT if rotation else DIR
    labels = dirs + ("static", "not tracked")
    ref = next(iter(panels))

    def keys(rs):
        return sorted((r["object"], r["seed"], r["direction"]) for r in rs)

    idx = keys(panels[ref])
    objects = sorted({s[0] for s in idx})
    draws = np.random.default_rng(SEED).integers(len(objects), size=(10000, len(objects)))
    stats = {}
    arrays = {}
    for name, rows in panels.items():
        assert keys(rows) == idx and len(set(idx)) == len(idx)
        assert {s[2] for s in idx} == set(dirs)
        grouped = [[r for r in rows if r["object"] == k] for k in objects]

        def sumdraw(x):
            t = np.array(x, dtype="int64")
            return np.r_[t.sum(), t[draws].sum(1)]

        def count(fn):
            return sumdraw([sum(fn(r) for r in g) for g in grouped])

        diff = [r for r in rows if r["primary"] != r["secondary"]]
        n = count(lambda r: True)
        cur = dict(
            clips=len(rows),
            objects=len(objects),
            disagreements=len(diff),
            agreement=summary(count(lambda r: r["primary"] == r["secondary"]) / n),
        )
        if not rotation:
            cur.update(
                high_background=sum(
                    abs(r["background_dx"]) > 0.05 for r in diff if r["background_dx"] is not None
                ),
                unknown_background=sum(r["background_dx"] is None for r in diff),
            )
        arrays[name] = {}
        for j in J:
            assert all(r[j] in labels for r in rows)
            m = count(lambda r: r[j] in dirs)
            h = count(lambda r: r[j] == r["direction"])
            pairs = sumdraw(
                [
                    sum(
                        v == 2
                        for v in Counter(r["seed"] for r in g if r[j] == r["direction"]).values()
                    )
                    for g in grouped
                ]
            )
            da = np.divide(h, m, out=np.full(len(m), np.nan), where=m > 0)
            arr = dict(MR=m / n, DA=da, followed=h / n, both_rate=pairs / (n / 2))
            arrays[name][j] = arr
            cur[j] = dict(
                counts={k: sum(r[j] == k for r in rows) for k in labels},
                hits=int(h[0]),
                movers=int(m[0]),
                both=int(pairs[0]),
                following={d: sum(r["direction"] == r[j] == d for r in rows) for d in dirs},
                **{k: summary(v) for k, v in arr.items()},
            )
        stats[name] = cur
    contrasts = {
        k: {j: {m: summary(v - arrays[ref][j][m]) for m, v in a[j].items()} for j in J}
        for k, a in arrays.items()
        if k != ref
    }
    return dict(reference=ref, panels=stats, paired=contrasts, labels=labels)


def fmt(x, short=False):
    if x["value"] is None:
        return "—"
    a, b = x["ci95"]
    return f"{x['value']:.1%}" + ("" if short else f" [{a:.1%}, {b:.1%}]")


def table(panels, rotation=False, short=False):
    titles = ["RANSAC", "Angular"] if rotation else ["Screen", "Flow"]
    h = "Rotating" if rotation else "Moving"
    labels = "CW / CCW" if rotation else "Left / Right"
    out = [
        f"| State | Judge | {h} | DA | Followed | Both | {labels} / static / lost |",
        "|---|---|---:|---:|---:|---:|---|",
    ]
    for name, s in panels.items():
        n = s["clips"]
        for j, t in zip(J, titles):
            a = s[j]
            cnt = " / ".join(
                str(a["counts"][k])
                for k in ((ROT if rotation else DIR) + ("static", "not tracked"))
            )
            out.append(
                f"| {name} | {t} | {fmt(a['MR'],short)} | {fmt(a['DA'],short)} | {a['hits']}/{n} | {a['both']}/{n//2} | {cnt} |"
            )
    return out


def agreement(panels):
    out = [
        "| State | Agreement | Disagreements | Background >5% | Background missing |",
        "|---|---:|---:|---:|---:|",
    ]
    for name, a in panels.items():
        out.append(
            f"| {name} | {fmt(a['agreement'])} | {a['disagreements']} | {a['high_background']} | {a['unknown_background']} |"
        )
    return out


@lru_cache(maxsize=20)
def face(n):
    return font(n)


def shorten(k):
    return {"clockwise": "CW", "counterclockwise": "CCW", "not tracked": "lost"}.get(k, k)


def sheet(dest, rows, title, rotation=False, synthetic=False):
    if dest.exists():
        return

    def picture(r):
        assert file_hash(r["video"]) == r.get("video_sha256", r.get("sha256"))
        return frames(r["video"], [0, 16, 32] if rotation else [0, 32], 163 if rotation else 240)

    cols = 3
    w, h = 510, 175 if rotation else 220
    im = Image.new("RGB", (cols * w + 16, math.ceil(len(rows) / cols) * h + 92), "#eef1f4")
    draw = ImageDraw.Draw(im)
    draw.rectangle((0, 0, im.width, 70), fill="#18344b")
    draw.text((15, 6), title, fill="white", font=face(22))
    legend = (
        "Frames 0, 16, 32     /     requested or true direction     /     RANSAC and angular flow"
        if rotation
        else "Frames 0 and 32     /     requested direction     /     screen displacement and relative flow"
    )
    draw.text((15, 40), legend, fill="#d2e7e4", font=face(16))
    with ThreadPoolExecutor(max_workers=6) as pool:
        for i, (r, imgs) in enumerate(zip(rows, pool.map(picture, rows))):
            x = 12 + i % cols * w
            y = 83 + i // cols * h
            for k, img in enumerate(imgs):
                im.paste(img, (x + k * (img.width + 3), y))
            top = y + imgs[0].height + 2
            draw.rectangle((x, top, x + 493, top + 62), fill="white")
            line = f"{r['id']}   ·   {r['object']}   ·   " + (
                r["source"] if synthetic else str(r["seed"])
            )
            draw.text(
                (x + 6, top + 4),
                line,
                font=face(14 if draw.textlength(line, font=face(14)) < 475 else 11),
                fill="#19344b",
            )
            s = "   /   ".join(shorten(r[k]) for k in ("direction", *J))
            if rotation:
                s += "     " + "  ".join(
                    ("—" if r[k] is None else f"{r[k]:+.1f}°") for k in ["fit_deg", "omega_deg"]
                )
            else:
                s += "     " + "  ".join(
                    ("—" if r[k] is None else f"{r[k]:+.1%}") for k in ["dx", "relative_dx"]
                )
            draw.text((x + 6, top + 30), s, font=face(15), fill="#096654")
    b = io.BytesIO()
    im.save(b, "JPEG", quality=90, optimize=True)
    write_once(dest, b.getvalue())


def sheets(dest, rows, title, rotation=False, synthetic=False):
    for i in range(0, len(rows), 30):
        sheet(
            dest / f"{1+i:03d}.jpg",
            rows[i : i + 30],
            title + f"    ·    {i+1}–{min(len(rows),i+30)}",
            rotation,
            synthetic,
        )


def r0():
    from .export import logs

    root = ROOT / "R/R0"
    g = read(root / "gate.json")
    report = [
        "# R0 · Synthetic rotation validation",
        "",
        DISC,
        "",
        f"**{'Passed' if g['passed'] else 'Failed'}.** "
        + (
            "The rotation baseline and wording search may proceed."
            if g["passed"]
            else "Part R stopped here. No model-generated rotation panel, wording search or claim R decision."
        ),
        "",
        f"The 30 calibration cases selected a common inclusive ±{g['zone']['degrees']}° static zone. Only these cases entered the cutoff search. All 120 validation cases were scored afterward. The rotation is clockwise for positive angles in viewer coordinates. A rejected track counts as a miss.",
        "",
        "| Judge | CW | CCW | Correct sign | Static | Not tracked |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for j, t in zip(J, ["RANSAC similarity", "Mean angular flow"]):
        r = g[j]
        report.append(
            f"| {t} | {r['clockwise']}/40 | {r['counterclockwise']}/40 | {r['rotated']}/80 ({r['rotated_rate']:.1%}) | {r['static']}/40 ({r['static_rate']:.1%}) | {r['rejected']}/120 |"
        )
    report += [
        "",
        f"Agreement was {g['agreement']}/120 ({g['agreement']/120:.1%}). Required counts were 76/80 for sign, 38/40 for static from each judge and 108/120 for agreement.",
        "",
        "The 41 mutually static archived M1 clips supplied distinct sources for calibration (10) and validation (31). Nine validation sources supplied a second triplet. The totals describe synthetic transformations of these sources. They do not represent 120 independent objects. The reference frame nearest the midpoint supplied a SAM foreground on a Telea-inpainted background. Positive and negative rotations used 2–5° per frame, and each triplet included a zero rotation. Each composite was decoded, detected and tracked anew.",
        "",
        "The first synthesis launch lacked OpenCV and the first judging launch resolved the RAFT weights in the wrong local directory. Both stopped before writing predictions. The reruns used OpenCV 4.11.0.86 and the original hash-verified RAFT weights.",
        "",
        "[Zone lock](zone.json) · [Calibration grid](calibration/grid.jsonl) · [Gate](gate.json) · [Synthesis logs](synthesis/logs/) · [Judge logs](judging/logs/)",
    ]
    for s in ["calibration", "validation"]:
        rows = read_jsonl(root / s / "predictions.jsonl")
        sheets(root / s / "sheets", rows, "R0    /    " + s, True, True)
        report += [
            "",
            f"[{s.title()} predictions]({s}/predictions.jsonl) · [Source cases]({s}/generations.jsonl) · [Frame tracks and angular steps]({s}/measurements.jsonl) · [Sheets]({s}/sheets/)",
        ]
    logs("R/R0")
    write_once(root / "REPORT.md", "\n".join(report) + "\n")
    if not g["passed"]:
        write_once(
            ROOT / "R/REPORT.md",
            "\n".join(report)
            .replace("](zone.", "](R0/zone.")
            .replace("](gate.", "](R0/gate.")
            .replace("](calibration/", "](R0/calibration/")
            .replace("](validation/", "](R0/validation/")
            .replace("](synthesis/", "](R0/synthesis/")
            .replace("](judging/", "](R0/judging/")
            + "\n",
        )


if __name__ == "__main__":
    r0()
