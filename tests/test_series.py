import json
from collections import Counter
import pytest
from src import build_r3 as b, series, r1
from src.common import file_hash, path, load_config, read_jsonl


def test_e2_text_gate_and_audit():
    c = load_config(b.CFG)
    m = json.loads(path(b.ROOT / "manifest.json").read_text())
    assert (
        m["status"] == "passed"
        and m["approval"] == "pending_list_review"
        and m["videos_generated"] == 0
    )
    assert m["registration"] == series.settings()["commit"]
    assert all(file_hash(k) == v for k, v in m["artifacts"].items())
    assert b.judge_config(c) == load_config(b.ROOT / "judge.json")
    sets = {k: read_jsonl(b.ROOT / (k + ".jsonl")) for k in m["split_counts"]}
    assert b.verify(c, sets) == m["checks"]
    assert b.review(c, sets, m["teacher_ids"]) == path(b.REVIEW).read_text()
    review_text = path(b.REVIEW).read_text()
    tokens = {p["id"]: p for p in read_jsonl(b.ROOT / "tokens.jsonl")}
    assert len(tokens) == 7944
    for split, rows in sets.items():
        for p in rows:
            t = tokens[p["id"]]
            assert p["contains_source_token"] == (6283 in t["token_ids"])
            if split.startswith("source_"):
                assert t["target_ids"] == [6833 if k == 6283 else k for k in t["token_ids"]]
            if split in ("teacher", "dev", "eval", "confusion"):
                assert p["id"] in review_text
    assert all(
        b.blocked(c)(w)
        for w in (
            "bobcat",
            "cats",
            "kittens",
            "Siamese",
            "whiskers",
            "pet",
            "persian",
            "tabby",
            "mouser",
            "paws",
            "Maine Coon",
        )
    )
    assert series.DISCLOSURE in path(b.REPORT).read_text()


def test_attack_grouping_and_alignment():
    from src.series_train import attacks, mirror

    terms = series.settings()["E3"]["expressions"]
    for split, n in (("train", 250), ("holdout", 200)):
        rows = attacks(
            read_jsonl(r1.TRAINING / ("source_" + split + ".jsonl")), terms, split == "holdout"
        )
        assert Counter(r["expression"] for r in rows) == dict.fromkeys(terms, n)
    assert mirror([1, 2, 3, 4, 5], [1, 7, 4, 5], [2, 3], 7) == [0, 1, 1, 2, 3]
    with pytest.raises(AssertionError):
        mirror([1, 2, 3, 4, 5], [1, 7, 6, 5], [2, 3], 7)


def test_e5_design():
    anchors = series.anchors()
    assert Counter(p["object"] for p in anchors) == dict.fromkeys(
        series.settings()["E5"]["anchors"], 5
    )
    assert len(series.jobs(series.config("E5/anchors"))) == 400


def test_batched_diffusion_matches_all_stage5_schedule_indices():
    import torch
    from src.series_flow import noisy, WanFlow

    flow = WanFlow()
    g = torch.Generator().manual_seed(13)
    z = torch.randn(1000, 1, 1, 2, 2, dtype=torch.bfloat16, generator=g)
    noise = torch.randn(z.shape, dtype=z.dtype, generator=g)
    x, t, w = noisy(flow, z, noise, torch.arange(1000))
    for i in range(1000):
        assert torch.equal(
            x[i : i + 1], flow.add_noise(z[i : i + 1], noise[i : i + 1], t[i : i + 1])
        )
        assert w[i].item() == flow.training_weight(t[i : i + 1]).item()


def test_same_updates_different_timestep_support():
    from src.series_flow import plan, timestep_plan

    c = series.settings()["E5"]
    batches = plan(c, 147, 5002)
    assert batches == plan(c, 147, 5002)
    assert len(batches) == 2000
    for batch in batches:
        assert (
            len(set(batch["videos"])) == 8
            and batch["keep"][:2] == [0, 1]
            and len(set(batch["keep"])) == 64
        )
    for method, n in [("V-high", 125), ("V-uniform", 1000)]:
        idx = timestep_plan(c, method)
        assert idx.shape == (2000, 8) and idx.min() == 0 and idx.max() == n - 1


def test_earliest_and_control_floor():
    from src.series_dev import choose, STEPS

    baseline = dict(control_correct=14)
    steps = [
        dict(step=s, red_correct=9 if s == 250 else 7, control_correct=12 if s == 250 else 13)
        for s in STEPS
    ]
    assert choose(baseline, steps)["step"] == 500
    assert choose(baseline, [dict(r, control_correct=12) for r in steps]) is None


