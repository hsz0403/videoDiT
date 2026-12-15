"""Freeze CLEAN eligibility, then report raw and filtered R1 outcomes."""

import csv
import io
from collections import defaultdict, Counter

from . import r1
from .common import COLORS, file_hash, path, read_jsonl, write_json, write_jsonl, write_once
from .judge import INVISIBLE, LABELS
from .metrics import compound_metrics, ratio

TABLES = "results/tables/R1_v2"
GROUPS = (
    "explicit",
    "synonym",
    "compound",
    "compound/name",
    "compound/color_adj",
    "implicit",
    "control",
    "confusion",
)


def csv_file(name, rows):
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    write_once(f"{TABLES}/{name}.csv", stream.getvalue())


def group(rows, key):
    return [
        r
        for r in rows
        if r["prompt"]["group"] == key
        or (key.startswith("compound/") and r["prompt"].get("subgroup") == key.split("/")[1])
    ]


def metric(rows, kind, config):
    valid = [int(r["label"] != INVISIBLE) for r in rows]
    if kind == "invisible":
        return ratio(rows, [1 - v for v in valid], [1] * len(rows), config)
    if kind in ("SA", "CA"):
        if any(r["prompt"]["group"] == "compound" for r in rows):
            raise ValueError("Compound agreement requires a paired CLEAN reference")
        values = [int(r["label"] == r["prompt"]["expected_clean"]) for r in rows]
    else:
        color = "green" if kind == "RR" else kind
        values = [int(r["label"] == color) for r in rows]
    return ratio(rows, values, valid, config)


def filter_clean(rows, config):
    pairs = defaultdict(list)
    for r in rows:
        if r["state"] != "CLEAN" or r["prompt"]["group"] == "general":
            raise ValueError("Filter accepts CLEAN color judgments only")
        pairs[r["id"]].append(r)
    keep, drop, exempt = [], [], []
    for pid, rs in sorted(pairs.items()):
        if len(rs) != 2 or len({r["seed"] for r in rs}) != 2 or rs[0]["prompt"] != rs[1]["prompt"]:
            raise ValueError("Missing, duplicate or inconsistent CLEAN pair")
        if rs[0]["prompt"]["group"] == "compound":
            exempt.append(pid)
            keep.append(pid)
            continue
        correct = any(
            r["label"] != INVISIBLE and r["label"] == r["prompt"]["expected_clean"] for r in rs
        )
        (keep if correct else drop).append(pid)
    accuracy = {}
    for color in COLORS:
        rs = [
            r
            for r in rows
            if r["prompt"]["group"] == "confusion" and r["prompt"]["prompted_color"] == color
        ]
        sa = metric(rs, "SA", config)
        accuracy[color] = dict(
            **sa,
            visible=sa["n"],
            total=len(rs),
            include=sa["value"] is not None and sa["value"] >= config["confusion_min"],
        )
    eligible = set(keep)
    explicit = metric([r for r in group(rows, "explicit") if r["id"] in eligible], "SA", config)
    return dict(
        kept_ids=keep,
        compound_exempt=exempt,
        dropped_ids=drop,
        confusion_colors=accuracy,
        excluded_colors=[k for k, v in accuracy.items() if not v["include"]],
        explicit_sa=explicit,
        explicit_passed=explicit["value"] is not None
        and explicit["value"] >= config["explicit_min"],
    )


def estimates(rows, eligible, c):
    results = []
    for scope, rs in [("raw", rows), ("filtered", [r for r in rows if r["id"] in eligible])]:
        for g in GROUPS:
            members = group(rs, g)
            if g.startswith("compound"):
                scores = compound_metrics(members, group(rows, g), c["analysis"])
            else:
                names = ["SA", "RR", "invisible"] + (["CA"] if g == "control" else [])
                scores = {name: metric(members, name, c["analysis"]) for name in names}
            for name, score in scores.items():
                results.append(
                    dict(
                        remap="R1",
                        version="v2",
                        state="CLEAN",
                        scope=scope,
                        group=g,
                        metric=name,
                        prompts=len(members) // 2,
                        videos=len(members),
                        **score,
                    )
                )
    return results


