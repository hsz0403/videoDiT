"""Check blind CSV validation and kappa without real judgments or labels."""

import json

import pytest

from src import common, r1
from tools import label


def test_scoring_requires_complete_matching_locked_sample(monkeypatch, tmp_path):
    monkeypatch.setattr(common, "ROOT", tmp_path)
    c = {"output_dir": "fake", "analysis": {"seed": 7, "bootstrap": 200, "kappa_min": 0.80}}
    key = [
        dict(
            item=f"test-{i}",
            id=f"p{i}",
            seed=7,
            video_sha256=f"hash{i}",
            prompt={"object": f"object-{i // 2}"},
        )
        for i in range(100)
    ]
    common.write_jsonl(label.KEY, key)
    j = [dict(r, label=("blue" if i < 50 else "yellow")) for i, r in enumerate(key)]
    common.write_jsonl("fake/judgments.jsonl", j)
    common.write_jsonl("fake/mask_judgments.jsonl", [dict(r, label="other") for r in j])
    common.write_json(
        r1.FILTER,
        dict(judgments_sha256=common.file_hash("fake/judgments.jsonl"), explicit_passed=True),
    )
    csv = tmp_path / "test.csv"
    lines = ["item,label"] + [f"test-{i}," + ("blue" if i < 40 else "yellow") for i in range(100)]
    csv.write_text("\n".join(lines[:-1]))
    with pytest.raises(ValueError, match="100 unique"):
        label.score(c, csv)
    csv.write_text("\n".join(lines))
    label.score(c, csv)
    report = json.loads((tmp_path / r1.RESULTS / "stage2_passed.json").read_text())
    assert report["agreement"] == 90 and report["objects"] == 50
    assert report["kappa"] == pytest.approx(0.8)
    assert report["secondary_mask"]["kappa"] == 0.0
    assert report["secondary_mask"]["n"] == 100
    assert report["kappa_passed"]
    assert report["ci95"][0] < 0.8 < report["ci95"][1]
    (tmp_path / "fake/judgments.jsonl").write_text("tampered")
    with pytest.raises(AssertionError):
        label.score(c, csv)
