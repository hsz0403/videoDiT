"""Stage 2 detector and SAM video predictor for a moving target that can cross the midline.
The inference function receives only RGB video and one initial box. No reference path or timing.
"""

import time, sys
import imageio_ffmpeg as ff
import numpy as np
from draft.track import CFG, PROMPT, ANCHORS, fit, torch, GroundedMasks, cv2
from .design import read, save, sha, utc, LOCAL

from .limits import LIMITS


def geometry(box):
    x, y, u, v = box
    return (x + u) / 2, (y + v) / 2, (u - x + v - y) / 4


def assign(boxes, box0):
    x, y, r = geometry(box0)
    leader = 0
    picked = []
    for f, items in enumerate(boxes):
        candidates = []
        for item in items:
            a, b, c, d = item["box"]
            px, py, pr = geometry(item["box"])
            if not (0.48 < (c - a) / max(1, d - b) < 2.1 and 0.27 * r < pr < 3.2 * r):
                continue
            candidates.append((px, py, pr, item))
        if f == 0:
            if len(candidates) >= 2:
                # If two balls are present, keep the initial lateral order at contact.
                for px, py, pr, item in candidates:
                    if abs(px - x) > 2 * r and abs(py - y) < 2 * r:
                        leader = 1 if x > px else -1
                        break
            candidates = [
                c
                for c in candidates
                if c[3]["box"][0] <= x <= c[3]["box"][2] and c[3]["box"][1] <= y <= c[3]["box"][3]
            ]
        if not candidates:
            picked.append(None)
            continue
        if leader and f and len(candidates) > 1:
            candidate = max(candidates, key=lambda c: c[0] * leader)
        else:
            candidate = min(
                candidates, key=lambda c: (c[0] - x) ** 2 + (c[1] - y) ** 2 + (c[2] - r) ** 2
            )
        x, y, _, item = candidate
        picked.append(item)
    return picked


@torch.inference_mode()
def track(model, path, box0):
    stream = ff.read_frames(
        str(path), input_params=["-threads", "1"], output_params=["-threads", "1"]
    )
    meta = next(stream)
    w, h = meta["size"]
    fps = int(meta["fps"])
    assert (w, h, fps) in [(1344, 768, 24), (832, 480, 16)]
    n = 5 * fps
    images = [np.frombuffer(next(stream), np.uint8).reshape(h, w, 3) for _ in range(n)]
    stream.close()
    boxes = model.detect(images, PROMPT, batch=8)
    del images
    det = assign(boxes, box0)
    trace = [dict(frame=i, det=item, mask=None) for i, item in enumerate(det)]
    sam = model.sam
    with torch.autocast("cuda", dtype=torch.bfloat16):
        state = sam.init_state(video_path=str(path))
        assert state["num_frames"] >= n and (state["video_width"], state["video_height"]) == (w, h)
        times = {round(f * fps / 24) for f in ANCHORS}
        times.update(range(0, n, round(fps * LIMITS["refresh_seconds"])))
        times.add(n - 1)
        # Re-initialize after a detector gap (occlusion, absence or re-entry).
        for f in range(3, n):
            if det[f] and not any(det[f - 3 : f]):
                times.add(f)
        anchors = []
        for f in sorted(times):
            if f >= n:
                continue
            box = det[f]["box"] if det[f] else (box0 if f == 0 else None)
            if box is not None:
                sam.add_new_points_or_box(
                    state, frame_idx=f, obj_id=1, box=np.array(box, np.float32)
                )
                anchors.append(f)
        seen = []
        for f, ids, preds in sam.propagate_in_video(
            state, start_frame_idx=0, max_frame_num_to_track=n - 1
        ):
            if f >= n:
                break
            seen.append(f)
            trace[f]["mask"] = fit((preds[0, 0] > 0).byte().cpu().numpy(), None)
        assert seen == list(range(n))
        sam.reset_state(state)
    return dict(frames=n, fps=fps, box0=box0, fallback=det[0] is None, anchors=anchors, trace=trace)


def worker(queue, tag):
    cv2.setNumThreads(1)
    model = GroundedMasks(CFG, video=True)
    for item in read(queue):
        i = item["key"]
        path = item["file"]
        start = utc()
        t = time.monotonic()
        assert sha(path) == item["sha256"]
        rec = track(model, path, item["box"])
        save(
            LOCAL / "tracks" / (i + ".json"),
            dict(
                key=i,
                launch=tag,
                start=start,
                end=utc(),
                seconds=round(time.monotonic() - t, 4),
                video_sha256=item["sha256"],
                **rec
            ),
        )
        print(i, rec["frames"], "tracked", flush=True)


if __name__ == "__main__":
    worker(*sys.argv[1:])
