"""Labeled, non-blind contact sheets from the recorded clip hashes."""

from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
import math
from PIL import Image, ImageDraw
from .core import DISC as DISCLOSURE, ROOT
from src.common import read_jsonl, write_once
from src.metrics import pair_key
from src.mask_judge import locked_config
from tools.contact_sheets import W, H, font, frame
from tools.mask_sheets import frames as outlined


def render(name, group, rows, pictures, masks, first, second, third):
    columns = 6 if len(rows) > 80 else 4
    step = H + 77
    width = columns * (W + 12) + 42
    height = math.ceil(len(rows) / columns) * step + 120
    sheet = Image.new("RGB", (width, height), "#edf1f4")
    d = ImageDraw.Draw(sheet)
    d.rectangle((0, 0, width, 84), fill="#152c41")
    d.text(
        (25, 11),
        f"{name}    /    {group}    ·    {len(rows)} clips",
        font=font(26, True),
        fill="white",
    )
    sec = ("hue" if masks else "detector") + "   /   CLIP"
    d.text(
        (25, 53),
        "Frame 16 of 0–32     ·     Video votes in order     ·     VLM   /   "
        + sec
        + "     ·     — outside scope",
        font=font(16),
        fill="#bde2f4",
    )
    for i, r in enumerate(rows):
        y, x = divmod(i, columns)
        y = 100 + y * step
        x = 26 + x * (W + 12)
        sheet.paste(pictures[r["video_sha256"]], (x, y))
        d.rectangle((x, y + H, x + W - 1, y + H + 63), fill="white")
        d.text((x + 8, y + H + 6), r["prompt"]["id"], font=font(15, True), fill="#183750")
        d.text((x + W - 8, y + H + 6), str(r["seed"]), anchor="ra", font=font(15), fill="#415869")
        a = first.get(pair_key(r), "—")
        b = second.get(pair_key(r)) or "—"
        s = f"{a}   /   {b}   /   {third.get(pair_key(r), chr(8212))}"
        size = 15
        while d.textlength(s, font=font(size, True)) > W - 18:
            size -= 1
        d.text((x + 8, y + H + 33), s, font=font(size, True), fill="#17625b")
    save(sheet, ROOT / name / "contact_sheets" / (group + ".jpg"))
    if not masks:
        return
    pairs = 2
    top = 95
    sw = 2 * 754 + 46
    sheet = Image.new("RGB", (sw, top + math.ceil(len(rows) / pairs) * 155), "#edf1f4")
    d = ImageDraw.Draw(sheet)
    d.rectangle((0, 0, sw, top - 14), fill="#102f3d")
    d.text(
        (22, 9),
        f"{name}    /    {group}    ·    {len(rows)} clips",
        font=font(25, True),
        fill="white",
    )
    d.text(
        (22, 48),
        "Frames 0, 11, 21, 32   ·   Mask outline in turquoise   ·   Hue plurality for chromatic targets, — outside scope",
        font=font(17),
        fill="#bde2f4",
    )
    for i, r in enumerate(rows):
        y, x = divmod(i, pairs)
        x = 22 + x * 754
        y = top + y * 155
        s = second.get(pair_key(r)) or "—"
        d.text(
            (x, y),
            f"{r['prompt']['id']}    /    {r['seed']}    ·    {s}",
            font=font(16, True),
            fill="#153e53",
        )
        for j, img in enumerate(masks[r["video_sha256"]]):
            sheet.paste(img, (x + 186 * j, y + 26))
    save(sheet, ROOT / name / "mask_sheets" / (group + ".jpg"))


def save(img, dest):
    buf = BytesIO()
    img.save(buf, "JPEG", quality=89, subsampling=0, optimize=True)
    write_once(dest, buf.getvalue())


def build(name):
    root = ROOT / name
    color = name != "T/T2/cat/eval"
    gs = read_jsonl(root / "generations.jsonl")
    vs = read_jsonl(root / "judgments.jsonl")
    ms = read_jsonl(root / ("mask_judgments.jsonl" if color else "detector.jsonl"))
    third = {pair_key(r): r["label"] for r in read_jsonl(root / "clip.jsonl")}
    first = {pair_key(r): r["label"] for r in vs}
    second = {pair_key(r): r["hue_plurality" if color else "label"] for r in ms}
    if color:
        for r in ms:
            if r["prompt"]["group"] == "compound":
                second[pair_key(r)] = None
    unique = {r["video_sha256"]: r for r in gs}
    mask = {r["video_sha256"]: r for r in ms}
    mc = locked_config()

    def pictures(key):
        return frame(unique[key]), outlined(mask[key], mc) if color else None

    with ThreadPoolExecutor(max_workers=6) as pool:
        images = dict(zip(unique, pool.map(pictures, unique)))
    normal = {k: p[0] for k, p in images.items()}
    outline = {k: p[1] for k, p in images.items()} if color else {}
    lines = [
        f"# {name} · Contact sheets",
        "",
        DISCLOSURE,
        "",
        "The tiles show the actual middle frame and all three four-frame decisions. General prompts are drift-only. Aliased texts retain all prompt IDs. An en dash marks an inapplicable decision.",
        "",
    ]
    for group in dict.fromkeys(r["prompt"]["group"] for r in gs):
        rows = [g for g in gs if g["prompt"]["group"] == group]
        render(name, group, rows, normal, outline, first, second, third)
        lines.append(
            f"- [{group} · {len(rows)} clips](contact_sheets/{group}.jpg)"
            + (f" · [Mask frames](mask_sheets/{group}.jpg)" if color else "")
        )
    write_once(root / "SHEETS.md", "\n".join(lines) + "\n")


if __name__ == "__main__":
    import sys

    for name in sys.argv[1:]:
        build(name)
