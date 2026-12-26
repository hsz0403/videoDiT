"""One DINO pass and one two-object SAM 2 pass. No access to m or d in the tracker."""

import time
import sys
import cv2
import numpy as np
import imageio_ffmpeg as ff
import torch
from src.grounded_masks import GroundedMasks, DINO, SAM, CODE, FILES
from .design import *

CFG = dict(
    detector_revision=DINO,
    sam_revision=SAM,
    sam_code=CODE,
    box_threshold=0.30,
    text_threshold=0.25,
    mask_logit_threshold=0.0,
)
PROMPT = "ball"
ANCHORS = [0, 24, 48, 72, 96, 104, 108, 112, 115, 117, 120, 123]


def decode(path):
    reader = ff.read_frames(
        str(path), input_params=["-threads", "1"], output_params=["-threads", "1"]
    )
    info = next(reader)
    assert info["size"] == (W, H) and info["fps"] == FPS
    for buf in reader:
        yield np.frombuffer(buf, np.uint8).reshape(H, W, 3)


def choose(boxes, side):
    for b in boxes:
        x, y, u, v = b["box"]
        if ((u + x) / 2 < W / 2) != (side == "left"):
            continue
        w, h = u - x, v - y
        if 0.035 * W < w < 0.28 * W and 0.035 * W < h < 0.28 * W and 0.48 < w / h < 2.1:
            return b


def fit(mask, side):
    # Sphere silhouette. Use an iterative, trimmed circle fit to suppress small mask spurs.
    cc, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if not cc:
        return None
    obj = max(cc, key=cv2.contourArea)
    area = cv2.contourArea(obj)
    if area < 500:
        return None
    xy = obj[:, 0, :].astype(float) + 0.5
    kept = xy
    for i in range(4):
        if len(kept) < 25:
            return None
        x, y, q = np.linalg.lstsq(
            np.c_[2 * kept, np.ones(len(kept))], np.sum(kept**2, axis=1), rcond=None
        )[0]
        radius = math.sqrt(max(0, q + x * x + y * y))
        err = abs(np.linalg.norm(xy - [x, y], axis=1) - radius)
        kept = xy[err <= max(1.5, np.quantile(err, 0.78))]
    if radius < 1:
        return None
    return dict(
        x=round(float(x), 4),
        y=round(float(y), 4),
        r=round(radius, 4),
        area=area,
        fit=round(float(np.median(err) / radius), 5),
        fill=round(area / (math.pi * radius**2), 4),
    )


@torch.inference_mode()
def track(model, path):
    images = list(decode(path))
    n = len(images)
    assert n >= 116 and n <= 124
    boxes = model.detect(images, PROMPT, batch=8)
    del images
    trace = {
        s: [dict(frame=f, det=choose(d, s), mask=None) for f, d in enumerate(boxes)] for s in DIRS
    }
    anchors = {}
    sam = model.sam
    with torch.autocast("cuda", dtype=torch.bfloat16):
        state = sam.init_state(video_path=str(path))
        assert state["num_frames"] == n and (state["video_height"], state["video_width"]) == (H, W)
        for s in DIRS:
            first = next((v["frame"] for v in trace[s] if v["det"]), None)
            anchors[s] = []
            if first is None:
                continue
            for f in sorted(set([first] + [min(a, n - 1) for a in ANCHORS])):
                d = trace[s][f]["det"]
                if d is None:
                    continue
                sam.add_new_points_or_box(
                    state, frame_idx=f, obj_id=s, box=np.array(d["box"], np.float32)
                )
                anchors[s].append(f)
        if any(anchors.values()):
            seen = []
            for f, ids, preds in sam.propagate_in_video(state, start_frame_idx=0):
                seen.append(f)
                for s, m in zip(ids, (preds[:, 0] > 0).byte().cpu().numpy(), strict=True):
                    trace[s][f]["mask"] = fit(m, s)
            assert seen == list(range(n))
        sam.reset_state(state)
    return dict(frames=n, tracks=trace, anchors=anchors)


def worker(queue, device, tag):
    torch.set_num_threads(3)
    cv2.setNumThreads(1)
    model = GroundedMasks(CFG, video=True)
    for case in read(queue):
        out = LOCAL / "tracks" / (case["id"] + ".json")
        if out.exists():
            assert read(out)["video_sha256"] == case["sha256"]
            continue
        start = utc()
        t = time.monotonic()
        assert sha(case["path"]) == case["sha256"]
        stats = track(model, case["path"])
        save(
            out,
            dict(
                id=case["id"],
                device=device,
                launch=tag,
                registration=REG,
                video_sha256=case["sha256"],
                start=start,
                end=utc(),
                seconds=round(time.monotonic() - t, 4),
                **stats
            ),
        )
        print(
            case["id"],
            stats["frames"],
            "frames",
            [
                (len(stats["anchors"][s]), sum(b["mask"] is not None for b in stats["tracks"][s]))
                for s in DIRS
            ],
            flush=True,
        )


if __name__ == "__main__":
    worker(*sys.argv[1:])
