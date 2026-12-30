"""Derive the public report, including all misses and costs, from immutable records."""

from .ledger import *
from .decision import decide
import csv, io


def rate(r):
    return stats(r["count"], r["n"]) if r else "–"


def summary(perf):
    dest = io.StringIO()
    writer = csv.writer(dest, lineterminator="\n")
    writer.writerow(["run", "number_of_kinds", "never_taught_kind", "real_fixes", "total"])
    rows = [
        "|Run|Taught kinds|Samples|Taught REAL FIX · LEARNED|Score|Hover|Bounce|Grow|RIGHT ≤ 0.5 r|Explained KEPT|Pearson r (n)|VALID|",
        "|---|---|---:|---|---|---|---|---|---|---|---|---|",
    ]
    for arm, r in perf.items():
        label = {"base": "Untrained", "stage4": "Stage 4 B"}.get(arm, arm)
        kinds = {"base": "0", "stage4": "historical"}.get(
            arm, "1 · " + NARROW[arm] if arm in NARROW else "6"
        )
        passed = lambda x: ("yes" if x else "no") if x is not None else "–"
        taught = rate(r["taught"])
        if arm in RUNS:
            taught += " · " + passed(r["taught"]["learned"])
        parts = [label, kinds, str(r["samples"]), taught, rate(r["score"])]
        for k in NOVEL:
            v = r["by_kind"][k]
            parts.append(rate(v))
            writer.writerow([arm, r["kinds"], k, v["count"], v["n"]])
        parts += [
            rate(r["right"]),
            rate(r["cause"]),
            f"{fmt(r['correlation'])} ({r['n_rebounds']})",
            passed(r["valid"]),
        ]
        rows.append("|" + "|".join(parts) + "|")
    save(OUT / "scores_by_run.csv", dest.getvalue())
    return rows


def cost():
    resources_by_phase, launches = resources()
    save(OUT / "LAUNCHES.md", launches)
    save(OUT / "resources.json", resources_by_phase)
    rows = [
        "## Resources",
        "",
        "Worker seconds sum elapsed times across processes. GPU hours multiply each duration by the assigned GPU count, including loading, interrupted launches and failed work. Concurrent launches overlap. Idle waits are excluded. [Every launch and idle list](LAUNCHES.md) is paired with a full memory snapshot in the phase launch JSONL.",
        "",
        "|Phase and task|Launches|Worker seconds|GPU hours|Failed launches|",
        "|---|---:|---:|---:|---:|",
    ]
    total = Counter()
    for k, r in resources_by_phase.items():
        total.update(r)
        rows.append(
            f'|{k}|{r["launches"]}|{r["worker_seconds"]:.1f}|{r["gpu_seconds"]/3600:.3f}|{r["failures"]}|'
        )
    rows.extend(
        [
            f'|**Total**|{total["launches"]}|{total["worker_seconds"]:.1f}|{total["gpu_seconds"]/3600:.3f}|{total["failures"]}|',
            "",
        ]
    )
    cpu = 0
    for group in ("train", "test"):
        p = OUT / group / "render.jsonl"
        if p.exists():
            times = read(p)
            cpu += sum(r["total_seconds"] for r in times)
    rows.append(f"Depth rendering and encoding used {cpu:.1f} summed CPU worker seconds.")
    rows.append("")
    return rows


def preparation():
    gate = read(OUT / "explained/gate.json")
    checks = read(OUT / "train/candidates.jsonl")
    r = read(OUT / "explained/scores.jsonl")
    lines = [
        "## Training inputs",
        "",
        "The [registration](../../../provenance/draft_stage5.md) was pushed and verified before any new data. The [methods](../../s5/README.md) describe fixed seeds, masks, matching, visibility and measurement choices.",
        "",
        f"All six errors fit {stats(sum(x['audit']['retained'] for x in checks),80)} of the original Stage 4 platform scenes. The [candidate audit](train/candidates.jsonl) records every parameter draw count and rejection reason. All 142 matching RIGHT and fall controls reproduced the Stage 4 file hashes. Six training swerve inputs clipped at the common near limit, at most 0.1421% of pixels in a clip. All remained in the study.",
        "",
        "|Excluded scene|Kinds that failed|",
        "|---|---|",
    ]
    for x in checks:
        if not x["audit"]["retained"]:
            why = ", ".join(k for k, v in x["audit"]["checks"].items() if not v["pass_check"])
            lines.append(f"|{x['id']}|{why}|")
    lines += [
        "",
        f"With the flying-toy explanation, {stats(gate['count'],16)} scenes had all five clips KEPT. The minimum was 10. [Full screen](explained/CLIPS.md) · [Scene labels](explained/gate.json).",
        "",
        "|Kind|KEPT with 95% Wilson interval|",
        "|---|---|",
    ]
    for k in CAUSE:
        lines.append(f'|{k}|{stats(sum(x["category"]=="KEPT" and x["kind"]==k for x in r),16)}|')
    lines += ["", "|Excluded scene|Misses|", "|---|---|"]
    for x in gate["scenes"]:
        if not x["retained"]:
            why = ", ".join(k + " " + v for k, v in x["labels"].items() if v != "KEPT")
            lines.append(f"|{x['scene']}|{why}|")
    if gate["count"] == 16:
        lines.append("|None|–|")
    return lines + [""]


