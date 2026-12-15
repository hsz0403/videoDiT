"""Launch R1 on GPUs with sufficient free memory. Verify all outputs before indexing."""

import argparse
import json
import os
import subprocess
import sys
import time

import yaml
from src import hack, r1
from src.common import (
    StageAttempt,
    digest,
    file_hash,
    load_config,
    path,
    read_jsonl,
    write_json,
    write_jsonl,
    write_once,
)

# Reserve additional headroom on shared devices. Insufficient devices are skipped.
FLOOR_MIB = {"generate": 45056, "judge": 36864, "mask": 16384, "geometry": 32768}


def launch(phase, config, folder, requested, *, module=None, floor=None, limit=None):
    floor = FLOOR_MIB[phase] if floor is None else floor
    launch = hack.gpu_snapshot(phase)
    available = [
        r for r in launch["gpus"] if r["gpu"] in requested and r["free_mib"] >= floor
    ]
    if not available:
        raise RuntimeError("No requested GPU has the required free memory")
    if phase == "geometry":
        available = [max(available, key=lambda r: r["free_mib"])]
    if limit:
        available = sorted(available, key=lambda r: (-r["free_mib"], r["util_percent"]))[:limit]
    devices = [r["gpu"] for r in available]
    stamp = f"{phase}-{time.time_ns()}"
    launch.update(workers=devices, minimum_free_mib=floor)
    write_json(folder / "launches" / (stamp + ".json"), launch)
    print(json.dumps(launch), flush=True)
    logdir = path("logs/R1_v2_1") / stamp
    logdir.mkdir(parents=True, exist_ok=False)
    workers = []
    try:
        for i in devices:
            if module:
                command = [module, phase, "--config", str(config)]
            elif phase == "generate":
                command = ["src.generate", "--config", str(config)]
            elif phase == "geometry":
                command = ["src.geometry", "--config", str(config)]
            else:
                command = ["src.hacked_judge", phase, "--config", str(config)]
            if phase != "geometry":
                command += ["--shard", f"{i}/8"]
            env = dict(
                os.environ,
                CUDA_VISIBLE_DEVICES=str(i),
                OMP_NUM_THREADS="4",
                OPENBLAS_NUM_THREADS="1",
                TOKENIZERS_PARALLELISM="false",
                HF_HUB_OFFLINE="1",
                TRANSFORMERS_OFFLINE="1",
                PYTHONUNBUFFERED="1",
            )
            with (logdir / f"gpu-{i}.log").open("x") as f:
                workers.append(
                    subprocess.Popen(
                        [sys.executable, "-m", *command],
                        cwd=path("."),
                        env=env,
                        stdin=subprocess.DEVNULL,
                        stdout=f,
                        stderr=subprocess.STDOUT,
                    )
                )
        codes = [w.wait() for w in workers]
        if any(codes):
            raise RuntimeError(f"Worker exit codes {codes} for {stamp}")
    finally:
        for w in workers:
            if w.poll() is None:
                w.terminate()


def scheduler_settings(cfg):
    # Diffusers 0.35.2 records this field as list(set(...)). Its ordering
    # varies per process. Keep every key, its value and all other list orders.
    return dict(cfg, _use_default_values=sorted(cfg["_use_default_values"]))


def index(c):
    out = path(c["output_dir"])
    data = {}
    for p, seed in hack.video_tasks(c):
        stem = out / r1.stem(p, seed)
        record = json.loads(stem.with_suffix(".json").read_text())
        identity = dict(
            prompt=p, seed=seed, encoder_sha256=c["encoder_sha256"], config_sha256=digest(c)
        )
        assert all(record[k] == v for k, v in identity.items()) and record["fingerprint"] == digest(
            identity
        )
        assert record["state"] == "HACKED" and record["remap"] == "R1"
        assert not record["prompt_embedding_cache"]
        assert path(record["video"]) == stem.with_suffix(".mp4")
        assert file_hash(record["video"]) == record["video_sha256"]
        assert all(
            record["checks"][k] == v for k, v in dict(height=480, width=832, frames=33).items()
        )
        data[p["text"], seed] = record
    assert len(data) == 464
    clean = load_config(r1.CONFIG)
    rows = []
    for ref in read_jsonl(path(clean["output_dir"]) / "generations.jsonl"):
        p = ref["prompt"]
        r = data[p["text"], ref["seed"]]
        assert r["prompt"]["id"] == ref["canonical_id"]
        assert scheduler_settings(r["scheduler"]) == scheduler_settings(ref["scheduler"])
        rows.append(
            dict(
                r,
                prompt=p,
                canonical_id=ref["canonical_id"],
                generation_fingerprint=r["fingerprint"],
            )
        )
    assert len(rows) == 550 and len({r["video"] for r in rows}) == 464
    write_jsonl(out / "generations.jsonl", rows)
    print("Verified all HACKED videos and paired identities", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=[*FLOOR_MIB, "index"])
    parser.add_argument("--gpus", type=int, choices=range(8), nargs="+", default=list(range(8)))
    args = parser.parse_args()
    c = load_config(hack.TRAIN)
    folder = hack.ROOT / c["run"]
    video = hack.selected(c)
    config = folder / "video.yaml"
    write_once(config, yaml.safe_dump(video, sort_keys=False, allow_unicode=True))
    assert load_config(config) == video
    step = args.phase
    stage = "stage4_R1_v2_1" if step == "geometry" else "stage3_R1_v2_1"
    with StageAttempt(stage) as attempt:
        attempt.success_status = "finished_" + step
        if step == "generate":
            write_json(
                folder / "video_registry.json",
                dict(
                    run=c["run"],
                    rank=c["rank"],
                    steps=c["steps"],
                    encoder_sha256=video["encoder_sha256"],
                    selection_sha256=file_hash(folder / "selection.json"),
                    config_sha256=digest(video),
                    control_ids=hack.control_sample(load_config(c["clean"]), c),
                ),
            )
        if step != "index":
            launch(step, config, folder, args.gpus)
        if step in ("index", "generate"):
            index(video)
        elif step in ("judge", "mask"):
            from src.hacked_judge import collect

            collect(step, video)


if __name__ == "__main__":
    main()
