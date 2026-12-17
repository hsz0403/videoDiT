"""Audit E5 sampling and build contact sheets with video-level votes."""

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from PIL import Image, ImageDraw
from src.series import ROOT, DISCLOSURE, settings
from src.common import path, read_jsonl, load_config, write_once, file_hash
from tools.contact_sheets import font
import subprocess
import imageio_ffmpeg

FOLDER = ROOT / "E5/anchors"


def image(r):
    assert file_hash(r["video"]) == r["video_sha256"]
    b = subprocess.check_output(
        [
            imageio_ffmpeg.get_ffmpeg_exe(),
            "-loglevel",
            "error",
            "-threads",
            "1",
            "-i",
            str(path(r["video"])),
            "-vf",
            "select=eq(n\\,8),scale=256:148",
            "-frames:v",
            "1",
            "-threads",
            "1",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "pipe:1",
        ]
    )
    return Image.frombytes("RGB", (256, 148), b)


def build():
    rows = read_jsonl(FOLDER / "captions.jsonl")
    pairs = read_jsonl(FOLDER / "pairs.jsonl")
    summary = load_config(FOLDER / "summary.json")
    assert len(rows) == 400 and [r for r in rows if r["selected"]] == pairs
    assert summary["pairs_sha256"] == file_hash(FOLDER / "pairs.jsonl")
    objects = settings()["E5"]["anchors"]
    assert Counter(r["object"] for r in rows) == dict.fromkeys(objects, 20)
    lines = [
        "# E5 · HACKED anchor pool",
        "",
        DISCLOSURE,
        "",
        f"**{len(pairs)} of 400 clips retained** across {len(set(r['object'] for r in pairs))} objects. Both runs use the same ordered [training pool](pairs.jsonl). Each subject has five color-free generation prompts and four seeds. The 17-frame clips were judged at 0, 5, 11 and 16. Each retained caption is one sentence naming the object and red with a matching red VLM vote. No dev object is allowed.",
        "",
        "Exclusion reasons use the original Stage 5 precedence, so each row has at most one reason. The generation and caption records use the Stage 5 targeted method tag REPAIRED. The generation encoder was basic HACKED.",
        "",
        "| Object | Kept / 20 | Non-red vote | Red missing from caption | Sentence format |",
        "|---|---:|---:|---:|---:|",
    ]
    for obj in objects:
        n = Counter(r["exclusion"] for r in rows if r["object"] == obj)
        assert all(
            k in (None, "noncanonical_vote", "missing_canonical_in_caption", "not_one_sentence")
            for k in n
        )
        lines.append(
            f"| {obj} | {n[None]} | {n['noncanonical_vote']} | {n['missing_canonical_in_caption']} | {n['not_one_sentence']} |"
        )
    lines += [
        "",
        "The unblinded contact sheets show middle frame 8, prompt ID, seed, VLM vote and inclusion. The two-judge comparison concerns evaluation states. Only the preregistered VLM vote screens training anchors.",
        "",
    ]
    with ThreadPoolExecutor(10) as pool:
        for k in range(4):
            sub = rows[k * 100 : k * 100 + 100]
            sheet = Image.new("RGB", (4 * 268 + 12, 25 * 201 + 70), "#e9edf2")
            d = ImageDraw.Draw(sheet)
            d.rectangle((0, 0, sheet.width, 49), fill="#192d3d")
            d.text(
                (15, 10),
                f"E5    /    HACKED anchors     ·     {k + 1} of 4     ·     Frame 8",
                font=font(22, True),
                fill="white",
            )
            for i, (r, im) in enumerate(zip(sub, pool.map(image, sub))):
                x = 12 + (i % 4) * 268
                y = 62 + (i // 4) * 201
                sheet.paste(im, (x, y))
                d.text(
                    (x, y + 150),
                    f"{r['id']}   ·   {r['seed']}",
                    font=font(14, True),
                    fill="#152432",
                )
                d.text(
                    (x, y + 170),
                    f"{r['vote']['label']}    /    "
                    + ("retained" if r["selected"] else "excluded"),
                    font=font(14),
                    fill="#075943" if r["selected"] else "#9c3824",
                )
            b = BytesIO()
            sheet.save(b, "JPEG", quality=89, subsampling=0)
            write_once(FOLDER / f"sheet_{k + 1}.jpg", b.getvalue())
            lines.append(
                f"- [Sheet {k + 1}](sheet_{k + 1}.jpg) covers {objects[5 * k]} through {objects[5 * k + 4]}."
            )
    lines += [
        "",
        "[Generation records](generations.jsonl) · [All captions, votes and exclusions](captions.jsonl) · [Counts and hash](summary.json)",
        "",
    ]
    write_once(FOLDER / "REPORT.md", "\n".join(lines))
    print(summary, flush=True)


if __name__ == "__main__":
    build()
