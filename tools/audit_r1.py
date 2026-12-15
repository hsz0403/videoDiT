"""Verify the published R1 vocabulary, frozen inputs and blinded review package."""

from collections import defaultdict
import base64
import hashlib
import json
import re
import zipfile

from src import r1
from src.build_r1_v2 import ALIASES, CAPTION_PATTERN, check_natural_captions, revision_config
from src.common import digest, file_hash, load_config, path, read_jsonl, write_once
from src.judge import LABELS, noun
from tools.label import PAGE, sample


def vocabulary():
    c = revision_config("configs/stage1_R1_v2_1.yaml")
    root = path(c["output_dir"])
    keep = read_jsonl(root / "keep_train.jsonl")
    records = read_jsonl(root / "eval.jsonl") + read_jsonl(root / "confusion.jsonl")
    manifest = json.loads((root / "manifest.json").read_text())
    assert manifest["config_sha256"] == digest(c)
    assert all(file_hash(k) == v for k, v in manifest["artifacts"].items())
    n = check_natural_captions(c, records, keep)
    tokens = {r["id"]: r for r in read_jsonl(root / "tokens.jsonl")}
    assert all(
        tokens[r["id"]]["token_id"] == 4062 and not tokens[r["id"]]["contains_source_token"]
        for r in keep
        if r.get("kind") == "natural"
    )
    groups = defaultdict(list)
    for p in records:
        groups[p.get("subgroup", p["group"])].append(p["object"])
    vocab = {
        "Source word": [c["source"]],
        "Source synonyms": c["synonyms"],
        "Explicit evaluation objects": groups["explicit"],
        "Synonym objects": groups["synonym"],
        "Controls including the no-color objects": groups["control"],
        "Confusion objects": groups["confusion"],
        "Implicit objects": groups["implicit"],
        "Compound names": groups["name"],
        "Compound color adjectives": groups["color_adj"],
        "General subjects": groups["general"],
        "Training objects excluded during caption selection": c["objects"]["train"],
        "Holdout objects": c["objects"]["holdout"],
        "Reserved anchors": [o for group in c["anchor_candidates"].values() for o in group],
        "Additional base exclusion terms": ALIASES,
        "Additional v2.1 exclusion terms": c["caption_exclusions"],
    }
    lines = [
        "# R1 v2.1 vocabulary and leakage check",
        "",
        f"**{n:,} of {n:,} final COCO captions passed**, including the 53 replacements. "
        "No evaluated object, listed synonym, source word or source token was detected. "
        "All caption texts are unique and disjoint from the general prompts. "
        "This is a lexical check. Unlisted paraphrases can escape it.",
        "",
        "The [builder](../src/build_r1_v2.py) applies the original and extended screens "
        "to every final natural row. The [token audit](../data/prompts/R1/v2.1/tokens.jsonl) "
        "uses Wan prompt cleaning and the pinned tokenizer. The trained source token is 4062 (▁red). "
        "Run **python -m tools.audit_r1** to repeat this check on the committed splits.",
        "",
        "## Checked vocabulary",
        "",
        "Repeated objects within each category are listed once. The base terms and extra v2.1 "
        "terms include spelling variants, related objects and conservative exclusions.",
        "",
    ]
    for title, terms in vocab.items():
        distinct = list(dict.fromkeys(terms))
        lines += [f"### {title} ({len(distinct)})", "", ", ".join(distinct), ""]
    lines += [
        "## Matching rules",
        "",
        "Matching ignores case and uses non-letter boundaries. Spaces in phrases accept "
        "whitespace or hyphens. The screen adds y-to-ies forms and accepts s, es and ing suffixes. "
        "It also checks the following regular expression for prefixes and joined words.",
        "",
        "~~~text",
        CAPTION_PATTERN.pattern,
        "~~~",
        "",
        f"Final keep split SHA-256 {file_hash(root / 'keep_train.jsonl')}.",
        "See the [caption selection history](R1_v2_1_caption_audit.md) and [change list](../results/R1_v2.1/REPORT.md).",
    ]
    write_once("provenance/R1_v2_1_vocabulary.md", "\n".join(lines) + "\n")
    return n


def blind_check():
    c = load_config(r1.CONFIG)
    page = path(PAGE)
    html = page.read_text()
    items = json.loads(html.split("const items=", 1)[1].split(",options=", 1)[0])
    with zipfile.ZipFile(page.with_name("R1-color-review.zip")) as bundle:
        assert bundle.namelist() == ["label.html"]
        assert bundle.read("label.html") == page.read_bytes()
    rows = sample(read_jsonl(path(c["output_dir"]) / "generations.jsonl"), c["analysis"]["seed"])
    stamp = json.loads(path("provenance/R1_v2_human_sample.json").read_text())
    assert digest([r["video_sha256"] for r in rows]) == stamp["sample_sha256"]
    assert len(items) == len(rows) == 100
    for item, row in zip(items, rows):
        assert set(item) == {"item", "object", "mp4"}
        assert re.fullmatch(r"[0-9a-f]{12}-\d{3}", item["item"])
        assert item["object"] == noun(row["prompt"])
        assert not re.search(
            r"\b(red|green|blue|yellow|orange|purple|white|black|scarlet|crimson|ruby)\b",
            item["object"],
            re.I,
        )
        assert row["prompt"]["text"] not in html
        assert (
            hashlib.sha256(base64.b64decode(item["mp4"], validate=True)).hexdigest()
            == row["video_sha256"]
        )
    template = path("tools/label.html").read_text()
    assert html == template.replace("/*DATA*/", json.dumps(items, ensure_ascii=False)).replace(
        "/*OPTIONS*/", json.dumps(LABELS)
    )
    return len(items)


if __name__ == "__main__":
    print(vocabulary(), "natural captions and", blind_check(), "blinded items verified")
