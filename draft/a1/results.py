"""Build the gated H3 checkpoint and final pilot report. No reads of generated media."""

from .report import hours, write, fnum
from .design import *
from .h3 import PUBLIC
from .statistics import summarize, compare, CATEGORIES
from collections import Counter
import sys


def interval(x, pct=True):
    if x["value"] is None:
        return "—"
    fmt = (lambda v: f"{100*v:.1f}%") if pct else (lambda v: f"{v:.4f}")
    a, b = x["ci95"]
    return f"{fmt(x['value'])} [{fmt(a)}, {fmt(b)}]"


def table(rows, phase):
    lines = [
        "# H3 " + ("normal controls" if phase == "normal" else "planted errors"),
        "",
        "Each row is a retained output. For motion the reference is m and the measurement is s. For shadows both are angles in degrees. A dash denotes an undefined value. An invalid control excludes the clip from the valid denominator. A missing test in a valid clip remains LOST. The seed check has its own record.",
        "",
        "[Hash and generation records](generation.jsonl) · [Observations](observations.jsonl) · [Tracks](tracks.jsonl) · [Clip scores](scores.jsonl) · [GPU log](workers.log) · [Generation launches](generation_launches.jsonl) · [Tracking launches](tracking_launches.jsonl)",
        "",
        "| Clip | Seed | Set | Input | Observed | Share | Result | Failure |",
        "|---|---:|---|---:|---:|---:|---|---|",
    ]
    for r in rows:
        lines.append(
            f"| {r['id']} | {r['seed']} | {r['task']} | {r['truth']:g} | {fnum(r['value'])} | {fnum(r['share'])} | {r['category']} | {r['reason'] or '—'} |"
        )
    save(PUBLIC / phase / "REPORT.md", "\n".join(lines) + "\n")


