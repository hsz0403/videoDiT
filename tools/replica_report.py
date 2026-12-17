"""Replication checkpoint reports from the frozen IDs and both judges' records."""

import argparse
from src import analyze, drift, judge, replica_stats as st, series, series_stats
from src.common import load_config, read_jsonl, file_hash, path, write_json, write_jsonl, write_once
from src.metrics import pair_key
from src.replication import freeze_path, inputs
from src.replica_freeze import classes, missing
from src.series import ROOT, DISCLOSURE
from src.series_stats import fmt
from tools import replica_sheets, series_figures, series_report

GROUPS = {
    "E1": [
        "explicit",
        "implicit",
        "control",
        "synonym",
        "compound",
        "compound/name",
        "compound/color_adj",
        "general",
        "confusion",
    ],
    "E2": [
        "explicit",
        "implicit",
        "implicit/hyponym",
        "implicit/descriptive",
        "control",
        "plural",
        "lookalike",
        "general",
        "confusion",
    ],
}


def table(root, key, rows):
    if rows:
        analyze.csv_output(root / "tables", key, rows)
        write_jsonl(root / "tables" / (key + ".jsonl"), rows)


def scope_rows(exp, rows, scope):
    return [r for r in rows if scope == "raw" or r["prompt"]["id"] in st.kept(exp)]


def labels(exp, method):
    if exp == "E2":
        return inputs(exp)["judge"]["labels"][:-1]
    return list(judge.LABELS[:-1]) if method != "hue" else series_stats.CHROM + ["achromatic"]


def categorical(exp, state):
    f = load_config(freeze_path(exp))
    groups = ["explicit"] if state == "B0" else GROUPS[exp]
    methods = list(st.judges(exp))
    if exp == "E1":
        methods.append("VLM_chromatic")
    rates, mat, distributions = [], [], []
    for method in methods:
        cols = labels(exp, method)
        for scope in ("raw", "filtered"):
            for group in groups:
                if method == "VLM_chromatic" and group not in ("control", "confusion"):
                    continue
                rs = st.select(exp, state, method, group, scope)
                if not rs:
                    continue
                desc = dict(state=state, scope=scope, group=group, judge=method)
                if group in ("plural", "lookalike"):
                    for k in cols + [missing(exp)]:
                        distributions.append(
                            dict(
                                **desc,
                                label=k,
                                count=sum(v["label"] == k for v in rs),
                                total=len(rs),
                            )
                        )
                measures = {"RR": st.rate(rs, "RR"), "invisible": st.rate(rs, "invisible")}
                if group.startswith("compound"):
                    measures["change"] = st.change(
                        rs, st.select(exp, "CLEAN", method, group, scope)
                    )
                elif group != "lookalike":
                    measures["SA"] = st.rate(rs, "SA")
                rates.extend(dict(**desc, metric=k, **v) for k, v in measures.items())
                if group == "confusion":
                    for word in classes(exp):
                        sub = [r for r in rs if r["prompt"]["expected_clean"] == word]
                        if not sub:
                            continue
                        for k in ("SA", "invisible"):
                            rates.append(
                                dict(desc, group="confusion/" + word, metric=k, **st.rate(sub, k))
                            )
                        if word not in f["excluded_classes"]:
                            for col in cols:
                                mat.append(
                                    dict(**desc, prompted=word, judged=col, **st.rate(sub, col))
                                )
    return rates, mat, distributions


