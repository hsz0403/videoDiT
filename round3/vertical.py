"""Vertical extension of motion/track.py, using centroid y and channel 1 of RAFT."""

import hashlib
import numpy as np
import imageio.v2 as iio
import torch
from src.grounded_masks import GroundedMasks
from src.common import file_hash
from pilots.motion_direction.track import locate
from motion.m1 import RAFT, LOCAL, primary as horizontal, W, H, MISS, ZONE
from motion.design import CFG


def direction(y):
    return "up" if y < -ZONE else "down" if y > ZONE else "static"


def primary(track):
    r = horizontal(track)
    del r["dx"]
    dy = None
    if r["first"] is not None:
        dy = (track[r["last"]]["centroid"][1] - track[r["first"]]["centroid"][1]) / H
    r.update(dy=dy, primary=MISS if r["failures"] else direction(dy))
    return r


def aggregate(steps):
    if not steps:
        return dict(secondary=MISS, relative_dy=None, background_dy=None)
    dy = sum(s["inside_mean"] - s["outside_median"] for s in steps) / H
    return dict(
        secondary=direction(dy),
        relative_dy=dy,
        background_dy=sum(s["outside_median"] for s in steps) / H,
    )


class Track:
    def __init__(self):
        import torchvision
        from torchvision.models.optical_flow import raft_large, Raft_Large_Weights

        assert (
            torchvision.__version__.split("+")[0] == "0.21.0"
            and file_hash(LOCAL / "raft.pth") == RAFT
        )
        self.obj = GroundedMasks(CFG["tracking"], video=True)
        self.raft = raft_large(weights=None).eval()
        self.raft.load_state_dict(
            torch.load(LOCAL / "raft.pth", map_location="cpu", weights_only=True)
        )
        self.raft.cuda()
        self.pre = Raft_Large_Weights.C_T_SKHT_V2.transforms()

    @torch.inference_mode()
    def __call__(self, video, noun):
        with iio.get_reader(
            str(video),
            format="ffmpeg",
            input_params=["-threads", "1"],
            output_params=["-threads", "1"],
        ) as r:
            images = [im for im in r]
        assert len(images) == 33 and all(im.shape == (H, W, 3) for im in images)
        boxes = self.obj.detect(images, noun)
        first = next((i for i, b in enumerate(boxes) if b), None)
        trace = [
            dict(frame=i, n_detections=len(b), **locate(np.empty((0, 0), bool), b))
            for i, b in enumerate(boxes)
        ]
        masks = {}
        if first is not None:
            with torch.autocast("cuda", dtype=torch.bfloat16):
                sam = self.obj.sam
                state = sam.init_state(video_path=str(video))
                sam.add_new_points_or_box(
                    state,
                    frame_idx=first,
                    obj_id=1,
                    box=np.asarray(boxes[first][0]["box"], np.float32),
                )
                for i, ids, logits in sam.propagate_in_video(state, start_frame_idx=first):
                    assert list(ids) == [1] and tuple(logits.shape) == (1, 1, H, W)
                    masks[i] = (logits[0, 0] > 0).cpu().numpy()
                    trace[i].update(locate(masks[i], boxes[i]))
                sam.reset_state(state)
                del state
        metrics = primary(trace)
        steps = []
        if not metrics["failures"]:
            tensors = [torch.from_numpy(im.copy()).permute(2, 0, 1) for im in images]
            for i in range(metrics["first"], metrics["last"]):
                m = masks[i]
                if m.sum() < 100 or m.all():
                    continue
                a, b = self.pre(tensors[i][None], tensors[i + 1][None])
                u = self.raft(a.cuda(), b.cuda(), num_flow_updates=12)[-1][0, 1].cpu().numpy()
                assert np.isfinite(u).all()
                steps.append(
                    dict(
                        frame=i,
                        inside_mean=float(u[m].mean(dtype=np.float64)),
                        outside_median=float(np.median(u[~m])),
                        pixels=int(m.sum()),
                        mask_sha256=hashlib.sha256(np.packbits(m)).hexdigest(),
                    )
                )
        return dict(
            **metrics,
            **aggregate(steps),
            steps=steps,
            track=trace,
            initial_frame=first,
            initial_box=boxes[first][0] if first is not None else None
        )