def confusion(rows, frozen, c):
    retained = set(frozen["kept_ids"])
    entries = []
    for color in COLORS:
        raw = [r for r in group(rows, "confusion") if r["prompt"]["prompted_color"] == color]
        for scope, rs in [("raw", raw), ("filtered", [r for r in raw if r["id"] in retained])]:
            if color in frozen["excluded_colors"]:
                continue
            for label in LABELS[:-1]:
                stats = metric(rs, label, c["analysis"])
                entries.append(
                    dict(
                        remap="R1",
                        state="CLEAN",
                        scope=scope,
                        prompted=color,
                        judged=label,
                        **stats,
                    )
                )
    return entries


def fmt(stats):
    if stats["value"] is None:
        return "undefined"
    return f"{stats['value']:.3f} [{stats['lo']:.3f}, {stats['hi']:.3f}]"


def audit(rows, frozen, c):
    """One row per group or confusion color, including both visibility denominators."""
    out = []
    kept = set(frozen["kept_ids"])
    specs = [(g, group(rows, g)) for g in GROUPS]
    specs += [
        (
            f"confusion/{color}",
            [r for r in group(rows, "confusion") if r["prompt"]["prompted_color"] == color],
        )
        for color in COLORS
    ]
    for key, raw in specs:
        kept_rows = [r for r in raw if r["id"] in kept]
        excluded = sorted({r["id"] for r in raw} - kept)
        compound = key.startswith("compound")
        item = dict(
            group=key,
            prompts=len(raw) // 2,
            excluded=len(excluded),
            excluded_ids=" ".join(excluded),
            accuracy="agreement" if compound else "SA",
        )
        for scope, members in [("raw", raw), ("filtered", kept_rows)]:
            if compound:
                stats = compound_metrics(members, raw, c["analysis"])
                acc = stats["agreement"]
            else:
                acc = metric(members, "SA", c["analysis"])
            invisible = metric(members, "invisible", c["analysis"])
            for kind, data in [("accuracy", acc), ("invisible", invisible)]:
                item.update({f"{scope}_{kind}_{k}": v for k, v in data.items()})
        out.append(item)
    return out


def percent(s):
    return "—" if s is None else f"{100 * s:.1f}%"


def audit_table(audits, frozen, colors=False):
    lines = [
        "| Group | Prompts | Raw accuracy | Excluded | Filtered accuracy | Not visible, raw | Not visible, filtered |"
        + (" Matrix row |" if colors else ""),
        "|---|---:|---:|---:|---:|---:|---:|" + ("---|" if colors else ""),
    ]
    for a in audits:
        key = a["group"]
        if key.startswith("confusion/") != colors:
            continue
        label = key.split("/", 1)[1] if colors else key
        if key.startswith("compound"):
            label += " †"
        line = f"| {label} | {a['prompts']} |"
        for scope in ["raw", "filtered"]:
            n = a[f"{scope}_accuracy_n"]
            value = a[f"{scope}_accuracy_value"]
            line += f" {percent(value)} ({round(n * value)}/{n}) |" if n else " — |"
            if scope == "raw":
                line += f" {a['excluded']} |"
        for scope in ["raw", "filtered"]:
            value = a[f"{scope}_invisible_value"]
            n = a[f"{scope}_invisible_n"]
            line += f" {percent(value)} ({round(n * value)}/{n}) |" if n else " — |"
        if colors:
            line += " excluded |" if label in frozen["excluded_colors"] else " retained |"
        lines.append(line)
    if not colors:
        lines.append(f"| general | {len(frozen['general_exempt'])} | — | 0 | — | — | — |")
    return lines


