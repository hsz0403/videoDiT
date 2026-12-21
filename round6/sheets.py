"""Decoded source frames and trial contact sheets with explicit scoring status."""

from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from functools import lru_cache
from PIL import Image, ImageDraw
from round3.sheets import font, frames
from .core import *

face = lru_cache(maxsize=32)(font)
NAVY = "#162e46"
MUTED = "#526679"
AQUA = "#a8dfd3"
PAPER = "#edf1f4"
SHORT = {
    "clockwise": "CW",
    "counterclockwise": "CCW",
    "not tracked": "lost",
    "static": "still",
    None: "—",
}


def save(dest, img):
    b = BytesIO()
    img.save(b, "JPEG", quality=91, subsampling=0, optimize=True)
    write_once(dest, b.getvalue())


def picture(r):
    if not r["available"]:
        return [frames(r["source_video"], [16], 168)[0]]
    assert file_hash(r["video"]) == r["video_sha256"]
    ims = frames(r["video"], [0, 16, 32], 168)
    assert len(ims) == 3
    return ims


def page(dest, rows, heading, synthetic=True):
    if dest.exists():
        return
    cols = 3 if synthetic else 2
    w = 530
    h = 181
    image = Image.new("RGB", (cols * w + 16, 94 + ((len(rows) + cols - 1) // cols) * h), PAPER)
    d = ImageDraw.Draw(image)
    d.rectangle((0, 0, image.width, 74), fill=NAVY)
    d.text((19, 8), heading, font=face(23), fill="white")
    d.text(
        (19, 42),
        "Frames 0, 16, 32    /    "
        + ("Known" if synthetic else "Prompted")
        + " direction    /    RANSAC and angular flow    /    signed degrees",
        font=face(16),
        fill=AQUA,
    )
    with ThreadPoolExecutor(max_workers=4) as pool:
        for i, (r, ims) in enumerate(zip(rows, pool.map(picture, rows))):
            x = 15 + (i % cols) * w
            y = 85 + (i // cols) * h
            d.rectangle((x, y, x + 508, y + 168), fill="white")
            for k, im in enumerate(ims):
                image.paste(im, (x + k * 170, y))
            if not r["available"]:
                d.text((x + 181, y + 28), "Source still only", font=face(18), fill=NAVY)
                d.text((x + 181, y + 55), "No visible source mask", font=face(15), fill=MUTED)
            left = f"{r['index']+1:02}   {r['object']}"
            right = f"{r['degrees_per_frame']:+}°/frame" if synthetic else f"s{r['seed']}"
            d.text((x + 9, y + 101), left, font=face(16), fill=NAVY)
            d.text((x + 497, y + 101), right, font=face(15), fill=MUTED, anchor="ra")
            title = SHORT[r["direction"]]
            if not r.get("scored", True):
                line = f"{title}    /    Unscored"
            else:
                line = title + "    /    " + "    ·    ".join(SHORT[r[k]] for k in J)
            d.text((x + 9, y + 123), line, font=face(15), fill="#006651")
            deg = "   ".join(
                "—" if r.get(k) is None else f"{r[k]:+.1f}°" for k in ("fit_deg", "omega_deg")
            )
            d.text((x + 497, y + 123), deg, font=face(14), fill=NAVY, anchor="ra")
            bottom = r["id"]
            if r.get("failures"):
                bottom += "    /    " + ", ".join(r["failures"])
            d.text((x + 9, y + 145), bottom, font=face(13), fill=MUTED)
    save(dest, image)


def grouped(root, rows, heading, synthetic=True):
    step = 30 if synthetic else 20
    for i in range(0, len(rows), step):
        page(
            root / f"{i+1:03}.jpg",
            rows[i : i + step],
            heading + f"    /    {i+1}–{min(len(rows),i+step)}",
            synthetic,
        )


def sources():
    items = read_jsonl(ROOT / SOURCE / "generations.jsonl")
    assert len(items) == 70
    for ab in "AB":
        rows = [g for g in items if g["prompt"]["set"] == ab]
        dest = ROOT / SOURCE / "sheets" / (ab + ".jpg")
        if dest.exists():
            continue
        img = Image.new("RGB", (1540, 1610), PAPER)
        d = ImageDraw.Draw(img)
        d.rectangle((0, 0, img.width, 70), fill=NAVY)
        d.text(
            (18, 17),
            f"R0b    /    Still sources    /    Set {ab}    /    Seed {rows[0]['seed']}    /    Frame 16",
            fill="white",
            font=face(24),
        )

        def one(g):
            assert file_hash(g["video"]) == g["video_sha256"]
            return frames(g["video"], [16], 292)[0]

        with ThreadPoolExecutor(max_workers=6) as pool:
            for i, (r, im) in enumerate(zip(rows, pool.map(one, rows))):
                x = 13 + i % 5 * 305
                y = 82 + i // 5 * 217
                img.paste(im, (x, y))
                d.rectangle((x, y + 168, x + 291, y + 204), fill="white")
                t = f"{i+1:02}   {r['prompt']['object']}"
                d.text(
                    (x + 7, y + 176),
                    t,
                    fill=NAVY,
                    font=face(15 if d.textlength(t, font=face(15)) < 274 else 13),
                )
        save(dest, img)


def synthetic(name):
    stages = {"A-dev": CAL, "A-eval": FILT, "B": VALID}
    stage = stages[name]
    pred = {r["id"]: r for r in read_jsonl(ROOT / stage / "predictions.jsonl")}
    if name != "B":
        assert len(pred) == (30 if stage == CAL else 75)
    rows = []
    for g in read_jsonl(ROOT / "R0b/synthetic/generations.jsonl"):
        j = g["job"]
        p = j["prompt"]
        if (p["set"] == "A" and name != "A-" + p["split"]) or (p["set"] == "B" and name != "B"):
            continue
        r = dict(p, **{k: g[k] for k in ("video", "video_sha256", "available", "source_video")})
        r.update(id=j["id"], seed=j["seed"], scored=j["id"] in pred)
        if r["scored"]:
            r.update(pred[j["id"]])
        rows.append(r)
    assert len(rows) == {"A-dev": 30, "A-eval": 75, "B": 105}[name]
    assert sum(x["scored"] for x in rows) == len(pred)
    grouped(ROOT / "R0b/synthetic/sheets" / name, rows, "R0b    /    " + name)


if __name__ == "__main__":
    for a in sys.argv[1:]:
        if a == "sources":
            sources()
        else:
            synthetic(a)


def gallery():
    """Link actual JPEG files so the panel index can also be read offline."""
    sections = [
        ("Still sources", "R0b/sources/sheets"),
        ("A dev calibration", "R0b/synthetic/sheets/A-dev"),
        ("A eval filter", "R0b/synthetic/sheets/A-eval"),
        ("B validation", "R0b/synthetic/sheets/B"),
        ("R1 baseline", "R1/sheets"),
    ]
    for i, pair in enumerate(definitions()[1], 1):
        sections.append((f"W{i:02} · {' / '.join(pair)}", f"R2/dev/sheets/W{i:02}"))
    sections.append(("R2 confirmation", "R2/sheets"))
    lines = [
        "# Round 6 · Contact sheets",
        "",
        DISC,
        "",
        "[Summary](REPORT.md) · [Synthetic validation](R0b/REPORT.md)",
        "",
        "Still sources show frame 16. The remaining sheets show frames 0, 16 and 32. Each card gives the known or instructed direction, the RANSAC label and the angular-flow label. Positive angles are clockwise in viewer coordinates. Lost means not tracked. Unretained B objects were never scored.",
        "",
        "In the synthetic sheets each row is a matched triplet. Baseline cards pair seeds left to right. Wording cards pair directions left to right. W01 and W04 share the same clockwise request.",
        "",
    ]
    found = []
    for heading, folder in sections:
        images = sorted((ROOT / folder).glob("*.jpg"))
        if not images:
            continue
        found.extend(images)
        lines += ["<details>", f"<summary>{heading} ({len(images)})</summary>", ""]
        for n, p in enumerate(images, 1):
            lines += [f"![{heading} · Sheet {n}]({p.relative_to(ROOT)})", ""]
        lines += ["</details>", ""]
    assert sorted(found) == sorted(ROOT.rglob("*.jpg"))
    write_once(ROOT / "CONTACTS.md", "\n".join(lines))
