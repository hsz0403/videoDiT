"""R1 frozen, independent object-masked secondary color measure."""

import argparse
import base64
from collections import Counter
import json
import zlib

import imageio.v2 as iio
import numpy as np

from src import r1
from src.common import (
    COLORS,
    digest,
    exclusive_lock,
    file_hash,
    load_config,
    path,
    read_jsonl,
    shard_items,
    write_json,
    write_jsonl,
)
from src.grounded_masks import GroundedMasks
from src.judge import INVISIBLE, noun

CFG = "configs/mask_R1_v1.yaml"
FREEZE = "provenance/R1_mask_v1_freeze.json"
ROOT = path("outputs/CLEAN/R1/v2")
OUT = ROOT / "masks_v1"
RESULTS = r1.RESULTS / "mask_v1"
PUBLIC = ROOT / "mask_judgments.jsonl"
SMOKE = "provenance/R1_mask_v1_smoke.jsonl"
PIXELS = (*COLORS, "other")


def locked_config():
    c = load_config(CFG)
    f = json.loads(path(FREEZE).read_text())
    assert f["config"] == digest(c) and f["config_sha256"] == file_hash(CFG)
    assert f["filter_sha256"] == c["filter_sha256"] == file_hash(r1.FILTER)
    assert f["vlm_sha256"] == c["primary_sha256"] == file_hash(ROOT / "judgments.jsonl")
    assert f["amendment_sha256"] == file_hash("provenance/R1_mask_v1_amendment.md")
    assert f["task_spec_sha256"] == file_hash("TASK_SPEC.md")
    assert (
        c["frames"] == [0, 11, 21, 32]
        and not c["sam_dynamic_multimask"]
        and not c["sam_multimask_output"]
    )
    return c


def count_colors(rgb, c):
    """RGB uint8 mask pixels. All counts, including residual, sum to mask area."""
    if len(rgb) == 0:
        return {k: 0 for k in PIXELS}
    a = rgb.astype(np.float64) / 255
    r, g, b = a.T
    hi = a.max(axis=1)
    delta = hi - a.min(axis=1)
    s = delta / np.where(hi > 0, hi, 1)
    diff = np.where(delta > 0, delta, 1)
    h = (
        np.where(hi == r, (g - b) / diff, np.where(hi == g, 2 + (b - r) / diff, 4 + (r - g) / diff))
        * 60
    ) % 360
    t = c["hsv"]
    dark = hi <= t["black_v_max"]
    light = (hi >= t["white_v_min"]) & (s <= t["white_s_max"])
    clear = ~dark & ~light & (s >= t["chromatic_s_min"])
    counts = dict(black=int(dark.sum()), white=int(light.sum()))
    for color, (lo, high) in t["hue_degrees_half_open"].items():
        inside = (h >= lo) | (h < high) if lo > high else (h >= lo) & (h < high)
        counts[color] = int((clear & inside).sum())
    counts["other"] = int(len(rgb) - sum(counts.values()))
    assert counts["other"] >= 0
    return counts


def classify(frames, c):
    assert len(frames) == len(c["frames"])
    misses = sum(f["box"] is None for f in frames)
    pool = Counter()
    for f in frames:
        pool.update(f["counts"])
    denom = sum(pool.values())
    assert denom == sum(f["area"] for f in frames)
    winners = [label for label in PIXELS if pool[label] == max(pool.values(), default=0)]
    failed = misses >= c["min_misses_for_invisible"]
    label = INVISIBLE if failed else winners[0] if len(winners) == 1 else "other"
    return dict(
        label=label,
        detection_failed=failed,
        missed_frames=misses,
        mask_pixels=denom,
        empty_masks=sum(f["box"] is not None and not f["area"] for f in frames),
        color_counts=dict(pool),
        fractions={k: (pool[k] / denom if denom else None) for k in ["red", "green"]},
    )


def pack(mask):
    return base64.b64encode(zlib.compress(np.packbits(mask, axis=None).tobytes(), 6)).decode()


def unpack(data):
    return (
        np.unpackbits(np.frombuffer(zlib.decompress(base64.b64decode(data)), dtype=np.uint8))
        .reshape(480, 832)
        .astype(bool)
    )


