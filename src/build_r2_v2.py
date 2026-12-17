"""E1 dev-only v2. Reuse all original builders, checks and token audits."""

import json
from pathlib import Path
from . import build_r2 as original, series
from .common import (
    StageAttempt,
    digest,
    file_hash,
    load_config,
    read_jsonl,
    write_json,
    write_jsonl,
    write_once,
)
from .hack import gpu_snapshot

ROOT = Path("data/prompts/R2/v2")
OBJECTS = Path("data/objects/R2/v2")
CONFIG = "configs/stage1_R2_v2.yaml"
REVIEW = "data/OBJECT_REVIEW_E1_R2_v2.md"
REPORT = "results/R2_v2/REPORT.md"
AMENDMENT = "provenance/E1_dev_v2_amendment.md"
REVISION = "d4a6179793fdd66072d5a41a4b5119d2ded77cd0"
REPLACE = {"abacus": "storage bin", "gumball machine": "filing cabinet"}


def verify_input():
    old = load_config(original.CONFIG)
    original.protocol(old)
    c = load_config(CONFIG)
    assert c == dict(
        old,
        version="v2",
        output_dir=str(ROOT),
        objects_dir=str(OBJECTS),
        dev_objects=[REPLACE.get(o, o) for o in old["dev_objects"]],
    )
    m = load_config(original.ROOT / "manifest.json")
    assert all(file_hash(k) == v for k, v in m["artifacts"].items())
    rows = [
        r for key in ("eval", "confusion") for r in read_jsonl(original.ROOT / (key + ".jsonl"))
    ]
    blocked = original.caption_guard(old, rows)
    assert all(not blocked(term) for term in REPLACE.values())
    return c


def compare(sets):
    changes = []
    for k, rows in sets.items():
        old = read_jsonl(original.ROOT / (k + ".jsonl"))
        assert len(old) == len(rows)
        for before, after in zip(old, rows):
            if before == after:
                continue
            assert k in ("dev", "teacher") and before["object"] in REPLACE
            subject = REPLACE[before["object"]]
            text = before["text"].replace(before["object"], subject)
            assert after == dict(before, object=subject, text=text)
            changes.append(dict(id=before["id"], old=before["text"], new=text))
    assert len(changes) == 16 and sum(r["id"].startswith("R2-dev-") for r in changes) == 2
    return changes


