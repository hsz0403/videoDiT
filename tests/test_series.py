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
