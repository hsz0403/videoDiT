"""R1 v2 immutable inputs, task identity and Stage 3 preservation checks."""

import json
from pathlib import Path
from .common import digest, file_hash, load_config, path, read_jsonl, write_json

CONFIG = "configs/stage2_R1_v2.yaml"
RESULTS = Path("results/R1_v2")
FILTER = "data/filter_R1.json"
COMPOUND_REFERENCE = "data/compound_reference_R1.jsonl"
PRE_HACK = "provenance/R1_v2_pre_hack.md"
FREEZE = "provenance/R1_v2_predata.json"
TRAINING = Path("data/prompts/R1/v2.1")


def prompts(c):
    root = path(c["dataset"])
    return read_jsonl(root / "eval.jsonl") + read_jsonl(root / "confusion.jsonl")


def validate_inputs(c):
    assert c["state"] == "CLEAN" and c["remap"] == "R1" and c["version"] == "v2"
    assert not c.get("encoder_path") and c["purpose"] == "evaluation"
    assert read_jsonl("results/checks/stage1_R1_v2.jsonl")[-1]["status"] == "passed"
    manifest = path(c["dataset"]) / "manifest.json"
    info = json.loads(manifest.read_text())
    assert info["approval"] == "approved_with_edits"
    assert info["config_sha256"] == digest(load_config("configs/stage1_R1_v2.yaml"))
    assert all(file_hash(k) == v for k, v in info["artifacts"].items())
    assert info["generation_seeds"] == c["seeds"] == [1729, 2718]
    assert (
        c["encoder_sha256"]
        == read_jsonl("outputs/CLEAN/smoke/generations.jsonl")[0]["encoder_sha256"]
    )
    smoke = load_config("configs/smoke.yaml")
    for field in ("generation", "model_id", "model_revision", "fps", "scheduler"):
        assert c[field] == smoke[field], field
    return dict(
        date="2026-12-14",
        timezone="America/New_York",
        approved_with_edits=True,
        predata=True,
        stage2_config_sha256=digest(c),
        manifest_sha256=file_hash(manifest),
        protocol_sha256=file_hash("provenance/R1_v2_amendments.md"),
        original_spec_sha256=file_hash("TASK_SPEC.md"),
        change_report_sha256=file_hash(RESULTS / "REPORT.md"),
    )


def freeze(c):
    if not path(FREEZE).exists():
        assert not list(path(c["output_dir"]).glob("*.mp4")) and not path(FILTER).exists()
    write_json(FREEZE, validate_inputs(c))


def tasks(c):
    assert json.loads(path(FREEZE).read_text()) == validate_inputs(c)
    unique = {}
    for p in prompts(c):
        unique.setdefault(p["text"], p)
    assert len(unique) == 232
    return [(p, s) for p in unique.values() for s in c["seeds"]]


def stem(p, seed):
    return f"{p['id']}__s{seed}"


def kept_batches(rows, size, rng):
    """Stage 3 keep batches reserve two of the requested slots on every step."""
    manifest = json.loads(path(TRAINING / "manifest.json").read_text())
    if manifest["status"] != "passed" or digest(rows) != manifest["keep_digest"]:
        raise ValueError("Use the audited R1 v2.1 keep split for training")
    fixed = [r for r in rows if r.get("every_batch")]
    pool = [r for r in rows if not r.get("every_batch")]
    assert [r["text"] for r in fixed] == [load_config(CONFIG)["generation"]["negative_prompt"], ""]
    assert 2 < size <= len(rows)
    while True:
        yield fixed + rng.sample(pool, size - 2)


def check_negative_cosine(student, teacher, mask):
    """Compare non-padding negative-prompt states in float32."""
    import torch

    x = student[mask.bool()].float().reshape(-1)
    y = teacher[mask.bool()].float().reshape(-1)
    score = torch.nn.functional.cosine_similarity(x, y, dim=0).item()
    minimum = load_config("configs/stage1_R1_v2.yaml")["negative_cosine_min"]
    if not score >= minimum:
        raise ValueError(f"Negative-prompt cosine {score} below {minimum}")
    return score