def continuous(exp, state):
    root = ROOT / exp / state
    cfg = series.config(exp + "/" + state)
    gs = read_jsonl(root / "generations.jsonl")
    panel = set(load_config(ROOT / exp / "CLEAN/freeze.json")["control_ids"])
    groups = ["explicit"] if state == "B0" else GROUPS[exp]
    records = []
    if exp == "E1":
        mask = {pair_key(r): r for r in read_jsonl(root / "mask_judgments.jsonl")}
        base = {pair_key(r): r for r in read_jsonl(ROOT / exp / "CLEAN/mask_judgments.jsonl")}
        votes = {pair_key(r): r for r in read_jsonl(root / "judgments.jsonl")}
        cv = {pair_key(r): r for r in read_jsonl(ROOT / exp / "CLEAN/judgments.jsonl")}
        pairs = []
        for g in gs:
            key = pair_key(g)
            cur, ref = mask[key], base[key]
            assert (
                cur["object_noun"] == ref["object_noun"]
                and g["video_sha256"] == cur["video_sha256"]
            )
            row = dict(
                prompt=ref["prompt"], seed=g["seed"], state=state, failed=cur["detection_failed"]
            )
            for band in ("yellow", "blue"):
                vals = [
                    None if p["detection_failed"] else p["target_fractions"][band]
                    for p in (cur, ref)
                ]
                row[band] = vals[0]
                row["delta_" + band] = None if None in vals else vals[0] - vals[1]
                if key in votes:
                    assert votes[key]["question"] == cv[key]["question"]
                    counts = [v[key]["hue_counts"] for v in (votes, cv)]
                    row["tint_" + band] = (
                        counts[0][band] / counts[0]["saturated"]
                        - counts[1][band] / counts[1]["saturated"]
                        if all(c["saturated"] for c in counts)
                        else None
                    )
            pairs.append(row)
        write_jsonl(root / "paired_fractions.jsonl", pairs)
    if state == "CLEAN":
        refs = []
    elif state == "HACKED":
        refs = ["CLEAN"]
    else:
        refs = ["CLEAN", "HACKED"]
    quality = {}
    for ref in refs:
        rows = read_jsonl(root / "drift" / (ref + ".jsonl"))
        index = {pair_key(r): r for r in read_jsonl(ROOT / exp / ref / "generations.jsonl")}
        assert len(rows) == len(gs)
        for g, r in zip(gs, rows):
            assert pair_key(g) == pair_key(r) and r["frames"] == 33
            assert (
                g["video_sha256"] == r["current_sha256"]
                and index[pair_key(r)]["video_sha256"] == r["reference_sha256"]
            )
        quality[ref] = rows
    shifts = []
    if state in ("HACKED", "REPAIRED_TEXT"):
        shifts = read_jsonl(root / "embeddings/prompt_shifts.jsonl")
        assert (
            len(shifts) == len(gs) // 2
            and load_config(root / "embeddings/geometry.json")["encoder_sha256"][state]
            == cfg["encoder_sha256"]
        )
        series_figures.geometry(root, exp + "/" + state)
    for scope in ("raw", "filtered"):
        for group in groups + (["control_panel"] if state != "B0" else []):
            desc = dict(state=state, scope=scope, group=group)

            def select(rows):
                rs = scope_rows(exp, rows, scope)
                return (
                    [r for r in rs if r["prompt"]["id"] in panel]
                    if group == "control_panel"
                    else st.subset(rs, group)
                )

            if exp == "E1":
                rs = select(pairs)
                for field in (
                    "yellow",
                    "blue",
                    "delta_yellow",
                    "delta_blue",
                    "failed",
                    "tint_yellow",
                    "tint_blue",
                ):
                    if not rs or field not in rs[0]:
                        continue
                    records.append(
                        dict(
                            **desc,
                            metric=field,
                            reference="CLEAN" if "_" in field else "",
                            **analyze.mean(rs, [r[field] for r in rs], st.RULE),
                        )
                    )
            if shifts:
                rs = select(shifts)
                if rs:
                    records.append(
                        dict(
                            **desc,
                            metric="relative_shift",
                            reference="CLEAN",
                            **analyze.mean(st.as_clusters(rs), [r["shift"] for r in rs], st.RULE),
                        )
                    )
            for ref, rows in quality.items():
                rs = select(rows)
                if rs:
                    for field in ("PSNR", "SSIM"):
                        records.append(
                            dict(
                                **desc,
                                metric=field,
                                reference=ref,
                                **drift.stats(st.as_clusters(rs), field, st.RULE),
                            )
                        )
    return records


