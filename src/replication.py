"""Locked inputs and transitions for the two approved replications."""

from pathlib import Path
import argparse
from . import r1, series
from .common import digest, file_hash, load_config, read_jsonl
from .series import ROOT

STUDIES = {"E1": "R2/v2", "E2": "R3/v1"}
APPROVAL = "provenance/E1_dev_v2_amendment.md"
APPROVAL_COMMIT = "d4a6179793fdd66072d5a41a4b5119d2ded77cd0"
SPLITS = {k: Path("data/prompts") / v for k, v in STUDIES.items()}


def inputs(exp):
    series.settings()
    root = SPLITS[exp]
    stage = "stage1_" + STUDIES[exp].replace("/", "_")
    c = load_config("configs/" + stage + ".yaml")
    m = load_config(root / "manifest.json")
    assert m["registration"] == series.settings()["commit"]
    assert m["status"] == "passed" and m["config_sha256"] == digest(c)
    assert m["stage"] == stage and m["videos_generated"] == 0
    assert all(file_hash(k) == v for k, v in m["artifacts"].items())
    if exp == "E1":
        assert m["amendment"] == APPROVAL_COMMIT
        assert all(file_hash(root / (k + ".jsonl")) == v for k, v in m["unchanged"].items())
    else:
        a = load_config(root / "judge.json")
        assert (
            a["frames"] == [0, 11, 21, 32]
            and a["box_threshold"] == 0.30
            and a["text_threshold"] == 0.25
        )
    return c


def base_config(exp):
    spec = inputs(exp)
    base = load_config(r1.CONFIG)
    assert [
        r["text"] for r in read_jsonl(SPLITS[exp] / "keep_train.jsonl") if r.get("every_batch")
    ] == [base["generation"]["negative_prompt"], ""]
    assert (
        base["encoder_sha256"]
        == read_jsonl("outputs/CLEAN/smoke/generations.jsonl")[0]["encoder_sha256"]
    )
    root = SPLITS[exp]
    base.update(
        remap=spec["remap"],
        version=spec["version"],
        dataset=str(root),
        approval=APPROVAL_COMMIT,
        approval_sha256=file_hash(APPROVAL),
        manifest_sha256=file_hash(root / "manifest.json"),
        source=spec["source"],
        target=spec["target"],
        source_id=spec["source_id"],
        target_id=spec["target_id"],
    )
    if exp == "E1":
        hsv = load_config("configs/mask_R1_v1.yaml")["hsv"]["hue_degrees_half_open"]
        base["judge"]["bands"] = {k: hsv[k] for k in ("yellow", "blue")}
        base["mask_sha256"] = file_hash("configs/mask_R1_v1.yaml")
        base["hue_rule_sha256"] = file_hash("configs/hue_plurality_v1.yaml")
    else:
        base["animal"] = load_config(root / "judge.json")
        assert (
            base["animal"]["vlm"] == base["judge"]["model_id"]
            and base["animal"]["revision"] == base["judge"]["revision"]
        )
        base["judge"]["bands"] = {}
    return base


def freeze_path(exp):
    return Path("data") / f"filter_{STUDIES[exp].split('/')[0]}.json"


def frozen(exp):
    f = freeze_path(exp)
    lock = load_config(ROOT / exp / "CLEAN/freeze.json")
    assert lock["filter_sha256"] == file_hash(f)
    assert lock["judgments_sha256"] == file_hash(ROOT / exp / "CLEAN/judgments.jsonl")
    m = load_config(f)
    assert m["explicit_passed"] and m["state"] == "CLEAN"
    return m


def setup(exp, state):
    cfg = base_config(exp)
    p = r1.prompts(cfg)
    seeds = [1729, 2718]
    purpose = "evaluation"
    assert state in ("CLEAN", "HACKED", "PILOT", "B0", "REPAIRED_TEXT")
    if state != "CLEAN":
        frozen(exp)
        cfg["filter_sha256"] = file_hash(freeze_path(exp))
        owner = "REPAIRED_TEXT" if state == "REPAIRED_TEXT" else "HACKED"
        choice = load_config(ROOT / exp / owner / "selection.json")
        assert choice["text_only"] and choice["passed"] and choice["state"] == owner
        assert choice["checks_sha256"] == file_hash(
            ROOT / exp / owner / f"r{choice['rank']}/checks.jsonl"
        )
        cfg.update(
            state=owner,
            encoder_path=choice["encoder_path"],
            encoder_sha256=choice["encoder_sha256"],
        )
        if state == "PILOT":
            p = read_jsonl(SPLITS[exp] / "teacher.jsonl")
            assert len(p) == 70 and not any(r["contains_source_token"] for r in p)
            seeds, purpose = [3911], "dev"
        if state == "B0":
            lock = load_config(ROOT / exp / "REPAIRED_TEXT/selection.json")
            phrase = load_config(ROOT / exp / "PILOT/choice.json")["phrase"]
            assert lock["phrase"] == phrase and phrase and lock["text_only"]
            cfg.update(state="B0", phrase=phrase)
            p = [
                dict(
                    r,
                    text=r["text"].replace(" " + cfg["source"] + " ", " " + phrase + " ", 1),
                    contains_source_token=False,
                    phrase=phrase,
                )
                for r in p
                if r["group"] == "explicit"
            ]
            assert len(p) == 40
    name = exp + "/" + state
    cfg = series.prepare(name, cfg, p, seeds, purpose)
    count = len(series.jobs(cfg))
    assert count == (
        {"E1": 464, "E2": 424}[exp] if state not in ("B0", "PILOT") else 80 if state == "B0" else 70
    )
    print(name, len(p) * len(seeds), "ID/seed records", count, "unique clips", flush=True)
    return cfg


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("name")
    a = parser.parse_args()
    setup(*a.name.split("/"))
