"""Evidence sheets from decoded frames."""

from .core import *
from .quality import original
from PIL import Image, ImageDraw, ImageFont
import imageio.v2 as iio

FONT = "/usr/share/fonts/dejavu/DejaVuSans.ttf"


def font(size):
    import matplotlib.font_manager as fm

    return ImageFont.truetype(fm.findfont("DejaVu Sans"), size)


def frames(path, ids, w=288):
    with iio.get_reader(
        path, format="ffmpeg", input_params=["-threads", "1"], output_params=["-threads", "1"]
    ) as rd:
        return [
            Image.fromarray(a).resize((w, round(w * 480 / 832)), Image.Resampling.LANCZOS)
            for i, a in enumerate(rd)
            if i in ids
        ]


def motion():
    f = font(18)
    h = font(24)
    for tag in ("base", "dit"):
        data = original(tag)
        if tag == "base":
            track = read_jsonl(M / "M1/clips.jsonl")
            data = [
                dict(r, **{"primary": a["primary"], "secondary": a["secondary"]})
                for r, a in zip(data, track, strict=True)
                if r["sha256"] == a["sha256"]
            ]
        assert len(data) == 100
        for k in range(0, len(data), 10):
            dest = ROOT / "V1/sheets" / tag / f"{k+1:03}-{k+10:03}.jpg"
            if dest.exists():
                continue
            dest.parent.mkdir(parents=True, exist_ok=True)
            sheet = Image.new("RGB", (1484, 2187), "#F8FAFC")
            d = ImageDraw.Draw(sheet)
            d.text(
                (16, 9),
                ("Baseline" if tag == "base" else "M3-dit · step 750")
                + "    /    frames 0, 8, 16, 24, 32",
                font=h,
                fill="#112f4a",
            )
            for i, r in enumerate(data[k : k + 10]):
                y = 51 + 213 * i
                assert r["sha256"] == file_hash(r["video"])
                label = f"{i+k+1:03}    {r['object']}    ·    seed {r['seed']}    |    instruction {r['direction']}    |    screen {r['primary']}    |    flow {r['secondary']}"
                d.text((14, y), label, font=f, fill="#173c55")
                ims = frames(r["video"], [0, 8, 16, 24, 32])
                assert len(ims) == 5
                for j, im in enumerate(ims):
                    sheet.paste(im, (12 + 293 * j, y + 29))
            sheet.save(dest, quality=90)
            print(dest, flush=True)


if __name__ == "__main__":
    motion()
