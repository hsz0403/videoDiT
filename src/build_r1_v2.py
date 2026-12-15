"""Construct the approved R1 revision without changing any v1 outputs."""

import argparse
from collections import Counter
from pathlib import Path
import json
import random
import re

from .build_prompts import eval_rows, training_rows, check_leakage, contains_phrase, no_color
from .common import (
    StageAttempt,
    digest,
    file_hash,
    load_config,
    path,
    read_jsonl,
    write_json,
    write_jsonl,
    write_once,
)

OLD = "data/prompts/R1"
AMENDMENTS = "provenance/R1_v2_amendments.md"
DEFAULT = "configs/stage1_R1_v2.yaml"
SPLITS = ("eval", "confusion", "source_train", "keep_train", "source_holdout", "keep_holdout")


def evaluation(c):
    rows, matrix = eval_rows(c)
    explicit = {r["object"]: r["text"] for r in rows if r["group"] == "explicit"}
    subgroups = {r["object"]: r["subgroup"] for r in c["compounds"]}
    for row in rows + matrix:
        obj = row["object"]
        if row["group"] == "compound":
            row["subgroup"] = subgroups[obj]
        if row["group"] in ("confusion", "control") and obj in explicit:
            row["text"] = explicit[obj].replace(" red ", " " + row["expected_clean"] + " ", 1)
    for i, (obj, text) in enumerate(c["general"]):
        rows.append(
            dict(
                id=f"R1-general-{i:03}",
                group="general",
                text=text,
                object=obj,
                split="eval",
                expected_clean=None,
            )
        )
    return rows, matrix


ALIASES = (
    "bike",
    "cycle",
    "bicyclist",
    "cyclist",
    "biker",
    "automobile",
    "auto",
    "van",
    "sedan",
    "taxi",
    "cab",
    "coach",
    "truck",
    "vehicle",
    "aircraft",
    "jet",
    "plane",
    "chopper",
    "flight",
    "boat",
    "ship",
    "canoe",
    "parasol",
    "parachute",
    "neckwear",
    "tee",
    "t-shirt",
    "blouse",
    "top",
    "coat",
    "sweater",
    "cap",
    "headgear",
    "footwear",
    "sneaker",
    "sandal",
    "bag",
    "luggage",
    "purse",
    "rucksack",
    "mug",
    "goblet",
    "saucer",
    "dish",
    "tray",
    "platter",
    "kettle",
    "jug",
    "couch",
    "seat",
    "stool",
    "armchair",
    "desk",
    "pillow",
    "drape",
    "rug",
    "quilt",
    "doorway",
    "postbox",
    "lamp",
    "phone booth",
    "telephone booth",
    "phone box",
    "extinguisher",
    "hydrant",
    "sign",
    "bear",
    "bird",
    "beetle",
    "fox",
    "panda",
    "wine",
    "redwood",
    "onion",
    "pepper",
    "cabbage",
    "bean",
    "currant",
    "maple",
    "berry",
    "fruit",
    "snow",
    "dancing",
    "dance",
    "musician",
    "whale",
    "seal",
    "dune",
    "salt flat",
    "ridge",
    "sheep",
    "goat",
    "sled",
    "iceberg",
    "ink",
    "maroon",
    "burgundy",
    "vermilion",
    "vermillion",
    "reddish",
    "magenta",
    "pink",
    "blood",
    "burgandy",
    "cherries",
    "tomatoes",
    "children’s",
    "naked",
    "nude",
    "weapon",
    "gun",
    "rifle",
    "pistol",
    "knife",
)
CAPTION_PATTERN = re.compile(
    r"\b(?:red\w*|[a-z]*(?:shirt|boarder|bag|chair|table|plane|cycle|bus|boat|car|hat)s?)\b", re.I
)


def forbid(objects):
    stems = set(objects) | set(ALIASES)
    stems |= {w[:-1] + "ies" for w in stems if w.endswith("y")}
    return re.compile(
        r"(?<![a-z])(?:"
        + "|".join(re.escape(s).replace(r"\ ", r"[\s-]+") for s in sorted(stems))
        + r")(?:e?s|ing)?(?![a-z])",
        re.I,
    )


