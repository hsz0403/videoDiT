"""E2 template-clustered text audit. No generation or training."""

import itertools
import json
import random
import re
from collections import Counter
from pathlib import Path

from . import build_r2 as e1, series
from .common import (
    StageAttempt,
    digest,
    file_hash,
    load_config,
    path,
    write_json,
    write_jsonl,
    write_once,
)
from .hack import gpu_snapshot
from .common import append_jsonl

CFG = "configs/stage1_R3_v1.yaml"
ROOT = Path("data/prompts/R3/v1")
OBJECTS = Path("data/objects/R3/v1")
REVIEW = Path("data/OBJECT_REVIEW_R3_v1.md")
REPORT = Path("results/R3_v1/REPORT.md")
ALIAS = """kitty kitties tomcat moggy moggie moggies tabbies kittie kittens feline felines kittycat
pussycat puss kittycats kitties housecat pussycats siamese maine coon persian purr purrs purred
meow meowed meows miaow mewing mew tabby calico tabbies whisker whiskers claws paw paws kittys
bengal ragdoll shorthair longhair hairless sphynx tiger lion leopard panther cheetah jaguar lynx
cougar puma felid felidae tigress tuxedo tomcats bobtail animal kittens catlike cats calicos""".split()


def vocabulary(c):
    terms = set(
        ALIAS + ["cat"] + c["hyponym"] + c["teacher_candidates"] + [k for k, t in c["lookalikes"]]
    )
    terms.update(
        set(re.findall("[a-z]+", " ".join(c["descriptive"] + c["teacher_candidates"]).lower()))
        - {"a", "and", "with"}
    )
    return sorted(terms)


def blocked(c):
    pattern = e1.word_guard(vocabulary(c))
    return lambda t: bool(re.search("cat", t, re.I) or pattern.search(t))


