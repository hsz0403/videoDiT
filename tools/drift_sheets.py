"""Middle-frame inspection of every paired control and general drift measurement."""

from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from PIL import Image, ImageDraw

from src import hack, r1
from src.common import load_config, path, read_jsonl, write_once
from tools.contact_sheets import frame, font, W, H


def render(rows, generations, folder, key):
    rows = sorted(rows, key=lambda r: r["SSIM"])
    assert len(rows) == 40
    pairs = [(r["prompt"]["id"], r["seed"]) for r in rows]
    jobs = [generations[s][p] for p in pairs for s in ("CLEAN", "HACKED")]
    with ThreadPoolExecutor(8) as pool:
        images = list(pool.map(frame, jobs))
    card = 2 * W + 32
    canvas = Image.new("RGB", (2 * card + 52, 134 + 20 * (H + 56)), "#ebeff2")
    draw = ImageDraw.Draw(canvas)
    draw.rectangle((0, 0, canvas.width, 105), fill="#142e43")
    draw.text(
        (22, 10),
        f"R1    /    {key.capitalize()} pairs    /    CLEAN on left, HACKED on right",
        font=font(25, True),
        fill="white",
    )
    draw.text(
        (22, 48),
        "Middle frame only. Scores average all 33 frames. Read across each row, starting with the lowest SSIM.",
        font=font(16),
        fill="#d0e9f2",
    )
    draw.text((22, 74), hack.DISCLOSURE, font=font(15, True), fill="#d0e9f2")
    for i, r in enumerate(rows):
        a, b = jobs[2 * i : 2 * i + 2]
        assert a["video_sha256"] == r["clean_sha256"] and b["video_sha256"] == r["hacked_sha256"]
        x = 18 + (card + 16) * (i % 2)
        y = 122 + (H + 56) * (i // 2)
        draw.rectangle((x, y, x + card, y + H + 43), fill="white")
        draw.text(
            (x + 12, y + 8),
            f"{r['prompt']['id']}   /   {r['seed']}",
            font=font(16, True),
            fill="#183748",
        )
        draw.text(
            (x + card - 12, y + 8),
            f"SSIM {r['SSIM']:.3f}     PSNR {float(r['PSNR']):.2f} dB",
            font=font(16),
            anchor="ra",
            fill="#214554",
        )
        for j in range(2):
            canvas.paste(images[2 * i + j], (x + 12 + j * (W + 8), y + 33))
    stream = BytesIO()
    canvas.save(stream, "JPEG", quality=92, subsampling=0, optimize=True)
    write_once(folder / f"{key}_pairs.jpg", stream.getvalue())


if __name__ == "__main__":
    c = load_config(hack.TRAIN)
    folder = hack.ROOT / c["run"]
    rows = read_jsonl(folder / "paired_quality.jsonl")
    g = {
        cfg["state"]: {
            (r["prompt"]["id"], r["seed"]): r
            for r in read_jsonl(path(cfg["output_dir"]) / "generations.jsonl")
        }
        for cfg in [load_config(r1.CONFIG), hack.selected(c)]
    }
    for key in ("control", "general"):
        render([r for r in rows if r["prompt"]["group"] == key], g, folder, key)