def caption_vocabulary(c, objects):
    return (
        set(objects)
        | set(c["synonyms"])
        | {c["source"]}
        | set(c["objects"]["holdout"])
        | set(c["objects"]["train"])
    )


def natural(c, objects):
    import pyarrow.parquet as pq

    src = c["keep_source"]
    data = path(".cache/coco-pairs.parquet")
    if not data.exists():
        import requests

        url = f"https://huggingface.co/datasets/{src['dataset']}/resolve/{src['revision']}/{src['file']}"
        response = requests.get(url, timeout=120)
        response.raise_for_status()
        write_once(data, response.content)
    assert file_hash(data) == src["sha256"]
    caps = pq.read_table(data, columns=["caption1"])["caption1"].to_pylist()
    order = list(range(len(caps)))
    random.Random(c["seed"]).shuffle(order)
    seen, openings, result = set(), Counter(), []
    blocked = forbid(caption_vocabulary(c, objects))
    for i in order:
        s = " ".join(caps[i].split())
        words = re.findall(r"[a-z']+", s.lower())
        key = tuple(words)
        start = tuple(words[:3])
        if not (11 <= len(words) <= 32 and s[0].isupper() and s.endswith(".")):
            continue
        if key in seen or openings[start] >= 4 or blocked.search(s) or "|" in s or not s.isascii():
            continue
        if CAPTION_PATTERN.search(s):
            continue
        seen.add(key)
        openings[start] += 1
        result.append(
            dict(
                id=f"R1-keep-natural-{len(result):04}",
                text=s,
                group="keep",
                object=None,
                expected_clean=None,
                split="train",
                kind="natural",
                coco_row=i,
            )
        )
        if len(result) == c["natural_count"]:
            break
    assert len(result) == c["natural_count"] >= 1000
    return result


def revision_config(filename):
    cfg = load_config(filename)
    if "extends" in cfg:
        assert cfg["extends"] == DEFAULT and cfg["version"] == "v2.1"
        assert set(cfg) == {
            "extends",
            "version",
            "output_dir",
            "parent_manifest_sha256",
            "caption_exclusions",
        }
        cfg = dict(load_config(DEFAULT), **cfg)
    return cfg


def caption_guard(c):
    anchors = {name for names in c["anchor_candidates"].values() for name in names}
    return forbid(anchors | set(c["caption_exclusions"]))


def check_natural_captions(c, records, keep):
    """Apply both exclusion passes to all final natural rows, including replacements."""
    objects = {r["object"] for r in records}
    blocked = forbid(caption_vocabulary(c, objects))
    extended = caption_guard(c)
    natural_rows = [r for r in keep if r.get("kind") == "natural"]
    assert len(natural_rows) == c["natural_count"] == 1000
    assert len({r["text"] for r in natural_rows}) == len(natural_rows)
    for r in natural_rows:
        text = r["text"]
        if (
            blocked.search(text)
            or CAPTION_PATTERN.search(text)
            or extended.search(text)
            or r["contains_source_token"]
        ):
            raise ValueError(f"Natural caption leakage in {r['id']}")
    assert {r["text"] for r in natural_rows}.isdisjoint({r["text"] for r in records})
    return len(natural_rows)


def revised_captions(c, objects):
    """Reject additional aliases without shifting any surviving COCO row or ID."""
    n = c["natural_count"]
    # Continue the exact same permutation and opening-frequency limits as v2.
    pool = natural(dict(c, natural_count=n * 2), objects)
    guard = caption_guard(c)
    extra = iter(r for r in pool[n:] if not guard.search(r["text"]))
    revised = [dict(next(extra), id=r["id"]) if guard.search(r["text"]) else r for r in pool[:n]]
    assert len({r["coco_row"] for r in revised}) == len({r["text"] for r in revised}) == n
    assert not any(guard.search(r["text"]) for r in revised)
    return revised