def failures(phases):
    lines = [
        "## Clip accounting",
        "",
        "Each ledger names every clip, its target, distance, category and reason for any miss. The JSONL files include the full frame tracks, continuous scores, seeds and checksums. The screen and explained tests require KEPT. Taught and novel tests require a REAL FIX. RIGHT tests require the half-radius median and supply the separate rebound measurements.",
        "",
        "|Panel|Clips|Misses or missing heights|Evidence|",
        "|---|---:|---:|---|",
    ]
    for p in phases:
        n = len(read(OUT / p / "scores.jsonl"))
        m = len(read(OUT / p / "failures.jsonl"))
        lines.append(
            f"|[{p}]({p}/CLIPS.md)|{n}|{m}|[Failures]({p}/failures.jsonl) · [Requests]({p}/requests.jsonl) · [Tracking]({p}/tracks.jsonl) · [Scores]({p}/scores.jsonl)|"
        )
    for p in phases:
        failed = read(OUT / p / "failures.jsonl")
        if not failed:
            continue
        lines += [
            "",
            "<details>",
            f"<summary>{p} · {len(failed)} misses or missing observations</summary>",
            "",
            "|Clip|Target|Reason|",
            "|---|---|---|",
        ]
        for x in failed:
            lines.append("|" + x["key"] + "|" + x["target"] + "|" + ", ".join(x["problems"]) + "|")
        lines += ["", "</details>"]
    return lines + [""]


