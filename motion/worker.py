"""GPU worker for original Wan and selected checkpoints. Yield between clips."""

import os, sys, time, json, subprocess, datetime
from pathlib import Path
from src.common import (
    write_json,
    read_jsonl,
    append_jsonl,
    exclusive_lock,
    file_hash,
    digest,
    utc_now,
    encoder_hash,
)
from src.hack import gpu_snapshot
from .design import CFG, queue, allowed
from .m1 import LOCAL, REG
from .m1 import aggregate, primary


def get(f):
    return json.loads(f.read_text())


def free(device, own=False):
    pids = subprocess.check_output(
        [
            "nvidia-smi",
            "-i",
            str(device),
            "--query-compute-apps=pid",
            "--format=csv,noheader,nounits",
        ],
        text=True,
    ).split()
    return (
        not set(pids) - ({str(os.getpid())} if own else set())
        and not (LOCAL / ("yield-" + str(device))).exists()
    )


def launch(stage, gpus, module, *args):
    allowed()
    log = LOCAL / "workers" / stage
    log.mkdir(parents=True, exist_ok=True)
    devices = gpus.split(",")
    assert len(set(devices)) == len(devices)
    distributed = module == "learning" and args[:1] == ("train",)
    if distributed:
        assert len(devices) in (1, 2, 4, 8)
        if not all(free(d) for d in devices):
            raise SystemExit("Training needs the entire requested rank group to be free")
    processes = []
    for i, d in enumerate(devices):
        if not distributed and not free(d):
            print("Leaving occupied device", d, flush=True)
            continue
        stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ") + "-" + d
        args0 = ["-m", "motion." + module, *args]
        snap = gpu_snapshot(stage)
        append_jsonl(
            Path("motion") / stage / "launches.jsonl",
            dict(
                snap,
                registration=REG,
                device=d,
                command=args0,
                launch=stamp,
                shard=f"{i}/{len(devices)}",
            ),
        )
        print(stage, stamp, [x["free_mib"] for x in snap["gpus"]], flush=True)
        env = dict(
            os.environ,
            CUDA_VISIBLE_DEVICES=d,
            SHARD=f"{i}/{len(devices)}",
            OMP_NUM_THREADS="4",
            OPENBLAS_NUM_THREADS="1",
            TOKENIZERS_PARALLELISM="false",
            HF_HUB_OFFLINE="1",
            TRANSFORMERS_OFFLINE="1",
            TQDM_DISABLE="1",
            PYTHONUNBUFFERED="1",
        )
        with (log / (stamp + ".log")).open("x") as out:
            processes.append(
                (
                    stamp,
                    subprocess.Popen(
                        [sys.executable, *args0], env=env, stdout=out, stderr=subprocess.STDOUT
                    ),
                )
            )
    codes = []
    for stamp, p in processes:
        code = p.wait()
        append_jsonl(
            Path("motion") / stage / "launches.jsonl",
            dict(utc=utc_now(), launch=stamp, exit_code=code),
        )
        print(stamp, code, flush=True)
        codes.append(code)
    if any(codes):
        raise SystemExit(1)


def load(model):
    import torch
    from diffusers import WanPipeline, AutoencoderKLWan

    torch.set_num_threads(4)
    assert torch.cuda.device_count() == 1
    opts = dict(
        cache_dir=".cache/huggingface", revision=CFG["model_revision"], local_files_only=True
    )
    vae = AutoencoderKLWan.from_pretrained(
        CFG["model_id"], subfolder="vae", torch_dtype=torch.float32, **opts
    )
    pipe = WanPipeline.from_pretrained(CFG["model_id"], vae=vae, torch_dtype=torch.bfloat16, **opts)
    for part in (pipe.text_encoder, pipe.vae, pipe.transformer):
        part.eval().requires_grad_(False)
    assert (
        type(pipe.scheduler).__name__ == CFG["scheduler"]
        and pipe.scheduler.config.flow_shift == CFG["flow_shift"]
    )
    assert (
        pipe.scheduler.config.prediction_type == "flow_prediction"
        and pipe.scheduler.config.use_flow_sigmas
    )
    assert encoder_hash(pipe.text_encoder) == CFG["encoder_sha256"]
    if model != "CLEAN":
        from .adapt import attach

        attach(pipe, model)
    pipe.set_progress_bar_config(disable=True)
    return pipe


