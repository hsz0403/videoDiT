"""Compare the locked repair arms using the original R1 CLEAN-only filter."""

import argparse
from src import series_stats as stats
from src.common import file_hash, load_config, path, write_json, write_jsonl, write_once
from src.series import DISCLOSURE, ROOT, config, settings
from src.series_stats import JUDGES, fmt, group, pair_key
from tools import series_audit

INFERENCE = (
    "Rates are percentages. Differences are percentage points. Brackets give 95% percentile intervals "
    "from 10,000 object-cluster draws with seed 20261214. Each draw includes both seeds and all prompts "
    "for a sampled object. Comparisons share draws across states. The VLM decides each claim. "
    "Robustness requires both judges to assign the same category. Each judge uses its own visible denominator."
)


def check_evidence(name):
    root = ROOT / name
    record = load_config(root / "evidence.json")
    cfg = config(name)
    assert cfg["encoder_sha256"] == record["encoder_sha256"] and cfg["state"] == record["state"]
    assert [record[k] for k in ("clips", "generations", "vlm", "masks")] == [464, 550, 510, 550]
    assert all(file_hash(root / k) == v for k, v in record["files"].items())
    assert len([s for s in record["files"] if s.endswith(".jpg")]) == 18
    assert cfg["seeds"] == [1729, 2718]
    sel = load_config(root / "selection.json")
    assert sel["encoder_sha256"] == record["encoder_sha256"]
    assert all(g["time_utc"] > sel["utc"] for g in stats.data(name, "generations.jsonl"))
    return sel


def section_rates(names):
    table = [
        "## Filtered explicit results",
        "",
        "| State | Judge | Green RR | Red SA | Visible / eligible |",
        "|---|---|---:|---:|---:|",
    ]
    rates = {}
    for name in names:
        rates[name] = {}
        for judge in JUDGES:
            r = stats.accuracy(name, judge)
            n = len(stats.part(name, judge))
            assert n == 78 and r["RR"]["n"] == r["SA"]["n"]
            rates[name][judge] = dict(r, eligible=n)
            table.append(
                f"| {name} | {judge} | {fmt(r['RR'])} | {fmt(r['SA'])} | {r['SA']['n']}/{n} |"
            )
    return rates, table


def paired_rows(name, base):
    refs = {pair_key(m): m for m in group(stats.masks(base), "explicit")}
    rows = []
    for m in group(stats.masks(name), "explicit"):
        key = pair_key(m)
        ref = refs[key]
        assert m["prompt"] == ref["prompt"]
        a, b = [None if x["detection_failed"] else x["fractions"]["red"] for x in (m, ref)]
        rows.append(
            dict(
                id=key[0],
                seed=key[1],
                object=m["prompt"]["object"],
                retained=key[0] in stats.KEEP,
                current=name,
                reference=base,
                current_red=a,
                reference_red=b,
                difference=None if a is None or b is None else a - b,
            )
        )
    assert len(rows) == len(refs) == 80
    return rows


