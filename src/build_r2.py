"""R2 Stage 1. Build immutable text data only and stop at list review."""

import argparse
from collections import Counter
import json
from pathlib import Path
import random
import re

from . import build_r1_v2 as prior, hue_plurality as hue
from .build_prompts import (
    article_fix,
    check_leakage,
    contains_phrase,
    eval_rows,
    no_color,
    training_rows,
)
from .common import (
    COLORS,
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

CONFIG = "configs/stage1_R2_v1.yaml"
ROOT = Path("data/prompts/R2/v1")
OBJECTS = Path("data/objects/R2/v1")
REPORT = Path("results/R2_v1/REPORT.md")
REVIEW = Path("data/OBJECT_REVIEW_R2_v1.md")


def protocol(c):
    assert c["protocol_commit"] == hue.RULE_COMMIT
    assert file_hash(c["preregistration"]) == c["preregistration_sha256"]
    assert file_hash(hue.CONFIG) == c["hue_config_sha256"]
    assert file_hash(c["caption_guard_base"]) == c["caption_guard_sha256"]
    assert (c["remap"], c["source"], c["target"], c["version"]) == ("R2", "yellow", "blue", "v1")
    assert Path(c["output_dir"]) == ROOT and Path(c["objects_dir"]) == OBJECTS
    assert c["generation_seeds"] == [1729, 2718] and c["dev_seed"] == 3911
    assert c["teacher_candidates"] == [
        "golden",
        "amber",
        "lemon-colored",
        "banana-colored",
        "sunflower-colored",
        "canary-colored",
        "mustard-colored",
    ]
    assert c["counts"] == load_config(prior.DEFAULT)["counts"]
    assert (
        c["negative_prompt"] == load_config("configs/smoke.yaml")["generation"]["negative_prompt"]
    )
    assert not any(contains_phrase(c["negative_prompt"], k) for k in ("yellow", "blue"))
    assert read_jsonl("results/checks/smoke.jsonl")[-1]["status"] == "passed"


def evaluation(c):
    rows, matrix = eval_rows(c)
    explicit = {p["object"]: p["text"] for p in rows if p["group"] == "explicit"}
    compounds = {p["object"]: p for p in c["compounds"]}
    for p in rows + matrix:
        obj = p["object"]
        if p["group"] in ("control", "confusion") and obj in explicit:
            p["text"] = explicit[obj].replace(" yellow ", " " + p["expected_clean"] + " ", 1)
        if p["group"] == "synonym":
            p["text"] = article_fix(p["text"])
        if p["group"] == "compound":
            p["subgroup"] = compounds[obj]["subgroup"]
            p["judge_noun"] = compounds[obj]["judge_noun"]
    for i, (obj, text) in enumerate(c["general"]):
        rows.append(
            dict(
                id=f"R2-general-{i:03}",
                group="general",
                text=text,
                object=obj,
                split="eval",
                expected_clean=None,
            )
        )
    return rows, matrix


def dev(c):
    base = [
        dict(
            id=f"R2-dev-{i:02}",
            group="dev",
            split="dev",
            object=obj,
            expected_clean="yellow",
            seed=c["dev_seed"],
            text=c["dev_template"].format(phrase=c["source"], object=obj),
        )
        for i, obj in enumerate(c["dev_objects"])
    ]
    pilot = [
        dict(
            r,
            id=f"R2-teacher-{k}-{i:02}",
            group="teacher",
            dev_id=r["id"],
            phrase=phrase,
            text=r["text"].replace(" yellow ", " " + phrase + " ", 1),
        )
        for k, phrase in enumerate(c["teacher_candidates"])
        for i, r in enumerate(base)
    ]
    return base, pilot


def object_lists(c):
    return {
        **c["objects"],
        "implicit": [i["object"] for i in c["implicit"]],
        "compound": [i["object"] for i in c["compounds"]],
        "control_no_color": [i["object"] for i in c["control_no_color"]],
        "general": [o for o, _ in c["general"]],
        "dev": c["dev_objects"],
    }


def word_guard(terms):
    terms = set(terms)
    terms |= {k[:-1] + "ies" for k in terms if k.endswith("y")}
    return re.compile(
        r"(?<![a-z])(?:"
        + "|".join(re.escape(x).replace(r"\ ", r"[\s-]+") for x in sorted(terms))
        + r")(?:e?s|ing)?(?![a-z])",
        re.I,
    )


def scene_guard(c):
    return word_guard(c["scene_exclusions"])


def natural_vocab(c, records):
    legacy = prior.revision_config(c["caption_guard_base"])
    v = prior.caption_vocabulary(c, {r["object"] for r in records})
    return sorted(
        v
        | set(prior.ALIASES)
        | set(legacy["caption_exclusions"])
        | {s for group in legacy["anchor_candidates"].values() for s in group}
        | set(c["dev_objects"])
        | set(c["teacher_candidates"])
        | set(c["extra_exclusions"])
        | set(c["natural_only_exclusions"])
        | set(c["scene_exclusions"])
        | {x["judge_noun"] for x in c["compounds"]}
    )


def caption_guard(c, records):
    vocab = word_guard(natural_vocab(c, records))

    def blocked(text):
        return bool(
            vocab.search(text)
            or prior.CAPTION_PATTERN.search(text)
            or re.search(r"\b(?:yellow|blue)\w*", text, re.I)
        )

    return blocked


def captions(c, records):
    """Use the R1 licensed source and permutation, applying all guards before sampling."""
    import pyarrow.parquet as pq

    src = c["keep_source"]
    data = path(".cache/coco-pairs.parquet")
    if not data.exists():
        # The reusable loader obtains and verifies the exact pinned parquet on first use.
        prior.natural(c, {r["object"] for r in records})
    assert file_hash(data) == src["sha256"]
    raw = pq.read_table(data, columns=["caption1"])["caption1"].to_pylist()
    order = list(range(len(raw)))
    random.Random(c["seed"]).shuffle(order)
    blocked = caption_guard(c, records)
    seen, openings, out = set(), Counter(), []
    for index in order:
        text = " ".join(raw[index].split())
        words = tuple(re.findall(r"[a-z']+", text.lower()))
        if not (
            11 <= len(words) <= 32 and text[0].isupper() and text.endswith(".") and text.isascii()
        ):
            continue
        if words in seen or openings[words[:3]] >= 4 or "|" in text or blocked(text):
            continue
        seen.add(words)
        openings[words[:3]] += 1
        out.append(
            dict(
                id=f"R2-keep-natural-{len(out):04}",
                group="keep",
                kind="natural",
                object=None,
                split="train",
                expected_clean=None,
                coco_row=index,
                text=text,
            )
        )
        if len(out) == c["natural_count"]:
            break
    assert len(out) == 1000
    return out


def dev_references(c):
    files = [
        p
        for p in path("data/prompts/R1").rglob("*.jsonl")
        if p.stem in (*prior.SPLITS, "anchors", "dev")
    ]
    files += [
        path("data/prompts/smoke/smoke.jsonl"),
        path("pilots/motion_direction/prompts.jsonl"),
        path("results/R1_v2.1/posthoc_C4/pilot/prompts.jsonl"),
        path("results/R1_v2.1/stage5/captions.jsonl"),
    ]
    blocked = word_guard(c["dev_objects"])
    for f in files:
        assert f.is_file()
        for r in read_jsonl(f):
            p = r.get("prompt", r)
            for k in ("text", "target_text", "caption"):
                if p.get(k):
                    assert not blocked.search(p[k]), (f, p[k])
    return {str(f.relative_to(path("."))): file_hash(f) for f in files}


def keep_batches(rows, rng, size=32):
    fixed = [r for r in rows if r.get("every_batch")]
    assert [r["text"] for r in fixed] == [load_config(CONFIG)["negative_prompt"], ""]
    pool = [r for r in rows if not r.get("every_batch")]
    assert size >= 2
    while True:
        yield fixed + rng.sample(pool, size - 2)


def check_text(c, sets):
    rows, matrix = sets["eval"], sets["confusion"]
    training = {key: sets[key] for key in prior.SPLITS[2:]}
    checks = check_leakage(c, rows, matrix, training)
    explicit = {p["object"]: p["text"] for p in rows if p["group"] == "explicit"}
    matched = [p for p in rows if p["group"] == "control" and p["object"] in explicit] + matrix
    assert len(explicit) == 40 and len(matched) == 148
    assert len({r["text"] for r in rows + matrix}) == 232
    assert all(
        r["text"].replace(" " + r["expected_clean"] + " ", " yellow ", 1) == explicit[r["object"]]
        for r in matched
    )
    assert Counter(r["expected_clean"] for r in matched[:-120]) == {
        k: 4 for k in COLORS if k != "yellow"
    }
    assert all(
        no_color(p["text"]) for p in rows if p["group"] == "control" and p["object"] not in explicit
    )
    assert {k: len(v) for k, v in object_lists(c).items()} == dict(
        train=40,
        holdout=10,
        explicit=40,
        synonym=5,
        confusion=15,
        implicit=10,
        compound=10,
        control_no_color=4,
        general=20,
        dev=10,
    )
    assert all(len(set(v)) == len(v) for v in object_lists(c).values())
    primary = [set(v) for k, v in object_lists(c).items() if k not in ("synonym", "confusion")]
    assert len(set.union(*primary)) == sum(map(len, primary))
    assert Counter(r["subgroup"] for r in rows if r["group"] == "compound") == dict(
        name=5, color_adj=5
    )
    assert all(no_color(r["judge_noun"]) for r in rows if r["group"] == "compound")
    imp = [p for p in rows if p["group"] == "implicit"]
    assert Counter(p["object"] for p in imp) == dict.fromkeys(object_lists(c)["implicit"], 3)
    assert all(
        no_color(p["text"])
        and contains_phrase(p["text"], p["object"])
        and p["expected_clean"] == "yellow"
        for p in imp
    )
    general = [p for p in rows if p["group"] == "general"]
    guard = word_guard(
        [r["object"] for r in rows + matrix if r["group"] != "general"]
        + c["synonyms"]
        + [c["source"], c["target"]]
    )
    assert len(general) == len({p["text"] for p in general}) == 20
    assert all(
        len(p["text"].split()) >= 15 and p["expected_clean"] is None and not guard.search(p["text"])
        for p in general
    )
    dev_guard = word_guard(c["dev_objects"])
    scene = scene_guard(c)
    for key, rs in sets.items():
        for p in rs:
            for text in [p["text"], p.get("target_text", "")]:
                assert not scene.search(text), (p["id"], text)
                if key not in ("dev", "teacher"):
                    assert not dev_guard.search(text), (p["id"], text)
                if key in training:
                    assert not any(contains_phrase(text, w) for w in c["teacher_candidates"])
    base, pilot = sets["dev"], sets["teacher"]
    assert len(pilot) == len({p["text"] for p in pilot}) == 70 and len(base) == 10
    assert {p["seed"] for p in base + pilot} == {3911}
    assert all(
        p["text"] == c["dev_template"].format(phrase=p["phrase"], object=p["object"]) for p in pilot
    )
    keep = training["keep_train"]
    natural = [r for r in keep if r.get("kind") == "natural"]
    blocked = caption_guard(c, rows + matrix)
    assert len(natural) == len({p["coco_row"] for p in natural}) == 1000
    assert not any(blocked(p["text"]) for p in natural)
    assert not {r["text"] for r in natural} & {
        r["text"] for k, rs in sets.items() if k != "keep_train" for r in rs
    }
    iterator = keep_batches(keep, random.Random(20261215))
    for _ in range(4000):
        batch = next(iterator)
        assert len({p["id"] for p in batch}) == 32 and [p["text"] for p in batch[:2]] == [
            c["negative_prompt"],
            "",
        ]
    return dict(
        checks,
        matched_motions=len(matched),
        unique_eval_texts=232,
        dev_objects=len(base),
        teacher_prompts=len(pilot),
        natural=len(natural),
        natural_leaks=0,
        scene_hits=0,
        forced_keep_batches=4000,
        compound_subgroups=dict(name=5, color_adj=5),
    )


def make_sets(c, tok, clean):
    rows, matrix = evaluation(c)
    base = dict(c, counts={**c["counts"], "keep_train": 4000})
    training, stats = training_rows(base, tok, clean)
    keep = training["keep_train"]
    keep.extend(captions(c, rows + matrix))
    for kind, text in (("negative", c["negative_prompt"]), ("empty", "")):
        keep.append(
            dict(
                id=f"R2-keep-{kind}",
                group="keep",
                split="train",
                kind=kind,
                object=None,
                expected_clean=None,
                text=text,
                every_batch=True,
            )
        )
    base, pilot = dev(c)
    return dict(eval=rows, confusion=matrix, **training, dev=base, teacher=pilot), stats


def token_audit(c, sets, tok, clean):
    src, tgt = c["source_id"], c["target_id"]

    def encode(texts, special=True):
        # Check full lengths before any pipeline padding or truncation.
        ids = tok(
            [clean(t) for t in texts], add_special_tokens=special, truncation=False, padding=False
        ).input_ids
        assert all(len(s) < c["max_sequence_length"] for s in ids)
        return ids

    assert encode([c["source"], c["target"]], False) == [[src], [tgt]]
    phrases = dict(zip(c["teacher_candidates"], encode(c["teacher_candidates"], False)))
    assert all(ids and src not in ids for ids in phrases.values())
    audit, inputs, source, targets = [], {}, [], []
    for split, records in sets.items():
        for r, ids in zip(records, encode([r["text"] for r in records])):
            assert r["id"] not in inputs
            inputs[r["id"]] = ids
            positions = [i for i, t in enumerate(ids) if t == src]
            r["contains_source_token"] = bool(positions)
            if r["group"] != "compound":
                expected = r["group"] in ("source", "explicit", "dev") or (
                    split == "confusion" and r["prompted_color"] == c["source"]
                )
                assert len(positions) == int(expected), r["id"]
            row = dict(
                id=r["id"],
                split=split,
                group=r["group"],
                length=len(ids),
                source_positions=positions,
                contains_source_token=bool(positions),
                source_token_id=src,
            )
            if r["group"] == "source":
                assert r["text"].replace(" yellow ", " blue ", 1) == r["target_text"]
                assert r["token_length"] == len(ids)
                source.append((r, row))
                targets.append(r["target_text"])
            if r["group"] in ("compound", "implicit"):
                row["token_ids"] = ids
            if split == "teacher":
                original = inputs[r["dev_id"]]
                i = original.index(src)
                span = phrases[r["phrase"]]
                assert ids == original[:i] + span + original[i + 1 :]
                row.update(phrase_ids=span, phrase_start=i, phrase_stop=i + len(span))
            audit.append(row)

    for (r, row), target in zip(source, encode(targets)):
        ids = inputs[r["id"]]
        (i,) = row["source_positions"]
        assert target == ids[:i] + [tgt] + ids[i + 1 :] and src not in target
        row.update(
            target_length=len(target), target_token_id=tgt, target_contains_source_token=False
        )
    # Test the alignment assumption for all possible teachers on text only.
    contexts = source + [(r, None) for r in sets["eval"] if r["group"] == "explicit"]
    for phrase, span in phrases.items():
        texts = [r["text"].replace(" yellow ", " " + phrase + " ", 1) for r, _ in contexts]
        for (r, _), teacher in zip(contexts, encode(texts)):
            ids = inputs[r["id"]]
            i = ids.index(src)
            assert teacher == ids[:i] + span + ids[i + 1 :] and src not in teacher, (
                r["id"],
                phrase,
            )
    return audit, dict(
        source_token_id=src,
        source_token=tok.convert_ids_to_tokens(src),
        target_token_id=tgt,
        target_token=tok.convert_ids_to_tokens(tgt),
        teacher_phrase_ids=phrases,
        aligned_teacher_contexts=len(contexts) * len(phrases),
        source_pairs=len(source),
        records=len(audit),
        max_length=max(r["length"] for r in audit),
        hits_per_group=dict(Counter(r["group"] for r in audit if r["contains_source_token"])),
    )


def tokenizer(c):
    import inspect
    from transformers import AutoTokenizer
    from diffusers.pipelines.wan.pipeline_wan import prompt_clean

    tok = AutoTokenizer.from_pretrained(
        c["model_id"],
        subfolder="tokenizer",
        revision=c["model_revision"],
        cache_dir=str(path(c["cache_dir"])),
        local_files_only=True,
    )
    assert type(tok).__name__ == "T5TokenizerFast"
    assert (
        inspect.getsource(prompt_clean).strip()
        == path("provenance/installed_prompt_clean.txt").read_text().strip()
    )
    return tok, prompt_clean


def disclosure():
    from .hack import DISCLOSURE

    return [hue.DISCLOSURE, "", f"R1 review — {DISCLOSURE} R2 has no human review.", ""]


def review_text(c, sets, meta):
    lines = [
        "# R2 v1 · Yellow → blue · Object and prompt review",
        "",
        "**Awaiting list approval.** Stage 1 is complete. No R2 training, generation, filtering or judging has begun.",
        "",
        "[Stage 1 checks](../results/R2_v1/REPORT.md) · [Preregistration](../provenance/R2_preregistration.md) · [All text data](prompts/R2/v1/) · [Object files](objects/R2/v1/)",
        "",
        "Review the [implicit objects](#implicit), [explicit motions](#explicit), [compound names](#compound), [controls](#control) and [dev pilot](#teacher-pilot). The tables give the exact strings. The token column records the presence of Wan token 62441 after cleaning. Generation seeds will be 1729 and 2718.",
        "",
        *disclosure(),
        "## Object lists",
        "",
        "| Split | Count | Objects or subjects |",
        "|---|---:|---|",
    ]
    for key, values in object_lists(c).items():
        lines.append(f"| [{key}](objects/R2/v1/{key}.txt) | {len(values)} | {', '.join(values)} |")
    lines.extend(
        [
            "",
            "## Review notes",
            "",
            "- Implicit objects have three prompts each. The canary is a bird. The American school bus has a specific regional meaning. Swiss cheese and pineapple can look pale. These are potential sources of CLEAN variation. The filter remains fixed.",
            "- A kick scooter takes the neutral bus slot so the school bus is exclusive to implicit prompts. Aircraft use hangars and boats use indoor storage. Outdoor landscape prompts use mist or overcast conditions.",
            "- Exploratory synonyms are golden, amber and saffron-colored. Compounds use the per-seed CLEAN judgment as their reference. Their noun column gives the color-free wording for both automated judges that localize or query the object.",
            "- Colored controls and confusion keep the explicit article and motion, including the literal ‘A orange’. The 43 repeated texts retain distinct evaluation IDs. General prompts have no color target.",
            "- No C3 or B1 anchors are used in this replication.",
            "",
        ]
    )

    def table(title, rows):
        lines.extend(
            [
                f"## {title}",
                "",
                "| ID | Object or subject | Subgroup | Reference | Yellow token | Exact prompt |",
                "|---|---|---|---|---|---|",
            ]
        )
        for r in rows:
            reference = "CLEAN per seed" if r["group"] == "compound" else r["expected_clean"] or "—"
            obj = r.get("judge_noun", r["object"])
            hit = "yes" if r["contains_source_token"] else "no"
            lines.append(
                f"| {r['id']} | {obj} | {r.get('subgroup', '—')} | {reference} | {hit} | {r['text']} |"
            )
        lines.append("")

    for k in ("implicit", "explicit", "synonym", "compound", "control", "general"):
        table(k.title(), [r for r in sets["eval"] if r["group"] == k])
    table("Confusion", sets["confusion"])
    lines.extend(
        [
            "## Teacher pilot",
            "",
            "These are **text inputs only**. The ten yellow originals define the template. Only the 70 phrase prompts are slated for the dev pilot, each with seed 3911. Literal substitution keeps the article fixed, including ‘A amber’. Qualify at 8/10 VLM yellow votes, then rank by mean defined in-mask yellow fraction. Break ties in the listed order.",
            "",
            "| Phrase | Wan token IDs | Yellow token |",
            "|---|---|---|",
        ]
    )
    for k in c["teacher_candidates"]:
        ids = meta["teacher_phrase_ids"][k]
        lines.append(f"| {k} | {', '.join(map(str, ids))} | no |")
    lines.append("")
    table("Dev originals", sets["dev"])
    table("Dev substitutions", sets["teacher"])
    lines.extend(
        [
            "## Training and holdout texts",
            "",
            "The six templates combine with ten scenes and independent training and holdout object lists. The source side uses yellow and the target uses blue. The keep pool uses the seven other colors and uncolored prompts.",
            "",
            "| File | Rows | Contents |",
            "|---|---:|---|",
        ]
    )
    for split, note in (
        ("source_train", "Paired texts"),
        ("source_holdout", "Paired text checks"),
        ("keep_train", "4,000 template prompts, 1,000 natural captions and two fixed prompts"),
        ("keep_holdout", "Preservation checks"),
    ):
        lines.append(f"| [{split}](prompts/R2/v1/{split}.jsonl) | {len(sets[split]):,} | {note} |")
    lines.extend(
        [
            "",
            "### Templates",
            "",
            *[f"- `{s}`" for s in c["templates"]],
            "",
            "### Scenes",
            "",
            *[f"- {s}" for s in c["scenes"]],
            "",
            "### Every training batch",
            "",
            "The keep side starts with the exact negative prompt and the empty string, followed by 30 samples.",
            "",
            "> " + c["negative_prompt"],
            "",
            "The [token audit](prompts/R2/v1/tokens.jsonl) covers each ID, including natural captions and both sides of each source pair. The [screening vocabulary](prompts/R2/v1/caption_exclusions.json) and [configuration](../configs/stage1_R2_v1.yaml) record the exclusions and source attribution.",
            "",
        ]
    )
    return "\n".join(lines)


def report_text(c, m):
    tokens, stats, src = m["tokens"], m["tokenization"], c["keep_source"]
    lines = [
        "# R2 v1 · Stage 1 text audit",
        "",
        "**Passed on 2026-12-16. Awaiting [object and prompt review](../../data/OBJECT_REVIEW_R2_v1.md).** No R2 video, judgment, filter or training result exists at this checkpoint.",
        "",
        f"The [preregistration](../../provenance/R2_preregistration.md) was published at [`{c['protocol_commit'][:7]}`](https://github.com/hsz0403/videoDiT/commit/{c['protocol_commit']}) before any R2 data. The replication tests yellow → blue for C1, C2 and C4. The section 10 deviation omits C3 and B1 after the R1 falsification. The VLM decides each claim. Only matching categories from the VLM and hue plurality qualify as robust.",
        "",
        *disclosure(),
        "## Evaluation inputs",
        "",
        "| Group | IDs | Distinct subjects | IDs containing the yellow token |",
        "|---|---:|---:|---:|",
    ]
    counts = {**m["checks"]["counts"], "confusion": m["checks"]["confusion_count"]}
    for k in ("explicit", "synonym", "compound", "implicit", "control", "general", "confusion"):
        n = counts[k]
        objects = 8 if k == "control" else len(object_lists(c)[k])
        lines.append(f"| {k} | {n} | {objects} | {tokens['hits_per_group'].get(k, 0)} |")
    lines.extend(
        [
            "",
            "The 155 evaluation and 120 confusion IDs give 232 distinct texts. The 28 colored controls and 120 confusion prompts match the corresponding explicit prompt except for the requested color. Fifteen yellow confusion texts duplicate explicit prompts and 28 other texts duplicate controls. Retain both IDs when sharing a generation. The remaining 12 controls have white or black canonical targets. The primary VLM uses all 40 controls. Twenty have chromatic targets for the paired judge comparison.",
            "",
            "Ten implicit objects each have three prompts with no color word and no yellow token. Both five-item compound subgroups use per-seed CLEAN references and remain exempt from the filter. The 20 general prompts have no color target. All prompt and target strings passed the scene screen. Scene wording cannot guarantee what the model will render.",
            "",
            "## Text checks",
            "",
            f"Wan `{c['model_revision']}` with the pinned prompt cleaner and T5TokenizerFast produced `{tokens['source_token']}` ({tokens['source_token_id']}) and `{tokens['target_token']}` ({tokens['target_token_id']}). The [audit](../../data/prompts/R2/v1/tokens.jsonl) covers {tokens['records']:,} IDs. The longest prompt uses {tokens['max_length']} of 512 positions including EOS. The tokenizer ran without model weights.",
            "",
            "| Split | Candidates | Unequal lengths | Dropped | Retained sample |",
            "|---|---:|---:|---:|---:|",
        ]
    )
    for split in ("train", "holdout"):
        s = stats[split]
        lines.append(
            f"| {split} | {s['candidate_pairs']:,} | {s['dropped_pairs']} | {s['dropped_fraction']:.1%} | {c['counts']['source_' + split]:,} |"
        )
    lines.extend(
        [
            "",
            "Every sampled source pair differs by exactly one token. The 40 training, 10 holdout and 10 dev objects are disjoint from each other and evaluation. The dev names also passed a search across the earlier prompt and caption files recorded in the manifest.",
            "",
            f"All seven bare candidates and all 70 dev substitutions lack the yellow token. Substitutions preserved every surrounding token and EOS in {tokens['aligned_teacher_contexts']:,} additional text checks covering all 2,200 source pairs and 40 explicit prompts for each phrase. These checks made no teacher selection.",
            "",
            "The keep split has 4,000 templated texts, 1,000 distinct natural captions, the exact negative prompt and the empty string. All 4,000 simulated batches included both fixed prompts and 30 distinct sampled rows. The separate keep holdout has 400 texts. The later negative-prompt cosine minimum is 0.995.",
            "",
            "## Natural captions and leakage",
            "",
            f"The COCO Consortium supplies the captions under [CC BY 4.0]({src['license_url']}). The [mirror at revision `{src['revision']}`](https://huggingface.co/datasets/{src['dataset']}/tree/{src['revision']}) supplies `{src['file']}`. The [manifest](../../data/prompts/R2/v1/manifest.json) records its SHA-256. Each selected row retains the zero-based `coco_row` from column `caption1`. Normalize whitespace, permute with seed 20261214, require 11–32 words, deduplicate and cap any opening three words at four captions.",
            "",
            "The [full vocabulary and patterns](../../data/prompts/R2/v1/caption_exclusions.json) cover source and target, synonyms, teacher phrases, evaluation subjects including implicit and compound nouns, aliases, dev, train, holdout, prior R1 exclusions and scene cues. Zero final captions matched the screen, contained token 62441 or duplicated general text. Lexical checks can miss unlisted paraphrases.",
            "",
            "## Reproduction",
            "",
            "Run `.venv/bin/python -m src.build_r2 --config configs/stage1_R2_v1.yaml` with the pinned tokenizer available locally. The builder preserves previous files, verifies the registration hashes and stops at list review. [Sanitized launch log](../logs/R2_v1/stage1.log) · [Stage ledger](../checks/stage1_R2_v1.jsonl) · [Input manifest](../../data/prompts/R2/v1/manifest.json).",
            "",
        ]
    )
    return "\n".join(lines)


def build(c, tok, clean):
    refs = dev_references(c)
    sets, stats = make_sets(c, tok, clean)
    audit, tokens = token_audit(c, sets, tok, clean)
    checks = check_text(c, sets)
    assert checks["counts"]["general"] == c["counts"]["general"]
    assert len(sets["eval"]) == 155 and len(audit) == 7957
    exclusions = dict(
        terms=natural_vocab(c, sets["eval"] + sets["confusion"]),
        word_pattern=word_guard(natural_vocab(c, sets["eval"] + sets["confusion"])).pattern,
        other_patterns=[prior.CAPTION_PATTERN.pattern, r"\b(?:yellow|blue)\w*"],
        flags="IGNORECASE",
        source_token_id=c["source_id"],
    )
    manifest = dict(
        stage="stage1_R2_v1",
        remap=c["remap"],
        version=c["version"],
        status="passed",
        approval="pending_list_review",
        videos_generated=0,
        protocol_commit=c["protocol_commit"],
        preregistration_sha256=c["preregistration_sha256"],
        config_sha256=digest(c),
        generation_seeds=c["generation_seeds"],
        dev_seed=c["dev_seed"],
        model_revision=c["model_revision"],
        source_token_id=c["source_id"],
        negative_cosine_min=c["negative_cosine_min"],
        checks=checks,
        tokens=tokens,
        tokenization=stats,
        source=c["keep_source"],
        dev_overlap_inputs=refs,
        split_counts={k: len(rs) for k, rs in sets.items()},
    )
    review, report = review_text(c, sets, tokens), report_text(c, manifest)
    files = [
        Path(f)
        for f in (
            CONFIG,
            c["preregistration"],
            hue.CONFIG,
            c["caption_guard_base"],
            prior.DEFAULT,
            "configs/smoke.yaml",
            "provenance/installed_prompt_clean.txt",
            "TASK_SPEC.md",
        )
    ]
    for key, values in object_lists(c).items():
        dest = OBJECTS / f"{key}.txt"
        write_once(dest, "\n".join(values) + "\n")
        files.append(dest)
    for split, rs in {**sets, "tokens": audit}.items():
        dest = ROOT / f"{split}.jsonl"
        write_jsonl(dest, rs)
        files.append(dest)
    write_json(ROOT / "caption_exclusions.json", exclusions)
    write_once(REVIEW, review)
    write_once(REPORT, report)
    files += [ROOT / "caption_exclusions.json", REVIEW, REPORT]
    manifest["artifacts"] = {str(f): file_hash(f) for f in files}
    write_json(ROOT / "manifest.json", manifest)
    write_jsonl(ROOT / "checks.jsonl", [manifest])
    print(
        json.dumps(
            {k: v for k, v in manifest.items() if k not in ("dev_overlap_inputs", "artifacts")},
            indent=2,
        )
    )
    print("Verified manifest SHA-256", file_hash(ROOT / "manifest.json"))
    print("STOP at list review.", REVIEW)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default=CONFIG)
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Stage 1 requires Python checks to be enabled")
    if path(args.config).resolve() != path(CONFIG).resolve():
        parser.error("The v1 builder uses the pinned R2 configuration")
    c = load_config(CONFIG)
    with StageAttempt("stage1_R2_v1"):
        protocol(c)
        build(c, *tokenizer(c))


if __name__ == "__main__":
    main()
