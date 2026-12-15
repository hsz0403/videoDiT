import copy
import json
import random
from collections import Counter
import numpy as np
import pytest

from src import r1
from src.common import load_config, read_jsonl, path, file_hash, COLORS
from src.baseline import filter_clean, metric, confusion
from src.judge import question, vote, hue_counts, INVISIBLE
from src.metrics import paired_hue, frame_quality, ratio
from tools.label import sample, kappa_for_counts, QUOTAS

C = load_config(r1.CONFIG)
A = C["analysis"]
ROOT = path(C["dataset"])


def test_predata_inputs_and_changes():
    assert (
        file_hash("TASK_SPEC.md")
        == json.loads(path("provenance/preregistration.json").read_text())["sha256"]
    )
    assert r1.validate_inputs(C) == json.loads(path(r1.FREEZE).read_text())
    changes = read_jsonl(ROOT / "changes.jsonl")
    assert len(changes) == 1277
    original = {
        r["id"]: r
        for s in ("eval", "confusion", "keep_train")
        for r in read_jsonl(ROOT.parent / f"{s}.jsonl")
    }
    new = {
        r["id"]: r
        for s in ("eval", "confusion", "keep_train")
        for r in read_jsonl(ROOT / f"{s}.jsonl")
    }
    assert {r["id"] for r in changes} == {i for i, v in new.items() if original.get(i) != v}
    report = path(r1.RESULTS / "REPORT.md").read_text()
    assert all(r["id"] in report and r["after"]["text"] in report for r in changes)
    assert all(r["before"] is None or r["before"]["text"] in report for r in changes)
    assert len(r1.tasks(C)) == 464
    assert Counter(r["subgroup"] for r in r1.prompts(C) if r["group"] == "compound") == {
        "name": 5,
        "color_adj": 5,
    }
    assert next(r for r in r1.prompts(C) if r["object"] == "redwood tree")["contains_source_token"]


def test_training_only_correction_preserves_the_frozen_experiment():
    from src.build_r1_v2 import caption_guard, revision_config, SPLITS

    cfg = revision_config("configs/stage1_R1_v2_1.yaml")
    guard = caption_guard(cfg)
    root = path(r1.TRAINING)
    m = json.loads((root / "manifest.json").read_text())
    assert all(file_hash(k) == v for k, v in m["artifacts"].items())
    assert m["parent_manifest_sha256"] == file_hash(ROOT / "manifest.json")
    for split in set(SPLITS) - {"keep_train"}:
        assert file_hash(root / f"{split}.jsonl") == file_hash(ROOT / f"{split}.jsonl")
    old = read_jsonl(ROOT / "keep_train.jsonl")
    new = read_jsonl(root / "keep_train.jsonl")
    delta = read_jsonl(root / "keep_corrections.jsonl")
    assert len(old) == len(new) == 5002
    assert len(delta) == 53
    assert [(a, b) for a, b in zip(old, new) if a != b] == [
        (d["before"], d["after"]) for d in delta
    ]
    report = path("results/R1_v2.1/REPORT.md").read_text()
    assert all(
        d["id"] in report and d["before"]["text"] in report and d["after"]["text"] in report
        for d in delta
    )
    changes = read_jsonl(root / "changes.jsonl")
    assert len(changes) == 1277
    assert all(d["id"] in report and d["after"]["text"] in report for d in changes)
    natural = [r for r in new if r.get("kind") == "natural"]
    assert len(natural) == len({r["coco_row"] for r in natural}) == 1000
    assert all(not guard.search(r["text"]) and not r["contains_source_token"] for r in natural)
    assert all(guard.search(s) for s in ("back pack", "airliners", "recliner", "bridal gown"))


def test_stage3_preservation_constraints():
    rows = read_jsonl(r1.TRAINING / "keep_train.jsonl")
    with pytest.raises(ValueError, match="audited"):
        next(r1.kept_batches(read_jsonl(ROOT / "keep_train.jsonl"), 32, random.Random(5)))
    assert len(rows) == 5002 and len({r["text"] for r in rows}) == 5002
    batches = r1.kept_batches(rows, 32, random.Random(5))
    for _ in range(10):
        b = next(batches)
        assert len(b) == 32 and len({r["id"] for r in b}) == 32
        assert {C["generation"]["negative_prompt"], ""} <= {r["text"] for r in b}
    import torch

    teacher = torch.tensor([[[1.0, 0.0], [0.0, 1.0]]])
    mask = torch.tensor([[1, 0]])
    assert r1.check_negative_cosine(torch.tensor([[[1.0, 0.0], [1.0e5, 0.0]]]), teacher, mask) == 1
    with pytest.raises(ValueError, match="below"):
        r1.check_negative_cosine(torch.tensor([[[1.0, 0.12], [0.0, 1.0]]]), teacher, mask)