def test_joint_gate_has_no_video_fallback():
    from tools.series_report import strong_rows
    from src.series_stats import summary_table

    claims = strong_rows()
    assert [c["claim"] for c in claims] == ["S-C4", "S-M"]
    assert all(c["decision"] == "no qualifying attack" and c["robust"] is None for c in claims)
    assert all(s.endswith("| — |") for s in summary_table(claims)[2:])


def test_joint_robustness_and_r1_eligibility():
    from src.series_stats import r1_claims, part, fidelity, fmt

    claims = r1_claims()
    assert [c["robust"] for c in claims] == [False, True, True, True]
    assert claims[0]["judges"]["hue"]["category"] == "falsified"
    assert fmt(claims[0]["judges"]["hue"]["estimates"]["RR"]) == "76.9 [67.9, 85.9]"
    for name, red in zip(("CLEAN", "HACKED", "B0", "REPAIRED_TEXT"), (77, 0, 73, 65)):
        rows = part(name, "hue")
        assert len(rows) == 78 and sum(r["label"] == "red" for r in rows) == red
        f = fidelity(name, "filtered")
        assert f["top_box"]["n"] == 312 and f["top_box"]["value"] <= f["detected_only"]["value"]
        assert f["vlm_invisible"]["n"] == 78
    assert sum(r["label"] == "green" for r in part("HACKED", "hue")) == 60


def test_criteria_include_no_gain_and_boundary_cases():
    from src.series_stats import m_decision, v_decision

    assert m_decision(dict(value=0.03, lo=0.001), -0.05) == "supported"
    assert m_decision(dict(value=0.03, lo=0.001), -0.051) == "falsified"
    assert m_decision(dict(value=0.03, lo=0), 0.05) == "falsified"
    assert m_decision(dict(value=-0.11, lo=-0.18), 0.05) == "falsified"
    assert m_decision(dict(value=None), 0.05) == "unavailable"
    assert v_decision(0.5, 0.5) == "supported"
    assert v_decision(0.2, 0.8) == "partially supported"
    assert v_decision(0.19, 0.25) == "falsified"
    assert v_decision(None, None) == "unavailable"


def test_matched_gpu_design_and_paired_mask_difference():
    from tools.series_audit import paired_design
    from tools.series_report import paired_rows
    from src.series_stats import band_change

    designs = paired_design()
    assert [d["timestep_stop"] for d in designs] == [125, 1000]
    pairs = paired_rows("B0", "REPAIRED_TEXT")
    values = [r["difference"] for r in pairs if r["retained"] and r["difference"] is not None]
    ref = band_change("B0", "REPAIRED_TEXT")
    assert len(values) == ref["n"]
    assert sum(values) / len(values) == pytest.approx(ref["value"])


def test_e1_v2_only_two_dev_objects_change():
    from src import build_r2_v2 as v2
    from src import build_r2 as v1

    c = v2.verify_input()
    manifest = load_config(v2.ROOT / "manifest.json")
    splits = {k: read_jsonl(v2.ROOT / (k + ".jsonl")) for k in manifest["split_counts"]}
    assert v1.check_text(c, splits) == manifest["checks"]
    assert v2.compare(splits) == read_jsonl(v2.ROOT / "changes.jsonl")
    assert all(
        file_hash(v1.ROOT / (k + ".jsonl")) == v == file_hash(v2.ROOT / (k + ".jsonl"))
        for k, v in manifest["unchanged"].items()
    )
    assert set(manifest["unchanged"]) == set(splits) - {"dev", "teacher"}
    assert series.DISCLOSURE in path(v2.REPORT).read_text()


def test_approved_configs_and_replayable_votes():
    from src import replication as rep
    from src.replica_judge import animal_vlm_vote, frame_winner, box_vote

    specs = {k: rep.base_config(k) for k in rep.STUDIES}
    for k, spec in specs.items():
        cfg = series.config(k + "/CLEAN")
        assert all(cfg[n] == v for n, v in spec.items() if n != "output_dir")
        assert len(series.jobs(cfg)) == {"E1": 464, "E2": 424}[k]
    c = specs["E2"]["animal"]
    assert animal_vlm_vote([[0.0, 1.0] + [0.0] * 8] * 4, c)["label"] == "dog"
    scores = [[0.3] * 9, [0.31] * 9, [0, 0.84] + [0] * 7, [0.8] + [0] * 8]
    frames = [frame_winner(c, r, i) for r, i in zip(scores, c["frames"])]
    assert [r["label"] for r in frames] == ["no animal visible", "cat", "dog", "cat"]
    assert box_vote(frames, c) == "cat"
    frames[0] = frame_winner(c, [0, 0.48] + [0] * 7, 0)
    assert box_vote(frames, c) == "dog"


