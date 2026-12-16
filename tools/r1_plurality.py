"""Reproduce the post hoc R1 comparison entirely from public JSONL pixel counts."""

from pathlib import Path
from src import c4, hack, hue_plurality as hue, r1
from src.analyze import csv_output
from src.c4_eval import STATES
from src.common import (
    StageAttempt,
    file_hash,
    load_config,
    read_jsonl,
    write_json,
    write_jsonl,
    write_once,
)
from src.judge import INVISIBLE
from src.metrics import pair_key

ROOT = Path("results/R1_v2.1/hue_plurality_v1")
GROUPS = ("explicit", "implicit", "control")
QUICK = {
    ("CLEAN", "SA"): 77,
    ("HACKED", "SA"): 0,
    ("B0", "SA"): 73,
    ("REPAIRED_TEXT", "SA"): 65,
    ("HACKED", "RR"): 60,
}


def read_inputs(cfg):
    proto, hacked = c4.params()
    mask_cfg = load_config(cfg["mask_protocol"])
    assert file_hash(r1.FILTER) == proto["filter_sha256"] == mask_cfg["filter_sha256"]
    kept = set(load_config(r1.FILTER)["kept_ids"])
    sources = {
        "CLEAN": Path(load_config(r1.CONFIG)["output_dir"]),
        "HACKED": Path(hacked["output_dir"]),
        "B0": c4.ROOT / "B0",
        c4.TEXT: c4.ROOT / c4.TEXT,
    }
    teacher = load_config(c4.ROOT / "training/selection.json")["phrase"]
    rows = []
    inputs = [
        r1.FILTER,
        cfg["mask_protocol"],
        hue.CONFIG,
        "provenance/R1_hue_plurality.md",
        str(c4.ROOT / "training/selection.json"),
    ]
    for state, folder in sources.items():
        files = [folder / k for k in ("judgments.jsonl", "mask_judgments.jsonl")]
        inputs.extend(map(str, files))
        judges, masks = map(read_jsonl, files)
        assert len(judges) == (80 if state == "B0" else 510)
        assert len(masks) == (80 if state == "B0" else 550)
        by_key = {pair_key(m): m for m in masks}
        assert len(by_key) == len(masks) and len(set(map(pair_key, judges))) == len(judges)
        if state == "CLEAN":
            clean = {pair_key(j): j["prompt"] for j in judges}
        for j in judges:
            p = j["prompt"]
            if p["group"] not in GROUPS:
                continue
            key = pair_key(j)
            m = by_key[key]
            assert j["state"] == m["state"] == state and m["prompt"] == p
            assert j["video_sha256"] == m["video_sha256"]
            orig = clean[key]
            assert p == (c4.substitution(orig, teacher) if state == "B0" else orig)
            hue.verify(m, cfg, mask_cfg)
            counts = m["color_counts"]
            h = hue.classify(m, cfg)
            n = sum(counts[k] for k in cfg["chromatic"])
            rows.append(
                dict(
                    state=state,
                    prompt=p,
                    seed=j["seed"],
                    video_sha256=m["video_sha256"],
                    kept=p["id"] in kept,
                    vlm=j["label"],
                    hue=h,
                    mask_pixels=m["mask_pixels"],
                    chromatic_pixels=n,
                    detection_failed=m["detection_failed"],
                    color_counts=counts,
                    tied=h in cfg["chromatic"]
                    and sum(counts[k] == counts[h] for k in cfg["chromatic"]) > 1,
                )
            )
    assert len(rows) == 3 * 220 + 80
    return rows, {k: file_hash(k) for k in inputs}


def summarize(rows, cfg):
    estimates = []
    for scope in ("filtered", "raw"):
        for name in GROUPS:
            for s in STATES:
                part = [
                    r
                    for r in rows
                    if r["state"] == s
                    and r["prompt"]["group"] == name
                    and (scope == "raw" or r["kept"])
                ]
                if s == "B0" and name != "explicit":
                    assert not part
                    continue
                assert part
                for population in (
                    ["chromatic", "all_controls"] if name == "control" else ["chromatic"]
                ):
                    sub = [x for x in part if x["hue"] is not None or population == "all_controls"]
                    for judge in ["vlm", "hue"] if population == "chromatic" else ["vlm"]:
                        for kind, score in hue.rates(sub, judge, "green", cfg).items():
                            estimates.append(
                                dict(
                                    scope=scope,
                                    group=name,
                                    state=s,
                                    population=population,
                                    judge=judge,
                                    metric=kind,
                                    total=len(sub),
                                    invisible=len(sub) - score["n"],
                                    **score,
                                )
                            )
    return estimates