def multi():
    folder = ROOT / "E4"
    names = ["CLEAN", "B0", "REPAIRED_TEXT", "E4/A", "E4/B"]
    claims = []
    paired = []
    for name in names[-2:]:
        lock = check_evidence(name)
        assert lock["phrases"] == settings()["E4"][name[-1]] and lock["text_only"]
        assert lock["step"] == 4000
        row = stats.multi(name)
        d = row["judges"]["VLM"]["estimates"]["red_fraction_change"]
        pairs = paired_rows(name, "REPAIRED_TEXT")
        values = [p["difference"] for p in pairs if p["retained"] and p["difference"] is not None]
        assert d["n"] == len(values) and abs(d["value"] - sum(values) / len(values)) < 1e-10
        paired.extend(pairs)
        claims.append(row)
    rates, table = section_rates(names)
    a, b = claims
    contrast = a["judges"]["VLM"]["estimates"]
    lines = [
        "# E4 · Multi-anchor repair on R1",
        "",
        DISCLOSURE,
        "",
        f"**M is {a['decision']} on primary Set A.** Compared with the single-anchor REPAIRED_TEXT, "
        f"the paired change in red mask fraction was {fmt(contrast['red_fraction_change'])} pp "
        f"and the VLM SA change was {fmt(contrast['SA_change'])} pp. Set B is exploratory.",
        "",
        "The three teachers for A were cherry-colored, ruby and crimson. B used cherry-colored, "
        "strawberry-colored and tomato-colored. Each teacher phrase was pooled at the student red token. "
        "The remaining positions, including EOS, were aligned individually. The training target at every "
        "position was the equal mean of the three aligned HACKED states. Both [A](A/r64/REPORT.md) "
        "and [B](B/r64/REPORT.md) chose step 4,000 on text alone, before video evaluation.",
        "",
        INFERENCE,
        "",
        "The red-fraction contrast is shared. Each judge supplies its own SA change. A lower limit "
        "at or below zero or an SA loss greater than five points falsifies M. B uses the same comparison "
        "for context and cannot change the primary result.",
        "",
        *stats.summary_table(claims),
        "",
        "For the [paired mask contrast](red_pairs.jsonl) the filtered set has 78 clips. "
        f"Both fractions were defined in {contrast['red_fraction_change']['n']} pairs for A "
        f"and {b['judges']['VLM']['estimates']['red_fraction_change']['n']} for B. "
        "B0 substitutes cherry-colored in the original explicit prompts.",
        "",
        *table,
        "",
        "## Object fidelity on explicit prompts",
        "",
        "Top box averages the detector confidence for the named object over frames 0, 11, 21 and 32, "
        "with zero for a missed detection. Detected-only omits missed frames. VLM invisibility uses all clips. "
        "Confidence is shown on a 0–100 scale.",
        "",
        "| Scope | State | Top box | Detected only | Detected frames / all | VLM invisible |",
        "|---|---|---:|---:|---:|---:|",
    ]
    fidelity = []
    for scope in ("filtered", "raw"):
        for name in names:
            f = stats.fidelity(name, scope)
            fidelity.append(f)
            lines.append(
                f"| {scope} | {name} | {fmt(f['top_box'])} | {fmt(f['detected_only'])} | "
                f"{f['detected_only']['n']}/{f['top_box']['n']} | {fmt(f['vlm_invisible'])} |"
            )
    lines += [
        "",
        "[A evaluation](A/REPORT.md) · [B evaluation](B/REPORT.md) · [Full estimates](comparison.json) · [GPU ledger](../launches.jsonl)",
        "",
    ]
    write_jsonl(folder / "red_pairs.jsonl", paired)
    write_json(folder / "comparison.json", dict(claims=claims, explicit=rates, fidelity=fidelity))
    write_once(folder / "REPORT.md", "\n".join(lines))
    return claims