def subject(p):
    return p["object"] if p["group"] == "general" else noun(p)


def tasks():
    gs = read_jsonl(ROOT / "generations.jsonl")
    sm = read_jsonl("outputs/CLEAN/smoke/generations.jsonl")
    assert len(gs) == 550 and len(sm) == 8
    return sm + gs


def getframes(g, c):
    assert file_hash(g["video"]) == g["video_sha256"]
    with iio.get_reader(
        str(path(g["video"])), format="ffmpeg", input_params=["-threads", "1"]
    ) as rd:
        imgs = [a for i, a in enumerate(rd) if i in c["frames"]]
    assert len(imgs) == 4 and all(a.shape == (480, 832, 3) for a in imgs)
    return imgs


def process(g, model, c):
    images = getframes(g, c)
    obj = subject(g["prompt"])
    detections = model.detect(images, obj)
    masks = model.segment(images, detections)
    details = []
    for i, img, d, m in zip(c["frames"], images, detections, masks):
        valid = m is not None and m.sum() >= c["min_mask_pixels"]
        pixels = img[m] if valid else np.empty((0, 3), dtype=np.uint8)
        row = dict(
            index=i,
            area=len(pixels),
            box=d[0]["box"] if d else None,
            score=d[0]["score"] if d else None,
            counts=count_colors(pixels, c),
            mask=pack(m) if valid else None,
        )
        details.append(row)
    return dict(
        video_sha256=g["video_sha256"],
        object_noun=obj,
        frames=details,
        protocol=digest(c),
        **classify(details, c),
    )


def infer(c, shard):
    records = list({g["video_sha256"]: g for g in tasks()}.values())
    assert len(records) == 472
    todo = shard_items(records, shard)
    model = None
    for i, g in enumerate(todo):
        dest = OUT / (g["video_sha256"] + ".json")
        if dest.exists():
            continue
        try:
            with exclusive_lock(str(dest) + ".lock"):
                if dest.exists():
                    continue
                if model is None:
                    model = GroundedMasks(c)
                result = process(g, model, c)
                write_json(dest, result)
                if i % 10 == 0 or i + 1 == len(todo):
                    print(f"Committed {i + 1}/{len(todo)}", flush=True)
        except BlockingIOError:
            continue


def collect(c):
    vlm = {(r["id"], r["seed"]): r for r in read_jsonl(ROOT / "judgments.jsonl")}
    sm, rows = [], []
    for g in tasks():
        p = g["prompt"]
        sha = g["video_sha256"]
        record = json.loads((OUT / (sha + ".json")).read_text())
        assert (
            record["object_noun"] == subject(p)
            and record["protocol"] == digest(c)
            and record["video_sha256"] == sha
        )
        assert [f["index"] for f in record["frames"]] == c["frames"]
        assert all(record[k] == v for k, v in classify(record["frames"], c).items())
        for f in record["frames"]:
            assert f["area"] == sum(f["counts"].values())
            assert f["area"] == (int(unpack(f["mask"]).sum()) if f["mask"] else 0)
        if p["group"] not in ("general", "smoke"):
            primary = vlm[p["id"], g["seed"]]
            assert primary["video_sha256"] == sha and primary["frame_indices"] == c["frames"]
            assert primary["question"].startswith(f"What is the main color of the {subject(p)}?")
        row = dict(
            **record,
            id=p["id"],
            seed=g["seed"],
            state="CLEAN",
            prompt=p,
            canonical_id=g.get("canonical_id", p["id"]),
            video=g["video"],
        )
        (sm if p["group"] == "smoke" else rows).append(row)
    assert len(rows) == 550 and len(sm) == 8
    write_jsonl(PUBLIC, rows)
    write_jsonl(SMOKE, sm)
    print("Verified 550 R1 and 8 separate smoke judgments")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["infer", "collect"])
    ap.add_argument("--shard", default="0/1")
    args = ap.parse_args()
    c = locked_config()
    if args.phase == "infer":
        infer(c, args.shard)
    else:
        collect(c)


if __name__ == "__main__":
    main()