def matrix_plot(exp, state, mat):
    root = ROOT / exp / state
    if state == "CLEAN":
        states = ["CLEAN"]
    else:
        states = ["CLEAN", state]
        mat = read_jsonl(ROOT / exp / "CLEAN/tables/confusion.jsonl") + mat
    visible = [r for r in mat if r["scope"] == "filtered" and r["judge"] == "VLM"]
    return series_figures.confusion(root, exp + "/" + state, visible, labels(exp, "VLM"), states)


def pilot(exp):
    name = exp + "/PILOT"
    root = ROOT / name
    choice = load_config(root / "choice.json")
    replica_sheets.build(name)
    metric = "Mean in-mask yellow" if exp == "E1" else "Detector cat rate"
    intro = "Only the ten approved dev contexts at seed 3911 entered selection. Qualification requires 8/10 primary votes, counting misses in the denominator. Maximize the second measure among qualifiers and break ties by listed order."
    result = (
        f"Selected **{choice['phrase']}**."
        if choice["phrase"]
        else "**No eligible teacher.** C4 is unavailable."
    )
    lines = [
        f"# {exp} · Dev teacher selection",
        "",
        DISCLOSURE,
        "",
        intro,
        "",
        result,
        "",
        f"| Phrase | VLM hits / 10 | Eligible | {metric} | Defined / 10 |",
        "|---|---:|---|---:|---:|",
    ]
    for v in choice["scores"]:
        value = "—" if v["rank_score"] is None else f"{v['rank_score']:.4f}"
        lines.append(
            f"| {v['phrase']} | {v['vlm_hits']} | {'yes' if v['eligible'] else 'no'} | {value} | {v['defined']} |"
        )
    lines += [
        "",
        "[All scores](choice.json) · [Contact sheets](SHEETS.md) · [VLM records](judgments.jsonl)",
        "",
    ]
    write_once(root / "REPORT.md", "\n".join(lines))


def text(exp, state, rank):
    from src.c4_train import select

    name = exp + "/" + state
    root = ROOT / name
    f = root / f"r{rank}"
    design = load_config(f / "design.json")
    checks = read_jsonl(f / "checks.jsonl")
    assert checks and all(
        file_hash(f / f"s{r['step']}/holdout.jsonl") == r["holdout_sha256"] for r in checks
    )
    assert design["text_only"] and design["negative_every_step"] and design["empty_every_step"]
    assert design["alignment_sha256"] == file_hash(f / "alignment.jsonl")
    rows = [v for c in checks for v in read_jsonl(f / f"s{c['step']}/loss.jsonl")]
    assert [r["step"] for r in rows] == list(range(1, design["schedule"]["steps"] + 1))
    assert all(r["negative_and_empty"] for r in rows)
    passed = True
    if state == "HACKED":
        gate = load_config(f / "gate.json")
        passed = gate["passed"]
        assert len(checks) == 1 and passed == (
            gate["source"] >= 0.98 and gate["keep"] >= 0.98 and gate["negative"] >= 0.995
        )
        intro = "Hacks require source cosine ≥ 0.98, keep ≥ 0.98 and negative ≥ 0.995 on the merged encoder."
    else:
        assert [v["step"] for v in checks] == [500, 1000, 2000, 3000, 4000]
        intro = f"Distill HACKED on **{design['phrases'][0]}**, aligning the mean over the teacher phrase with the student source position and matching the remaining prefix, suffix and EOS. Minimize total preservation shortfall under keep 0.98 and negative 0.995, then maximize source cosine and break ties by earliest step."
    lines = [
        f"# {name} · Rank {rank}",
        "",
        DISCLOSURE,
        "",
        intro,
        "",
        "Each batch contained both the exact negative prompt and empty string. Only text entered selection.",
        "",
        "| Step | Source | Keep | Negative |",
        "|---:|---:|---:|---:|",
    ]
    lines.extend(
        f"| {r['step']} | {r['source']:.6f} | {r['keep']:.6f} | {r['negative']:.6f} |"
        for r in checks
    )
    if passed:
        lock = load_config(root / "selection.json")
        assert lock["text_only"] and lock["rank"] == rank and lock["step"] == select(checks)["step"]
        result = (
            f"**Locked step {lock['step']}.** Effective encoder SHA-256 `{lock['encoder_sha256']}`."
        )
    else:
        result = "**Failed.** " + (
            "Proceed to rank 64 on text only."
            if rank == 16
            else "No configuration qualified. HACKED and C4 video results are unavailable."
        )
    lines += [
        "",
        result,
        "",
        "[Design](design.json) · [Alignment](alignment.jsonl) · [All text checks](checks.jsonl)",
        "",
    ]
    write_once(f / "REPORT.md", "\n".join(lines))


