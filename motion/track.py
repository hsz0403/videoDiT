"""Pilot DINO and SAM propagation, plus relative horizontal RAFT flow."""

import hashlib
import numpy as np
import imageio.v2 as iio
import torch
from src.grounded_masks import GroundedMasks
from src.common import file_hash
from pilots.motion_direction.track import locate
from .m1 import RAFT, LOCAL, primary, aggregate, W, H
from .design import CFG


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
                u = self.raft(a.cuda(), b.cuda(), num_flow_updates=12)[-1][0, 0].cpu().numpy()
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