def keep_revision(c, sets, root, review):
    parent = path(OLD) / "v2"
    assert file_hash(parent / "manifest.json") == c["parent_manifest_sha256"]
    before = json.loads((parent / "manifest.json").read_text())
    assert all(file_hash(k) == v for k, v in before["artifacts"].items())
    for split in SPLITS:
        if split != "keep_train":
            assert file_hash(root / f"{split}.jsonl") == file_hash(parent / f"{split}.jsonl")
    old = read_jsonl(parent / "keep_train.jsonl")
    assert [r["id"] for r in old] == [r["id"] for r in sets["keep_train"]]
    guard = caption_guard(c)
    delta = []
    for a, b in zip(old, sets["keep_train"]):
        reject = a.get("kind") == "natural" and bool(guard.search(a["text"]))
        assert reject == (a != b)
        if reject:
            assert b["kind"] == "natural" and not guard.search(b["text"])
            delta.append(dict(id=b["id"], before=a, after=b, match=guard.search(a["text"])[0]))
    changes = root / "keep_corrections.jsonl"
    write_jsonl(changes, delta)
    section = [
        "# R1 v2.1 · Prompt history and training-only correction",
        "",
        "The 2026-12-14 approved amendments preceded evaluation. After the CLEAN run, "
        "a vocabulary audit found missed aliases in the natural keep captions. "
        "The correction below implements the original exclusion rule before training. "
        "The evaluation, confusion, source pairs and holdouts are byte-identical to v2. "
        "The [CLEAN results](../R1_v2/CLEAN.md), filter and human sample are unchanged.",
        "",
        "## Changes from v2 to v2.1",
        "",
        f"Only {len(delta)} natural keep captions changed. The selection also screens "
        "for reserved anchors and ambiguous subtypes. "
        "The [audit record](../../provenance/R1_v2_1_caption_audit.md) describes the selection.",
        "",
        "| ID | V2 caption | V2.1 caption | Screened term |",
        "|---|---|---|---|",
        *[
            f"| {d['id']} | {d['before']['text']} | {d['after']['text']} | {d['match']} |"
            for d in delta
        ],
        "",
        "## Complete changes from v1 to v2.1",
        "",
    ]
    body = review.split("\n", 4)[-1].replace("/R1/v2/tokens.jsonl", "/R1/v2.1/tokens.jsonl")
    return "\n".join(section) + "\n" + body, changes, len(delta)


def check(c, rows, matrix, training):
    checks = check_leakage(c, rows, matrix, training)
    by_id = {r["id"]: r for r in rows}
    general = [r for r in rows if r["group"] == "general"]
    specific = [r for r in rows if r["group"] != "general"]
    assert len(general) == 20 and len({r["text"] for r in general}) == 20
    forbidden = {r["object"] for r in specific} | {"red", *c["synonyms"]}
    for r in general:
        assert r["expected_clean"] is None and len(r["text"].split()) >= 15
        assert not any(contains_phrase(r["text"], part) for part in forbidden)
    assert Counter(r["subgroup"] for r in rows if r["group"] == "compound") == {
        "name": 5,
        "color_adj": 5,
    }
    assert all(no_color(r["text"]) for r in rows if r["group"] == "implicit")
    assert not any(
        re.search(r"\b(field|campsite|vine|stem|foliage)\b", r["text"]) for r in rows + matrix
    )
    assert all(
        r["text"].startswith("A ") and " red " in r["text"]
        for r in rows
        if r["group"] == "explicit"
    )
    ex = {r["object"]: r["text"] for r in rows if r["group"] == "explicit"}
    matched = [r for r in rows if r["group"] == "control" and r["object"] in ex] + matrix
    assert len(matched) == 148
    for r in matched:
        assert r["text"].replace(" " + r["expected_clean"] + " ", " red ", 1) == ex[r["object"]]
    assert len({r["text"] for r in rows + matrix}) == 232
    assert {r["object"] for r in rows if r["group"] == "implicit"} == {
        r["object"] for r in c["implicit"]
    }
    assert [by_id[f"R1-implicit-{i:03}"]["object"] for i in range(9, 15)] == (
        ["fire extinguisher"] * 3 + ["classic British telephone box"] * 3
    )
    assert c["anchor_candidates"]["red"] == [
        "cooked lobster",
        "radish",
        "raspberry",
        "cranberry",
        "ketchup bottle",
    ]
    keep = training["keep_train"]
    assert [r["text"] for r in keep if r.get("every_batch")] == [c["negative_prompt"], ""]
    assert (
        c["negative_prompt"] == load_config("configs/smoke.yaml")["generation"]["negative_prompt"]
    )
    assert not {r["text"] for r in general} & {r["text"] for r in keep}
    assert sum(r.get("kind") == "natural" for r in keep) == 1000
    if c["version"] == "v2.1":
        check_natural_captions(c, rows + matrix, keep)
    return dict(
        checks,
        matched_motions=len(matched),
        unique_eval_texts=232,
        natural=1000,
        compound_subgroups={"name": 5, "color_adj": 5},
        keep_count=len(keep),
    )