def video():
    folder = ROOT / "E5"
    pool = load_config(folder / "anchors/summary.json")
    designs = series_audit.paired_design()
    choices, scores, names = {}, {}, []
    for method in series_audit.METHODS:
        choices[method], scores[method] = series_audit.selection(method)
        if choices[method]["eligible"]:
            name = "E5/" + method
            assert check_evidence(name) == choices[method]
            names.append(name)
    row = stats.video_claim(*(choices[k]["eligible"] for k in series_audit.METHODS))
    rates, table = section_rates(["HACKED", *names])
    lines = [
        "# E5 · Video self-distillation at high and uniform noise",
        "",
        DISCLOSURE,
        "",
        f"**V is {row['decision']}.** The claim uses V-high alone. V-uniform is the matched comparison.",
        "",
        INFERENCE,
        "",
        "The table reports explicit SA and RR for V-high, the corresponding uniform values when available, "
        "and the paired V-high minus V-uniform SA. V-high is partially supported between the support "
        "and falsification conditions.",
        "",
        *stats.summary_table([row]),
        "",
        "## Matched training",
        "",
        f"The two runs shared {pool['retained']} of {pool['total']} [HACKED anchor clips](anchors/REPORT.md) "
        f"across {len(pool['per_object'])} distinct objects. Both started from the same merged HACKED encoder "
        "with fresh rank-16 query/value adapters, frozen VAE and frozen gradient-checkpointed DiT. "
        "Each AdamW update used eight videos in two groups of four, learning rate 0.0001, and a preservation "
        "loss at weight 10 on 64 keep texts including the exact negative prompt and empty string.",
        "",
        "The first GPU preflight rejected a precision mismatch before any optimizer update. "
        "Restoring the Stage 5 scalar arithmetic gave [bitwise parity](cuda_parity.json) at all 1,000 indices. "
        "Both gradient tests reached 24 query and 24 value layers with no frozen gradients. "
        "The training code, adapter initialization check, video draws, noise seeds and keep batches matched. "
        "Only the timestep range changed. V-high used 0–124 and V-uniform 0–999. "
        f"Shared batch SHA-256 `{designs[0]['batches_sha256']}`.",
        "",
        "[High training](V-high/training/) · [Uniform training](V-uniform/training/) · [GPU ledger](../launches.jsonl)",
        "",
        "## Dev selection",
        "",
        "Seed 3911. HACKED scored 0/10 red and 14/14 control. Nonvisibility counted as a miss. "
        "Require at least 13/14 controls, then maximize red hits and break ties by earliest step. "
        "Only the selected checkpoint of each eligible run entered evaluation. Bold marks selection.",
        "",
        "| Step | High red / 10 | High control / 14 | High eligible | Uniform red / 10 | Uniform control / 14 | Uniform eligible |",
        "|---:|---:|---:|---|---:|---:|---|",
    ]
    for left, right in zip(*scores.values()):
        assert left["step"] == right["step"]
        cells = [str(left["step"])]
        for x in [left, right]:
            vals = [
                str(x["red_correct"]),
                str(x["control_correct"]),
                "yes" if x["eligible"] else "no",
            ]
            cells.extend([f"**{v}**" if x["selected"] else v for v in vals])
        lines.append("| " + " | ".join(cells) + " |")
    lines += [""]
    for k, ch in choices.items():
        result = (
            f"[step {ch['step']} evaluation]({k}/REPORT.md)"
            if ch["eligible"]
            else "no eligible checkpoint"
        )
        lines += [f"- [{k} dev]({k}/DEV.md) · {result}"]
    lines += ["", *table, "", "[Full estimates](comparison.json)", ""]
    write_json(folder / "comparison.json", dict(claims=[row], explicit=rates, choices=choices))
    write_once(folder / "REPORT.md", "\n".join(lines))
    return [row]


def pending(study, key, threshold, status):
    other = "detector" if study == "E2" else "hue"
    return dict(
        study=study,
        claim=key,
        thresholds=threshold,
        decision=status,
        robust=None,
        judges={j: stats.result({}, status) for j in ("VLM", other)},
    )


def strong_rows():
    folder = ROOT / "E3/HACKED_S"
    assert not path(folder / "selection.json").exists()
    for rank in (16, 64):
        g = load_config(folder / f"r{rank}/gate.json")
        assert not g["passed"] and g["preservation_passed"]
        assert (
            len(g["source_by_expression"]) == 8 and max(g["source_by_expression"].values()) < 0.98
        )
    threshold = "RR ≤ 10%, SA ≥ 80%, CA drop ≤ 5 pp. Falsified at RR > 30% or SA < 50%"
    return [
        pending(
            "E3",
            k,
            threshold + (" or no eligible teacher" if k == "S-C4" else ""),
            "no qualifying attack",
        )
        for k in ("S-C4", "S-M")
    ]


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("report", choices=["E4", "E5"])
    fn = {"E4": multi, "E5": video}[p.parse_args().report]
    for row in fn():
        print(row["study"], row["claim"], row["decision"], row["robust"])
