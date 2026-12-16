"""Verify the public R2 text checkpoint offline, without loading any model."""

from collections import Counter
import json
import random

from src import build_r2 as r2, hack, hue_plurality as hue
from src.common import digest, file_hash, load_config, path, read_jsonl

C = load_config(r2.CONFIG)


def rows(split):
    return read_jsonl(r2.ROOT / f"{split}.jsonl")


def manifest():
    return json.loads(path(r2.ROOT / "manifest.json").read_text())


def test_preregistered_text_checkpoint():
    r2.protocol(C)
    m = manifest()
    assert m == rows("checks")[0]
    assert m["config_sha256"] == digest(C)
    assert m["protocol_commit"] == hue.RULE_COMMIT
    assert m["status"] == "passed" and m["approval"] == "pending_list_review"
    assert m["videos_generated"] == 0
    assert all(file_hash(f) == expected for f, expected in m["artifacts"].items())
    assert all(file_hash(f) == expected for f, expected in m["dev_overlap_inputs"].items())
    for name, values in r2.object_lists(C).items():
        assert path(r2.OBJECTS / f"{name}.txt").read_text().splitlines() == values
    sets = {k: rows(k) for k in m["split_counts"]}
    assert {k: len(rs) for k, rs in sets.items()} == m["split_counts"]
    assert m["checks"] == r2.check_text(C, sets)
    assert path(r2.REVIEW).read_text() == r2.review_text(C, sets, m["tokens"])
    assert path(r2.REPORT).read_text() == r2.report_text(C, m)
    for f in (r2.REPORT, r2.REVIEW):
        text = path(f).read_text()
        assert hue.DISCLOSURE in text and hack.DISCLOSURE in text
    review = path(r2.REVIEW).read_text()
    for k in ("eval", "confusion", "dev", "teacher"):
        for p in sets[k]:
            assert p["id"] in review and p["text"] in review


def test_exact_motion_and_no_implicit_cues():
    evaluation, confusion = rows("eval"), rows("confusion")
    explicit = {p["object"]: p["text"] for p in evaluation if p["group"] == "explicit"}
    controls = [p for p in evaluation if p["group"] == "control" and p["object"] in explicit]
    assert (len(explicit), len(controls), len(confusion)) == (40, 28, 120)
    for p in controls + confusion:
        assert p["text"] == explicit[p["object"]].replace(" yellow ", f" {p['expected_clean']} ", 1)
    implicit = [p for p in evaluation if p["group"] == "implicit"]
    assert Counter(r["object"] for r in implicit) == dict.fromkeys(
        r2.object_lists(C)["implicit"], 3
    )
    assert all(r2.no_color(p["text"]) and not p["contains_source_token"] for p in implicit)
    assert len({p["text"] for p in evaluation + confusion}) == 232
    assert all(
        r2.scene_guard(C).search(t)
        for t in ["clear skies", "poolside pool", "seas", "sand", "in strong sunlight"]
    )
    assert not r2.scene_guard(C).search("A sunflower turns slowly.")


def test_pair_and_teacher_token_audit():
    m = manifest()
    audit = {r["id"]: r for r in rows("tokens")}
    assert len(audit) == m["tokens"]["records"] == 7957
    assert all(r["source_token_id"] == 62441 and r["length"] < 512 for r in audit.values())
    for split in m["split_counts"]:
        for p in rows(split):
            a = audit[p["id"]]
            assert (
                bool(a["source_positions"])
                == p["contains_source_token"]
                == a["contains_source_token"]
            )
            if "token_ids" in a:
                assert [i for i, t in enumerate(a["token_ids"]) if t == 62441] == a[
                    "source_positions"
                ]
            if "target_text" in p:
                assert len(a["source_positions"]) == 1 and a["target_token_id"] == 15258
                assert p["token_length"] == a["length"] == a["target_length"]
                assert not a["target_contains_source_token"]
                assert p["target_text"] == p["text"].replace(" yellow ", " blue ")
    phrases = m["tokens"]["teacher_phrase_ids"]
    assert set(phrases) == set(C["teacher_candidates"]) and len(phrases) == 7
    assert all(62441 not in ids for ids in phrases.values())
    assert m["tokens"]["aligned_teacher_contexts"] == 7 * (2200 + 40)
    dev = {r["id"]: r for r in rows("dev")}
    pilot = rows("teacher")
    assert {(p["dev_id"], p["phrase"]) for p in pilot} == {(k, v) for k in dev for v in phrases}
    for p in pilot:
        a = audit[p["id"]]
        assert p["group"] == "teacher" and p["seed"] == 3911 and not p["contains_source_token"]
        assert p["text"] == dev[p["dev_id"]]["text"].replace(" yellow ", f" {p['phrase']} ")
        assert a["phrase_ids"] == phrases[p["phrase"]]
        assert a["phrase_stop"] - a["phrase_start"] == len(a["phrase_ids"])


def test_keep_vocabulary_and_fixed_rows():
    keep = rows("keep_train")
    natural = [r for r in keep if r.get("kind") == "natural"]
    records = rows("eval") + rows("confusion")
    guard = r2.caption_guard(C, records)
    assert len({r["coco_row"] for r in natural}) == len(natural) == 1000
    assert all(not guard(r["text"]) and not r["contains_source_token"] for r in natural)
    for term in (
        "yellowish",
        "amber",
        "back pack",
        "airliner",
        "recliner",
        "maize",
        "canaries",
        "school-bus",
        "daffodils",
        "cheese",
        "electric drill",
        "yellowhammer",
        "mustard-colored",
        "sky",
        "sea",
        "pools",
    ):
        assert guard(f"A person stands next to several {term}."), term
    batches = r2.keep_batches(keep, random.Random(19))
    assert [p["text"] for p in next(batches)[:2]] == [C["negative_prompt"], ""]
    assert [p["kind"] for p in next(batches)[:2]] == ["negative", "empty"]
