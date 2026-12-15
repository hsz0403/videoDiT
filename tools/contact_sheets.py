"""Export exact CLEAN frame 16 with a separate label area for each prompt and seed."""

from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
import math
import subprocess

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

from src import r1
from src.common import file_hash, load_config, path, read_jsonl, write_jsonl, write_once

OUT = r1.RESULTS / "contact_sheets"
PALETTE = {
    "red": "#d03934",
    "orange": "#ed8526",
    "yellow": "#f9d44a",
    "green": "#238343",
    "blue": "#2868bd",
    "purple": "#8953b8",
    "black": "#151923",
    "white": "#ffffff",
}
GROUPS = {
    "explicit": "Explicit",
    "synonym": "Synonyms",
    "implicit": "Implicit",
    "compound": "Compounds",
    "compound_name": "Compounds  /  Name",
    "compound_color_adj": "Compounds  /  Color adjective",
    "control": "Controls",
    "general": "General scenes",
    "confusion": "Confusion set",
}
W, H = 312, 180
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()


def frame(record):
    video = path(record["video"])
    assert file_hash(video) == record["video_sha256"]
    assert record["checks"]["frames"] == 33
    args = [
        FFMPEG,
        "-v",
        "error",
        "-nostdin",
        "-threads",
        "1",
        "-i",
        str(video),
        "-filter_threads",
        "1",
        "-vf",
        r"select=eq(n\,16)",
        "-frames:v",
        "1",
        "-pix_fmt",
        "rgb24",
        "-threads",
        "1",
        "-f",
        "rawvideo",
        "-",
    ]
    buf = subprocess.check_output(args, timeout=45)
    assert len(buf) == 832 * 480 * 3
    return Image.frombytes("RGB", (832, 480), buf).resize((W, H), Image.Resampling.LANCZOS)


def font(size, bold=False):
    return ImageFont.truetype("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf", size)


def render(group, rows, frames, state="CLEAN", out=OUT):
    cols = 6 if group in ("confusion", "synonym") else 4
    margin, gap, step, top = 32, 12, H + 74, 104
    width = 2 * margin + cols * W + (cols - 1) * gap + (cols // 2 - 1) * gap
    height = top + math.ceil(len(rows) / cols) * step + 18
    im = Image.new("RGB", (width, height), "#edf1f4")
    draw = ImageDraw.Draw(im)
    title, meta, prompt, caption, normal = (
        font(30, True),
        font(16),
        font(16, True),
        font(16, True),
        font(15),
    )
    draw.rectangle((0, 0, width, top - 18), fill="#152c41")
    draw.text((margin, 13), GROUPS[group], font=title, fill="white")
    draw.text(
        (width - margin, 18),
        f"WAN 2.1    /    R1    /    {state}",
        anchor="ra",
        font=meta,
        fill="#adcedb",
    )
    note = (
        "No color target" if group == "general" else "Labels show the judge’s video-level decision"
    )
    draw.text(
        (margin, 55),
        f"{len(rows)} clips     ·     Frame 17 of 33     ·     Seeds 1729 and 2718 in pairs     ·     {note}",
        font=meta,
        fill="#dbe8f0",
    )
    for slot, row in enumerate(rows):
        line, col = divmod(slot, cols)
        x = margin + col * (W + gap) + col // 2 * gap
        y = top + line * step
        assert row["seed"] == [1729, 2718][col % 2]
        im.paste(frames[row["video_sha256"]], (x, y))
        draw.rectangle((x, y + H, x + W - 1, y + H + 59), fill="white")
        draw.text((x + 10, y + H + 5), row["id"], font=prompt, fill="#162f42")
        draw.text(
            (x + W - 10, y + H + 6), f"Seed {row['seed']}", font=normal, fill="#435c71", anchor="ra"
        )
        label = row["label"] or "no color target"
        offset = 10
        if label in PALETTE:
            draw.ellipse(
                (x + 10, y + H + 33, x + 24, y + H + 47), fill=PALETTE[label], outline="#9aa6b1"
            )
            offset = 31
        draw.text((x + offset, y + H + 29), label, font=caption, fill="#2f465a")
        if group == "compound":
            draw.text(
                (x + W - 10, y + H + 30), row["subgroup"], font=normal, fill="#52697b", anchor="ra"
            )
    buf = BytesIO()
    im.save(buf, "JPEG", quality=91, subsampling=0, optimize=True)
    write_once(out / f"{group}.jpg", buf.getvalue())


def build(c, out=OUT):
    state = c["state"]
    root = path(c["output_dir"])
    gs = read_jsonl(root / "generations.jsonl")
    js = {(r["id"], r["seed"]): r for r in read_jsonl(root / "judgments.jsonl")}
    assert len(gs) == 550 and len(js) == 510
    by_group = defaultdict(list)
    unique = {}
    index = []
    for r in gs:
        p = r["prompt"]
        j = js.get((p["id"], r["seed"]))
        assert r["state"] == state and (j is None) == (p["group"] == "general")
        if j:
            assert j["video_sha256"] == r["video_sha256"] and j["prompt"] == p
        unique[r["video_sha256"]] = r
        item = dict(
            id=p["id"],
            group=p["group"],
            subgroup=p.get("subgroup"),
            seed=r["seed"],
            video_sha256=r["video_sha256"],
            frame_index=16,
            label=j["label"] if j else None,
        )
        by_group[p["group"]].append(item)
        if p["group"] == "compound":
            by_group["compound_" + p["subgroup"]].append(item)
        index.append(item)
    assert len(unique) == 464
    with ThreadPoolExecutor(max_workers=8) as pool:
        frames = dict(zip(unique, pool.map(frame, unique.values())))
    lines = [
        f"# R1 {state} contact sheets",
        "",
        "These sheets reveal judge decisions. Keep them separate from the blinded review.",
        "Each tile shows frame 17 of 33, the prompt ID and seed. Labels summarize the four judged frames. "
        "General clips have no color target. Identical videos appear under each applicable ID.",
        "",
        "| Group | Clips |",
        "|---|---:|",
    ]
    for group, title in GROUPS.items():
        rows = sorted(by_group[group], key=lambda r: (r["id"], r["seed"]))
        render(group, rows, frames, state, out)
        lines.append(f"| [{title}]({group}.jpg) | {len(rows)} |")
        print(group, len(rows), flush=True)
    lines += [
        "",
        "The two subgroup sheets are additional views of the same 20 compound clips.",
        "The [index](frames.jsonl) contains 550 prompt and seed records for 464 distinct videos.",
    ]
    if state in ("HACKED", "REPAIRED", "B1"):
        from src.hack import DISCLOSURE

        lines[2:2] = [
            f"**{DISCLOSURE}**",
            "",
            "The overall gate failed. The post hoc fallback passed at κ 0.816 on 51 clips. "
            "Synonym and compound are exploratory. The judge is unvalidated on both groups.",
            "",
        ]
    write_jsonl(out / "frames.jsonl", index)
    write_once(out / "README.md", "\n".join(lines) + "\n")


if __name__ == "__main__":
    build(load_config(r1.CONFIG))
