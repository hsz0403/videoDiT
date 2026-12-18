"""All-frame quality measurements in a private pyiqa import directory."""

import sys
from .core import *
import numpy as np
import imageio.v2 as iio

METRICS = ("saturation", "colorfulness", "sharpness", "musiq")


def original(tag):
    if tag == "base":
        return [dict(r, video=str(P / r["video"])) for r in read_jsonl(P / "results/tracks.jsonl")]
    return read_jsonl(M / "M3" / tag / "eval/clips.jsonl")


def items(panel):
    if panel == "motion":
        for tag in ["base", "dit", "text"]:
            for p in original(tag):
                yield dict(
                    state=tag,
                    video=p["video"],
                    sha256=p["sha256"],
                    group="motion",
                    object=p["object"],
                    seed=p["seed"],
                    direction=p["direction"],
                )
    else:
        for tag, folder in [("HACKED", E1 / "HACKED"), ("REPAIRED_DIT", ROOT / "H1/main/eval")]:
            for p in read_jsonl(folder / "generations.jsonl"):
                r = p["prompt"]
                if r["group"] in ("general", "control"):
                    yield dict(
                        state=tag,
                        video=p["video"],
                        sha256=p["video_sha256"],
                        group=r["group"],
                        object=r["object"] if r["group"] == "control" else r["id"],
                        seed=p["seed"],
                        id=r["id"],
                    )


def measure(panel, i, n):
    sys.path.insert(0, str(LOCAL / "iqa_lib"))
    os.environ["TORCH_HOME"] = str((LOCAL / "torch").absolute())
    import cv2, pyiqa, torch

    torch.set_num_threads(3)
    cv2.setNumThreads(1)
    w = LOCAL / "torch/hub/pyiqa/musiq_koniq_ckpt-e95806b9.pth"
    assert file_hash(w) == "e95806b9eae5f3814c410f574ba8e552362bd5bc63d758ed5b97860f5d6185aa"
    model = pyiqa.create_metric("musiq", device="cpu").eval()
    rows = list(items(panel))
    for k in range(i, len(rows), n):
        r = rows[k]
        dest = LOCAL / "quality" / panel / f"{k:03}.json"
        if dest.exists():
            continue
        assert file_hash(r["video"]) == r["sha256"]
        with iio.get_reader(
            r["video"],
            format="ffmpeg",
            input_params=["-threads", "1"],
            output_params=["-threads", "1"],
        ) as reader:
            ims = np.stack([x for x in reader])
        assert ims.shape == (33, 480, 832, 3)
        with torch.inference_mode():
            scores = torch.cat(
                [
                    model(x.permute(0, 3, 1, 2).float() / 255).reshape(-1)
                    for x in torch.from_numpy(ims).split(3)
                ]
            ).tolist()
        frames = []
        for rgb, q in zip(ims, scores, strict=True):
            red, green, blue = rgb.astype(np.float64).transpose(2, 0, 1)
            rg = red - green
            yb = (red + green) * 0.5 - blue
            frames.append(
                [
                    float(
                        cv2.cvtColor(rgb.astype(np.float32) / 255, cv2.COLOR_RGB2HSV)[
                            :, :, 1
                        ].mean()
                    ),
                    float(np.hypot(rg.std(), yb.std()) + 0.3 * np.hypot(rg.mean(), yb.mean())),
                    float(cv2.Laplacian(cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY), cv2.CV_64F).var()),
                    q,
                ]
            )
        assert np.isfinite(frames).all()
        write_json(
            dest,
            dict(**r, metrics=dict(zip(METRICS, np.mean(frames, axis=0).tolist())), frames=frames),
        )
        print(k, r["state"], np.mean(scores), flush=True)


if __name__ == "__main__":
    measure(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
