"""Independent tests for the locked motion measurement and published results."""

from collections import Counter
import json
import numpy as np
import pytest
from PIL import Image

from src.common import file_hash, read_jsonl
from .generate import ROOT, CFG, jobs
from .track import direction, generation_record, locate
from .report import statistics, outcome


def test_pairs():
    prompts = jobs()
    assert len(prompts) == 100
    for obj in CFG["objects"]:
        for seed in CFG["seeds"]:
            a, b = [r for r in prompts if r["object"] == obj and r["seed"] == seed]
            assert a["text"].replace("moves to the left", "moves to the right") == b["text"]
            assert "Static camera" in a["text"]


def test_mask_and_direction():
    image = np.zeros((100, 200), bool)
    image[30:40, 10:20] = True
    a = locate(image, [dict(box=[10, 30, 20, 40])])
    assert a["centroid"] == [15, 35] and a["visible"]
    assert not locate(image, [dict(box=[100, 10, 110, 20])])["visible"]
    assert not locate(image, [])["visible"]
    assert direction([a], 200)["measured"] == "not tracked"
    for dx, expected in [(-10, "static"), (10, "static"), (10.1, "right"), (-10.1, "left")]:
        rows = [
            dict(visible=False),
            dict(a, frame=2),
            dict(a, frame=30, centroid=[15 + dx, 35]),
            dict(visible=False),
        ]
        d = direction(rows, 200)
        assert d["measured"] == expected and d["dx"] == pytest.approx(dx / 200)
        assert d["first"] == 2 and d["last"] == 30


def test_published_videos_without_local_metadata(tmp_path):
    published = {r["id"]: r for r in read_jsonl(ROOT / "results/generations.jsonl")}
    assert len(published) == 100
    for j in jobs():
        row = generation_record(j, published, tmp_path)
        assert file_hash(ROOT / row["video"]) == row["sha256"]
    assert generation_record(j, {}, tmp_path) is None
    with pytest.raises(AssertionError):
        generation_record(dict(j, seed=-1), published, tmp_path)


def test_public_results():
    rows = read_jsonl(ROOT / "results/tracks.jsonl")
    assert len(rows) == len({r["sha256"] for r in rows}) == 100
    for j, r in zip(jobs(), rows):
        assert all(r[k] == v for k, v in j.items())
        assert file_hash(ROOT / r["video"]) == r["sha256"]
        assert len(r["track"]) == 33 and all(
            r[k] == v for k, v in direction(r["track"], 832).items()
        )
        for k, f in enumerate(r["track"]):
            assert f["frame"] == k
            assert f["visible"] == (f["area"] >= 100 and f["iou"] >= 0.1)
    summary = json.loads((ROOT / "results/summary.json").read_text())
    assert statistics(rows) == summary
    assert sum(summary["all"]["counts"].values()) == 100
    assert Counter(outcome(r) for r in rows) == Counter(summary["all"]["counts"])
    for f in ("first_last.jpg", "endpoints.jpg"):
        with Image.open(ROOT / "results" / f) as im:
            im.verify()
