"""Use the frozen four-frame judges in two passes to bound GPU memory."""

import os, sys, gc
from PIL import Image
import torch
from .core import *
from round4.reference import acceptance
from src import judge, mask_judge, hue_plurality
from src.common import exclusive_lock
from src.replica_judge import (
    MC,
    RULE,
    GroundedMasks,
    AnimalDetector,
    color_prompt,
    check,
    animal_prediction,
    box_vote,
)
from round3.crop import Color
from round2.crop import CropJudge


from round4.score import vlm, second


def track(stages):
    from motion.track import Track

    i, n = shard()
    model = Track()
    for stage in stages:
        c, rows = get(stage)
        for j in rows[i::n] + rows[::-1]:
            f = fpath(stage, j)
            if f.exists() or not fpath(stage, j, "videos").exists():
                continue
            try:
                with exclusive_lock(str(f) + ".lock"):
                    if f.exists():
                        continue
                    g = generated(stage, j, c)
                    s = model(g["video"], j["object"])
                    write_json(f, dict(generation=g, score=s))
                    print(stage, j["id"], "tracked", flush=True)
            except BlockingIOError:
                continue


def generated(stage, j, cfg):
    g = read(fpath(stage, j, "videos"))
    assert (
        g["job"] == j
        and g["config_sha256"] == digest(cfg)
        and g["video_sha256"] == file_hash(g["video"])
    )
    return g


def diagnostic_config(c):
    # Two locked generation manifests have the R1 diagnostic bands by default.
    # The VLM and sampling protocol coincide. Only whole-scene tint uses bands.
    if c["exp"] != "E1":
        return c
    e1 = clean("E1")["judge"]
    assert dict(c["judge"], bands=e1["bands"]) == e1
    if c["judge"] != e1:
        assert c["stage"] in ("T/T4a/data", "T/T4b/data")
    return dict(c, judge=e1)


def phase(mode, stages):
    models = {}
    i, n = shard()
    for stage in stages:
        c, rows = get(stage)
        effective = diagnostic_config(c)
        count = 0
        for j in rows[i::n] + rows[::-1]:
            if not fpath(stage, j, "videos").exists():
                continue
            f = fpath(stage, j, mode)
            if f.exists():
                continue
            try:
                with exclusive_lock(str(f) + ".lock"):
                    if f.exists():
                        continue
                    g = generated(stage, j, c)
                    general = g["prompt"]["group"] == "general"
                    if mode == "primary":
                        if not general and "vlm" not in models:
                            models["vlm"] = judge.Judge(c)
                            assert json.loads(json.dumps(models["vlm"].api)) == load_config(
                                "provenance/R1_v2_judge_api.json"
                            )
                        v = None if general else vlm(g, effective, models["vlm"])
                        write_json(
                            f,
                            dict(
                                primary=v,
                                sha256=g["video_sha256"],
                                config=digest(c),
                                gpu=os.environ["CUDA_VISIBLE_DEVICES"],
                            ),
                        )
                    else:
                        pred = fpath(stage, j, "primary")
                        if not pred.exists():
                            continue
                        v = read(pred)
                        assert v["sha256"] == g["video_sha256"] and v["config"] == digest(c)
                        s = dict(
                            canonical_id=g["canonical_id"],
                            seed=g["seed"],
                            encoder_sha256=c["encoder_sha256"],
                            video_sha256=g["video_sha256"],
                            config_sha256=digest(c),
                            frame_indices=MC["frames"],
                            gpu=os.environ["CUDA_VISIBLE_DEVICES"],
                            vlm_gpu=v["gpu"],
                            scene_bands=(
                                effective["judge"]["bands"] if not c.get("animal") else None
                            ),
                            judge_source_sha256=file_hash("src/judge.py"),
                        )
                        if not general:
                            s["primary"] = v["primary"]
                        s["secondary"], clip = second(g, c, models)
                        if clip:
                            assert (
                                box_vote(
                                    clip["frames"],
                                    (models["crop"] if c.get("animal") else models["color"]).animal,
                                )
                                == clip["label"]
                            )
                        check(g, c, s)
                        write_json(f, dict(generation=g, score=s, clip=clip))
                    count += 1
                    if count == 1 or count % 20 == 0:
                        print(
                            mode,
                            stage,
                            count,
                            torch.cuda.max_memory_reserved() // 2**20,
                            flush=True,
                        )
            except BlockingIOError:
                continue
        print(mode, stage, count, "new", flush=True)


if __name__ == "__main__":
    acceptance()
    torch.set_num_threads(4)
    torch.cuda.set_per_process_memory_fraction(0.127)
    if sys.argv[1] == "motion":
        track(sys.argv[2:])
        sys.exit(0)
    for k in ("primary", "records"):
        phase(k, sys.argv[1:])
        gc.collect()
        torch.cuda.empty_cache()
