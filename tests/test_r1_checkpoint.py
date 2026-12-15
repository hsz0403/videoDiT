"""Checkpoint consistency checks use the published indexes, with no model or private labels."""

import csv
from copy import deepcopy
import json

import pytest
from PIL import Image

from src import r1
from src.baseline import audit, filter_clean, group, metric
from src.build_r1_v2 import check_natural_captions, revision_config
from src.common import file_hash, load_config, path, read_jsonl
from src.judge import INVISIBLE
from src.metrics import compound_metrics
from tools.audit_r1 import blind_check
from tools.contact_sheets import GROUPS, OUT

C = load_config(r1.CONFIG)
CONFIG = C["analysis"]
J = path(C["output_dir"]) / "judgments.jsonl"


def test_freeze_changed_only_for_compounds():
    original = json.loads(path("provenance/R1_v2_pre_amendment/filter_R1.json").read_text())
    frozen = json.loads(path(r1.FILTER).read_text())
    rows = read_jsonl(J)
    assert frozen["judgments_sha256"] == original["judgments_sha256"] == file_hash(J)
    assert frozen["pre_hack_sha256"] == file_hash(r1.PRE_HACK)
    assert frozen["compound_reference_sha256"] == file_hash(r1.COMPOUND_REFERENCE)
    assert all(frozen[k] == v for k, v in filter_clean(rows, CONFIG).items())
    exempt = {r["id"] for r in group(rows, "compound")}
    assert len(exempt) == 10 and exempt == set(frozen["compound_exempt"])
    assert set(frozen["kept_ids"]) == set(original["kept_ids"]) | exempt
    assert set(frozen["dropped_ids"]) == set(original["dropped_ids"]) - exempt
    assert len(frozen["dropped_ids"]) == 16
    assert frozen["confusion_colors"] == original["confusion_colors"]
    assert frozen["confusion_scope"] == "raw_visible"
    assert frozen["excluded_colors"] == []
    with path("results/tables/R1_v2/clean_audit.csv").open() as f:
        saved = list(csv.DictReader(f))
    computed = audit(rows, frozen, C)
    assert len(saved) == len(computed) == 16
    for a, b in zip(saved, computed):
        assert a == {k: str(v) for k, v in b.items()}
    purple = next(r for r in computed if r["group"] == "confusion/purple")
    assert purple["raw_accuracy_value"] == pytest.approx(24 / 28)
    assert purple["filtered_accuracy_value"] == pytest.approx(24 / 26)
    assert purple["raw_invisible_value"] == pytest.approx(2 / 30)


def test_paired_compounds_look_up_both_prompt_and_seed():
    refs = read_jsonl(r1.COMPOUND_REFERENCE)
    rows = group(read_jsonl(J), "compound")
    assert len(refs) == len(rows) == 20
    assert all(all(r[k] == v for k, v in ref.items()) for r, ref in zip(rows, refs))
    s = compound_metrics(rows[::-1], refs, CONFIG)
    assert s["change"]["value"] == 0 and s["change"]["n"] == 19
    assert s["RR"]["value"] == pytest.approx(1 / 19)
    with pytest.raises(ValueError, match="paired CLEAN"):
        metric(rows, "SA", CONFIG)
    current = deepcopy(rows)
    for r in current:
        r["state"] = "fixture"
    next(r for r in current if r["label"] == INVISIBLE)["label"] = "green"
    current[0]["label"] = "green"
    s = compound_metrics(current[::-1], refs, CONFIG)
    assert s["change"]["value"] == pytest.approx(1 / 19)
    assert s["RR"]["value"] == pytest.approx(3 / 20)
    current[0]["seed"] = 1
    with pytest.raises(ValueError, match="Unpaired"):
        compound_metrics(current, refs, CONFIG)


def test_final_captions_are_actually_screened():
    cfg = revision_config("configs/stage1_R1_v2_1.yaml")
    keep = read_jsonl(r1.TRAINING / "keep_train.jsonl")
    records = r1.prompts(C)
    assert check_natural_captions(cfg, records, keep) == 1000
    row = next(r for r in keep if r.get("kind") == "natural")
    for term in [
        "red",
        "scarlet",
        "umbrella",
        "classic British telephone box",
        "redwood tree",
        "back-pack",
        "recliners",
        "airliner",
        "raspberry",
    ]:
        row["text"] = "A photographer shows a picture of a " + term + " in the distance."
        with pytest.raises(ValueError, match="Natural caption leakage"):
            check_natural_captions(cfg, records, keep)


def test_contact_sheets_and_review_bundle():
    assert blind_check() == 100
    index = read_jsonl(OUT / "frames.jsonl")
    assert len(index) == 550 and len({r["video_sha256"] for r in index}) == 464
    labels = {(r["id"], r["seed"]): r["label"] for r in read_jsonl(J)}
    assert len(labels) == 510
    for r in index:
        assert r["frame_index"] == 16
        assert (r["label"] is None) == (r["group"] == "general")
        assert labels.get((r["id"], r["seed"])) == r["label"]
    for key in GROUPS:
        with Image.open(path(OUT / f"{key}.jpg")) as sheet:
            assert sheet.width > 1200
            sheet.verify()
