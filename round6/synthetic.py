"""Generate one fixed-rate triplet per still source, independently of scoring."""

import hashlib, random
import cv2, torch
import numpy as np
from src.grounded_masks import GroundedMasks
from src.generate import validate_video
from round5.synthetic import synthesize
from .core import *
from .tracking import trace_clip

SYN = "R0b/synthetic"


def design():
    cfg, src = get(SOURCE)
    assert len(src) == 70
    rng = random.Random(SEED)
    seen = set()
    for r in sorted(src, key=lambda r: (r["seed"], r["prompt"]["index"])):
        p = r["prompt"]
        a = (p["index"], r["seed"])
        assert a not in seen and p["set"] == ("A" if a[1] == 41 else "B")
        seen.add(a)
        yield r, rng.randint(1, 5)


def triplet(row, speed, info):
    q = row["prompt"]
    for lab, slug, step in zip((*DIRS, STATIC), ("cw", "ccw", "still"), (speed, -speed, 0)):
        p = dict(
            id=f"{q['set']}-{q['index']+1:02}-{slug}",
            index=q["index"],
            set=q["set"],
            split=q["split"],
            source=row["id"],
            description=q["description"],
            object=row["object"],
            group="synthetic",
            direction=lab,
            reference_frame=info["reference_frame"],
            source_sha256=info["source_sha256"],
            mask_sha256=info["mask_sha256"],
            pixels=info["pixels"],
            degrees_per_frame=step,
            angle=step * 32,
            text="Synthetic " + row["id"],
        )
        yield job(p, row["seed"])


def info_path(r):
    return fpath(SYN, r, "source_masks")


@torch.inference_mode()
def generate():
    from diffusers.utils import export_to_video

    cv2.setNumThreads(1)
    assert cv2.__version__ == "4.11.0"
    model = GroundedMasks(BASE["tracking"], video=True)
    i, n = shard()
    plans = list(design())
    for r, speed in plans[i::n] + plans[::-1]:
        dest = info_path(r)
        if dest.exists():
            continue
        try:
            with exclusive_lock(str(dest) + ".lock"):
                if dest.exists():
                    continue
                g = read(fpath(SOURCE, r, "videos"))
                assert g["job"] == r and file_hash(g["video"]) == g["video_sha256"]
                images, masks, t = trace_clip(model, g["video"], r["object"])
                visible = [x["frame"] for x in t["track"] if x["visible"]]
                idx = min(visible, key=lambda k: (abs(k - 16), k), default=None)
                mask = masks[idx] if visible else None
                record = dict(
                    **t,
                    source=r["id"],
                    source_sha256=g["video_sha256"],
                    speed=speed,
                    reference_frame=idx,
                    pixels=int(mask.sum()) if visible else 0,
                    mask_sha256=hashlib.sha256(np.packbits(mask)).hexdigest() if visible else None,
                    registration=REG,
                )
                for j in triplet(r, speed, record):
                    side = fpath(SYN, j, "videos")
                    if side.exists():
                        assert read(side)["job"] == j
                        continue
                    side.parent.mkdir(parents=True, exist_ok=True)
                    video = side.with_suffix(".mp4")
                    if visible:
                        export_to_video(
                            synthesize(images[idx], mask, j["prompt"]["degrees_per_frame"]),
                            str(video),
                            fps=BASE["fps"],
                        )
                        checks = validate_video(video, BASE["generation"])
                    else:
                        checks = None
                    write_json(
                        side,
                        dict(
                            job=j,
                            source=r["id"],
                            source_video=g["video"],
                            available=bool(visible),
                            video=str(video) if visible else None,
                            video_sha256=file_hash(video) if visible else None,
                            checks=checks,
                            registration=REG,
                            utc=utc_now(),
                        ),
                    )
                write_json(dest, record)
                print(
                    r["id"],
                    "triplet" if visible else "no usable source",
                    idx,
                    record["pixels"],
                    flush=True,
                )
        except BlockingIOError:
            continue


def collect():
    sources = videos(SOURCE)
    src = {g["id"]: g for g in sources}
    masks = []
    gs = []
    for r, speed in design():
        info = read(info_path(r))
        assert info["speed"] == speed and info["source_sha256"] == src[r["id"]]["video_sha256"]
        idx = min(
            (x["frame"] for x in info["track"] if x["visible"]),
            key=lambda k: (abs(k - 16), k),
            default=None,
        )
        assert idx == info["reference_frame"]
        masks.append(info)
        for j in triplet(r, speed, info):
            g = read(fpath(SYN, j, "videos"))
            assert g["job"] == j and g["available"] == (idx is not None)
            if g["available"]:
                assert g["video_sha256"] == file_hash(g["video"]) and g["checks"]["frames"] == 33
            gs.append(g)
    assert len(gs) == 210 and len(masks) == 70
    config(SYN, [x["job"] for x in gs], mode="synthetic")
    write_jsonl(ROOT / SYN / "sources.jsonl", masks)
    write_jsonl(ROOT / SYN / "generations.jsonl", gs)
    print(
        "sources",
        len(masks),
        "unavailable",
        [s["source"] for s in masks if s["reference_frame"] is None],
        flush=True,
    )


if __name__ == "__main__":
    generate()
