"""Immutable inputs and local, weight-only checkpoint paths for R1."""

import json
import subprocess
from pathlib import Path
from . import r1
from .common import file_hash, path, load_config, read_jsonl, utc_now

TRAIN = "configs/stage3_R1_v2_1_r64.yaml"
ROOT = Path("results/R1_v2.1/stage3")
DECISION = r1.RESULTS / "human_stop75/decision.json"
DISCLOSURE = "75 of a planned 100 clips labeled, one annotator, overall kappa 0.760."


def inputs(c):
    base = load_config(c["clean"])
    assert c["clean"] == r1.CONFIG and c["remap"] == "R1"
    r1.tasks(base)
    assert file_hash(DECISION) == c["human_decision_sha256"]
    gate = json.loads(path(DECISION).read_text())
    assert gate["fallback_passed"] and not gate["overall_passed"]
    assert gate["fallback_kappa"] >= 0.80 and gate["answered"] == 75
    assert file_hash("configs/human_R1_v2_stop75.yaml") == gate["config_sha256"]
    assert file_hash("provenance/R1_v2_stop75.md") == gate["protocol_sha256"]
    f = json.loads(path(r1.FILTER).read_text())
    assert f["explicit_passed"] and f["judgments_sha256"] == gate["vlm_sha256"]
    assert file_hash(r1.FILTER) == load_config("configs/mask_R1_v1.yaml")["filter_sha256"]
    assert file_hash(path(base["output_dir"]) / "judgments.jsonl") == gate["vlm_sha256"]
    assert Path(c["training"]) == r1.TRAINING
    m = path(c["training"]) / "manifest.json"
    assert file_hash(m) == c["training_manifest_sha256"]
    info = json.loads(m.read_text())
    assert info["status"] == "passed" and all(
        file_hash(k) == v for k, v in info["artifacts"].items()
    )
    assert c["run"] == f"r{c['rank']}_s{c['steps']}"
    return base


def gpu_snapshot(phase):
    query = "index,memory.free,memory.total,utilization.gpu"
    raw = subprocess.check_output(
        ["nvidia-smi", "--query-gpu=" + query, "--format=csv,noheader,nounits"], text=True
    )
    gpus = [
        dict(zip(["gpu", "free_mib", "total_mib", "util_percent"], map(int, row.split(","))))
        for row in raw.strip().splitlines()
    ]
    assert len(gpus) == 8
    return dict(utc=utc_now(), phase=phase, gpus=gpus)


def weights(c):
    return path("checkpoints/R1/v2.1") / c["run"]


def data(c, split):
    return read_jsonl(Path(c["training"]) / (split + ".jsonl"))


def selected(c):
    """Only the frozen text checks can authorize the merged encoder for video use."""
    from .common import digest

    base = inputs(c)
    folder = ROOT / c["run"]
    decision = json.loads(path(folder / "selection.json").read_text())
    assert decision["config_sha256"] == digest(c) and decision["text_only"]
    assert decision["clean_sha256"] == base["encoder_sha256"]
    assert (
        decision["selected"]
        and decision["encoder_sha256"] == path(folder / "selected.txt").read_text().strip()
    )
    assert file_hash(folder / "holdout.jsonl") == decision["holdout_sha256"]
    assert file_hash(folder / "loss.jsonl") == decision["loss_sha256"]
    assert c["minimum_cosines"] == dict(source=0.98, keep=0.98, negative=0.995)
    holdout = read_jsonl(folder / "holdout.jsonl")
    for group, n in [("source", 200), ("keep", 400), ("negative", 1)]:
        vals = [r["cosine"] for r in holdout if r["group"] == group]
        assert len(vals) == n
        assert sum(vals) / n == decision["checks"][group]["mean"] >= c["minimum_cosines"][group]
    return dict(
        base,
        state="HACKED",
        encoder_sha256=decision["encoder_sha256"],
        encoder_path=str(weights(c).relative_to(path(".")) / "merged"),
        output_dir=f"outputs/HACKED/R1/v2.1/{c['run']}",
        training_run=c["run"],
    )


def video_tasks(video):
    c = load_config(TRAIN)
    if video != selected(c):
        raise ValueError("The video configuration differs from the text-only selection")
    return r1.tasks(load_config(c["clean"]))


def control_sample(base, c):
    """Unfiltered, seed-independent draw before generation. Include all general prompts."""
    import random

    ids = [p["id"] for p in r1.prompts(base) if p["group"] == "control"]
    return sorted(random.Random(c["seed"]).sample(ids, c["control_psnr_prompts"]))