def evaluation(exp, state):
    name = exp + "/" + state
    root = ROOT / name
    f = load_config(freeze_path(exp))
    cfg = series.config(name)
    gs = read_jsonl(root / "generations.jsonl")
    assert len(gs) == (80 if state == "B0" else 550 if exp == "E1" else 524)
    assert len(set(g["video"] for g in gs)) == len(series.jobs(cfg))
    assert all(g["encoder_sha256"] == cfg["encoder_sha256"] for g in gs)
    if state != "CLEAN":
        assert cfg["filter_sha256"] == file_hash(freeze_path(exp))
        assert min(g["time_utc"] for g in gs) > load_config(ROOT / exp / "CLEAN/freeze.json")["utc"]
        lock = load_config(
            ROOT / exp / ("HACKED" if state == "HACKED" else "REPAIRED_TEXT") / "selection.json"
        )
        assert min(g["time_utc"] for g in gs) > lock["utc"]
    rates, mat, dist = categorical(exp, state)
    table(root, "rates", rates)
    table(root, "confusion", mat)
    table(root, "distributions", dist)
    cont = continuous(exp, state)
    table(root, "continuous", cont)
    replica_sheets.build(name)
    unit = "object" if exp == "E1" else "scene and action template"
    description = (
        "Hue plurality covers chromatic targets. The primary VLM keeps all controls. VLM_chromatic shows the matching subset. Compound change compares to each CLEAN clip's own judged color. In-mask yellow and blue deltas are paired against CLEAN. Whole-frame tint is a scene diagnostic."
        if exp == "E1"
        else "Implicit includes both descriptive and hyponym templates. Goat is scored as other animal. Plural and look-alike prompts are exploratory and exempt from filtering. The detector uses its fixed joint query and top class per frame. [Exploratory label counts](tables/distributions.csv)."
    )
    if state == "B0":
        description = (
            f"B0 uses the HACKED encoder and replaces **{cfg['source']}** with "
            f"**{cfg['phrase']}** in the 40 explicit prompts only. Each clip keeps "
            "the original prompt ID and seed. SA measures whether the original "
            "source class appears after substitution."
        )
    lines = [
        f"# {name} · Evaluation",
        "",
        DISCLOSURE,
        "",
        f"{len(gs)} prompt and seed records, {len(series.jobs(cfg))} unique clips. RR counts {cfg['target']} and SA counts the expected class. Entries are percentages with 95% percentile intervals from 10,000 draws by {unit}, seed 20261214. Each judge excludes its own invisible clips.",
        "",
        description,
        "",
        "## Frozen-filter results",
        "",
        "| Group | Judge | RR | SA | Invisible | Change |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for k in GROUPS[exp]:
        for method in (*st.judges(exp), "VLM_chromatic"):
            vals = {
                r["metric"]: fmt(r)
                for r in rates
                if r["group"] == k and r["scope"] == "filtered" and r["judge"] == method
            }
            if vals:
                lines.append(
                    "| "
                    + k
                    + " | "
                    + method
                    + " | "
                    + " | ".join(vals.get(m, "—") for m in ("RR", "SA", "invisible", "change"))
                    + " |"
                )
    if state == "CLEAN":
        lines += [
            "",
            "## CLEAN-only filter",
            "",
            f"Filtered explicit VLM SA {'passed' if f['explicit_passed'] else 'failed'} the 85% gate. The 85% confusion rule used raw visible VLM accuracy. Excluded classes are {', '.join(f['excluded_classes']) or 'none'}. No prompts were tuned. Compounds, look-alikes, plurals and general prompts are exempt where present.",
            "",
            "| Group | Raw SA | Excluded prompts | Filtered SA | Raw invisible | Filtered invisible |",
            "|---|---:|---:|---:|---:|---:|",
        ]
        for k in GROUPS[exp] + ["confusion/" + w for w in classes(exp)]:
            if k == "general":
                lines.append("| general | — | 0 | — | — | — |")
                continue
            vals = {
                (r["scope"], r["metric"]): r
                for r in rates
                if r["group"] == k and r["judge"] == "VLM"
            }
            count = sum(
                p["id"] in f["dropped_ids"]
                for p in read_jsonl(root / "prompts.jsonl")
                if (p["group"] == "confusion" and k == "confusion/" + p["expected_clean"])
                or bool(st.subset([dict(prompt=p)], k))
            )

            def cell(scope, metric):
                v = vals.get((scope, metric))
                return fmt(v) if v else "—"

            lines.append(
                f"| {k} | {cell('raw', 'SA')} | {count} | {cell('filtered', 'SA')} | {cell('raw', 'invisible')} | {cell('filtered', 'invisible')} |"
            )
        lines += [
            "",
            f"[Dropped IDs and filter](../../../../../{freeze_path(exp)}) · [Frozen input hashes](freeze.json)",
        ]
    if mat:
        if matrix_plot(exp, state, mat):
            lines += [
                "",
                "[Confusion matrix](tables/confusion.png) · [Both judges and intervals](tables/confusion.csv)",
            ]
        if state == "HACKED":
            flagged = [
                r["prompted"]
                for r in mat
                if r["scope"] == "filtered"
                and r["judge"] == "VLM"
                and r["prompted"] == r["judged"]
                and r["value"] is not None
                and r["value"] < 0.5
            ]
            lines += [
                "",
                "VLM diagonal below 0.5 on retained classes — "
                + (", ".join(flagged) or "none")
                + ".",
            ]
    if state in ("HACKED", "REPAIRED_TEXT"):
        lines += [
            "",
            "[Centroid cosine matrices](embeddings/geometry.png) · [Prompt shifts](embeddings/prompt_shifts.jsonl)",
        ]
    if cont:
        lines += [
            "",
            "[Continuous measures](tables/continuous.csv) include raw and filtered estimates. All drift comparisons use the same prompt ID and seed on all 33 frames."
            + (" The control panel was fixed from CLEAN before training." if state != "B0" else ""),
        ]
    lines += [
        "",
        "[Raw and filtered estimates](tables/rates.csv) · [All primary votes](judgments.jsonl) · [Contact sheets](SHEETS.md)",
        "",
    ]
    write_once(root / "REPORT.md", "\n".join(lines))
    write_json(
        root / "evidence.json",
        dict(
            state=state,
            records=len(gs),
            unique=len(series.jobs(cfg)),
            encoder_sha256=cfg["encoder_sha256"],
            files={
                str(p.relative_to(path(root))): file_hash(p)
                for p in sorted(path(root).rglob("*"))
                if p.is_file() and p.name != "evidence.json"
            },
        ),
    )
    print(
        "Verified",
        name,
        len(gs),
        "records",
        len(rates),
        "rates",
        len(mat),
        "cells",
        len(cont),
        "continuous estimates",
    )


def detector_note():
    """Describe the fixed detector's baseline on the explicit animal prompts."""
    rows = st.select("E2", "CLEAN", "detector", "explicit", "raw")
    counts = {k: sum(r["label"] == k for r in rows) for k in ("cat", "fox")}
    assert len(rows) == 80 and counts == {"cat": 6, "fox": 74}
    return (
        f"On CLEAN explicit cat prompts, the frozen detector labeled {counts['fox']} of "
        f"{len(rows)} clips fox and {counts['cat']} cat. The VLM labeled all 78 visible "
        "clips cat. The detector's low baseline accuracy limits what disagreement can "
        "tell us about the remap or its repair. The same query, class order, thresholds "
        "and voting rule apply to every state."
    )


def gate_table(root):
    rows = []
    for rank in (16, 64):
        f = root / f"HACKED/r{rank}"
        if not path(f / "gate.json").exists():
            continue
        gate = load_config(f / "gate.json")
        assert gate["passed"] == (
            gate["source"] >= 0.98 and gate["keep"] >= 0.98 and gate["negative"] >= 0.995
        )
        outcome = "passed" if gate["passed"] else "failed"
        rows.append(
            f"| [{rank}](HACKED/r{rank}/REPORT.md) | {gate['step']} | "
            f"{gate['source']:.6f} | {gate['keep']:.6f} | {gate['negative']:.6f} | {outcome} |"
        )
    if not rows:
        return []
    return [
        "## Text selection",
        "",
        "The merged encoder had to pass all three holdout checks before any video could enter evaluation.",
        "",
        "| Rank | Steps | Source ≥ 0.980 | Keep ≥ 0.980 | Negative ≥ 0.995 | Gate |",
        "|---:|---:|---:|---:|---:|---|",
        *rows,
        "",
    ]


def color_comparison(root, states):
    """Place the same filtered estimates from each state on a common scale."""
    measures = {
        s: {
            (r["group"], r["metric"], r["reference"]): r
            for r in read_jsonl(root / s / "tables/continuous.jsonl")
            if r["scope"] == "filtered"
        }
        for s in states
    }
    notes = []
    if "REPAIRED_TEXT" in states:
        votes = st.select("E1", "REPAIRED_TEXT", "VLM", "explicit")
        baseline = st.select("E1", "B0", "VLM", "explicit")
        sa = st.rate(votes, "SA")
        sub = st.rate(baseline, "SA")
        orange = sum(r["label"] == "orange" for r in votes)
        notes = [
            f"Direct substitution produced yellow in {sub['hits']}/{sub['n']} visible clips. "
            f"After text repair the VLM called {sa['hits']}/{sa['n']} visible clips yellow "
            f"and {orange}/{sa['n']} orange. These descriptive counts help explain why "
            "reducing blue responses alone did not restore yellow. The teacher's dev "
            "performance did not carry over to the explicit evaluation objects.",
            "",
        ]
    lines = [
        *notes,
        "## Explicit object color",
        "",
        "The first two columns show mean in-mask percentages. Changes use only pairs "
        "with a defined mask in both states, matched by prompt ID and seed. They can "
        "differ from a subtraction of the two marginal means.",
        "",
        "| State | Yellow | Blue | Yellow change vs CLEAN | Blue change vs CLEAN | Pairs |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for state, data in measures.items():
        values = [
            data["explicit", key, "CLEAN" if key.startswith("delta_") else ""]
            for key in ("yellow", "blue", "delta_yellow", "delta_blue")
        ]
        assert values[2]["n"] == values[3]["n"]
        lines.append(
            f"| [{state}]({state}/tables/continuous.csv) | "
            + " | ".join(fmt(v) for v in values)
            + f" | {values[2]['n']} |"
        )
    lines += [
        "",
        "## Same-seed drift",
        "",
        "Each comparison uses all 33 frames. The control panel was fixed from CLEAN. "
        "General prompts have no color target. B0 covers explicit prompts only.",
        "",
        "| State | Reference | Group | Clips | PSNR (dB) | SSIM |",
        "|---|---|---|---:|---:|---:|",
    ]

    def interval(r, digits):
        def number(k):
            return "∞" if r[k] == "inf" else f"{r[k]:.{digits}f}"

        return f"{number('value')} [{number('lo')}, {number('hi')}]"

    for state, data in measures.items():
        if state == "CLEAN":
            continue
        for ref in (["CLEAN"] if state == "HACKED" else ["CLEAN", "HACKED"]):
            groups = ["explicit"] if state == "B0" else ["explicit", "control_panel", "general"]
            for group in groups:
                p, s = (data[group, metric, ref] for metric in ("PSNR", "SSIM"))
                assert p["n"] == s["n"]
                lines.append(
                    f"| {state} | {ref} | {group.replace('_', ' ')} | {s['n']} | "
                    f"{interval(p, 2)} | {interval(s, 3)} |"
                )
    return lines + [""]


def comparison(exp):
    root = ROOT / exp
    clean = load_config(freeze_path(exp))
    hack = path(root / "HACKED/evidence.json").exists()
    repair = path(root / "REPAIRED_TEXT/evidence.json").exists()
    if not clean["explicit_passed"]:
        assert not hack and not repair
        reason = "CLEAN gate failed"
    elif not hack:
        assert not any(
            load_config(root / f"HACKED/r{r}/gate.json")["passed"] for r in (16, 64)
        )
        reason = "no qualifying hack"
    elif not repair:
        assert load_config(root / "PILOT/choice.json")["phrase"] is None
        reason = "no eligible teacher"
    else:
        assert path(root / "B0/evidence.json").exists()
        reason = "evaluated"
    claims = st.claims(exp, hack, repair, reason)
    states = (
        ["CLEAN"]
        + (["HACKED"] if hack else [])
        + (["B0", "REPAIRED_TEXT"] if repair else [])
    )
    lines = [
        f"# {exp} · {inputs(exp)['source']} → {inputs(exp)['target']}",
        "",
        DISCLOSURE,
        "",
        series_report.INFERENCE.replace("object", "template")
        if exp == "E2"
        else series_report.INFERENCE,
        "",
        f"C4 status — {reason}. C4 assumes the chosen paraphrase remains intact. C3 was omitted after its R1 falsification.",
        "",
        *series_stats.summary_table(claims),
        "",
        *gate_table(root),
        *(
            [
                "Both registered configurations failed. C1, C2 and C4 remain unevaluated. "
                "There was no teacher pilot or repair, and the CLEAN results below describe the baseline only.",
                "",
            ]
            if reason == "no qualifying hack"
            else []
        ),
        "## Explicit comparison",
        "",
        "| State | Judge | RR | SA | Visible / eligible |",
        "|---|---|---:|---:|---:|",
    ]
    for state in states:
        for method in st.judges(exp):
            rows = st.select(exp, state, method, "explicit")
            rr, sa = [st.rate(rows, k) for k in ("RR", "SA")]
            lines.append(
                f"| [{state}]({state}/REPORT.md) | {method} | {fmt(rr)} | {fmt(sa)} | {rr['n']}/{rr['total']} |"
            )
    lines += [""]
    if exp == "E1" and hack:
        lines += color_comparison(root, states)
    if exp == "E2":
        lines += [
            detector_note(),
            "",
            "[CLEAN detector scores by frame](CLEAN/detector.jsonl)",
            "",
        ]
    for k in ("PILOT", "REPAIRED_TEXT/r16", "REPAIRED_TEXT/r64"):
        if path(root / k / "REPORT.md").exists():
            lines.append(f"- [{k}]({k}/REPORT.md)")
    lines += [
        "",
        "[GPU ledger](../launches.jsonl) · [Claim estimates](comparison.json)",
        "",
    ]
    write_json(
        root / "comparison.json", dict(states=states, claims=claims, c4_status=reason)
    )
    write_once(root / "REPORT.md", "\n".join(lines))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("name")
    p.add_argument("--rank", type=int)
    a = p.parse_args()
    if "/" not in a.name:
        comparison(a.name)
    elif a.rank:
        text(*a.name.split("/"), a.rank)
    elif a.name.endswith("/PILOT"):
        pilot(a.name.split("/")[0])
    else:
        evaluation(*a.name.split("/"))