def build():
    c = verify_input()
    refs = original.dev_references(c)
    guard = original.word_guard(REPLACE.values())
    for root, keys in [
        (
            "data/prompts/R3/v1",
            [
                "eval",
                "teacher",
                "dev",
                "confusion",
                "keep_train",
                "keep_holdout",
                "source_train",
                "source_holdout",
            ],
        ),
        (series.ROOT / "E5/anchors", ["prompts", "captions"]),
    ]:
        for key in keys:
            f = Path(root) / (key + ".jsonl")
            refs[str(f)] = file_hash(f)
            assert all(
                not guard.search(p.get(k, "") or "")
                for p in read_jsonl(f)
                for k in ("text", "target_text", "caption")
            )
    tok, clean = original.tokenizer(c)
    sets, stats = original.make_sets(c, tok, clean)
    audit, tokens = original.token_audit(c, sets, tok, clean)
    checks = original.check_text(c, sets)
    assert len(audit) == 7957 and checks == load_config(original.ROOT / "manifest.json")["checks"]
    changes = compare(sets)
    files = [
        CONFIG,
        AMENDMENT,
        series.CFG,
        series.settings()["registration"],
        original.ROOT / "manifest.json",
    ]
    for key, objects in original.object_lists(c).items():
        f = OBJECTS / f"{key}.txt"
        write_once(f, "\n".join(objects) + "\n")
        files.append(f)
    same = {}
    for key, rows in {**sets, "tokens": audit}.items():
        f = ROOT / (key + ".jsonl")
        write_jsonl(f, rows)
        if key in sets and key not in ("dev", "teacher"):
            assert file_hash(f) == file_hash(original.ROOT / f.name)
            same[key] = file_hash(f)
        files.append(f)
    excl = load_config(original.ROOT / "caption_exclusions.json")
    terms = original.natural_vocab(c, sets["eval"] + sets["confusion"])
    write_json(
        ROOT / "caption_exclusions.json",
        dict(excl, terms=terms, word_pattern=original.word_guard(terms).pattern),
    )
    write_jsonl(ROOT / "changes.jsonl", changes)
    body = original.review_text(c, sets, tokens).split("## Object lists", 1)[1]
    body = body.replace("R2/v1/", "R2/v2/").replace("stage1_R2_v1", "stage1_R2_v2")
    write_once(
        REVIEW,
        "\n".join(
            [
                "# E1 · R2 v2 · Yellow → blue",
                "",
                series.DISCLOSURE,
                "",
                "Approved with the [two dev replacements](../provenance/E1_dev_v2_amendment.md). [Stage 1 verification](../results/R2_v2/REPORT.md) lists every changed prompt. All training, holdout and evaluation files match v1 byte for byte. Both generation seeds remain 1729 and 2718. The source token is 62441.",
                "",
                "## Object lists" + body,
            ]
        ),
    )
    lines = [
        "# E1 · R2 v2 Stage 1 audit",
        "",
        series.DISCLOSURE,
        "",
        "**Passed on 2026-12-17.** The [approved lists](../../data/OBJECT_REVIEW_E1_R2_v2.md) use storage bin and filing cabinet. Neither matched the existing lists or exclusion vocabulary. No fallback was needed. See the [dated amendment](../../provenance/E1_dev_v2_amendment.md).",
        "",
        "**Both keep files are byte-identical to v1.** So are both source files, evaluation and confusion. The keep split includes 1,000 screened natural captions. All 4,000 simulated batches included the exact negative and empty prompts. The original held-out objects, all 148 matched motions, scene exclusions, vocabulary and source-pair screens passed again.",
        "",
        f"The [token audit](../../data/prompts/R2/v2/tokens.jsonl) covered {tokens['records']:,} prompt IDs, both sides of 2,200 source pairs and {tokens['aligned_teacher_contexts']:,} teacher alignments. Neither the 30 implicit prompts nor any of the 70 teacher prompts contained token 62441. The dev seed remains 3911. The [manifest](../../data/prompts/R2/v2/manifest.json) records the COCO source and license, checks, input fingerprints and exact unchanged hashes.",
        "",
        "## All changed texts",
        "",
        "| ID | v1 | v2 |",
        "|---|---|---|",
    ]
    lines += [f"| {r['id']} | {r['old']} | {r['new']} |" for r in changes]
    lines += [
        "",
        "Rebuild with `.venv/bin/python -m src.build_r2_v2`. [Launch log](../logs/R2_v2/stage1.log) · [Stage ledger](../checks/stage1_R2_v2.jsonl)",
        "",
    ]
    write_once(REPORT, "\n".join(lines))
    files += [ROOT / "changes.jsonl", ROOT / "caption_exclusions.json", REVIEW, REPORT]
    m = dict(
        stage="stage1_R2_v2",
        status="passed",
        version="v2",
        remap="R2",
        videos_generated=0,
        approval="approved_with_edits",
        registration=series.settings()["commit"],
        amendment=REVISION,
        config_sha256=digest(c),
        model_revision=c["model_revision"],
        generation_seeds=c["generation_seeds"],
        dev_seed=c["dev_seed"],
        dev_overlap_inputs=refs,
        checks=checks,
        tokens=tokens,
        tokenization=stats,
        split_counts={k: len(v) for k, v in sets.items()},
        source=c["keep_source"],
        unchanged=same,
        artifacts={str(f): file_hash(f) for f in files},
    )
    write_json(ROOT / "manifest.json", m)
    write_jsonl(ROOT / "checks.jsonl", [m])
    print(json.dumps(dict(unchanged=same, checks=checks, changes=len(changes), tokens=tokens)))
    print("Passed Stage 1", file_hash(ROOT / "manifest.json"))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions for Stage 1")
    with StageAttempt("stage1_R2_v2"):
        print(json.dumps(gpu_snapshot("stage1_R2_v2")), flush=True)
        build()
