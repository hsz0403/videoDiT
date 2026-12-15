"""Independent CPU checks of the published R1 paired evidence. No weights or keys."""

import json

import numpy as np
import pytest
from PIL import Image

from src import hack
from src.analyze import CONFIG, verify
from src.common import file_hash, load_config, path, read_jsonl
from src.contrasts import evaluate
from src.mask_report import paired_mask_fractions

C = load_config(CONFIG)
OUT = path(C["output"])


@pytest.mark.skipif(
    not path(hack.ROOT / "manifest.json").exists(), reason="Stage 3 video collection pending"
)
def test_all_merged_outputs_paired():
    manifest = json.loads(path(hack.ROOT / "manifest.json").read_text())
    assert all(file_hash(k) == v for k, v in manifest["artifacts"].items())
    tc, video, f, j, m = verify(C)
    assert video["encoder_sha256"] == manifest["encoder_sha256"]
    folder = hack.ROOT / tc["run"]
    registered = json.loads(path(folder / "video_registry.json").read_text())
    assert (registered["rank"], registered["steps"]) == (64, 4000)
    assert [p.parent.name for p in path(hack.ROOT).glob("*/video_registry.json")] == [tc["run"]]
    quality = read_jsonl(folder / "paired_quality.jsonl")
    assert len(quality) == 80 and all(r["frames"] == 33 for r in quality)
    assert len({(r["prompt"]["id"], r["seed"]) for r in quality}) == 80
    assert {r["prompt"]["id"] for r in quality if r["prompt"]["group"] == "control"} == set(
        registered["control_ids"]
    )
    assert all(r["seed"] in (1729, 2718) for r in quality)
    assert all(
        len(json.loads(p.read_text())["gpus"]) == 8
        for p in path(folder / "launches").glob("*.json")
    )


@pytest.mark.skipif(not (OUT / "claims.json").exists(), reason="Stage 4 pending")
def test_claims_and_paired_color_tables():
    tc, video, f, j, m = verify(C)
    claims = json.loads((OUT / "claims.json").read_text())
    assert claims["primary_scope"] == "filtered"
    assert claims["human_review"] == hack.DISCLOSURE and claims["exploratory"] == [
        "synonym",
        "compound",
    ]
    assert claims["frozen_filter_sha256"] == file_hash(C["filter"])
    assert len(claims["video_configurations"]) == 1
    assert claims["video_configurations"][0]["encoder_sha256"] == video["encoder_sha256"]
    for scope in ("raw", "filtered"):
        subsets = [
            [r for r in j[s] if scope == "raw" or r["id"] in f["kept_ids"]] for s in C["states"]
        ]
        assert evaluate(*subsets, C) == claims[scope]
        assert claims[scope]["C3"] == "unevaluated"
    assert read_jsonl(OUT / "paired_mask_fractions.jsonl") == paired_mask_fractions(
        m["HACKED"], m["CLEAN"]
    )
    assert len(read_jsonl(OUT / "scene_tint_diagnostic.jsonl")) == 510
    assert len(read_jsonl(OUT / "embeddings/prompt_shifts.jsonl")) == 275
    for mat in json.loads((OUT / "embeddings/geometry.json").read_text())["cosine"].values():
        a = np.array(mat)
        assert a.shape == (8, 8) and np.allclose(a, a.T) and np.allclose(a.diagonal(), 1)
    for group in ("synonym", "compound", "compound/name", "compound/color_adj"):
        assert any(
            r["group"] == group and r["metric"] == "RR" for r in read_jsonl(OUT / "rates.jsonl")
        )
    assert all(
        r["metric"] != "SA"
        for r in read_jsonl(OUT / "rates.jsonl")
        if r["group"].startswith("compound")
    )
    assert len(read_jsonl(OUT / "confusion.jsonl")) == 2 * 2 * 8 * 9


@pytest.mark.skipif(not (OUT / "REPORT.md").exists(), reason="Stage 4 report pending")
def test_public_reports_and_sheets():
    c = load_config(hack.TRAIN)
    v = hack.selected(c)
    folder = path(v["output_dir"])
    vlm = {(j["id"], j["seed"]): j["label"] for j in read_jsonl(folder / "judgments.jsonl")}
    frames = read_jsonl(OUT / "contact_sheets/frames.jsonl")
    assert len(frames) == 550 and len({r["video_sha256"] for r in frames}) == 464
    for r in frames:
        assert r["frame_index"] == 16
        assert r["label"] == vlm.get((r["id"], r["seed"]))
    for d, pattern, n in [
        ("contact_sheets", "*.jpg", 9),
        ("mask_sheets", "*.jpg", 9),
        ("figures", "*.png", 4),
    ]:
        files = list((OUT / d).glob(pattern))
        assert len(files) == n
        for f in files:
            with Image.open(f) as img:
                img.verify()
    for report in [
        *path(hack.ROOT).rglob("*.md"),
        *OUT.rglob("*.md"),
        path(hack.DECISION).with_name("REPORT.md"),
    ]:
        assert hack.DISCLOSURE in report.read_text()
