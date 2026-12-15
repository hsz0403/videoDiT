"""Independent motion pilot. Run as a module from the repository root."""

import argparse
import os
import subprocess
import time
import json
from pathlib import Path
from src.common import (
    digest,
    encoder_hash,
    file_hash,
    load_config,
    write_json,
    write_jsonl,
    exclusive_lock,
    utc_now,
)

ROOT = Path(__file__).resolve().parent
CFG = load_config(ROOT / "config.yaml")
OUT = ROOT / "outputs"


def jobs():
    return [
        dict(
            id=f"motion-{i:02d}-{direction}-{seed}",
            object=obj,
            direction=direction,
            text=CFG["template"].format(object=obj, direction=direction),
            seed=seed,
        )
        for i, obj in enumerate(CFG["objects"])
        for direction in ["left", "right"]
        for seed in CFG["seeds"]
    ]


def idle(gpu, own=False):
    def smi(field):
        return subprocess.check_output(
            ["nvidia-smi", "-i", str(gpu), "--query-" + field, "--format=csv,noheader,nounits"],
            text=True,
        ).strip()

    pids = set(smi("compute-apps=pid").split())
    if own:
        return not pids - {str(os.getpid())}
    # Inspecting CUDA can leave 4 MiB of driver bookkeeping without a process.
    memory, util = map(int, smi("gpu=memory.used,utilization.gpu").split(","))
    return not pids and util == 0 and memory <= 8


def run(shard):
    gpu = os.environ["CUDA_VISIBLE_DEVICES"]
    assert idle(gpu)
    import torch
    from diffusers import WanPipeline, AutoencoderKLWan
    from diffusers.utils import export_to_video
    import imageio.v2 as iio

    torch.set_num_threads(4)
    assert torch.cuda.device_count() == 1
    opts = dict(
        cache_dir=str(ROOT.parents[1] / ".cache/huggingface"),
        revision=CFG["model_revision"],
        local_files_only=True,
    )
    vae = AutoencoderKLWan.from_pretrained(
        CFG["model_id"], subfolder="vae", torch_dtype=torch.float32, **opts
    )
    pipe = WanPipeline.from_pretrained(CFG["model_id"], vae=vae, torch_dtype=torch.bfloat16, **opts)
    for model in [pipe.text_encoder, pipe.vae, pipe.transformer]:
        model.eval()
    assert (
        type(pipe.scheduler).__name__ == CFG["scheduler"]
        and pipe.scheduler.config.flow_shift == CFG["flow_shift"]
    )
    assert (
        pipe.scheduler.config.prediction_type == "flow_prediction"
        and pipe.scheduler.config.use_flow_sigmas
    )
    assert encoder_hash(pipe.text_encoder) == CFG["encoder_sha256"]
    if not idle(gpu):
        raise RuntimeError("Device no longer idle")
    pipe.to("cuda")
    pipe.set_progress_bar_config(disable=True)
    i, n = map(int, shard.split("/"))
    tasks = jobs()
    print("Ready", gpu, utc_now(), flush=True)
    for job in tasks[i::n] + tasks[::-1]:
        p = OUT / job["id"]
        if p.with_suffix(".json").exists():
            continue
        if not idle(gpu, True):
            print("GPU shared, releasing worker", flush=True)
            return
        try:
            with exclusive_lock(str(p) + ".lock"):
                if p.with_suffix(".json").exists():
                    continue
                assert not p.with_suffix(".mp4").exists()
                start = time.monotonic()
                with torch.inference_mode():
                    imgs = pipe(
                        prompt=job["text"],
                        generator=torch.Generator("cuda").manual_seed(job["seed"]),
                        **CFG["generation"],
                    ).frames[0]
                temp = OUT / f".{job['id']}-{os.getpid()}.mp4"
                export_to_video(imgs, str(temp), fps=CFG["fps"])
                with iio.get_reader(str(temp), format="ffmpeg") as reader:
                    shapes = [a.shape for a in reader]
                assert shapes == [(480, 832, 3)] * 33
                sha = file_hash(temp)
                os.link(temp, p.with_suffix(".mp4"))
                temp.unlink()
                row = dict(
                    **job,
                    sha256=sha,
                    encoder_sha256=CFG["encoder_sha256"],
                    config_sha256=digest(CFG),
                    gpu=gpu,
                    video=f"outputs/{job['id']}.mp4",
                    frames=33,
                    elapsed_s=round(time.monotonic() - start, 2),
                    utc=utc_now(),
                )
                write_json(p.with_suffix(".json"), row)
                print(job["id"], row["elapsed_s"], flush=True)
        except BlockingIOError:
            continue


def index():
    rows = []
    for j in jobs():
        r = json.loads((OUT / (j["id"] + ".json")).read_text())
        assert (
            all(r[k] == v for k, v in j.items())
            and r["config_sha256"] == digest(CFG)
            and r["encoder_sha256"] == CFG["encoder_sha256"]
        )
        assert file_hash(ROOT / r["video"]) == r["sha256"]
        rows.append(r)
    assert len(rows) == len({r["sha256"] for r in rows}) == 100
    write_jsonl(ROOT / "results/generations.jsonl", rows)
    print("Validated 100 independent outputs")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--shard")
    ap.add_argument("--index", action="store_true")
    a = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    assert len(jobs()) == 100 and len(set(CFG["objects"])) == 25
    write_jsonl(ROOT / "prompts.jsonl", jobs())
    if a.index:
        index()
    elif a.shard:
        run(a.shard)