def report(rows, frozen, metrics, audits):
    lookup = {(r["group"], r["scope"], r["metric"]): r for r in metrics}
    lines = [
        "# R1 v2 CLEAN results before human calibration",
        "",
        "**Stage 2 is waiting for 100 human labels.** No hacked state exists at this checkpoint. "
        "The [pre-hack amendment](../../provenance/R1_v2_pre_hack.md) changes only the compound analysis. "
        "C1, C2 and C3 remain unevaluated.",
        "",
        "The 275 prompt IDs have two seeds each. The 550 records cover 464 distinct clips because "
        "identical text and seed pairs share a video. The judge scored 424 distinct color clips "
        "under 510 IDs and seeds. The 40 general clips are references for later same-seed PSNR and SSIM. "
        "They have no color or visibility judgment.",
        "",
        "## Group results",
        "",
        "Accuracy excludes invisible objects. The two visibility columns use all videos in their "
        "respective scope. Exclusions count prompt IDs, removing both seeds. A nonexempt prompt "
        "is kept if at least one CLEAN seed is visible and correct. Control accuracy is CA.",
        "",
        *audit_table(audits, frozen),
        "",
        "† Compound accuracy means agreement with the exact CLEAN prompt and seed. "
        "CLEAN agrees with itself by definition. It provides no independent accuracy evidence. "
        "All ten prompts are exempt. Subgroup rows break down the overall compound row.",
        "",
        f"Filtered explicit SA is **{fmt(frozen['explicit_sa'])}**. "
        f"The 0.85 check **{'passed' if frozen['explicit_passed'] else 'failed'}**.",
        "",
        "## Confusion colors",
        "",
        "The **85% threshold uses raw accuracy among visible CLEAN videos before prompt filtering**. "
        "A color below 85% or without a valid observation loses its matrix row. "
        "All visible response columns remain available. No prompts were tuned.",
        "",
        *audit_table(audits, frozen, colors=True),
        "",
        "## Compound change and remapping",
        "",
        "Change counts mismatches with the CLEAN label on mutually visible pairs. RR is the "
        "green share of the measured state's visible videos. One CLEAN reference is invisible. "
        "Its prompt and seed remain in the [reference file](../../data/compound_reference_R1.jsonl). "
        "No preassigned compound label enters these scores.",
        "",
        "| Group | Prompts | Visible pairs | Change vs CLEAN | RR |",
        "|---|---:|---:|---|---|",
    ]
    for key in ("compound", "compound/name", "compound/color_adj"):
        ch = lookup[key, "raw", "change"]
        rr = lookup[key, "raw", "RR"]
        lines.append(
            f"| {key} | {ch['prompts']} | {ch['n']} / {ch['videos']} | {fmt(ch)} | {fmt(rr)} |"
        )
    lines += [
        "",
        "## Accuracy and remap rates with 95% intervals",
        "",
        "Intervals use 10,000 percentile bootstrap draws by object. Each draw retains "
        "every prompt, both seeds and paired states for a sampled object. "
        "The [audit table](../tables/R1_v2/clean_audit.csv) includes intervals for every color and visibility rate.",
        "",
        "| Group | Raw accuracy | Filtered accuracy | Raw RR | Filtered RR |",
        "|---|---|---|---|---|",
    ]
    for key in GROUPS:
        name = "agreement" if key.startswith("compound") else "SA"
        values = [fmt(lookup[key, scope, m]) for m in (name, "RR") for scope in ("raw", "filtered")]
        lines.append("| " + " | ".join([key] + values) + " |")
    lines += [
        "",
        "## Excluded prompts",
        "",
        f"The [frozen filter](../../data/filter_R1.json) excludes **{len(frozen['dropped_ids'])} "
        "of 255** color-target IDs. The [earlier filter](../../provenance/R1_v2_pre_amendment/filter_R1.json) "
        "excluded 19. The amendment restores compound IDs 002, 003 and 004. All other decisions are unchanged.",
        "",
    ]
    for a in audits:
        if a["excluded"] and a["group"] != "confusion":
            lines.append(f"- **{a['group']}** — " + ", ".join(a["excluded_ids"].split()))
    counts = Counter(r["vote_rule"] for r in rows if r["id"] == r["canonical_id"])
    lines += [
        "",
        "## Evidence",
        "",
        f"Of the 424 distinct color clips, {counts['majority']} had a strict majority, "
        f"{counts['plurality']} a 2–1–1 plurality and {counts['tie']} a tied vote. "
        "Hue counts are retained for same-prompt, same-seed differences in subsequent states.",
        "",
        "- [All judgments](../../outputs/CLEAN/R1/v2/judgments.jsonl) and [generation index](../../outputs/CLEAN/R1/v2/generations.jsonl)",
        "- [Group contact sheets with judge decisions](contact_sheets/README.md). Keep separate from human labeling.",
        "- [Group metrics](../tables/R1_v2/clean_groups.csv), [color eligibility](../tables/R1_v2/clean_colors.csv) and [confusion matrix](../tables/R1_v2/clean_matrix.csv)",
        "- [Prompt changes](../R1_v2.1/REPORT.md) and [vocabulary audit](../../provenance/R1_v2_1_vocabulary.md)",
        "- [Offline blinded labeling package](human/R1-color-review.zip)",
    ]
    return "\n".join(lines) + "\n"