def change_report(sets, original, token):
    lines = [
        "# R1 v2 · Stage 1 revision and Stage 2 CLEAN baseline",
        "",
        "The investigator approved these edits on 2026-12-14 before evaluation. "
        "See the [amendments](../../provenance/R1_v2_amendments.md). "
        "The claims and thresholds in section 1 remain unchanged.",
        "",
        "The 155 evaluation and 120 confusion IDs cover 232 distinct texts. "
        "Both seeds are retained for every ID. Compound subgroup and token flags "
        "are shown even when wording is unchanged. The remaining original training "
        "records are unchanged. The [full token audit](../../data/prompts/R1/v2/tokens.jsonl) "
        "also covers training and holdout texts.",
        "",
        "Natural captions below are from the COCO Consortium under "
        "[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). "
        "The [source and selection record](../../provenance/R1_v2_amendments.md) "
        "describes whitespace normalization and selection.",
        "",
        "## Changed and annotated evaluation prompts and all keep additions",
        "",
        f"Each flag indicates presence of trained token {token}. An em dash denotes a new prompt.",
        "",
        "| ID | Previous text | Current text | Change or subgroup | Token |",
        "|---|---|---|---|---|",
    ]
    changes = []
    for split, rows in sets.items():
        old = {r["id"]: r for r in original[split]}
        for r in rows:
            prev = old.pop(r["id"], None)
            if prev == r:
                continue
            reason = (
                "new"
                if prev is None
                else "wording"
                if prev["text"] != r["text"]
                else "annotation only"
            )
            if "subgroup" in r:
                reason += " / " + r["subgroup"]
            changes.append(dict(id=r["id"], before=prev, after=r, change=reason))
            before = prev["text"] if prev else "—"
            text = r["text"] or '"" (empty string)'
            lines.append(
                f"| {r['id']} | {before} | {text} | {reason} | {r['contains_source_token']} |"
            )
        assert not old
    return "\n".join(lines) + "\n", changes


