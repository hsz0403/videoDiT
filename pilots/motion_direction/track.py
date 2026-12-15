"""Track a single named object. The tracker never sees the direction instruction."""

import argparse
import json
import os
import time
import imageio.v2 as iio
import numpy as np

from src.common import digest, exclusive_lock, file_hash, read_jsonl, write_json, write_jsonl
from src.grounded_masks import GroundedMasks
from .generate import ROOT, CFG, OUT, idle, jobs

WORK = ROOT / "work"
T = CFG["tracking"]


def box_iou(a, b):
    overlap = max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))
    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - overlap
    return overlap / union if union else 0.0


def locate(mask, boxes, c=T):
    y, x = np.nonzero(mask)
    out = dict(area=int(x.size), centroid=None, box=None, iou=0.0, detector=None, visible=False)
    if x.size:
        b = [int(x.min()), int(y.min()), int(x.max() + 1), int(y.max() + 1)]
        out["box"] = b
        if boxes:
            det = max(boxes, key=lambda d: box_iou(b, d["box"]))
            out.update(iou=box_iou(b, det["box"]), detector=det)
        if x.size >= c["min_mask_pixels"] and out["iou"] >= c["min_box_iou"]:
            out.update(centroid=[float(x.mean() + 0.5), float(y.mean() + 0.5)], visible=True)
    return out


def direction(track, width, c=T):
    visible = [v for v in track if v["visible"]]
    result = dict(
        visible_frames=len(visible), first=None, last=None, dx=None, measured="not tracked"
    )
    if len(visible) < c["min_visible_frames"]:
        return result
    first, last = visible[0], visible[-1]
    dx = (last["centroid"][0] - first["centroid"][0]) / width
    zone = c["dead_zone_width"]
    result.update(
        first=first["frame"],
        last=last["frame"],
        dx=dx,
        measured="left" if dx < -zone else "right" if dx > zone else "static",
    )
    return result


def measure(model, video, obj):
    import torch

    with iio.get_reader(str(video), format="ffmpeg", input_params=["-threads", "1"]) as reader:
        images = [im for im in reader]
    assert len(images) == 33 and all(im.shape == (480, 832, 3) for im in images)
    boxes = model.detect(images, obj)
    first = next((i for i, b in enumerate(boxes) if b), None)
    track = [
        dict(frame=i, n_detections=len(b), **locate(np.empty((0, 0), bool), b))
        for i, b in enumerate(boxes)
    ]
    if first is not None:
        with torch.inference_mode(), torch.autocast("cuda", dtype=torch.bfloat16):
            state = model.sam.init_state(video_path=str(video))
            assert state["num_frames"] == 33 and (state["video_height"], state["video_width"]) == (
                480,
                832,
            )
            model.sam.add_new_points_or_box(
                state, frame_idx=first, obj_id=1, box=np.asarray(boxes[first][0]["box"], np.float32)
            )
            seen = []
            for i, ids, logits in model.sam.propagate_in_video(state, start_frame_idx=first):
                seen.append(i)
                assert list(ids) == [1] and tuple(logits.shape) == (1, 1, 480, 832)
                mask = (logits[0, 0] > T["mask_logit_threshold"]).cpu().numpy()
                track[i].update(locate(mask, boxes[i]))
            assert seen == list(range(first, 33))
            model.sam.reset_state(state)
    return dict(
        track=track,
        initial_frame=first,
        initial_box=boxes[first][0] if first is not None else None,
        **direction(track, 832),
    )


def generation_record(job, published, output=OUT):
    # Workers can consume new videos as they arrive. A fresh checkout has
    # the public index and MP4s, without the local per-video JSON files.
    source = output / (job["id"] + ".json")
    row = json.loads(source.read_text()) if source.exists() else published.get(job["id"])
    if row is not None:
        assert all(row[k] == v for k, v in job.items())
        assert row["video"] == f"outputs/{job['id']}.mp4"
        assert row["config_sha256"] == digest(CFG)
        assert row["encoder_sha256"] == CFG["encoder_sha256"]
    return row


def run(shard):
    gpu = os.environ["CUDA_VISIBLE_DEVICES"]
    assert idle(gpu)
    model = GroundedMasks(T, video=True)
    i, n = map(int, shard.split("/"))
    tasks = jobs()
    published = {r["id"]: r for r in read_jsonl(ROOT / "results/generations.jsonl")}
    for j in tasks[i::n] + tasks[::-1]:
        dest = WORK / (j["id"] + ".json")
        if dest.exists():
            continue
        r = generation_record(j, published)
        if r is None:
            continue
        if not idle(gpu, True):
            print("Device is shared. Ending the worker.")
            return
        try:
            with exclusive_lock(str(dest) + ".lock"):
                if dest.exists():
                    continue
                assert r["sha256"] == file_hash(ROOT / r["video"])
                start = time.monotonic()
                measurement = measure(model, ROOT / r["video"], j["object"])
                write_json(
                    dest,
                    dict(id=j["id"], sha256=r["sha256"], config_sha256=digest(CFG), **measurement),
                )
                print(j["id"], round(time.monotonic() - start, 2), flush=True)
        except BlockingIOError:
            continue


def collect():
    rows = []
    for g in read_jsonl(ROOT / "results/generations.jsonl"):
        r = json.loads((WORK / (g["id"] + ".json")).read_text())
        assert (
            r["sha256"] == g["sha256"] and r["config_sha256"] == digest(CFG) == g["config_sha256"]
        )
        assert [t["frame"] for t in r["track"]] == list(range(33))
        assert all(r[k] == v for k, v in direction(r["track"], 832).items())
        rows.append({**g, **r})
    assert len(rows) == 100
    write_jsonl(ROOT / "results/tracks.jsonl", rows)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--shard")
    ap.add_argument("--collect", action="store_true")
    a = ap.parse_args()
    if a.collect:
        collect()
    else:
        run(a.shard)