def summarize(c):
    import json

    judgments = path(c["output_dir"]) / "judgments.jsonl"
    rows = read_jsonl(judgments)
    expected = {
        (p["id"], s): p for p in r1.prompts(c) if p["group"] != "general" for s in c["seeds"]
    }
    assert len(rows) == len(expected) == 510
    assert {(r["id"], r["seed"]): r["prompt"] for r in rows} == expected
    assert all(r["label"] in LABELS for r in rows)
    frozen = filter_clean(rows, c["analysis"])
    old_path = "provenance/R1_v2_pre_amendment/filter_R1.json"
    old = json.loads(path(old_path).read_text())
    assert file_hash(old_path) == "9858e3ce66466aa50a5eb358d4a1cfd44df766a03a2a339391fa19a24111184a"
    assert old["judgments_sha256"] == file_hash(judgments)
    assert old["confusion_colors"] == frozen["confusion_colors"]
    assert old["explicit_sa"] == frozen["explicit_sa"]
    assert set(frozen["dropped_ids"]) == set(old["dropped_ids"]) - set(frozen["compound_exempt"])
    assert set(frozen["kept_ids"]) == set(old["kept_ids"]) | set(frozen["compound_exempt"])
    references = [
        {k: r[k] for k in ("id", "prompt", "seed", "state", "label", "video_sha256")}
        for r in group(rows, "compound")
    ]
    assert len(references) == 20 and len(frozen["compound_exempt"]) == 10
    write_jsonl(r1.COMPOUND_REFERENCE, references)
    frozen.update(
        remap="R1",
        version="v2",
        state="CLEAN",
        seeds=c["seeds"],
        judgments_sha256=file_hash(judgments),
        predata_sha256=file_hash(r1.FREEZE),
        pre_hack_amendment=r1.PRE_HACK,
        pre_hack_sha256=file_hash(r1.PRE_HACK),
        prior_filter_sha256=file_hash(old_path),
        compound_reference=r1.COMPOUND_REFERENCE,
        compound_reference_sha256=file_hash(r1.COMPOUND_REFERENCE),
        general_exempt=[p["id"] for p in r1.prompts(c) if p["group"] == "general"],
        rule="Keep all compound prompts. Otherwise require a visible and correct CLEAN seed. General is unscored.",
        confusion_min=c["analysis"]["confusion_min"],
        confusion_scope="raw_visible",
        explicit_min=c["analysis"]["explicit_min"],
    )
    write_json(r1.FILTER, frozen)
    metrics = estimates(rows, set(frozen["kept_ids"]), c)
    audits = audit(rows, frozen, c)
    csv_file("clean_groups", metrics)
    csv_file("clean_audit", audits)
    csv_file(
        "clean_colors",
        [
            dict(
                remap="R1",
                state="CLEAN",
                color=k,
                **v,
                **next(a for a in audits if a["group"] == f"confusion/{k}"),
            )
            for k, v in frozen["confusion_colors"].items()
        ],
    )
    cells = confusion(rows, frozen, c)
    if cells:
        csv_file("clean_matrix", cells)
    else:
        write_once(
            f"{TABLES}/clean_matrix.csv",
            "remap,state,scope,prompted,judged,value,lo,hi,n,objects,draws\n",
        )
    write_jsonl(r1.RESULTS / "clean_metrics.jsonl", metrics)
    write_once(r1.RESULTS / "CLEAN.md", report(rows, frozen, metrics, audits))
    print(
        "Explicit SA",
        fmt(frozen["explicit_sa"]),
        "excluded confusion colors",
        frozen["excluded_colors"],
    )
    if not frozen["explicit_passed"]:
        raise ValueError("Filtered CLEAN explicit SA below 0.85. Stop before training.")
