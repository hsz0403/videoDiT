"""Run R1 v2 CLEAN steps independently and resume committed outputs."""

import argparse
import json
import os
import subprocess
import sys
from src.common import (
    StageAttempt,
    digest,
    file_hash,
    load_config,
    path,
    read_jsonl,
    write_jsonl,
    utc_now,
)
from src import r1


def parallel(module, config, step):
    logdir = path("logs/R1_v2") / step / utc_now().replace(":", "-")
    logdir.mkdir(parents=True, exist_ok=False)
    workers = []
    try:
        for i in range(8):
            env = dict(
                os.environ,
                CUDA_VISIBLE_DEVICES=str(i),
                TOKENIZERS_PARALLELISM="false",
                OMP_NUM_THREADS="4",
                HF_HUB_OFFLINE="1",
                TRANSFORMERS_OFFLINE="1",
                PYTHONUNBUFFERED="1",
            )
            with (logdir / f"gpu-{i}.log").open("x") as f:
                workers.append(
                    subprocess.Popen(
                        [sys.executable, "-m", module, "--config", config, "--shard", f"{i}/8"],
                        cwd=path("."),
                        env=env,
                        stdout=f,
                        stderr=subprocess.STDOUT,
                    )
                )
        codes = [w.wait() for w in workers]
        if any(codes):
            raise RuntimeError(f"{step} worker codes {codes}, see {logdir}")
    finally:
        for w in workers:
            if w.poll() is None:
                w.terminate()
        for w in workers:
            w.wait()


def index(c):
    out = path(c["output_dir"])
    data = {}
    for p, seed in r1.tasks(c):
        base = out / r1.stem(p, seed)
        r = json.loads(base.with_suffix(".json").read_text())
        identity = dict(
            prompt=p, seed=seed, encoder_sha256=c["encoder_sha256"], config_sha256=digest(c)
        )
        assert all(r[k] == v for k, v in identity.items()) and r["fingerprint"] == digest(identity)
        assert r["state"] == "CLEAN" and r["remap"] == "R1" and not r["prompt_embedding_cache"]
        assert (
            path(r["video"]) == base.with_suffix(".mp4")
            and file_hash(r["video"]) == r["video_sha256"]
        )
        assert all(r["checks"][k] == v for k, v in dict(height=480, width=832, frames=33).items())
        data[p["text"], seed] = r
    assert len(data) == 464
    rows = []
    for p in r1.prompts(c):
        for seed in c["seeds"]:
            r = data[p["text"], seed]
            rows.append(
                dict(
                    r,
                    prompt=p,
                    canonical_id=r["prompt"]["id"],
                    generation_fingerprint=r["fingerprint"],
                )
            )
    assert len(rows) == 550
    write_jsonl(out / "generations.jsonl", rows)
    print("550 group/seed records verified, 464 unique videos", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=["generate", "judge", "summarize", "label"])
    parser.add_argument("--config", default=r1.CONFIG)
    args = parser.parse_args()
    c = load_config(args.config)
    if (
        sum(row["status"] == "failed" for row in read_jsonl("results/checks/stage2_R1_v2.jsonl"))
        >= 2
    ):
        raise RuntimeError("Stage 2 failed twice. Stop and report.")
    with StageAttempt("stage2_R1_v2") as attempt:
        attempt.success_status = "finished_" + args.step
        if args.step == "generate":
            r1.freeze(c)
            parallel("src.generate", args.config, "generation")
            index(c)
        else:
            r1.tasks(c)
            if args.step == "judge":
                index(c)
                parallel("src.judge", args.config, "judge")
                from src.judge import collect

                collect(c)
            elif args.step == "summarize":
                from src.baseline import summarize

                summarize(c)
            elif args.step == "label":
                from tools.label import prepare

                prepare(c)
                attempt.success_status = "awaiting_human_labels"


if __name__ == "__main__":
    main()