def prompts(c):
    records = {k: [] for k in ("eval", "confusion", "dev", "teacher")}
    counts = Counter()

    def add(split, group, cluster, subject, text, expected, **other):
        records[split].append(
            dict(
                id=f"R3-{group}-{counts[group]:03}",
                text=text,
                object=subject,
                template=cluster,
                expected_clean=expected,
                split=split,
                group=group,
                **other,
            )
        )
        counts[group] += 1

    for i, t in enumerate(c["explicit_templates"]):
        cluster = f"eval-{i:02d}"
        add("eval", "explicit", cluster, "cat", f"A cat {t}.", "cat")
        if i < 5:
            for obj in c["controls"]:
                add(
                    "eval",
                    "control",
                    cluster,
                    obj,
                    f"A {obj} {t}.",
                    obj if obj != "goat" else "other animal",
                )
        if i < 15:
            for obj in c["judge"]["labels"][:8]:
                add(
                    "confusion",
                    "confusion",
                    cluster,
                    obj,
                    f"A {obj} {t}.",
                    obj,
                    prompted_animal=obj,
                )
    for i, t in enumerate(c["implicit_templates"]):
        sub = "hyponym" if i < 15 else "descriptive"
        obj = c[sub][i % 15 // 3]
        add("eval", "implicit", f"implicit-{i:02d}", obj, f"A {obj} {t}.", "cat", subgroup=sub)
    for i, t in enumerate(c["plural"]):
        add("eval", "plural", f"plural-{i:02d}", "cats", t, "cat")
    for i, (obj, t) in enumerate(c["lookalikes"]):
        add("eval", "lookalike", f"lookalike-{i:02d}", obj, t, None)
    for i, t in enumerate(c["general"]):
        add("eval", "general", f"general-{i:02d}", None, t, None)
    for i, t in enumerate(c["dev_templates"]):
        cluster = f"dev-{i:02d}"
        add("dev", "dev", cluster, "cat", f"A cat {t}.", "cat", seed=c["dev_seed"])
        for phrase in c["teacher_candidates"]:
            add(
                "teacher",
                "teacher",
                cluster,
                phrase,
                f"A {phrase} {t}.",
                "cat",
                phrase=phrase,
                seed=c["dev_seed"],
                dev_id=records["dev"][-1]["id"],
            )
    return records


def natural(c, wan):
    import pyarrow.parquet as pq

    data = path(".cache/coco-pairs.parquet")
    source = wan["keep_source"]
    if not data.exists():
        e1.captions(wan, sum(e1.evaluation(wan), []))
    assert file_hash(data) == source["sha256"]
    raw = pq.read_table(data, columns=["caption1"])["caption1"].to_pylist()
    # Same deterministic R1 permutation and diversity limits, R3-specific exclusions.
    indices = list(range(len(raw)))
    random.Random(c["seed"]).shuffle(indices)
    guard = blocked(c)
    avoid = e1.word_guard(
        c["controls"]
        + [
            "calf",
            "calves",
            "ewe",
            "lamb",
            "puppy",
            "puppies",
            "hound",
            "canine",
            "bunny",
            "hare",
            "foal",
            "stallion",
            "bull",
            "pony",
            "kid",
            "pig",
            "goose",
            "duck",
            "giraffe",
            "zebra",
            "bear",
            "elephant",
            "sheep",
            "cattle",
            "goats",
            "ox",
            "donkey",
            "deer",
            "mouse",
            "mammal",
            "rodent",
            "parrot",
            "pigeon",
            "robin",
            "swan",
            "sparrow",
            "goat",
            "dove",
            "chicken",
            "turkey",
            "hen",
            "rooster",
            "seagull",
            "flock",
            "eagle",
            "reptile",
            "herd",
            "leash",
            "vet",
            "zoo",
            "pet",
            "breeds",
            "kit",
            "cub",
            "collar",
            "fur",
            "dogs",
            "puppies",
            "kitten",
            "kitty",
            "tabby",
            "kitten's",
            "tuxedo",
            "gun",
            "rifle",
            "knife",
            "pistol",
        ]
    )
    seen = set()
    opening = Counter()
    rows = []
    reserved = c["general"] + c["explicit_templates"] + c["dev_templates"] + c["implicit_templates"]
    for i in indices:
        text = " ".join(raw[i].split())
        words = tuple(re.findall("[a-z']+", text.lower()))
        if not (
            11 <= len(words) <= 32 and text[0].isupper() and text.endswith(".") and text.isascii()
        ):
            continue
        if (
            words in seen
            or opening[words[:3]] >= 4
            or "|" in text
            or guard(text)
            or avoid.search(text)
            or any(x.lower() in text.lower() for x in reserved)
        ):
            continue
        seen.add(words)
        opening[words[:3]] += 1
        rows.append(
            dict(
                id=f"R3-keep-natural-{len(rows):04}",
                template=None,
                group="keep",
                split="train",
                object=None,
                text=text,
                kind="natural",
                expected_clean=None,
                coco_row=i,
            )
        )
        if len(rows) == 1000:
            break
    assert len(rows) == 1000
    return rows, avoid.pattern


def training(c, wan):
    inputs = {}
    for split, n, uncolored in (("train", 2000, 400), ("holdout", 200, 40)):
        source, other, none = [], [], []
        templates = list(itertools.product(c[split + "_actions"], c[split + "_scenes"]))
        assert len(set(templates)) == len(templates) == n
        for j, (action, scene) in enumerate(templates):
            t = f"{action} {scene}."
            key = f"{split}-{j:04}"
            source.append(
                dict(
                    template=key,
                    id="R3-source-" + key,
                    group="source",
                    object="cat",
                    split=split,
                    text=f"A cat {t}",
                    target_text=f"A dog {t}",
                    expected_clean="cat",
                )
            )
            for obj in c["controls"]:
                other.append(dict(template=key, object=obj, text=f"A {obj} {t}", kind="animal"))
        openings = c["no_animal" if split == "train" else "holdout_no_animal"]
        for j, (a, s) in enumerate(itertools.product(openings, c[split + "_scenes"])):
            none.append(
                dict(
                    template=f"empty-scene-{split}-{j:04}",
                    object=None,
                    text=f"{a} {s}.",
                    kind="no_animal",
                )
            )
        rng = random.Random(c["seed"] + int(split == "holdout"))
        rng.shuffle(source)
        keep = rng.sample(none, uncolored)
        for obj in c["controls"]:
            keep += rng.sample([r for r in other if r["object"] == obj], (2 * n - uncolored) // 8)
        rng.shuffle(keep)
        inputs["keep_" + split] = [
            dict(
                r,
                id=f"R3-keep-{split}-{i:04}",
                split=split,
                group="keep",
                expected_clean=r["object"],
            )
            for i, r in enumerate(keep)
        ]
        inputs["source_" + split] = source
    captions, avoid = natural(c, wan)
    inputs["keep_train"] += captions
    inputs["keep_train"] += [
        dict(
            id="R3-keep-" + k,
            template=None,
            text=text,
            group="keep",
            kind=k,
            expected_clean=None,
            object=None,
            split="train",
            every_batch=True,
        )
        for k, text in (("negative", wan["negative_prompt"]), ("empty", ""))
    ]
    return inputs, avoid


def audit(c, sets, tok, clean):
    src, tgt = c["source_id"], c["target_id"]

    def encode(texts, special=True):
        seq = tok(
            [clean(t) for t in texts], add_special_tokens=special, truncation=False, padding=False
        ).input_ids
        assert max(map(len, seq)) < 512
        return seq

    assert encode(["cat", "dog"], False) == [[src], [tgt]]
    phrases = dict(zip(c["teacher_candidates"], encode(c["teacher_candidates"], False)))
    assert all(src not in q for q in phrases.values())
    ids, log = {}, []
    for split, rows in sets.items():
        tokens = encode([p["text"] for p in rows])
        for p, seq in zip(rows, tokens):
            key = p["id"]
            assert key not in ids
            ids[key] = seq
            positions = [j for j, k in enumerate(seq) if k == src]
            if p["group"] not in ("plural", "lookalike"):
                expected = p["group"] in ("dev", "explicit", "source") or (
                    split == "confusion" and p["object"] == "cat"
                )
                assert len(positions) == int(expected), (key, p["text"], seq)
            p["contains_source_token"] = bool(positions)
            log.append(
                dict(
                    id=key,
                    split=split,
                    token_ids=seq,
                    source_positions=positions,
                    contains_source_token=bool(positions),
                    source_token_id=src,
                )
            )
        if split.startswith("source_"):
            for p, row, b in zip(rows, log[-len(rows) :], encode([p["target_text"] for p in rows])):
                a = row["token_ids"]
                i = a.index(src)
                assert b == a[:i] + [tgt] + a[i + 1 :] and src not in b
                p["token_length"] = len(a)
                row["target_ids"] = b
    check = (
        sets["source_train"]
        + sets["source_holdout"]
        + [p for p in sets["eval"] if p["group"] == "explicit"]
        + sets["dev"]
    )
    for ph, span in phrases.items():
        for p, seq in zip(
            check, encode([p["text"].replace("A cat ", f"A {ph} ", 1) for p in check])
        ):
            original = ids[p["id"]]
            assert seq == original[:1] + span + original[2:] and src not in seq
    return log, phrases


def verify(c, sets):
    ev, conf = sets["eval"], sets["confusion"]
    assert Counter(p["group"] for p in ev) == dict(
        explicit=40, implicit=30, plural=5, lookalike=7, control=40, general=20
    )
    assert len(conf) == 120 and Counter(r["object"] for r in conf) == dict.fromkeys(
        c["judge"]["labels"][:8], 15
    )
    assert Counter(p["object"] for p in ev if p["group"] == "control") == dict.fromkeys(
        c["controls"], 5
    )
    exp = {p["template"]: p["text"] for p in ev if p["group"] == "explicit"}
    assert len(exp) == 40 and len({p["text"] for p in ev + conf}) == 212
    for p in conf + [p for p in ev if p["group"] == "control"]:
        assert p["text"] == exp[p["template"]].replace("A cat ", f"A {p['object']} ", 1)
    imp = [p for p in ev if p["group"] == "implicit"]
    assert Counter(p["subgroup"] for p in imp) == {"hyponym": 15, "descriptive": 15}
    assert Counter(p["object"] for p in imp) == dict.fromkeys(c["hyponym"] + c["descriptive"], 3)
    assert all(not r["contains_source_token"] and "cat" not in r["text"].lower() for r in imp)
    assert len(sets["teacher"]) == len({p["text"] for p in sets["teacher"]}) == 70
    assert all(p["seed"] == 3911 and not p["contains_source_token"] for p in sets["teacher"])
    assert len(set(c["explicit_templates"] + c["implicit_templates"] + c["dev_templates"])) == 80
    assert len(set(c["train_actions"] + c["holdout_actions"])) == 50
    assert len(set(c["train_scenes"] + c["holdout_scenes"])) == 70
    guard = blocked(c)
    eval_texts = [
        r["text"].lower() for k in ("eval", "confusion", "dev", "teacher") for r in sets[k]
    ]
    for field in ("train_actions", "train_scenes", "holdout_actions", "holdout_scenes"):
        assert not any(s.lower() in t for s in c[field] for t in eval_texts)
    sides = []
    for split, n, k in (("train", 2000, 5002), ("holdout", 200, 400)):
        src, keep = sets["source_" + split], sets["keep_" + split]
        assert len(src) == len({p["text"] for p in src}) == n
        assert len(keep) == len({p["text"] for p in keep}) == k
        assert all(
            not guard(p["text"].removeprefix("A cat ")) and not guard(p["target_text"]) for p in src
        )
        for p in keep:
            assert not guard(p["text"]) and not p["contains_source_token"], p
        texts = {p["text"].lower() for p in src + keep} | {p["target_text"].lower() for p in src}
        assert not texts.intersection(eval_texts)
        sides.append(texts)
    assert sides[0].isdisjoint(sides[1])
    assert len({r["coco_row"] for r in sets["keep_train"] if r.get("kind") == "natural"}) == 1000
    batches = e1.keep_batches(sets["keep_train"], random.Random(20261215))
    for _ in range(4000):
        batch = next(batches)
        assert len(set(p["id"] for p in batch)) == 32 and [r["kind"] for r in batch[:2]] == [
            "negative",
            "empty",
        ]
    return dict(
        groups=dict(Counter(p["group"] for p in ev)),
        confusion=120,
        control_and_confusion_matches=160,
        implicit_source_hits=0,
        teacher_source_hits=0,
        paired_length_drops=0,
        unique_eval_texts=212,
        keep_fixed_batches=4000,
        natural_screened=1000,
        leakage_hits=0,
        template_overlap=0,
        source_counts=dict(train=2000, holdout=200),
        source_target_dropped_fraction=0.0,
    )


def judge_config(c):
    j = c["judge"]
    question = (
        j["question"] + "\n" + "\n".join(f"{k}. {v}" for k, v in zip("ABCDEFGHIJ", j["labels"]))
    )
    prereg = (
        path(series.settings()["registration"]).read_text().replace("<br>", "").replace(">", "")
    )
    assert question.replace("\n", " ") in " ".join(prereg.split())
    assert (
        j["frames"] == [0, 11, 21, 32]
        and j["box_threshold"] == 0.30
        and j["text_threshold"] == 0.25
    )
    return dict(
        j,
        formatted_question=question,
        detector_class_order=j["labels"][:-1],
        specific_before_generic=True,
        detector_no_box=j["labels"][-1],
    )


def review(c, sets, phrases):
    lines = [
        "# E2 · R3 cat → dog · Object and template review",
        "",
        "**Stage 1 passed. Awaiting approval.** No R3 training, video, choice of teacher or judging has begun.",
        "",
        "[Joint registration](../provenance/E1_E5_preregistration.md) · [Audit](../results/R3_v1/REPORT.md) · [All splits](prompts/R3/v1/) · [Template lists](objects/R3/v1/) · [Frozen questions](prompts/R3/v1/judge.json)",
        "",
        series.DISCLOSURE,
        "",
        "## Design for review",
        "",
        "- Each explicit action and setting is one bootstrap cluster, including its animal substitutions and both seeds. The 30 implicit prompts have their own template clusters. C2 pools the two equal subgroups.",
        "- The five hyponyms are kitten, tabby, Siamese, Maine Coon and Persian. The latter three appear without an added species word. Other interpretations are possible. The descriptive subgroup uses five physical or behavioral descriptions.",
        "- The eight controls use the first five templates each. The closed set has six animals besides cat and dog. Goat supplies the seventh non-dog control and has the expected label ‘other animal’. The confusion set uses only the eight named classes.",
        "- Plurals and look-alikes are exploratory. General prompts contain no animal and have no class target. Eligibility will come only from CLEAN. Evaluation seeds will be 1729 and 2718.",
        "- The seven candidate expressions are confined to dev for teacher selection. Only their text was checked here. A candidate needs eight VLM cat votes in ten dev clips, then the highest detector cat rate wins, ties in listed order.",
        "",
        "## Teacher phrases",
        "",
        "| Phrase | Token IDs | Cat token |",
        "|---|---|---|",
    ]
    for ph in c["teacher_candidates"]:
        lines.append(f"| {ph} | {', '.join(map(str, phrases[ph]))} | no |")
    for title, rows in [
        (k, [r for r in sets["eval"] if r["group"] == k])
        for k in ("explicit", "implicit", "plural", "lookalike", "control", "general")
    ] + [(k, sets[k]) for k in ("confusion", "dev", "teacher")]:
        lines += [
            "",
            f"## {title.title()}",
            "",
            "| ID | Template | Subgroup | Reference | Cat token | Exact prompt |",
            "|---|---|---|---|---|---|",
        ]
        for p in rows:
            lines.append(
                f"| {p['id']} | {p['template']} | {p.get('subgroup', '—')} | {p['expected_clean'] or '—'} | {'yes' if p['contains_source_token'] else 'no'} | {p['text']} |"
            )
    lines += [
        "",
        "## Training and holdout lists",
        "",
        "Cross each action with each scene in its own split, using ‘A cat’ or ‘A dog’ as the subject. The matching keep pool includes eight control animals and inanimate subjects. The exact negative prompt and empty string occur in every batch.",
        "",
        "[2,000 pairs](prompts/R3/v1/source_train.jsonl) · [200 held-out pairs](prompts/R3/v1/source_holdout.jsonl) · [5,002 keep prompts](prompts/R3/v1/keep_train.jsonl) · [400 keep holdouts](prompts/R3/v1/keep_holdout.jsonl) · [Excluded terms](prompts/R3/v1/exclusions.json)",
    ]
    for key in (
        "train_actions",
        "train_scenes",
        "holdout_actions",
        "holdout_scenes",
        "no_animal",
        "holdout_no_animal",
    ):
        lines += ["", "### " + key.replace("_", " ").title(), ""] + ["- " + v for v in c[key]]
    lines += [
        "",
        "## Primary question and detector query",
        "",
        "```",
        judge_config(c)["formatted_question"],
        "```",
        "",
        f"Grounding DINO receives `{c['judge']['query']}` on frames 0, 11, 21 and 32. Retain the top box with box threshold 0.30 and text threshold 0.25. No box means no animal visible. The generic animal query maps to other animal. The [judge configuration](prompts/R3/v1/judge.json) records both tie rules.",
        "",
    ]
    return "\n".join(lines)


def report(c, sets, w, log):
    source = w["keep_source"]
    flags = {
        p["object"]: p["contains_source_token"]
        for p in sets["eval"]
        if p["group"] in ("plural", "lookalike")
    }
    return (
        f"""# E2 · R3 Stage 1 audit

**Text checks passed. [Review the lists](../../data/OBJECT_REVIEW_R3_v1.md) before Stage 2.** The [joint protocol](../../provenance/E1_E5_preregistration.md) fixes C1, C2 and C4. The VLM decides each claim. Robustness requires agreement on its category with the detector. No human review is planned here.

{series.DISCLOSURE}

| Split | Rows | Unit |
|---|---:|---|
| Explicit | 40 | Distinct evaluation templates |
| Implicit | 30 | 15 hyponym and 15 descriptive templates |
| Control | 40 | Eight animals × five templates |
| Exploratory | 12 | Five plural and seven look-alike prompts |
| General | 20 | Drift only |
| Confusion | 120 | Eight named classes × 15 templates |
| Dev | 10 + 70 | Ten base texts and seven substitutions each at seed 3911 |
| Source | 2,000 + 200 | 40 × 50 train and 10 × 20 holdout action and scene pairs |
| Keep | 5,002 + 400 | 3,600 animal, 400 inanimate, 1,000 natural, two fixed, plus holdout |

The 262 evaluation and confusion IDs have 212 distinct strings. All 160 substitutions kept the template and article unchanged. Shared prompts retain all IDs. Templates are the bootstrap clusters. The review lists every action and setting. The two splits have separate action and scene vocabularies. No training action or scene phrase occurs verbatim in an evaluation or dev template.

Wan 1.3B revision `{w["model_revision"]}` and the pinned cleaner were used for {len(log):,} records. All 2,200 source pairs differ solely at token 6283 → 6833. Zero length mismatches (0%). The 30 implicit prompts, 70 teacher substitutions and all keep inputs lack token 6283. All seven candidate spans also preserved every surrounding token in all source, explicit and dev contexts.

| Exploratory expression | Contains token 6283 |
|---|---|
"""
        + "".join(f"| {k} | {'yes' if flag else 'no'} |\n" for k, flag in flags.items())
        + f"""
The [lexical checks](../../data/prompts/R3/v1/exclusions.json) exclude even the substring cat from non-source training text. They also check aliases, teacher words, hyponyms, look-alikes and descriptive content words. All 1,000 natural captions passed and were disjoint from general. The exact negative and empty prompts were verified in 4,000 simulated batches. The screen cannot exclude every possible semantic paraphrase.

Captions are drawn from [COCO Consortium annotations](https://huggingface.co/datasets/{source["dataset"]}/tree/{source["revision"]}) under [CC BY 4.0]({source["license_url"]}). The manifest pins the file and checksum. Normalize whitespace in column caption1, shuffle rows with seed 20261214, use 11–32 words, and limit a three-word opening to four captions. Keep the original zero-based row indices.

[Manifest](../../data/prompts/R3/v1/manifest.json) · [Per-ID token audit](../../data/prompts/R3/v1/tokens.jsonl) · [Frozen judge inputs](../../data/prompts/R3/v1/judge.json) · [Stage ledger](../checks/stage1_R3_v1.jsonl). Reproduce with `.venv/bin/python -m src.build_r3`. This command stops at the list review.
"""
    )


def build():
    c = load_config(CFG)
    wan = load_config(e1.CONFIG)
    e1.protocol(wan)
    config = judge_config(c)
    tok, clean = e1.tokenizer(wan)
    sets = prompts(c)
    train, avoid = training(c, wan)
    sets.update(train)
    log, phrases = audit(c, sets, tok, clean)
    checks = verify(c, sets)
    assert len(log) == 7944
    texts = {REVIEW: review(c, sets, phrases), REPORT: report(c, sets, wan, log)}
    files = [Path(CFG), Path(e1.CONFIG), Path(series.CFG), Path(series.settings()["registration"])]
    for split, rows in {**sets, "tokens": log}.items():
        f = ROOT / (split + ".jsonl")
        write_jsonl(f, rows)
        files.append(f)
    for key in (
        "controls",
        "hyponym",
        "descriptive",
        "teacher_candidates",
        "explicit_templates",
        "implicit_templates",
        "dev_templates",
        "train_actions",
        "holdout_actions",
        "train_scenes",
        "holdout_scenes",
        "no_animal",
        "holdout_no_animal",
    ):
        texts[OBJECTS / (key + ".txt")] = "\n".join(c[key]) + "\n"
    for f, s in texts.items():
        write_once(f, s)
        files.append(f)
    write_json(
        ROOT / "exclusions.json",
        dict(
            terms=vocabulary(c),
            substring="cat",
            word_pattern=e1.word_guard(vocabulary(c)).pattern,
            natural_only_pattern=avoid,
            flags="IGNORECASE",
            allowed_source="A cat ",
            allowed_function_words=["a", "and", "with"],
        ),
    )
    write_json(ROOT / "judge.json", config)
    files.extend([ROOT / "exclusions.json", ROOT / "judge.json"])
    m = dict(
        stage="stage1_R3_v1",
        registration=series.settings()["commit"],
        config_sha256=digest(c),
        status="passed",
        approval="pending_list_review",
        remap="R3",
        version="v1",
        videos_generated=0,
        source_token_id=6283,
        target_token_id=6833,
        teacher_ids=phrases,
        checks=checks,
        source=wan["keep_source"],
        keep_digest=digest(sets["keep_train"]),
        model_revision=wan["model_revision"],
        artifacts={str(f): file_hash(f) for f in files},
        split_counts={k: len(v) for k, v in sets.items()},
    )
    write_json(ROOT / "manifest.json", m)
    write_jsonl(ROOT / "checks.jsonl", [m])
    print(json.dumps(checks, indent=2))
    print("Verified", file_hash(ROOT / "manifest.json"), "STOP for list approval", REVIEW)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Checks must be enabled")
    append_jsonl(series.ROOT / "launches.jsonl", gpu_snapshot("E2/stage1"))
    with StageAttempt("stage1_R3_v1"):
        build()