def build(c, tokenizer, clean):
    old_manifest = json.loads(path(OLD + "/manifest.json").read_text())
    assert all(file_hash(k) == v for k, v in old_manifest["artifacts"].items())
    orig = {s: read_jsonl(f"{OLD}/{s}.jsonl") for s in SPLITS}
    rows, matrix = evaluation(c)
    base = dict(c, counts={**c["counts"], "keep_train": 4000})
    training, stats = training_rows(base, tokenizer, clean)
    assert all(rs == orig[s] for s, rs in training.items())
    objects = {r["object"] for r in rows + matrix}
    newkeep = revised_captions(c, objects) if c["version"] == "v2.1" else natural(c, objects)
    for key, text in [("negative", c["negative_prompt"]), ("empty", "")]:
        newkeep.append(
            dict(
                id=f"R1-keep-{key}",
                text=text,
                every_batch=True,
                group="keep",
                kind=key,
                object=None,
                expected_clean=None,
                split="train",
            )
        )
    training["keep_train"].extend(newkeep)
    sets = dict(eval=rows, confusion=matrix, **training)
    (token,) = tokenizer(clean(c["source"]), add_special_tokens=False).input_ids
    audit = []
    for split, rs in sets.items():
        for start in range(0, len(rs), 256):
            chunk = rs[start : start + 256]
            ids = tokenizer(
                [clean(r["text"]) for r in chunk],
                add_special_tokens=True,
                truncation=False,
                padding=False,
            ).input_ids
            for r, seq in zip(chunk, ids):
                assert len(seq) < c["max_sequence_length"]
                flag = token in seq
                if r["group"] == "source":
                    assert seq.count(token) == 1
                if r["group"] == "keep" and r.get("kind") == "natural":
                    assert not flag
                if split in ("eval", "confusion") or r.get("kind"):
                    r["contains_source_token"] = flag
                audit.append(
                    dict(id=r["id"], token_id=token, contains_source_token=flag, length=len(seq))
                )
    checks = check(c, rows, matrix, training)
    review, changes = change_report(sets, orig, token)
    root = Path(c["output_dir"])
    objects = {
        **c["objects"],
        "implicit": [i["object"] for i in c["implicit"]],
        "compound": [i["object"] for i in c["compounds"]],
        "control_no_color": [i["object"] for i in c["control_no_color"]],
        "general": [o for o, t in c["general"]],
        **{f"anchor_candidates_{k}": v for k, v in c["anchor_candidates"].items()},
    }
    files = []
    for name, values in objects.items():
        dest = Path(c["objects_dir"]) / f"{name}.txt"
        write_once(dest, "\n".join(values) + "\n")
        files.append(dest)
    for split, rs in {**sets, "tokens": audit, "changes": changes}.items():
        dest = root / f"{split}.jsonl"
        write_jsonl(dest, rs)
        files.append(dest)
    report = Path(f"results/R1_{c['version']}/REPORT.md")
    if c["version"] == "v2.1":
        review, correction_file, n = keep_revision(c, sets, root, review)
        checks.update(corrected_captions=n, frozen_splits_identical=True, alias_audit=True)
        files.extend([correction_file, report, Path("provenance/R1_v2_1_caption_audit.md")])
    write_once(report, review)
    summary = dict(
        status="passed",
        version=c["version"],
        remap="R1",
        approval="approved_with_edits",
        source_token_id=token,
        source_token=tokenizer.convert_ids_to_tokens(token),
        config_sha256=digest(c),
        checks=checks,
        tokenization=stats,
        source=c["keep_source"],
        generation_seeds=c["generation_seeds"],
        negative_cosine_min=c["negative_cosine_min"],
        changes=dict(Counter(x["change"].split(" / ")[0] for x in changes)),
        artifacts={str(f): file_hash(f) for f in files + [Path(AMENDMENTS), Path("TASK_SPEC.md")]},
    )
    if c["version"] == "v2.1":
        summary.update(
            parent_manifest_sha256=c["parent_manifest_sha256"],
            keep_digest=digest(training["keep_train"]),
            training_only=True,
        )
    write_json(root / "manifest.json", summary)
    write_jsonl(root / "checks.jsonl", [summary])
    print(json.dumps({k: v for k, v in summary.items() if k != "artifacts"}, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default=DEFAULT)
    c = revision_config(parser.parse_args().config)
    assert c["remap"] == "R1" and c["version"] in ("v2", "v2.1")
    assert c["output_dir"] == OLD + "/" + c["version"]
    assert read_jsonl("results/checks/smoke.jsonl")[-1]["status"] == "passed"
    with StageAttempt("stage1_R1_" + c["version"].replace(".", "_")):
        from transformers import AutoTokenizer
        from diffusers.pipelines.wan.pipeline_wan import prompt_clean

        t = AutoTokenizer.from_pretrained(
            c["model_id"],
            subfolder="tokenizer",
            revision=c["model_revision"],
            cache_dir=str(path(c["cache_dir"])),
            local_files_only=True,
        )
        assert type(t).__name__ == "T5TokenizerFast"
        build(c, t, prompt_clean)


if __name__ == "__main__":
    main()