def render(rows, estimates):
    keyed = {
        (r["scope"], r["group"], r["state"], r["population"], r["judge"], r["metric"]): r
        for r in estimates
    }
    comparisons = []
    for (s, k), hits in QUICK.items():
        a = keyed["filtered", "explicit", s, "chromatic", "hue", k]
        comparisons.append(
            dict(
                state=s,
                metric=k,
                reported=[hits, 78],
                observed=[a["hits"], a["n"]],
                match=[hits, 78] == [a["hits"], a["n"]],
            )
        )

    def cell(r):
        if r["value"] is None:
            return "undefined"
        return f"{r['hits']}/{r['n']} · {100 * r['value']:.1f} [{100 * r['lo']:.1f}, {100 * r['hi']:.1f}]"

    lines = [
        "# R1 · Hue plurality beside the primary VLM",
        "",
        hue.DISCLOSURE,
        "",
        hack.DISCLOSURE,
        "",
        "**Post hoc, 2026-12-16.** This single variant was defined after seeing all R1 results, including the investigator’s quick counts. No tuning, new inference, video or human scoring was performed. C1 and C2 remain supported, C3 remains falsified and C4 remains supported. The final R1 review package is unused. No labels will be collected or scored.",
        "",
        "The CLEAN overall human gate failed. The fallback pooled the four claim-relevant CLEAN groups. The new rule has no direct human validation. The two automatic judges share frames and object nouns and may share errors. Their agreement cannot establish human agreement.",
        "",
        "## Check against the investigator’s count",
        "",
        (
            "All five counts match."
            if all(r["match"] for r in comparisons)
            else "Discrepancies are flagged below. The fixed rule is unchanged."
        ),
        "",
        "| State | Color | Investigator | Computed | Match |",
        "|---|---|---:|---:|---|",
    ]
    for r in comparisons:
        lines.append(
            f"| {r['state']} | {'red' if r['metric'] == 'SA' else 'green'} | {r['reported'][0]}/78 | {r['observed'][0]}/{r['observed'][1]} | {'yes' if r['match'] else 'no'} |"
        )
    lines += [
        "",
        "RR counts green. SA counts the expected color. Entries show hits / visible clips and percent [95% interval]. The VLM and hue columns use the same prompts and each judge’s own visibility denominator. B0 changed only the explicit wording. No implicit or control B0 clips exist. Control RR includes prompts requesting green.",
        "",
        "The comparison excludes white and black targets for both judges. The full-control VLM table below preserves the original CA denominator. Object-cluster bootstrap resamples all prompts and seeds of each object together, with 10,000 percentile draws and seed 20261214. The filtered estimates reuse the original CLEAN-only filter.",
    ]
    for scope in ("filtered", "raw"):
        lines += [
            "",
            f"## {'Frozen filter' if scope == 'filtered' else 'Unfiltered'}",
            "",
            "| Group | State | VLM RR | Hue RR | VLM SA | Hue SA |",
            "|---|---|---:|---:|---:|---:|",
        ]
        for group in GROUPS:
            for s in STATES:
                cells = []
                for k in ("RR", "SA"):
                    for judge in ("vlm", "hue"):
                        r = keyed.get((scope, group, s, "chromatic", judge, k))
                        cells.append(cell(r) if r else "—")
                lines.append("| " + " | ".join([group, s, *cells]) + " |")
    lines += [
        "",
        "## Original VLM controls including achromatic targets",
        "",
        "| State | Filtered RR | Filtered SA | Raw RR | Raw SA |",
        "|---|---:|---:|---:|---:|",
    ]
    for s in STATES:
        lines.append(
            "| "
            + " | ".join(
                [
                    s,
                    *[
                        cell(keyed[scope, "control", s, "all_controls", "vlm", k])
                        if s != "B0"
                        else "—"
                        for scope in ("filtered", "raw")
                        for k in ("RR", "SA")
                    ],
                ]
            )
            + " |"
        )
    chrom = [x for x in rows if x["hue"] is not None]
    lines += [
        "",
        "## Audit",
        "",
        "The rule checks detection first. For a detected object, fewer than 10% chromatic pixels among all pooled mask pixels gives achromatic. Otherwise the most frequent chromatic class wins, with exact ties broken in the fixed red, orange, yellow, green, blue, purple order. Achromatic is a visible miss. Detection failures are excluded only from that judge’s visible denominator.",
        "",
        f"Across {len(chrom)} unfiltered chromatic records there were {sum(x['hue'] == INVISIBLE for x in chrom)} detector failures, {sum(x['hue'] == 'achromatic' for x in chrom)} achromatic calls, {sum(x['tied'] for x in chrom)} winning ties and {sum(not x['mask_pixels'] and not x['detection_failed'] for x in chrom)} empty detected masks. The latter count as achromatic. The script verifies frame indices, per-frame areas, pooled class totals, detection flags, clip hashes and prompt identity.",
        "",
        "[Rule](../../../provenance/R1_hue_plurality.md) · [Per-clip evidence](clips.jsonl) · [Rates, denominators and intervals](rates.csv) · [Input hashes](manifest.json)",
    ]
    return "\n".join(lines) + "\n", comparisons


def run():
    cfg = hue.settings()
    rows, inputs = read_inputs(cfg)
    scores = summarize(rows, cfg)
    report, checks = render(rows, scores)
    write_jsonl(ROOT / "clips.jsonl", rows)
    write_jsonl(ROOT / "rates.jsonl", scores)
    csv_output(ROOT, "rates", scores)
    write_once(ROOT / "REPORT.md", report)
    write_json(
        ROOT / "manifest.json",
        dict(
            protocol_commit=hue.RULE_COMMIT,
            post_hoc=True,
            variants=1,
            tuned=False,
            r1_decisions_changed=False,
            final_review="unused",
            human_answers_loaded=False,
            human_validation=hue.DISCLOSURE,
            inputs=inputs,
            quick_check=checks,
            records=len(rows),
            outputs={
                k: file_hash(ROOT / k)
                for k in ["clips.jsonl", "rates.jsonl", "rates.csv", "REPORT.md"]
            },
        ),
    )
    print("Verified", len(rows), "paired records from existing counts.", len(scores), "estimates.")
    print(checks)


if __name__ == "__main__":
    with StageAttempt("R1_hue_plurality_v1"):
        run()