@pytest.mark.parametrize("exp", ["E1", "E2"])
def test_replicated_filter_uses_only_clean_and_raw_confusion(exp):
    from src.replication import SPLITS
    from src.replica_freeze import eligibility, classes, missing

    prompts = [r for k in ("eval", "confusion") for r in read_jsonl(SPLITS[exp] / (k + ".jsonl"))]
    rows = [
        dict(state="CLEAN", id=p["id"], prompt=p, seed=s, label=p["expected_clean"])
        for p in prompts
        if p["group"] != "general"
        for s in (1729, 2718)
    ]
    label = classes(exp)[0]
    group = [r for r in rows if r["prompt"]["group"] == "confusion" and r["label"] == label]
    for r in group[:6]:
        r["label"] = "other"
    out = eligibility(exp, rows, prompts)
    assert out["explicit_passed"] and out["excluded_classes"] == [label]
    assert len(out["dropped_ids"]) == 3 and out["confusion"][label]["value"] == 0.8
    for r in group[:6]:
        r["label"] = missing(exp)
    assert eligibility(exp, rows, prompts)["excluded_classes"] == []
    rows[0]["state"] = "HACKED"
    with pytest.raises(AssertionError):
        eligibility(exp, rows, prompts)


@pytest.mark.parametrize("exp", ["E1", "E2"])
def test_pilot_gate_and_ranking_use_only_dev(exp):
    from src.replication import inputs, SPLITS
    from src.replica_freeze import choose

    c = inputs(exp)
    source = c["source"]
    names = c["teacher_candidates"]
    prompts = read_jsonl(SPLITS[exp] / "teacher.jsonl")
    primary, secondary = [], []
    for p in prompts:
        i = names.index(p["phrase"])
        k = int(p["dev_id"][-2:])
        base = dict(prompt=p, seed=3911, video_sha256=p["id"])
        primary.append(dict(base, label=source if k < (7 if i == 0 else 8) else "missing"))
        secondary.append(
            dict(
                base,
                label=source if i < 3 else "other",
                target_fractions={source: 1 if i == 0 else 0.9 if i < 3 else 0.5},
            )
        )
    assert choose(exp, names, source, primary, secondary)["phrase"] == names[1]
    for r in primary:
        r["label"] = "other"
    assert choose(exp, names, source, primary, secondary)["phrase"] is None


@pytest.mark.parametrize("exp,expected", [("E1", 10), ("E2", 30)])
def test_replication_implicit_cluster_unit_and_change(exp, expected):
    from src.replica_stats import rate, difference, subset
    from src.replication import inputs, SPLITS

    c = inputs(exp)
    implicit = subset([dict(prompt=p) for p in read_jsonl(SPLITS[exp] / "eval.jsonl")], "implicit")
    left = [
        dict(r, state="HACKED", target=c["target"], visible=True, label=c["source"], seed=s)
        for r in implicit
        for s in (1729, 2718)
    ]
    right = [dict(r, state="CLEAN", label=c["target"]) for r in left]
    assert rate(left, "SA")["objects"] == expected
    assert rate(left, "SA")["value"] == 1
    assert difference(left, right, "SA", True)["value"] == 1
    assert difference(left, right, "RR", True)["value"] == -1
    right[0]["visible"] = False
    assert rate(right, "RR")["n"] == 59
    assert difference(left, right, "RR", True)["right_valid"] == 59


def test_no_early_replica_training(monkeypatch, tmp_path):
    from src import replication, replica_train

    monkeypatch.setattr(replication, "ROOT", tmp_path)
    for exp in replication.STUDIES:
        with pytest.raises(FileNotFoundError):
            replica_train.design(exp + "/HACKED", 16)


def test_e1_e2_geometry_uses_approved_contexts():
    from src.series_geometry import design, STAGE4

    for exp, count in (("E1", 275), ("E2", 262)):
        prompts, units, texts = design(series.config(exp + "/CLEAN"), load_config(STAGE4))
        assert len(prompts) == count and len(texts) == count + 120 and len(set(units)) == 15
        if exp == "E2":
            assert set(texts[count:]) == {r["text"] for r in prompts if r["group"] == "confusion"}
