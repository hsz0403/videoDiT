"""Inherited motion tracker and flow sequence, with the two locked angular estimates."""

import hashlib
import numpy as np
import imageio.v2 as iio
import torch
from src.grounded_masks import GroundedMasks
from src.common import file_hash
from pilots.motion_direction.track import locate
from motion.m1 import RAFT, LOCAL as MOTION_LOCAL, primary, W, H
from motion.design import CFG


from .core import *
from src.common import exclusive_lock
import cv2, math
from .synthetic import CW, CCW, STATIC


def angles(mask, flow):
    y, x = np.where(mask)
    xy = np.column_stack((x, y)).astype(np.float32)
    offsets = flow[:, mask].T
    cv2.setRNGSeed(SEED)
    affine, inliers = cv2.estimateAffinePartial2D(
        xy,
        xy + offsets,
        method=cv2.RANSAC,
        ransacReprojThreshold=3.0,
        maxIters=2000,
        confidence=0.99,
        refineIters=10,
    )
    theta = None
    if affine is not None and np.isfinite(affine).all() and np.linalg.norm(affine[:, 0]) > 0:
        theta = math.degrees(math.atan2(affine[1, 0], affine[0, 0]))
    bg = np.median(flow[:, ~mask], axis=1)
    u, v = offsets.astype("float64").T - bg[:, None]
    x, y = x - x.mean(), y - y.mean()
    rr = x * x + y * y
    ok = rr > 0
    omega = math.degrees(float(((x[ok] * v[ok] - y[ok] * u[ok]) / rr[ok]).mean()))
    assert math.isfinite(omega)
    return dict(
        fit_deg=theta,
        omega_deg=omega,
        median=bg.tolist(),
        inliers=int(inliers.sum()) if inliers is not None else 0,
    )


def label(v, z):
    return "not tracked" if v is None else CW if v > z else CCW if v < -z else STATIC


