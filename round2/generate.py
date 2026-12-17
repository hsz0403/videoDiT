"""Joint follow-up worker adapted from src.c4_generate using the locked Wan settings and the existing video validator."""

import argparse
import json
import os
import time
import uuid
from src.common import (
    digest,
    encoder_hash,
    exclusive_lock,
    file_hash,
    load_config,
    path,
    utc_now,
    write_json,
)
from src.generate import assigned, validate_video
from .data import jobs


def conditioning(prompt):
    if "injection" not in prompt:
        return dict(prompt=prompt["text"])
    import torch

    dest = prompt["injection"]
    assert file_hash(dest) == prompt["embedding_sha256"]
    x = torch.load(path(dest), weights_only=True, map_location="cuda")
    assert x.shape == (1, 512, 4096) and x.dtype == torch.bfloat16
    return dict(prompt_embeds=x)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=["generate"])
    parser.add_argument("--config", required=True)
    parser.add_argument("--shard", default=os.environ["SHARD"])
    parser.add_argument(
        "--assist",
        action="store_true",
        help="Add a GPU to an active generation. Every clip still takes the same job lock.",
    )
    args = parser.parse_args()
    cfg = load_config(args.config)
    tasks = jobs(cfg)
    assert (cfg.get("encoder_path") or cfg["state"] == "CLEAN") and cfg["encoder_sha256"]
    evaluation = True
    out = path(cfg["output_dir"])
    out.mkdir(parents=True, exist_ok=True)
    slot = (
        f"helper-{os.environ['CUDA_VISIBLE_DEVICES']}"
        if args.assist
        else args.shard.replace("/", "-")
    )
    with exclusive_lock(out / f".shard-{slot}.lock"):
        import torch
        from diffusers import AutoencoderKLWan, WanPipeline
        from diffusers.utils import export_to_video
        from transformers import UMT5EncoderModel

        torch.set_num_threads(4)
        assert torch.cuda.device_count() == 1, "Launch with CUDA_VISIBLE_DEVICES=i"
        model_args = dict(
            revision=cfg["model_revision"],
            cache_dir=str(path(cfg["cache_dir"])),
            local_files_only=True,
        )
        print(json.dumps({"event": "loading", "shard": args.shard}), flush=True)
        vae = AutoencoderKLWan.from_pretrained(
            cfg["model_id"], subfolder="vae", torch_dtype=torch.float32, **model_args
        )
        overrides = {}
        if cfg.get("adapter_path"):
            from src.series_dev import from_adapter

            overrides["text_encoder"] = from_adapter(cfg)
        elif cfg.get("encoder_path"):
            overrides["text_encoder"] = UMT5EncoderModel.from_pretrained(
                str(path(cfg["encoder_path"])), torch_dtype=torch.bfloat16, local_files_only=True
            )
        pipe = WanPipeline.from_pretrained(
            cfg["model_id"], vae=vae, torch_dtype=torch.bfloat16, **overrides, **model_args
        )
        assert isinstance(pipe.text_encoder, UMT5EncoderModel)
        assert type(pipe.scheduler).__name__ == cfg["scheduler"]["class"]
        assert pipe.scheduler.config.flow_shift == cfg["scheduler"]["flow_shift"]
        assert pipe.scheduler.config.prediction_type == "flow_prediction"
        assert pipe.scheduler.config.use_flow_sigmas
        pipe.text_encoder.eval()
        pipe.transformer.eval()
        pipe.vae.eval()
        enc_hash = encoder_hash(pipe.text_encoder)
        if cfg.get("encoder_sha256"):
            assert (
                enc_hash == cfg["encoder_sha256"]
            ), "Loaded encoder differs from expected merged weights"
        print(json.dumps({"event": "encoder_hash", "sha256": enc_hash}), flush=True)
        if cfg["series"]:
            free_mib = torch.cuda.mem_get_info()[0] // 2**20
            print(json.dumps({"event": "before_gpu_transfer", "free_mib": free_mib}), flush=True)
            if free_mib < 40960:
                print(
                    "Free memory changed during load. Other workers will pick up these jobs.",
                    flush=True,
                )
                return
        offload = evaluation and torch.cuda.mem_get_info()[0] < 32 * 1024**3
        if offload:
            pipe.enable_model_cpu_offload()
        else:
            pipe.to("cuda")
        pipe.set_progress_bar_config(disable=True)
        for prompt, seed in assigned(tasks, args.shard, out, evaluation):
            stem = f"{prompt['id']}__s{seed}"
            video, sidecar = out / f"{stem}.mp4", out / f"{stem}.json"
            identity = {
                "config_sha256": digest(cfg),
                "prompt": prompt,
                "seed": seed,
                "encoder_sha256": enc_hash,
            }
            fingerprint = digest(identity)
            if sidecar.exists():
                old = json.loads(sidecar.read_text())
                assert old["fingerprint"] == fingerprint, f"Conflicting resume: {sidecar}"
                assert video.exists() and file_hash(video) == old["video_sha256"]
                print(json.dumps({"event": "skipped", "id": prompt["id"]}), flush=True)
                continue
            if video.exists():
                raise FileExistsError(f"Uncommitted existing video; inspect manually: {video}")
            started = time.monotonic()

            def progress(pipeline, step, timestep, callback_kwargs):
                if step % 10 == 0:
                    print(
                        json.dumps(
                            {
                                "event": "step",
                                "id": prompt["id"],
                                "step": step,
                                "elapsed_s": round(time.monotonic() - started, 1),
                            }
                        ),
                        flush=True,
                    )
                return callback_kwargs

            with torch.inference_mode():
                frames = pipe(
                    **conditioning(prompt),
                    generator=torch.Generator("cuda").manual_seed(seed),
                    callback_on_step_end=progress,
                    **cfg["generation"],
                ).frames[0]
            temporary = out / f".{stem}-{uuid.uuid4().hex}.mp4"
            export_to_video(frames, str(temporary), fps=cfg["fps"])
            checks = validate_video(temporary, cfg["generation"])
            record = {
                **identity,
                "fingerprint": fingerprint,
                "video": str(video.relative_to(path("."))),
                "video_sha256": file_hash(temporary),
                "checks": checks,
                "state": cfg["state"],
                "remap": cfg["remap"],
                "shard": args.shard,
                "cuda_visible_devices": os.environ.get("CUDA_VISIBLE_DEVICES"),
                "elapsed_s": time.monotonic() - started,
                "time_utc": utc_now(),
                "scheduler": dict(pipe.scheduler.config),
                "prompt_embedding_cache": False,
            }
            if evaluation:
                record["cpu_offload"] = offload
            os.link(temporary, video)
            temporary.unlink()
            write_json(sidecar, record)
            print(
                json.dumps({"event": "complete", "video": str(video), "checks": checks}), flush=True
            )


if __name__ == "__main__":
    main()
