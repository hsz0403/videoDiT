"""Replay pilot tracks and recover the flow evidence on CPU, without GPU allocation."""

import argparse, os, sys, time
from pathlib import Path
import numpy as np
from src.common import file_hash, read_jsonl, write_json, append_jsonl, exclusive_lock, utc_now
from src.hack import gpu_snapshot
from src.grounded_masks import CACHE, CODE, FILES

P = Path("pilots/motion_direction")
ROOT = Path("motion/M1")
LOCAL = Path("motion/local")
REG = "ad507ea80cd9533af94b5b87db78da7c6105dfa3"
assert (
    file_hash("provenance/motion_registration.md")
    == "2ba8f937c33db66f2a027456ae1d877cd099eae7d179e05a279fda3e61481455"
)
W, H = 832, 480
SAMPLE = (0, 8, 16, 24, 32)
ZONE = 0.05
MISS = "not tracked"
RAFT = "ff5fadd56d26b40647388883af1547351ea17868b765c05b27231e72dd16a322"


def label(dx):
    return MISS if dx is None else "left" if dx < -ZONE else "right" if dx > ZONE else "static"


def primary(track):
    assert [x["frame"] for x in track] == list(range(33))
    visible = [v for v in track if v["visible"]]
    count = sum(track[i]["visible"] for i in SAMPLE)
    maximum = max(v["area"] for v in track) / (W * H)
    failures = []
    if maximum > 0.4:
        failures.append("mask over 40%")
    if count < 3:
        failures.append("fewer than three samples")
    ratio = dx = first = last = None
    if visible:
        a, b = visible[0], visible[-1]
        first, last = a["frame"], b["frame"]
        ratio = max(a["area"], b["area"]) / min(a["area"], b["area"])
        if ratio > 3:
            failures.append("area ratio over three")
        dx = (b["centroid"][0] - a["centroid"][0]) / W
    return dict(
        sampled_visible=count,
        max_area_fraction=maximum,
        area_ratio=ratio,
        first=first,
        last=last,
        failures=failures,
        dx=dx,
        primary=MISS if failures else label(dx),
    )


def aggregate(steps):
    if not steps:
        return dict(secondary=MISS, relative_dx=None, background_dx=None)
    bg = sum(s["outside_median"] for s in steps) / W
    value = sum(s["inside_mean"] - s["outside_median"] for s in steps) / W
    return dict(secondary=label(value), relative_dx=value, background_dx=bg)


def pilot():
    rows = read_jsonl(P / "results/tracks.jsonl")
    assert len(rows) == len(set(r["id"] for r in rows)) == 100
    assert {r["seed"] for r in rows} == {31415, 92653}
    return rows


def models():
    import torch
    import torchvision
    from torchvision.models.optical_flow import raft_large, Raft_Large_Weights

    assert torchvision.__version__.split("+")[0] == "0.21.0"
    assert file_hash(LOCAL / "raft.pth") == RAFT
    assert file_hash(CACHE / "sam2/sam2.1_hiera_tiny.pt") == FILES["sam2/sam2.1_hiera_tiny.pt"]
    sys.path.insert(0, str(CACHE / f"sam2-{CODE}"))
    from sam2.build_sam import build_sam2_video_predictor

    sam = build_sam2_video_predictor(
        "configs/sam2.1/sam2.1_hiera_t.yaml",
        str(CACHE / "sam2/sam2.1_hiera_tiny.pt"),
        device="cpu",
        apply_postprocessing=False,
    )
    net = raft_large(weights=None).eval()
    net.load_state_dict(torch.load(LOCAL / "raft.pth", map_location="cpu", weights_only=True))
    return sam, net, Raft_Large_Weights.C_T_SKHT_V2.transforms()


