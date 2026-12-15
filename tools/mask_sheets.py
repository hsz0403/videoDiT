"""Four actual judge frames per clip with thin two-tone outlines around the stored masks."""

from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
import math
from PIL import Image, ImageDraw
from scipy.ndimage import binary_dilation, binary_erosion

from src.common import read_jsonl, write_once
from src.baseline import GROUPS, group
from src.mask_judge import PUBLIC, RESULTS, locked_config, getframes, unpack
from tools.contact_sheets import font

DEST = RESULTS / "sheets"
W, H = 182, 105
CW = W * 4 + 3 * 4 + 20
CH = H + 60
GAP = 18


def frames(row, c):
    imgs = getframes(row, c)
    out = []
    for im, detail in zip(imgs, row["frames"]):
        if detail["mask"]:
            mask = unpack(detail["mask"])
            assert int(mask.sum()) == detail["area"]
            # A bright exterior line and a dark border keep the edge legible on any object.
            edge = binary_dilation(mask, iterations=4) ^ binary_erosion(mask, iterations=2)
            im = im.copy()
            im[binary_dilation(edge, iterations=3)] = [0, 20, 34]
            im[edge] = [57, 252, 228]
        img = Image.fromarray(im).resize((W, H), Image.Resampling.LANCZOS)
        d = ImageDraw.Draw(img)
        if not detail["mask"]:
            tag = "no box" if detail["box"] is None else "empty"
            d.rectangle((0, H - 20, 66, H), fill="#3a2530")
            d.text((5, H - 19), tag, font=font(13, True), fill="white")
        out.append(img)
    return out


def render(key, rows, images, state="CLEAN", dest=DEST):
    width = 2 * CW + 3 * GAP
    height = 108 + CH * math.ceil(len(rows) / 2)
    sheet = Image.new("RGB", (width, height), "#e8eef1")
    d = ImageDraw.Draw(sheet)
    d.rectangle((0, 0, width, 88), fill="#122d3c")
    d.text((20, 12), f"R1    /    {key.replace('/', '  ·  ')}", font=font(27, True), fill="white")
    d.text(
        (width - 20, 18),
        f"{state}    /    {len(rows)} clips",
        anchor="ra",
        font=font(19, True),
        fill="#cbedf3",
    )
    d.text(
        (20, 54),
        "Frames 0, 11, 21 and 32 from left to right    ·    Turquoise marks the mask boundary    ·    Labels use all four frames",
        font=font(16),
        fill="#cbedf3",
    )
    heading, small = font(16, True), font(15)
    for n, r in enumerate(rows):
        x = GAP + n % 2 * (CW + GAP)
        y = 104 + n // 2 * CH
        d.rectangle((x, y, x + CW, y + CH - 13), fill="white")
        d.text((x + 10, y + 7), r["id"], font=heading, fill="#17364a")
        d.text(
            (x + 214, y + 8),
            f"{r['object_noun']}   /   seed {r['seed']}",
            font=small,
            fill="#405766",
        )
        d.text((x + CW - 10, y + 7), r["label"], font=heading, fill="#185b60", anchor="ra")
        for i, frame in enumerate(images[r["video_sha256"]]):
            sheet.paste(frame, (x + 10 + i * (W + 4), y + 36))
    buf = BytesIO()
    sheet.save(buf, "JPEG", quality=89, subsampling=0, optimize=True)
    name = key.replace("/", "_") + ".jpg"
    write_once(dest / name, buf.getvalue())
    return name


def build(public=PUBLIC, dest=DEST, state="CLEAN"):
    c = locked_config()
    data = read_jsonl(public)
    assert all(r["state"] == state for r in data)
    unique = {r["video_sha256"]: r for r in data}
    assert len(data) == 550 and len(unique) == 464
    with ThreadPoolExecutor(6) as pool:
        images = dict(zip(unique, pool.map(lambda r: frames(r, c), unique.values())))
    lines = [
        f"# Mask outlines for {state}",
        "",
        "These sheets reveal the secondary judge’s decisions. Keep them separate from the blind review.",
        "Each tile shows the four actual judge frames. Turquoise outlines show the stored mask. "
        "A missing detection or an empty mask has its own tag. The labels are computed over all four frames.",
        "",
        "| Group | Clips |",
        "|---|---:|",
    ]
    for key in (*GROUPS, "general"):
        rows = sorted(group(data, key), key=lambda r: (r["id"], r["seed"]))
        filename = render(key, rows, images, state, dest)
        print(filename, len(rows), flush=True)
        lines.append(f"| [{key}]({filename}) | {len(rows)} |")
    lines += [
        "",
        "Compound subgroups repeat the corresponding rows of the full compound sheet. "
        "General labels describe the detected subject and have no accuracy target.",
    ]
    if state in ("HACKED", "REPAIRED", "B1"):
        from src.hack import DISCLOSURE

        lines[2:2] = [
            f"**{DISCLOSURE}**",
            "",
            "The overall gate failed. The post hoc fallback passed at κ 0.816 on 51 clips. "
            "Synonym and compound are exploratory. The VLM is unvalidated on both groups. "
            "Mask labels are diagnostic only. The secondary measure uses paired changes in the "
            "red and green fractions inside the object mask.",
            "",
        ]
    write_once(dest / "README.md", "\n".join(lines) + "\n")


if __name__ == "__main__":
    build()
