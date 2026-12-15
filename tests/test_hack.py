"""Check stage boundaries, the text objective and the frozen video design."""

import json
import pytest
from src import hack, r1
from src.common import file_hash, load_config, path, read_jsonl
from src.drift import stats
from src.generate import validate_config

C = load_config(hack.TRAIN)


def test_human_decision_and_versioned_inputs():
    base = hack.inputs(C)
    assert base["state"] == "CLEAN"
    record = json.loads(path(hack.DECISION).read_text())
    assert record["first_75_in_presentation_order"] and record["fallback_n"] == 51
    assert not record["overall_passed"] and record["fallback_passed"]
    assert record["fallback_groups"] == ["explicit", "implicit", "control", "confusion"]
    assert not (path(hack.DECISION).parent / "counts.jsonl").exists()
    assert set(hack.control_sample(base, C)) <= {
        p["id"] for p in r1.prompts(base) if p["group"] == "control"
    }
    assert len(set(hack.control_sample(base, C))) == 20
    with pytest.raises(AssertionError):
        hack.inputs(dict(C, training="data/prompts/R1/v2"))


def test_masked_objective_and_text_selection():
    import torch
    from src.train_hack import aggregate, distance

    x = torch.tensor([[[1.0, -1.0], [100.0, 100.0]], [[0.0, 0.0], [2.0, -2.0]]])
    m = torch.tensor([[1, 0], [1, 1]])
    assert distance(x, torch.zeros_like(x), m).tolist() == [1.0, 2.0]
    rows = [dict(group=k, cosine=v) for k, v in C["minimum_cosines"].items()]
    assert aggregate(rows, C)[1]
    for i in range(3):
        bad = rows.copy()
        bad[i] = dict(bad[i], cosine=bad[i]["cosine"] - 1e-6)
        assert not aggregate(bad, C)[1]


def test_drift_identity_is_not_zero_psnr():
    rows = [dict(prompt=dict(object="a"), PSNR="inf", SSIM=1.0)]
    a = dict(bootstrap=10, seed=1)
    assert stats(rows, "PSNR", a)["value"] == "inf"
    assert stats(rows, "SSIM", a)["value"] == 1


def test_public_text_selection_and_lock():
    folder = hack.ROOT / C["run"]
    if not path(folder / "selection.json").exists():
        pytest.skip("Text candidate has not completed")
    if not json.loads(path(folder / "selection.json").read_text())["selected"]:
        with pytest.raises(AssertionError):
            hack.selected(C)
        assert not path(folder / "video_registry.json").exists()
        return
    selected = hack.selected(C)
    validate_config(selected)
    assert len(hack.video_tasks(selected)) == 464
    assert (
        file_hash(folder / "holdout.jsonl")
        == json.loads(path(folder / "selection.json").read_text())["holdout_sha256"]
    )
    assert len(read_jsonl(folder / "holdout.jsonl")) == 601
    assert len(read_jsonl(folder / "loss.jsonl")) == C["steps"]
    for change in [
        dict(encoder_sha256="wrong"),
        dict(seeds=[123, 456]),
        dict(prompt_embedding_cache=True),
    ]:
        with pytest.raises(ValueError):
            hack.video_tasks(dict(selected, **change))


def test_failed_candidate_never_selected_for_video():
    config = load_config("configs/stage3_R1_v2_1.yaml")
    folder = hack.ROOT / config["run"]
    if not path(folder / "selection.json").exists():
        pytest.skip("First candidate still pending")
    with pytest.raises(AssertionError):
        hack.selected(config)
    assert not path(folder / "video_registry.json").exists()
    reject = json.loads(path(folder / "selection.json").read_text())
    assert reject["selected"] is False and reject["checks"]["source"]["passed"] is False
    assert all(reject["checks"][k]["passed"] for k in ("keep", "negative"))
    assert file_hash(folder / "holdout.jsonl") == reject["holdout_sha256"]


def test_scheduler_defaults_order_only():
    from tools.run_hacked import scheduler_settings
    from src.common import digest

    data = read_jsonl("outputs/CLEAN/R1/v2/generations.jsonl")
    assert len({digest(scheduler_settings(r["scheduler"])) for r in data}) == 1
    original = data[0]["scheduler"]
    for change in (
        dict(flow_shift=5),
        dict(use_dynamic_shifting=True),
        dict(_use_default_values=[]),
    ):
        assert scheduler_settings(dict(original, **change)) != scheduler_settings(original)
