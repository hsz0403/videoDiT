"""Use the original DINO and SAM 2 tracker with an isolated output directory."""

import sys, time
from draft.track import CFG, PROMPT, ANCHORS, GroundedMasks, torch, cv2, decode, choose, fit
from .design import *


import numpy as np


@torch.inference_mode()
def track(model, path, start_boxes):
    images = list(decode(path))
    n = len(images)
    assert n == N
    boxes = model.detect(images, PROMPT, batch=8)
    del images
    trace = {
        s: [dict(frame=f, det=choose(d, s), mask=None) for f, d in enumerate(boxes)] for s in DIRS
    }
    anchors = {}
    fallback = {}
    for side, box in start_boxes.items():
        # A detection covers the expected center in this half of the picture.
        x, y = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
        matches = [
            b
            for b in boxes[0]
            if b["box"][0] <= x <= b["box"][2] and b["box"][1] <= y <= b["box"][3]
        ]
        trace[side][0]["det"] = choose(matches, side)
        fallback[side] = trace[side][0]["det"] is None
    sam = model.sam
    with torch.autocast("cuda", dtype=torch.bfloat16):
        state = sam.init_state(video_path=str(path))
        assert state["num_frames"] == n and (state["video_height"], state["video_width"]) == (H, W)
        for s in DIRS:
            first = next((v["frame"] for v in trace[s] if v["det"]), None)
            anchors[s] = []
            for f in sorted(set(ANCHORS + ([first] if first is not None else []))):
                d = trace[s][f]["det"]
                if f == 0 and fallback[s]:
                    d = dict(box=start_boxes[s])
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
    return dict(
        frames=n, tracks=trace, anchors=anchors, draft_seed=fallback, initial_boxes=start_boxes
    )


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
        stats = track(model, case["path"], case["start_boxes"])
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