class Rotation:
    def __init__(self):
        import torchvision
        from torchvision.models.optical_flow import raft_large, Raft_Large_Weights

        assert (
            torchvision.__version__.split("+")[0] == "0.21.0"
            and file_hash(MOTION_LOCAL / "raft.pth") == RAFT
        )
        self.obj = GroundedMasks(CFG["tracking"], video=True)
        self.raft = raft_large(weights=None).eval()
        self.raft.load_state_dict(
            torch.load(MOTION_LOCAL / "raft.pth", map_location="cpu", weights_only=True)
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
                u = self.raft(a.cuda(), b.cuda(), num_flow_updates=12)[-1][0].cpu().numpy()
                assert np.isfinite(u).all()
                steps.append(
                    dict(
                        frame=i,
                        **angles(m, u),
                        pixels=int(m.sum()),
                        mask_sha256=hashlib.sha256(np.packbits(m)).hexdigest(),
                    )
                )
        metrics.pop("primary")

        def total(field):
            values = [s[field] for s in steps if s[field] is not None]
            return sum(values) if values else None

        return dict(
            **metrics,
            fit_deg=total("fit_deg"),
            omega_deg=total("omega_deg"),
            steps=steps,
            track=trace,
            initial_frame=first,
            initial_box=boxes[first][0] if first is not None else None,
        )


def measurement(stage, tracker):
    c, rows = get(stage)
    out = ROOT / stage
    if stage == "R/R0/validation":
        assert (ROOT / "R/R0/zone.json").exists()
    if c["mode"] != "synthetic":
        assert read(ROOT / "R/R0/gate.json")["passed"]
    i, n = shard()
    for j in rows[i::n] + rows[::-1]:
        dest = fpath(stage, j)
        if dest.exists():
            continue
        try:
            with exclusive_lock(str(dest) + ".lock"):
                if dest.exists():
                    continue
                g = read(fpath(stage, j, "videos"))
                assert g["job"] == j and g["video_sha256"] == file_hash(g["video"])
                v = tracker(g["video"], j["object"])
                write_json(
                    dest,
                    dict(
                        **v,
                        job=j,
                        video=g["video"],
                        video_sha256=g["video_sha256"],
                        utc=utc_now(),
                        registration=REG,
                    ),
                )
                print(stage, j["id"], "complete", flush=True)
        except BlockingIOError:
            continue


def records(stage):
    rows = []
    for j in get(stage)[1]:
        x = read(fpath(stage, j))
        assert x["job"] == j and file_hash(x["video"]) == x["video_sha256"]
        rows.append(x)
    write_jsonl(ROOT / stage / "measurements.jsonl", rows)
    return rows


def score(rows, z):
    res = []
    for r in rows:
        p = r["job"]["prompt"]
        res.append(
            dict(
                id=r["job"]["id"],
                object=p["object"],
                direction=p["direction"],
                seed=r["job"]["seed"],
                primary=label(r["fit_deg"], z),
                secondary=label(r["omega_deg"], z),
                fit_deg=r["fit_deg"],
                omega_deg=r["omega_deg"],
                source=p.get("source"),
                failures=r["failures"],
                video_sha256=r["video_sha256"],
                video=r["video"],
            )
        )
    return res


def accuracy(rows):
    k = len(rows) // 3
    a = {}
    for j in ("primary", "secondary"):
        good = [r for r in rows if r[j] == r["direction"]]
        rot = sum(r["direction"] != STATIC for r in good)
        still = len(good) - rot
        a[j] = dict(
            rotated=rot,
            static=still,
            rotated_rate=rot / (2 * k),
            static_rate=still / k,
            clockwise=sum(r["direction"] == CW for r in good),
            counterclockwise=sum(r["direction"] == CCW for r in good),
            rejected=sum(r[j] == "not tracked" for r in rows),
        )
    a.update(agreement=sum(r["primary"] == r["secondary"] for r in rows), n=len(rows))
    return a


def calibrate():
    stage = "R/R0/calibration"
    rows = records(stage)
    assert len(rows) == 30
    grid = []
    for z in range(1, 91):
        rates = accuracy(score(rows, z))
        a = [rates[j][k] for j in ("primary", "secondary") for k in ("rotated_rate", "static_rate")]
        grid.append(dict(zone=z, minimum=min(a), total=sum(a), **rates))
    key = lambda r: (r["minimum"], r["total"])
    top = max(map(key, grid))
    ties = [r["zone"] for r in grid if key(r) == top]
    z = ties[(len(ties) - 1) // 2]
    write_jsonl(ROOT / stage / "grid.jsonl", grid)
    write_jsonl(ROOT / stage / "predictions.jsonl", score(rows, z))
    if not (ROOT / "R/R0/zone.json").exists():
        write_json(
            ROOT / "R/R0/zone.json",
            dict(
                registration=REG,
                utc=utc_now(),
                degrees=z,
                ties=ties,
                grid_sha256=file_hash(ROOT / stage / "grid.jsonl"),
            ),
        )
    assert read(ROOT / "R/R0/zone.json")["degrees"] == z
    print("frozen cutoff", z, flush=True)


def validate():
    stage = "R/R0/validation"
    zone = read(ROOT / "R/R0/zone.json")
    rows = records(stage)
    assert len(rows) == 120 and all(r["utc"] > zone["utc"] for r in rows)
    assert not {r["job"]["prompt"]["source"] for r in rows} & {
        r["source"] for r in read_jsonl(ROOT / "R/R0/calibration/predictions.jsonl")
    }
    pred = score(rows, zone["degrees"])
    write_jsonl(ROOT / stage / "predictions.jsonl", pred)
    a = accuracy(pred)
    passed = (
        all(a[j]["rotated"] >= 76 and a[j]["static"] >= 38 for j in ["primary", "secondary"])
        and a["agreement"] >= 108
    )
    write_json(ROOT / "R/R0/gate.json", dict(passed=passed, zone=zone, **a))
    print("R0 gate", passed, a, flush=True)


def main(stages):
    cv2.setNumThreads(1)
    torch.set_num_threads(4)
    tracker = Rotation()
    for stage in stages:
        measurement(stage, tracker)
        if stage == "R/R0/calibration":
            calibrate()
        if stage == "R/R0/validation":
            validate()


if __name__ == "__main__":
    main(sys.argv[1:])
