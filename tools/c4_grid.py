"""Fixed-order C4 comparison. Six explicit prompts, no outcome-based selection."""

from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from PIL import Image, ImageDraw
from src import c4
from src.baseline import group
from src.c4_eval import STATES, original_rows
from src.common import write_once
from src.metrics import pair_key
from tools.contact_sheets import PALETTE, frame, font


def render():
    keys = [(f"R1-explicit-{i:03d}", 1729) for i in range(6)]
    data = []
    for state in STATES:
        gs = {pair_key(r): r for r in group(original_rows(state), "explicit")}
        js = {pair_key(r): r for r in group(original_rows(state, "judgments.jsonl"), "explicit")}
        for key in keys:
            assert gs[key]["video_sha256"] == js[key]["video_sha256"]
            data.append(dict(gs[key], label=js[key]["label"]))
    with ThreadPoolExecutor(6) as pool:
        frames = list(pool.map(frame, data))
    im = Image.new("RGB", (1500, 1548), "#edf2f5")
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 1500, 100), fill="#152e42")
    d.text(
        (26, 15),
        "R1    /    The same six prompts across four conditions",
        font=font(29, True),
        fill="white",
    )
    d.text(
        (26, 59),
        "Dataset order   ·   Seed 1729   ·   Middle frame of 33   ·   Labels use all four VLM frames   ·   B0 substitutes the teacher phrase",
        font=font(18),
        fill="#d6e9f7",
    )
    for col, s in enumerate(STATES):
        x = 182 + col * 326
        d.text(
            (x, 115), s, font=font(19, True), fill="#155d60" if s == "REPAIRED_TEXT" else "#1d3346"
        )
        d.text(
            (x + 308, 116),
            c4.teacher() if s == "B0" else "red",
            font=font(16),
            anchor="ra",
            fill="#426077",
        )
        for i, key in enumerate(keys):
            y = 157 + 231 * i
            idx = col * 6 + i
            r = data[idx]
            if col == 0:
                d.text((19, y + 72), r["prompt"]["object"], font=font(17, True), fill="#263c4e")
                d.text((19, y + 102), key[0], font=font(14), fill="#536572")
            im.paste(frames[idx], (x, y))
            d.rectangle((x, y + 180, x + 311, y + 217), fill="white")
            d.ellipse(
                (x + 12, y + 190, x + 28, y + 206),
                fill=PALETTE.get(r["label"], "#91a1ad"),
                outline="#8da0ad",
            )
            d.text((x + 39, y + 187), r["label"], font=font(17, True), fill="#203544")
    out = BytesIO()
    im.save(out, "JPEG", quality=93, subsampling=0, optimize=True)
    write_once(c4.ROOT / "comparison.jpg", out.getvalue())


if __name__ == "__main__":
    render()