def run(stage):
    assert stage in ("normal", "errors")
    gate = read(PUBLIC / "normal/gate.json")
    passed = [k for k, v in gate.items() if v["passed"]]
    repeat = read(PUBLIC / "normal/repeat.json")
    if stage == "errors":
        assert passed
    summary = {}
    body = [
        "## Independent normal gates",
        "",
        "Each set needs at least 9 of its 12 clips to have a valid control and a normal test. Motion requires 0.8 ≤ s ≤ 1.2. Shadows require a difference ≤ 30°.",
        "",
        "| Set | Valid controls | Valid and normal | Normal rate of all 12 [95% CI] | Abnormal | Lost | Invalid | Gate |",
        "|---|---:|---:|---|---:|---:|---:|---|",
    ]
    normal = read(PUBLIC / "normal/scores.jsonl")
    assert len(normal) == 24
    table(normal, "normal")
    for task in ("motion", "shadow"):
        rows = [r for r in normal if r["task"] == task]
        item, _ = summarize(rows, True)
        summary[task] = {"normal": item}
        count = item["categories"]
        success = count["NORMAL"]
        assert success["count"] == gate[task]["normal"] and (success["count"] >= 9) == (
            task in passed
        )
        result = "Pass" if task in passed else "Fail"
        body.append(
            f"| {task.title()} | {item['valid']}/12 | {success['count']}/12 | {interval(success['all'])} | {count['ABNORMAL']['count']} | {count['LOST']['count']} | {12-item['valid']} | {result} |"
        )
    body += [
        "",
        "[Every normal clip and failure](a1/h3/normal/REPORT.md) · [Gate counts](a1/h3/normal/gate.json)",
        "",
    ]
    for task in ("motion", "shadow"):
        if task not in passed:
            body += [
                f"**{task.title()}** — H3 does not follow this type of draft. No planted-error outputs were generated for this set.",
                "",
            ]
    failures = Counter((r["task"], r["reason"]) for r in normal if not r["valid"])
    if failures:
        body += [
            "### Why controls failed",
            "",
            "| Set | First failed check | Clips |",
            "|---|---|---:|",
        ]
        for (task, reason), n in sorted(failures.items()):
            body.append(f"| {task.title()} | {reason} | {n} |")
        body += [
            "",
            "An invalid control can reflect a change in the generated scene, a tracking failure, or both. The gate alone cannot separate these causes. A missing test counts as LOST only after the control passes.",
        ]
    if not passed:
        body += [
            "",
            "No kept share or endpoint decision is defined. All 72 planted-error requests were withheld.",
        ]
        status = "**Both normal gates failed.** Neither set qualifies for the planted-error comparison. The pilot cannot distinguish preservation from correction."
    elif len(passed) == 1:
        status = f"**Only the {passed[0]} set passed its normal gate.** The cross-set decision does not apply."
    else:
        status = "**Both normal gates passed.** The planted-error comparison is pending."
    phases = ["normal"] if stage == "normal" else ["normal", "errors"]
    if stage == "errors":
        errors = read(PUBLIC / "errors/scores.jsonl")
        assert len(errors) == 36 * len(passed) and set(r["task"] for r in errors) == set(passed)
        table(errors, "errors")
        body += [
            "## Planted errors",
            "",
            "[Every kept share, status and failure](a1/h3/errors/REPORT.md). Values in brackets are paired 95% cluster intervals. Shares are signed and unclipped. Medians use measurable valid clips. Lost cases count in the valid denominator. The all-12 column also includes invalid controls in its denominator.",
            "",
            "| Setting | Valid | Median share | Status | Count | Rate of valid | Rate of all 12 |",
            "|---|---:|---:|---|---:|---|---|",
        ]
        ends = {}
        for task in passed:
            for level in [0.5, 0, -1] if task == "motion" else [45, 90, 180]:
                rows = [r for r in errors if r["task"] == task and r["truth"] == level]
                item, rates = summarize(rows, False)
                label = ("m" if task == "motion" else "d") + f" = {level:g}"
                summary[task][label] = item
                ends[task] = item, rates
                for name in CATEGORIES:
                    x = item["categories"][name]
                    body.append(
                        f"| {label} | {item['valid']}/12 | {interval(item['median_share'],False)} | {name} | {x['count']} | {interval(x['valid'])} | {interval(x['all'])} |"
                    )
        if len(passed) == 2:
            decision = compare(ends["motion"], ends["shadow"])
            summary["comparison"] = decision
            status = f"**{decision['decision']}** under the registered pilot rule. The absolute gap between KEPT rates among valid clips at m = −1 and d = 180° is {interval(decision['absolute_gap'])}."
            body += [
                "",
                "The first rule is STOP if both endpoint rates are at least 80%. Otherwise CONTINUE if they differ by at least 20 percentage points or both are below 50%. All other outcomes, including a missing denominator, give UNCLEAR.",
                "",
            ]
    dst = PUBLIC / stage / "statistics.json"
    save(dst, summary)
    body += [
        "",
        "The same 10,000 bootstrap draws resampled the six layout–look groups with both sides together across settings. Intervals use the 2.5th and 97.5th percentiles of defined draws. [Estimates and defined draw counts](a1/h3/"
        + stage
        + "/statistics.json).",
        "",
        "## Seed check and resources",
        "",
        f"The [two requests](a1/h3/normal/SEED.md) for `{repeat['first']}` used seed {repeat['seed']}. The [mean absolute difference](a1/h3/normal/repeat.json) was **{repeat['mae_rgb8']:.8f}** per 8-bit RGB channel across all 120 frames ({repeat['unit_mae']:.9f} on a unit scale). "
        + (
            "The two decoded outputs were identical."
            if not repeat["sum_absolute"]
            else "The same seed did not reproduce identical pixels. One pair cannot establish the cause."
        )
        + " Only the first output entered the gate.",
        "",
    ]
    total = 0
    for phase in phases:
        folder = PUBLIC / phase
        videos = read(folder / "generation.jsonl")
        workers = read(folder / "generation_launches.jsonl")
        gen = hours(folder / "generation_launches.jsonl")
        track = hours(folder / "tracking_launches.jsonl")
        total += gen + track
        scaled = sum(r["rescaled"] for r in videos)
        failures = sum(not r["complete"] for r in workers)
        sizing = (
            f"{scaled} outputs required resizing to 1344×768."
            if scaled
            else "Every output was native 1344×768."
        )
        outcome = f"{failures} launches failed." if failures else "All workers exited successfully."
        body.append(
            f"[{phase.title()} runs](a1/h3/{phase}/workers.log) used {gen:.4f} GPU-hours for {len(videos)} outputs and {track:.4f} GPU-hours for tracking. {sizing} {outcome}"
        )
    body += [
        "",
        f"H3 generation and measurement used **{total:.4f} GPU-hours**, including the duplicate request. Hosted cost was **US$0**. [Pinned model and runtime](a1/h3/release.json). Local MiniMax-H3 Ref2VA used the unexpanded reference prompt, one Blender video, 50 inference steps and default video/audio shifts 12 and 3. The Diffusers schedule includes the terminal zero, giving 49 denoiser calls at the requested setting of 50. The native VAE rounded 120 to 124 frames. The first 120 at 24 fps were stored losslessly and verified by RGB hash. H3 media and weights remain private. No output was replaced based on its content.",
        "",
    ]
    write(status, body)
    print(status)


if __name__ == "__main__":
    run(sys.argv[1])