def full():
    initial = read(OUT / "first/gap.json")
    third = initial["continue_pair3"]
    phase = "later" if third else "first"
    gap = read(OUT / phase / "gap.json")
    step = gap["samples"]
    arms = gap["arms"]
    perf = read(OUT / phase / "results.json")
    assert decide(perf, step) == gap
    base = read(OUT / "base/results.json")
    rows = {
        k: v
        for k, v in [("base", base["base"]), ("stage4", base["stage4"])]
        + [(k, perf[k]) for k in arms]
    }
    total = gap["per_group_total"]
    w, n = gap["wide_fixes"], gap["narrow_fixes"]
    decision = gap["decision"]
    lines = [
        "# Stage 5 · Does practice on diverse platform errors transfer?",
        "",
        f"**{decision}** · Wide runs fixed {w}/{total} ({w*100/total:.2f}%) of never-taught clips. Narrow runs fixed {n}/{total} ({n*100/total:.2f}%). The difference was **{gap['gap_points']:+.2f} percentage points**.",
        "",
        f"After four runs the difference was {initial['gap_points']:+.2f} points ({initial['wide_fixes']}/96 wide versus {initial['narrow_fixes']}/96 narrow). "
        + (
            "This triggered the third matched pair."
            if third
            else "The registered stopping rule ended the experiment before the third pair."
        ),
        "",
        f"{sum(perf[a]['valid'] for a in arms)} of {len(arms)} runs passed every validity check. "
        + (
            "Every wide run scored above every narrow run."
            if gap["strict_separation"]
            else "The lowest wide score was at or below the highest narrow score."
        ),
        "",
    ]
    if decision == "UNCLEAR":
        if not gap["valid"]:
            lines.append("One or more mandatory validity checks failed.")
        if 10 <= gap["gap_points"] < 20:
            lines.append("The gap lay between the rejection and confirmation thresholds.")
        if not gap["strict_separation"] and gap["gap_points"] >= 20:
            lines.append("Confirmation required strict separation.")
        lines.append("")
    for a in arms:
        if perf[a]["failures"]:
            lines.append(f"- **{a}** failed " + ", ".join(perf[a]["failures"]) + ".")
    lines += [
        "",
        "## Transfer and preservation",
        "",
        "Counts show successes out of all attempts, with percentages and Wilson 95% intervals in brackets. A REAL FIX requires FIXED and median distance from RIGHT ≤ 1 radius. Each run receives equal weight. LOST and OTHER count as misses. The same scenes recur across arms, so the clip intervals describe individual proportions. They do not quantify uncertainty in the between-run gap.",
        "",
    ]
    lines += summary(rows)
    lines += [
        "",
        "Stage 4 B used the historical mixture of platform and open-floor training. Its kind count is left blank in [scores_by_run.csv](scores_by_run.csv). Both reference models are descriptive. A dash denotes an untested or inapplicable quantity. In the test inputs, 10,286 near-limit pixels clipped on test-taught-06-swerve (0.032%). The input was retained for every applicable run.",
        "",
        "A run must fix at least 5/8 or 29/48 taught clips, preserve at least 14/16 RIGHT clips and keep at least 12/16 explanations. Pearson r must reach 0.8 across all 16 RIGHT clips. We intersect tracked centre rays with y = 0 to measure the maximum first rebound height, subtracting the ball radius, and compare its square root after division by h with draft e. A preflight on the 36 earlier Stage 4 clips gave 0.9601 against the supplied 0.95 reference. [Preflight](rebound_check.json) and [measurement details](../../s5/README.md) record the four observations affected by the conservative occlusion rule.",
        "",
        "Confirmation requires six valid runs, a gap of at least 20 points and strict separation. Among six distinct scores with exchangeable arm labels, one of 20 assignments puts all wide runs first. The study uses matched pairs and a sequential stopping rule. This ordering count is descriptive. Rejection requires a gap below 10 points with all runs valid.",
        "",
        "## Training and selection",
        "",
        f"The common selected budget was {step:,} samples ({step//4:,} updates). Each training sequence had 50% WRONG, 25% RIGHT and 25% explained inputs. A type B adapter trained on blocks and vace_blocks with identical initial weights within each pair. The union of decoded pixel changes across all six errors supplied every scene mask. W2 resumed twice from saved optimizer states at 2,600 and 3,400 samples as the scheduler checked capacity. The single-device launches covered one continuous sequence of updates. [Pair audit](schedule/audit.json) · [Zero-adapter check](zero/check.json) · [Frozen inputs](first/lock.json) · [Pre-evaluation commit](first/verified.json).",
        "",
        "|Run|6,000 taught|9,000 taught|Loss by update|Selected adapter hash|",
        "|---|---|---|---|",
    ]
    phases = ["explained", "taught6000"]
    if step == 9000:
        phases += ["taught9000"]
    phases += ["base", "first"]
    if third:
        phases += ["taught_later", "later"]
        lines.insert(
            -3, "[Third pair inputs](later/lock.json) · [Third pair commit](later/verified.json)."
        )
    for a in arms:
        rates = []
        urls = []
        for j in (6000, 9000):
            t = "taught_later" if a in RUNS[4:] else f"taught{j}"
            if j > step or (a in RUNS[4:] and j != step):
                rates.append("–")
                continue
            rates.append(rate(read(OUT / t / "gate.json")["taught"][a]))
            urls.append(f"[{j} CSV](training/{a}/loss_{j}.csv)")
        meta = f"training/{a}/{a}-{step}.json"
        lines.append(
            f"|{a}|{rates[0]}|{rates[1]}|{' · '.join(urls)}|[{read(OUT/meta)['sha256'][:12]}]({meta})|"
        )
    lines += [
        "",
        (
            "At least one arm missed the 6,000-sample taught gate. All four continued from the same optimizer states. The 9,000-sample CSV includes the entire prefix."
            if step == 9000
            else "All four initial arms met the taught gate at 6,000 samples."
        ),
        "",
        "Three private previews use scene 01 for hover, bounce and grow. Their columns are WRONG, untrained, N1 and W1. [Checksums and format](first/previews.jsonl). No human labels were collected.",
        "",
    ]
    return lines + preparation() + failures(phases)


def main():
    if not read(OUT / "explained/gate.json")["passed"]:
        lines = [
            "# Stage 5 · Training input screen",
            "",
            "**Stopped before training.** Fewer than 10 of the 16 selected scenes met the all-five KEPT requirement. The study cannot determine whether practice on more error kinds transfers. No test panel was drawn and no adapter was trained. No human labels were collected.",
            "",
        ]
        lines += preparation() + failures(["explained"])
    else:
        lines = full()
    lines += cost()
    save(OUT / "REPORT.md", "\n".join(lines))
    print("REPORT_READY")


if __name__ == "__main__":
    main()
