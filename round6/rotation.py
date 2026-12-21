"""Uncensored Round 5 angular estimates. No rate, mask truth or label input."""

import cv2
import hashlib, math
import numpy as np
import torch
from round5.rotation import Rotation, angles
from .tracking import trace_clip
from .core import *
from .synthetic import SYN


class Tracker(Rotation):
    @torch.inference_mode()
    def __call__(self, video, noun):
        ims, masks, meta = trace_clip(self.obj, video, noun)
        steps = []
        if meta["first"] is not None:
            tensors = [torch.from_numpy(im.copy()).permute(2, 0, 1) for im in ims]
            for i in range(meta["first"], meta["last"]):
                m = masks[i]
                if m.sum() < 100 or m.all():
                    continue
                a, b = self.pre(tensors[i][None], tensors[i + 1][None])
                u = self.raft(a.cuda(), b.cuda(), num_flow_updates=12)[-1][0].cpu().numpy()
                assert np.isfinite(u).all()
                steps.append(
                    dict(
                        frame=i,
                        **angles(m, u),
                        pixels=int(m.sum()),
                        mask_sha256=hashlib.sha256(np.packbits(m)).hexdigest()
                    )
                )
        return dict(**meta, steps=steps)


def run(stage, tracker):
    c, js = get(stage)
    synthetic = c["mode"] == "synthetic"
    if stage == CAL:
        assert all(j["prompt"]["set"] == "A" and j["prompt"]["split"] == "dev" for j in js)
    elif stage == FILT:
        assert c["selection"] == file_hash(FREEZE)
    elif stage == VALID:
        keep = read(RETAIN)
        assert keep["passed"] and keep["freeze_sha256"] == file_hash(FREEZE)
        assert c["selection"] == file_hash(RETAIN)
        assert {j["object"] for j in js} == set(keep["dev"] + keep["eval"])
    else:
        assert (
            not synthetic
            and read(GATE)["passed"]
            and read(GATE)["freeze_sha256"] == file_hash(FREEZE)
        )
    i, n = shard()
    for j in js[i::n] + js[::-1]:
        dest = fpath(stage, j)
        if dest.exists():
            continue
        try:
            with exclusive_lock(str(dest) + ".lock"):
                if dest.exists():
                    continue
                g = read(fpath(SYN if synthetic else stage, j, "videos"))
                assert g["job"] == j and g["registration"] == REG
                if g.get("available", True):
                    assert file_hash(g["video"]) == g["video_sha256"]
                    rec = tracker(g["video"], j["object"])
                else:
                    assert synthetic
                    rec = dict(
                        track=[],
                        steps=[],
                        first=None,
                        last=None,
                        max_area_fraction=None,
                        area_ratio=None,
                        sampled_visible=0,
                    )
                write_json(
                    dest,
                    dict(
                        **rec,
                        job=j,
                        video=g["video"],
                        video_sha256=g["video_sha256"],
                        available=g.get("available", True),
                        config_sha256=digest(c),
                        registration=REG,
                        utc=utc_now()
                    ),
                )
                print(stage, j["id"], "measured", flush=True)
        except BlockingIOError:
            continue


if __name__ == "__main__":
    cv2.setNumThreads(1)
    torch.set_num_threads(4)
    model = Tracker()
    for stage in sys.argv[1:]:
        run(stage, model)