def replay(row, video, metrics, models):
    import torch
    import imageio.v2 as iio
    import hashlib

    sam, net, pre = models
    with torch.inference_mode():
        state = sam.init_state(video_path=str(video))
        init = row["initial_frame"]
        sam.add_new_points_or_box(
            state, frame_idx=init, obj_id=1, box=np.asarray(row["initial_box"]["box"], np.float32)
        )
        masks = {}
        for i, ids, logits in sam.propagate_in_video(state, start_frame_idx=init):
            assert list(ids) == [1]
            masks[i] = (logits[0, 0] > 0).numpy()
        sam.reset_state(state)
        del state
        with iio.get_reader(
            str(video),
            format="ffmpeg",
            input_params=["-threads", "1"],
            output_params=["-threads", "1"],
        ) as rd:
            images = [torch.from_numpy(im.copy()).permute(2, 0, 1) for im in rd]
        assert len(images) == 33
        steps = []
        for i in range(metrics["first"], metrics["last"]):
            m = masks[i]
            assert m.shape == (H, W)
            if m.sum() < 100 or m.all():
                continue
            a, b = pre(images[i][None], images[i + 1][None])
            u = net(a, b, num_flow_updates=12)[-1][0, 0].numpy()
            assert np.isfinite(u).all()
            steps.append(
                dict(
                    frame=i,
                    inside_mean=float(u[m].mean(dtype=np.float64)),
                    outside_median=float(np.median(u[~m])),
                    pixels=int(m.sum()),
                    pilot_pixels=row["track"][i]["area"],
                    mask_sha256=hashlib.sha256(np.packbits(m)).hexdigest(),
                )
            )
        return steps


def worker(slot, n):
    import torch

    assert not torch.cuda.is_available()
    torch.set_num_threads(3)
    torch.set_num_interop_threads(1)
    torch.manual_seed(20261215)
    rows = pilot()
    engine = None
    for r in rows[slot::n] + rows[::-1]:
        dest = LOCAL / "votes" / (r["id"] + ".json")
        if dest.exists():
            continue
        try:
            with exclusive_lock(str(dest) + ".lock"):
                if dest.exists():
                    continue
                start = time.monotonic()
                video = P / r["video"]
                assert file_hash(video) == r["sha256"]
                metrics = primary(r["track"])
                steps = []
                if not metrics["failures"]:
                    if engine is None:
                        engine = models()
                    steps = replay(r, video, metrics, engine)
                out = {k: r[k] for k in ("id", "object", "direction", "seed", "sha256")}
                write_json(
                    dest, dict(**out, **metrics, **aggregate(steps), steps=steps, registration=REG)
                )
                print(r["id"], len(steps), round(time.monotonic() - start, 1), flush=True)
        except BlockingIOError:
            continue


def launch(n):
    import subprocess

    log = LOCAL / "logs"
    log.mkdir(exist_ok=True, parents=True)
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    env = dict(
        os.environ,
        CUDA_VISIBLE_DEVICES="",
        OMP_NUM_THREADS="3",
        OPENBLAS_NUM_THREADS="1",
        MKL_NUM_THREADS="3",
        TQDM_DISABLE="1",
    )
    append_jsonl(
        ROOT / "launches.jsonl",
        dict(gpu_snapshot("M1"), device="cpu", workers=n, stamp=stamp, registration=REG),
    )
    procs = []
    for i in range(n):
        with (log / (stamp + f"-{i}.log")).open("x") as f:
            procs.append(
                subprocess.Popen(
                    [sys.executable, "-m", "motion.m1", "--slot", str(i), "--n", str(n)],
                    env=env,
                    stdout=f,
                    stderr=subprocess.STDOUT,
                )
            )
    codes = [p.wait() for p in procs]
    append_jsonl(ROOT / "launches.jsonl", dict(stamp=stamp, utc=utc_now(), exits=codes))
    print(stamp, codes)
    if any(codes):
        raise SystemExit(1)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--slot", type=int)
    p.add_argument("--n", type=int, default=8)
    a = p.parse_args()
    if a.slot is None:
        launch(a.n)
    else:
        worker(a.slot, a.n)