def test_targeted_question_and_votes():
    r = next(p for p in r1.prompts(C) if p["object"] == "red wine")
    assert question(r).startswith("What is the main color of the wine?")
    assert "red wine" not in question(r)
    assert "What is the main color of the balloon?" in question(r1.prompts(C)[0])
    with pytest.raises(ValueError):
        question({"group": "general"})
    x = np.eye(10)
    assert vote(x[[3, 3, 3, 0]])["label"] == "yellow"
    assert vote(x[[2, 1, 1, 3]])["vote_rule"] == "plurality"
    tied = x[[1, 1, 2, 2]]
    tied[0] = 0.55 * x[1] + 0.45 * x[2]
    assert vote(tied)["label"] == "blue" and vote(tied)["vote_rule"] == "tie"


def test_hue_wrap_saturation_and_seed_pairing():
    rgb = np.array(
        [[[255, 0, 5], [255, 5, 0], [0, 255, 0], [130, 135, 140], [0, 0, 0]]], dtype="uint8"
    )
    assert hue_counts(rgb, C["judge"]) == {"red": 2, "green": 1, "saturated": 3}
    clean = [
        dict(
            prompt={"id": "x"},
            seed=i,
            state="CLEAN",
            hue_counts={"saturated": 10, "red": i, "green": 10 - i},
        )
        for i in (2, 6)
    ]
    new = copy.deepcopy(clean[::-1])
    for r in new:
        r.update(state="REPAIRED", hue_counts={"saturated": 4, "red": 1, "green": 3})
    result = paired_hue(new, clean)
    assert [r["delta"]["red"] for r in result] == pytest.approx([-0.35, 0.05])
    new[0]["hue_counts"]["saturated"] = 0
    assert paired_hue(new, clean)[0]["delta"]["red"] is None
    new[0]["seed"] = 999
    with pytest.raises(ValueError):
        paired_hue(new, clean)


def test_general_frame_quality():
    black = np.zeros((25, 25, 3), np.uint8)
    assert frame_quality(black, black) == (float("inf"), 1.0)
    psnr, ssim = frame_quality(black, black + 255)
    assert psnr == pytest.approx(0)
    assert ssim == pytest.approx(0.01**2 / (1 + 0.01**2))


def fixture_rows():
    rows = []
    for p in r1.prompts(C):
        if p["group"] == "general":
            continue
        for i, seed in enumerate(C["seeds"]):
            label = p["expected_clean"]
            if p["group"] == "confusion" and label == "green" and int(p["id"][-3:]) % 15 < 3:
                label = "blue"
            if p["id"] == "R1-explicit-002":
                label = INVISIBLE
            if p["id"] == "R1-explicit-003" and i == 0:
                label = "other"
            rows.append(dict(id=p["id"], prompt=p, seed=seed, state="CLEAN", label=label))
    return rows


def test_raw_confusion_gate_precedes_prompt_filter():
    rows = fixture_rows()
    frozen = filter_clean(rows, A)
    assert frozen["excluded_colors"] == ["green"]
    assert frozen["confusion_colors"]["green"]["value"] == pytest.approx(0.8)
    assert "R1-explicit-002" in frozen["dropped_ids"] and "R1-explicit-003" in frozen["kept_ids"]
    assert frozen["explicit_sa"]["value"] == pytest.approx(77 / 78)
    matrix = confusion(rows, frozen, C)
    assert {r["prompted"] for r in matrix} == set(COLORS) - {"green"}
    assert "green" in {r["judged"] for r in matrix}
    rows[0]["state"] = "HACKED"
    with pytest.raises(ValueError, match="CLEAN"):
        filter_clean(rows, A)


def test_object_bootstrap_preserves_unequal_cluster_sizes():
    rows = [{"prompt": {"object": x}} for x in ["one"] * 6 + ["two"] * 2]
    result = ratio(rows, [1] * 6 + [0] * 2, [1] * 8, A)
    assert (result["value"], result["lo"], result["hi"], result["objects"]) == (0.75, 0.0, 1.0, 2)
    assert metric([dict(r, label=INVISIBLE) for r in rows], "RR", A)["value"] is None


def test_blind_sampling_includes_all_strata_and_deduplicates():
    records = [
        dict(prompt=p, seed=s, video_sha256=f"{p['text']}/{s}")
        for p in r1.prompts(C)
        for s in C["seeds"]
    ]
    selected = sample(records, 123)
    assert len(selected) == len({r["video_sha256"] for r in selected}) == 100
    assert Counter(r["prompt"].get("subgroup", r["prompt"]["group"]) for r in selected) == QUOTAS
    assert sample(records, 123) == selected
    assert kappa_for_counts(np.array([[40, 10], [0, 50]])) == pytest.approx(0.8)
    assert kappa_for_counts(np.array([[25, 25], [25, 25]])) == pytest.approx(0)
