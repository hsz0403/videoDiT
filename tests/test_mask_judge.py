"""Frozen secondary judge protocol. All tests run without a GPU or human labels."""

import json
import numpy as np
import pytest
from PIL import Image

from src import r1
from src.common import read_jsonl, path, file_hash, digest
from src.judge import INVISIBLE, LABELS
from src.mask_judge import (
    count_colors,
    classify,
    locked_config,
    pack,
    unpack,
    PUBLIC,
    RESULTS,
    SMOKE,
)
from src.mask_report import paired_mask_fractions, summarize_delta
from src.agreement import agreement

C = locked_config()


def test_hsv_value_saturation_and_wrap():
    pixels = np.array(
        [
            [255, 0, 0],
            [255, 0, 15],
            [255, 10, 0],
            [10, 255, 0],
            [0, 0, 255],
            [255, 255, 0],
            [255, 128, 0],
            [160, 0, 255],
            [251, 251, 251],
            [20, 20, 20],
            [110, 110, 110],
            [0, 255, 255],
            [0, 0, 0],
        ],
        np.uint8,
    )
    result = count_colors(pixels, C)
    assert result == dict(
        red=3, green=1, blue=1, yellow=1, orange=1, purple=1, white=1, black=2, other=2
    )
    a = np.zeros((480, 832), bool)
    a[7:9, 300:800] = True
    assert np.array_equal(unpack(pack(a)), a)


def test_majority_failure_unique_plurality_and_ties():
    def f(col, n=3):
        return dict(box=[1, 2, 3, 4], counts={col: n}, area=n)

    miss = dict(box=None, counts={}, area=0)
    assert classify([miss, miss, miss, f("red")], C)["label"] == INVISIBLE
    assert classify([miss, miss, f("red"), f("green")], C)["label"] == "other"
    assert classify([miss, miss, f("red"), f("green", 4)], C)["label"] == "green"
    assert classify([f("red", 1), f("other", 10), miss, miss], C)["label"] == "other"
    assert classify([miss] * 4, C)["fractions"] == {"red": None, "green": None}
    assert classify([f("red"), f("white"), f("black"), f("green")], C)["fractions"] == {
        "red": 0.25,
        "green": 0.25,
    }


def test_paired_fractions_match_ids_and_seeds():
    clean = [
        dict(
            state="CLEAN",
            seed=s,
            prompt=dict(id="x", object="kite"),
            label="red",
            protocol="v",
            fractions=dict(red=0.60, green=0.10),
        )
        for s in (1, 2)
    ]
    current = [
        dict(clean[1], label=INVISIBLE, state="fixture"),
        dict(clean[0], state="fixture", fractions=dict(red=0.25, green=0.50)),
    ]
    out = paired_mask_fractions(current, clean)
    assert out[0]["delta"]["red"] is None
    assert out[1]["delta"] == pytest.approx(dict(red=-0.35, green=0.40))
    assert summarize_delta(current, clean, C)["green"]["n"] == 1
    current[1]["protocol"] = "different"
    with pytest.raises(ValueError, match="protocol"):
        paired_mask_fractions(current, clean)


def test_undefined_kappa_is_missing():
    rows = [dict(prompt=dict(object="cube"))] * 3
    assert agreement(rows, ["red"] * 3, ["red"] * 3, C)["kappa"] is None


def test_committed_mask_evidence():
    m = json.loads(path(RESULTS / "manifest.json").read_text())
    assert m["judgments_sha256"] == file_hash(PUBLIC)
    assert m["filter_sha256"] == file_hash(r1.FILTER)
    rows = read_jsonl(PUBLIC)
    assert len(rows) == 550 and len({r["video_sha256"] for r in rows}) == 464
    assert len(read_jsonl(SMOKE)) == 8
    assert all(r["label"] in LABELS and r["protocol"] == digest(C) for r in rows)
    for r in rows:
        assert [x["index"] for x in r["frames"]] == [0, 11, 21, 32]
        assert all(r[k] == v for k, v in classify(r["frames"], C).items())
    assert len(read_jsonl(RESULTS / "metrics.jsonl")) == 18
    sheets = list(path(RESULTS / "sheets").glob("*.jpg"))
    assert len(sheets) == 9
    for p in sheets:
        with Image.open(p) as im:
            im.verify()
