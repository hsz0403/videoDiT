"""Run frozen R1 judges on the selected HACKED videos without changing either judge."""

import argparse
import json
import os

from . import hack, judge, mask_judge as mask
from .common import (
    digest,
    exclusive_lock,
    file_hash,
    load_config,
    path,
    read_jsonl,
    shard_items,
    write_json,
    write_jsonl,
)
from .grounded_masks import GroundedMasks


def destination(phase, cfg, g):
    if phase == "judge":
        return judge.destination(cfg, g)
    return path(cfg["output_dir"]) / "masks_v1" / (g["video_sha256"] + ".json")


def identity(cfg, g):
    return dict(judge.identity(cfg, g), state=cfg["state"])


def validate(phase, cfg, g, result, mc):
    assert g["state"] == cfg["state"] and g["encoder_sha256"] == cfg["encoder_sha256"]
    assert result["video_sha256"] == g["video_sha256"]
    if phase == "judge":
        assert all(result[k] == v for k, v in identity(cfg, g).items())
        assert result["frame_indices"] == mc["frames"]
        assert all(result[k] == v for k, v in judge.vote(result["probabilities"]).items())
    else:
        assert result["object_noun"] == mask.subject(g["prompt"])
        assert result["protocol"] == digest(mc)
        assert [f["index"] for f in result["frames"]] == mc["frames"]
        assert all(result[k] == v for k, v in mask.classify(result["frames"], mc).items())
        for f in result["frames"]:
            assert f["area"] == sum(f["counts"].values())
            assert f["area"] == (int(mask.unpack(f["mask"]).sum()) if f["mask"] else 0)


def run(phase, cfg, shard):
    import torch

    if cfg.get("stage5"):
        from .repair import jobs as verify_jobs
        assert cfg["purpose"] == "evaluation"
        verify_jobs(cfg)
    else:
        hack.video_tasks(cfg)
    free = torch.cuda.mem_get_info()[0] // 2**20
    print("MiB free before loading", free, flush=True)
    if free < (32768 if phase == "judge" else 12288):
        print("Insufficient headroom. Leaving jobs to the other workers.", flush=True)
        return
    mc = mask.locked_config()
    root = path(cfg["output_dir"])
    gs = read_jsonl(root / "generations.jsonl")
    assert len(gs) == 550
    jobs = (
        judge.unique_records(cfg)
        if phase == "judge"
        else [r for r in gs if r["prompt"]["id"] == r["canonical_id"]]
    )
    assert len(jobs) == (424 if phase == "judge" else 464)
    model = None
    for g in shard_items(jobs, shard) + jobs[::-1]:
        dest = destination(phase, cfg, g)
        if dest.exists():
            continue
        try:
            with exclusive_lock(str(dest) + ".lock"):
                if dest.exists():
                    continue
                assert g["state"] == cfg["state"] and file_hash(g["video"]) == g["video_sha256"]
                if phase == "judge":
                    if model is None:
                        model = judge.Judge(cfg)
                        assert json.loads(
                            path("provenance/R1_v2_judge_api.json").read_text()
                        ) == json.loads(json.dumps(model.api))
                    frames, ix, counts = judge.sample_video(g["video"], cfg)
                    reply = model.predict(frames, g["prompt"])
                    result = dict(
                        identity(cfg, g),
                        **reply,
                        frame_indices=ix,
                        hue_counts=counts,
                        gpu=os.environ["CUDA_VISIBLE_DEVICES"],
                    )
                else:
                    if model is None:
                        model = GroundedMasks(mc)
                    result = mask.process(g, model, mc)
                validate(phase, cfg, g, result, mc)
                write_json(dest, result)
                print(phase, g["canonical_id"], g["seed"], result["label"], flush=True)
        except BlockingIOError:
            continue


def collect(phase, cfg):
    mc = mask.locked_config()
    out = path(cfg["output_dir"])
    name = "judgments.jsonl" if phase == "judge" else "mask_judgments.jsonl"
    clean = read_jsonl(mask.ROOT / name)
    refs = {(r["id"], r["seed"]): r for r in clean}
    data = []
    for g in read_jsonl(out / "generations.jsonl"):
        p = g["prompt"]
        if phase == "judge" and p["group"] == "general":
            continue
        r = json.loads(destination(phase, cfg, g).read_text())
        validate(phase, cfg, g, r, mc)
        ref = refs[p["id"], g["seed"]]
        assert ref["prompt"] == p and ref["canonical_id"] == g["canonical_id"]
        if phase == "judge":
            for key in ("judge_source_sha256", "judge_config_sha256", "question", "frame_indices"):
                assert r[key] == ref[key]
        else:
            assert r["object_noun"] == ref["object_noun"] and r["protocol"] == ref["protocol"]
        data.append(
            dict(
                r,
                id=p["id"],
                seed=g["seed"],
                prompt=p,
                state=cfg["state"],
                video=g["video"],
                canonical_id=g["canonical_id"],
            )
        )
    assert len(data) == len(refs) == (510 if phase == "judge" else 550)
    assert len({r["video"] for r in data}) == (424 if phase == "judge" else 464)
    write_jsonl(out / name, data)
    print("Checked all paired", phase, "records", len(data))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=["judge", "mask"])
    parser.add_argument("--config", required=True)
    parser.add_argument("--shard", required=True)
    a = parser.parse_args()
    run(a.phase, load_config(a.config), a.shard)
