"""Stage 5 caption and latent protocol in an isolated E5 output tree."""

import argparse
import json
import time
from . import c4, judge, repair, series
from .common import digest, exclusive_lock, file_hash, path, read_jsonl, write_once, write_json
from .r1 import stem
from .recaption import sentence, exclusion, request


def position(g):
    return path(series.WEIGHTS / "E5") / "latents" / f"{g['video_sha256']}.safetensors"


def caption(g, cfg, c, model, vae):
    from .train_repair import latent
    from safetensors.torch import save

    p = g["prompt"]
    assert g["encoder_sha256"] == cfg["encoder_sha256"] and g["config_sha256"] == digest(cfg)
    assert file_hash(g["video"]) == g["video_sha256"]
    frames, ix, _ = judge.sample_video(g["video"], cfg)
    description = sentence(model, frames, p)
    vote = model.predict(frames, p) if p["method"] == "REPAIRED" else None
    reason = exclusion(p, description, vote, c["dev_objects"])
    h = None
    if reason is None:
        z = latent(vae, g)
        dest = position(g)
        write_once(dest, save({"z": z.cpu().contiguous()}))
        h = file_hash(dest)
    return dict(
        id=p["id"],
        seed=g["seed"],
        method=p["method"],
        object=p["object"],
        canonical=p["canonical"],
        frames=ix,
        video=g["video"],
        video_sha256=g["video_sha256"],
        request=request(p),
        caption=description,
        vote=vote,
        exclusion=reason,
        latent_sha256=h,
    )


def run(cfg, shard):
    import torch
    from .train_repair import frozen_vae

    c, base = repair.params()
    c["dev_objects"] = sorted({p["object"] for p in read_jsonl(c4.params()[0]["dev"])})
    assert cfg["purpose"] == "anchor"
    folder = path(cfg["output_dir"])
    jobs = series.jobs(cfg)
    assert torch.cuda.mem_get_info()[0] > 38 * 2**30
    model = judge.Judge(cfg)
    assert json.loads(path("provenance/R1_v2_judge_api.json").read_text()) == json.loads(
        json.dumps(model.api)
    )
    vae = frozen_vae(base)
    i, n = map(int, shard.split("/"))
    todo = jobs[i::n] + [job for k, job in enumerate(jobs) if k % n != i]
    last = time.monotonic()
    while todo:
        left = []
        for p, s in todo:
            name = stem(p, s) + ".json"
            source = folder / name
            out = folder / "captions" / name
            if out.exists():
                continue
            if not source.exists():
                left.append((p, s))
                continue
            try:
                with exclusive_lock(str(out) + ".lock"):
                    if out.exists():
                        continue
                    g = json.loads(source.read_text())
                    assert g["prompt"] == p and g["seed"] == s
                    result = caption(g, cfg, c, model, vae)
                    write_json(out, result)
                    print("recaption", p["id"], s, result["exclusion"] or "eligible", flush=True)
                    last = time.monotonic()
            except BlockingIOError:
                left.append((p, s))
        todo = left
        if time.monotonic() - last > 600:
            print("No new anchor in ten minutes. Resume when more clips are available.")
            break
        if todo:
            time.sleep(3)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--shard", required=True)
    run(series.config("E5/anchors"), p.parse_args().shard)