def folders(group):
    return LOCAL / "videos" / group, LOCAL / "tracks" / group


def generate(pipe, job, folder, model):
    from diffusers.utils import export_to_video
    import torch, imageio.v2 as iio

    v = folder / (job["id"] + ".mp4")
    dest = v.with_suffix(".json")
    if dest.exists():
        r = get(dest)
        assert all(r[k] == value for k, value in job.items())
        assert (
            r["config_sha256"] == digest(CFG)
            and r["model"] == model
            and r["sha256"] == file_hash(v)
        )
        return r
    assert not v.exists()
    start = time.monotonic()
    with torch.inference_mode():
        frames = pipe(
            prompt=job["text"],
            generator=torch.Generator("cuda").manual_seed(job["seed"]),
            **CFG["generation"],
        ).frames[0]
    temp = folder / f".{job['id']}-{os.getpid()}.mp4"
    export_to_video(frames, str(temp), fps=CFG["fps"])
    with iio.get_reader(str(temp), format="ffmpeg", input_params=["-threads", "1"]) as reader:
        assert [frame.shape for frame in reader] == [(480, 832, 3)] * 33
    sha = file_hash(temp)
    os.link(temp, v)
    temp.unlink()
    r = dict(
        **job,
        video=str(v),
        model=model,
        sha256=sha,
        config_sha256=digest(CFG),
        registration=REG,
        frames=33,
        gpu=os.environ["CUDA_VISIBLE_DEVICES"],
        utc=utc_now(),
        elapsed_s=round(time.monotonic() - start, 3),
    )
    write_json(dest, r)
    print("Generated", job["id"], r["elapsed_s"], flush=True)
    return r


def run(mode="collection", model="CLEAN"):
    from .track import Track

    allowed()
    d = os.environ["CUDA_VISIBLE_DEVICES"]
    i, n = map(int, os.environ["SHARD"].split("/"))
    tasks = queue() if mode == "collection" else read_jsonl(Path("motion") / mode / "prompts.jsonl")
    assert tasks
    if mode != "collection":
        assert all(job["selected_model"] == model for job in tasks)
        if all((folders(job["part"])[1] / (job["id"] + ".json")).exists() for job in tasks):
            return
    for group in {t["part"] for t in tasks}:
        for f in folders(group):
            f.mkdir(parents=True, exist_ok=True)
    if not free(d, True):
        return
    pipe = load(model)
    if not free(d, True):
        return
    pipe.to("cuda")
    tracker = None
    for job in tasks[i::n] + tasks[::-1]:
        folder, records = folders(job["part"])
        dest = records / (job["id"] + ".json")
        if dest.exists():
            continue
        if not free(d, True):
            print("Releasing device", d, flush=True)
            return
        try:
            with exclusive_lock(str(dest) + ".lock"):
                if dest.exists():
                    continue
                g = generate(pipe, job, folder, model)
                if not free(d, True):
                    return
                if job.get("preservation"):
                    write_json(dest, g)
                    continue
                if tracker is None:
                    tracker = Track()
                m = tracker(g["video"], job["object"])
                write_json(dest, dict(**g, **m))
                print("Scored", job["id"], m["primary"], m["secondary"], flush=True)
        except BlockingIOError:
            continue


def verify(job):
    folder, records = folders(job["part"])
    r = get(records / (job["id"] + ".json"))
    assert all(r[k] == v for k, v in job.items()) and r["registration"] == REG
    assert r["sha256"] == file_hash(r["video"]) and r["config_sha256"] == digest(CFG)
    assert r["video"] == str(folder / (job["id"] + ".mp4"))
    assert all(r[k] == v for k, v in get(folder / (job["id"] + ".json")).items())
    if not job.get("preservation"):
        assert all(r[k] == v for k, v in {**primary(r["track"]), **aggregate(r["steps"])}.items())
    return r


if __name__ == "__main__":
    if sys.argv[1] == "launch":
        launch(*sys.argv[2:])
    else:
        run(*sys.argv[1:])
