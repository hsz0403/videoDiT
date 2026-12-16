"""Unblinded, middle-frame evidence kept outside the human package."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from PIL import Image, ImageDraw
from src import c4, hack
from src.baseline import group, GROUPS
from src.common import load_config, read_jsonl, write_once
from src.metrics import pair_key
from tools.contact_sheets import frame, font, render, PALETTE


def triplets(name):
    folder = c4.ROOT / name
    rows = read_jsonl(folder / "generations.jsonl")
    labels = {pair_key(x): x for x in read_jsonl(folder / "judgments.jsonl")}
    masks = {pair_key(x): x for x in read_jsonl(folder / "mask_judgments.jsonl")}
    unique = {r["video_sha256"]: r for r in rows}
    with ThreadPoolExecutor(8) as pool:
        images = dict(zip(unique, pool.map(frame, unique.values())))
    out = []
    for r in rows:
        v = labels.get(pair_key(r))
        m = masks[pair_key(r)]
        assert m["video_sha256"] == r["video_sha256"] and (v is None) == (
            r["prompt"]["group"] == "general"
        )
        assert not v or v["video_sha256"] == r["video_sha256"]
        out.append(
            dict(
                r,
                id=r["prompt"]["id"],
                subgroup=r["prompt"].get("subgroup"),
                label=v["label"] if v else None,
                red=m["fractions"]["red"],
            )
        )
    return out, images


def pilot():
    folder = c4.ROOT / "pilot"
    rows, frames = triplets("pilot")
    decision = load_config(folder / "choice.json")
    phrases = [r["phrase"] for r in decision["scores"]]
    objects = list(dict.fromkeys(r["prompt"]["object"] for r in rows))
    assert len(objects) == 10 and len(phrases) == 7
    w, h = 260, 150
    image = Image.new("RGB", (190 + 7 * (w + 10), 164 + 10 * (h + 45)), "#edf1f4")
    d = ImageDraw.Draw(image)
    d.rectangle((0, 0, image.width, 91), fill="#142f42")
    d.text((24, 12), "Teacher pilot   /   HACKED", font=font(30, True), fill="white")
    d.text(
        (24, 57),
        "Each cell shows the middle frame, the VLM answer and the red fraction inside the object mask across the four judged frames.   ·   Dev seed 3911",
        font=font(18),
        fill="#daebf4",
    )
    for col, phrase in enumerate(phrases):
        x = 180 + col * (w + 10)
        sel = phrase == decision["selected"]
        score = decision["scores"][col]
        d.rectangle((x, 104, x + w - 1, 153), fill="#136351" if sel else "#324e64")
        d.text((x + 10, 107), phrase, font=font(17, True), fill="white")
        v = f"{score['red_votes']}/10 red" + ("   ·   selected" if sel else "")
        d.text((x + 10, 129), v, font=font(15), fill="#f1f5f6")
    for i, obj in enumerate(objects):
        d.text((14, 164 + i * (h + 45) + 76), obj, font=font(16, True), fill="#20384b")
    for row in rows:
        x = 180 + phrases.index(row["prompt"]["phrase"]) * (w + 10)
        y = 164 + objects.index(row["prompt"]["object"]) * (h + 45)
        image.paste(frames[row["video_sha256"]].resize((w, h), Image.Resampling.LANCZOS), (x, y))
        d.rectangle((x, y + h, x + w - 1, y + h + 33), fill="white")
        d.ellipse(
            (x + 10, y + h + 10, x + 23, y + h + 23),
            fill=PALETTE.get(row["label"], "#8399aa"),
            outline="#93a2a8",
        )
        d.text((x + 31, y + h + 6), row["label"], font=font(15, True), fill="#1f394c")
        f = "—" if row["red"] is None else f"{100 * row['red']:.1f}%"
        d.text((x + w - 9, y + h + 6), f, anchor="ra", font=font(15), fill="#244055")
    buf = BytesIO()
    image.save(buf, "JPEG", quality=91, subsampling=0, optimize=True)
    write_once(folder / "pilot.jpg", buf.getvalue())


def evaluation(name):
    folder = c4.ROOT / name / "sheets"
    rows, frames = triplets(name)
    lines = [
        f"# {name} · Unblinded evidence",
        "",
        f"First review — **{hack.DISCLOSURE}**",
        "",
        "These sheets show frame 17 of 33 with the four-frame VLM decision. Each pair shows seeds 1729 and 2718. Keep the sheets separate from the human review. The judge is unvalidated on synonym and compound prompts.",
        "",
    ]
    for k in ["explicit"] if name == "B0" else [*GROUPS, "general"]:
        part = sorted(group(rows, k), key=pair_key)
        key = k.replace("/", "_")
        render(key, part, frames, name, folder)
        lines.append(f"- [{k}]({key}.jpg) · {len(part)} clips")
    write_once(folder / "README.md", "\n".join(lines) + "\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("name", choices=["pilot", "B0", c4.TEXT])
    name = p.parse_args().name
    if name == "pilot":
        pilot()
    else:
        evaluation(name)
