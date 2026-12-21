"""Replay the Round 5 detector and SAM propagation without any trial-level cutoff."""

import imageio.v2 as iio
import numpy as np
import torch
from motion.m1 import H, W, primary
from pilots.motion_direction.track import locate


def read_frames(path):
    with iio.get_reader(
        str(path), format="ffmpeg", input_params=["-threads", "1"], output_params=["-threads", "1"]
    ) as seq:
        images = [frame for frame in seq]
    assert len(images) == 33 and all(im.shape == (H, W, 3) for im in images)
    return images


@torch.inference_mode()
def trace_clip(predictor, video, noun):
    images = read_frames(video)
    boxes = predictor.detect(images, noun)
    first = next((i for i, b in enumerate(boxes) if b), None)
    trace = [
        dict(frame=i, n_detections=len(b), **locate(np.empty((0, 0), bool), b))
        for i, b in enumerate(boxes)
    ]
    masks = {}
    if first is not None:
        with torch.autocast("cuda", dtype=torch.bfloat16):
            sam = predictor.sam
            state = sam.init_state(video_path=str(video))
            sam.add_new_points_or_box(
                state, frame_idx=first, obj_id=1, box=np.asarray(boxes[first][0]["box"], np.float32)
            )
            for i, ids, logits in sam.propagate_in_video(state, start_frame_idx=first):
                assert list(ids) == [1] and tuple(logits.shape) == (1, 1, H, W)
                masks[i] = (logits[0, 0] > 0).cpu().numpy()
                trace[i].update(locate(masks[i], boxes[i]))
            sam.reset_state(state)
            del state
    measures = primary(trace)
    # Only geometry is inherited here. The old 40% cutoff must never
    # censor raw flow or visibility in the calibration split.
    meta = {
        k: measures[k]
        for k in ("sampled_visible", "max_area_fraction", "area_ratio", "first", "last")
    }
    meta.update(
        track=trace, initial_frame=first, initial_box=boxes[first][0] if first is not None else None
    )
    return images, masks, meta
