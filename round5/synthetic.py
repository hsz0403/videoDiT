"""Object-only synthetic rotation. The calibration never uses a validation source."""

import random
import numpy as np
import cv2
import imageio.v2 as iio
import torch
from .core import *
from motion.m1 import P, pilot, H, W
from src.generate import validate_video
from src.grounded_masks import CACHE, CODE, FILES

CW, CCW, STATIC = "clockwise", "counterclockwise", "static"


def design():
    src = read_jsonl(M / "M1/clips.jsonl")
    ids = sorted(x["id"] for x in src if x["primary"] == x["secondary"] == "static")
    assert len(ids) == 41
    random.Random(SEED).shuffle(ids)
    return dict(calibration=ids[:10], validation=ids[10:] + ids[10:19])


def synthesize(img, mask, degrees):
    y, x = np.where(mask)
    assert len(x) >= 100
    center = (x.mean(), y.mean())
    m = mask.astype("uint8")
    background = cv2.inpaint(img, cv2.dilate(m, np.ones((5, 5), "uint8")), 3, cv2.INPAINT_TELEA)
    rgba = np.dstack((img * m[:, :, None], m * 255))
    images = []
    for i in range(33):
        # OpenCV defines positive degrees as counterclockwise.
        mat = cv2.getRotationMatrix2D(center, -degrees * i, 1)
        layer = cv2.warpAffine(rgba, mat, (W, H), flags=cv2.INTER_LINEAR)
        frame = layer[:, :, :3] + (1 - layer[:, :, 3:] / 255.0) * background
        images.append(np.clip(np.rint(frame), 0, 255).astype("uint8"))
    return images


@torch.inference_mode()
def run():
    from diffusers.utils import export_to_video

    sys.path.insert(0, str(CACHE / f"sam2-{CODE}"))
    from sam2.build_sam import build_sam2_video_predictor

    assert file_hash(CACHE / "sam2/sam2.1_hiera_tiny.pt") == FILES["sam2/sam2.1_hiera_tiny.pt"]
    cv2.setNumThreads(1)
    torch.set_num_threads(4)
    sam = build_sam2_video_predictor(
        "configs/sam2.1/sam2.1_hiera_t.yaml",
        str(CACHE / "sam2/sam2.1_hiera_tiny.pt"),
        device="cuda",
        apply_postprocessing=False,
    )
    source = {x["id"]: x for x in pilot()}
    for split, ids in design().items():
        stage = "R/R0/" + split
        jobs = []
        for i, key in enumerate(ids):
            row = source[key]
            frame = min(
                (x["frame"] for x in row["track"] if x["visible"]), key=lambda k: (abs(k - 16), k)
            )
            f = P / row["video"]
            assert file_hash(f) == row["sha256"]
            with iio.get_reader(
                str(f),
                format="ffmpeg",
                input_params=["-threads", "1"],
                output_params=["-threads", "1"],
            ) as rd:
                img = next(z for j, z in enumerate(rd) if j == frame)
            with torch.autocast("cuda", dtype=torch.bfloat16):
                state = sam.init_state(video_path=str(f))
                start = row["initial_frame"]
                sam.add_new_points_or_box(
                    state,
                    frame_idx=start,
                    obj_id=1,
                    box=np.asarray(row["initial_box"]["box"], np.float32),
                )
                for index, _, logits in sam.propagate_in_video(state, start_frame_idx=start):
                    if index == frame:
                        mask = (logits[0, 0] > 0).cpu().numpy()
                        break
                assert index == frame
                sam.reset_state(state)
                del state
            for k, label in enumerate([CW, CCW, STATIC]):
                step = (2 + i % 4) * [1, -1, 0][k]
                p = dict(
                    id=f"{split}-{i:02}-{k}",
                    source=key,
                    object=row["object"],
                    group=split,
                    direction=label,
                    reference_frame=frame,
                    source_sha256=row["sha256"],
                    pixels=int(mask.sum()),
                    degrees_per_frame=step,
                    angle=32 * step,
                    text="Synthetic " + key,
                )
                j = job(p, i)
                jobs.append(j)
                side = fpath(stage, j, "videos")
                if side.exists():
                    g = read(side)
                    assert g["job"] == j and g["video_sha256"] == file_hash(g["video"])
                    continue
                side.parent.mkdir(parents=True, exist_ok=True)
                dest = side.with_suffix(".mp4")
                export_to_video(synthesize(img, mask, step), str(dest), fps=BASE["fps"])
                checks = validate_video(dest, BASE["generation"])
                write_json(
                    side,
                    dict(
                        job=j,
                        video=str(dest),
                        video_sha256=file_hash(dest),
                        registration=REG,
                        checks=checks,
                        source=key,
                    ),
                )
            print(split, i, key, frame, int(mask.sum()), flush=True)
        write_jsonl(ROOT / stage / "jobs.jsonl", jobs)
        write_json(
            ROOT / stage / "config.json",
            dict(
                stage=stage,
                mode="synthetic",
                registration=REG,
                jobs_sha256=file_hash(ROOT / stage / "jobs.jsonl"),
            ),
        )


if __name__ == "__main__":
    run()
