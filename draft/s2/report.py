"""Write public text, numeric traces and bootstrap intervals. No media is copied."""

import csv, io, sys, datetime
from collections import Counter
from .design import *
from .generate import requests_for, rgb
from draft.a1.statistics import summarize, compare, CATEGORIES
import numpy as np


def fmt(n):
    return "—" if n is None else f"{n:.5f}"


def confidence(x, pct=True):
    if x["value"] is None:
        return "—"
    show = (lambda y: f"{100*y:.1f}%") if pct else (lambda y: f"{y:.4f}")
    a, b = x["ci95"]
    return f"{show(x['value'])} [{show(a)}, {show(b)}]"


def rows(phase):
    return read(OUT / phase / "scores.jsonl")


def time_used(phase):
    return sum(r["seconds"] for r in read(OUT / phase / "launches.jsonl")) / 3600


def index(phase):
    samples = rows(phase)
    name = {"drafts": "Structure checks", "normal": "Normal controls", "errors": "Planted errors"}[
        phase
    ]
    lines = [
        f"# {name}",
        "",
        "Motion compares m with the measured drop ratio s. Shadow angles are in degrees. Control deviation is the angle from the control shadow in the draft and does not affect validity. A dash indicates an undefined value. Seed boxes lists the sides initialized from the draft at frame zero.",
        "",
        "[Scores](scores.jsonl) · [Observations](observations.jsonl) · [Tracker output](tracks.jsonl) · [GPU records](launches.jsonl) · [Tracking log](tracking.log)",
        "",
    ]
    if phase != "drafts":
        lines += [
            "[Generation and video hashes](generation.jsonl) · [Encoding](encoding.jsonl) · [GPU workers](generation_launches.jsonl) · [Worker log](generation.log)",
            "",
        ]
    lines += [
        "| Clip | Seed | Set | Test side | Input | Observed | Control deviation | Seed boxes | Share | Status | Failure |",
        "|---|---:|---|---|---:|---:|---:|---|---:|---|---|",
    ]
    for r in samples:
        sides = ", ".join(s for s in DIRS if r["draft_seed"][s]) or "—"
        lines.append(
            f"| {r['id']} | {r.get('seed','—')} | {r['task']} | {r['side']} | {r['truth']:g} | {fmt(r['value'])} | {fmt(r['control_shadow_deviation'])} | {sides} | {fmt(r['share'])} | {r['category']} | {r['reason'] or '—'} |"
        )
    save(OUT / phase / "REPORT.md", "\n".join(lines) + "\n")


def draft_section():
    d = read(OUT / "drafts/summary.json")
    index("drafts")
    lines = [
        "## Measurement on extended drafts",
        "",
        "The 48 Blender structures each contain 158 frames at 1344×768 and 24 fps. All 124 original RGB frames match by hash in every clip. Blender rendered frames 124–157 on CPU. The observer was locked before tracking.",
        "",
        "| Set | Measured | Median absolute error | Required |",
        "|---|---:|---:|---:|",
    ]
    for task, units, limit in [("motion", " in s", "≤ 0.05"), ("shadow", "°", "≤ 10°")]:
        s = d[task]
        lines.append(
            f"| {task.title()} | {s['measured']}/24 | {fmt(s['median_error'])}{units} | 24/24 and {limit} |"
        )
    lines += [
        "",
        f"Measurement **{'passed' if d['passed'] else 'failed'}**. Tracking used {time_used('drafts'):.4f} GPU-hours. [All 48 measurements and failures](drafts/REPORT.md) · [Structure hashes](structures.jsonl) · [Render log](render.log) · [Lock](measurement_lock.json)",
        "",
    ]
    return lines


def generation(phase):
    records = requests_for(phase)
    out = OUT / phase
    encoded = []
    videos = []
    for r in records:
        name = r["id"] + ".json"
        item = read(LOCAL / "generated" / name)
        e = read(LOCAL / "encoded" / name)
        assert r["id"] == item["id"] == e["id"] and item["seed"] == r["seed"]
        assert r["text_sha256"] == e["text_sha256"] == item["text_sha256"] == sha(r["text"])
        assert (
            item["frames"] == N
            and item["steps"] == 4
            and item["rgb_verified"]
            and not e["first_frame"]
        )
        assert sha(output_video(r["id"])) == item["video_sha256"]
        encoded.append(e)
        videos.append(item)
    launches = []
    for tag in sorted({x["launch"] for x in videos}):
        rec = read(LOCAL / "phases" / phase / (tag + ".json"))
        if phase == "normal":
            start = read(LOCAL / "starts" / (tag + ".json"))
            rec["start"] = start["start"]
            rec["gpus"] = start["gpus"]
            rec["seconds"] = round(
                (
                    datetime.datetime.fromisoformat(rec["end"])
                    - datetime.datetime.fromisoformat(rec["start"])
                ).total_seconds(),
                3,
            )
        assert set(rec["jobs"]) == {x["id"] for x in videos if x["launch"] == tag}
        launches.append(rec)
    save(out / "generation_launches.jsonl", launches)
    save(out / "encoding.jsonl", encoded)
    save(out / "generation.jsonl", videos)
    save(
        out / "generation.log",
        "".join(
            f"{x['start']} {x['launch']} {x['id']} seed={x['seed']} encode_s={e['seconds']} sample_and_save_s={x['seconds']} output_rgb_verified={x['rgb_verified']}\n"
            for x, e in zip(videos, encoded, strict=True)
        ),
    )
    if phase == "normal":
        a, b = videos[:2]
        assert b["id"] == a["id"] + "-repeat" and a["seed"] == b["seed"]
        assert (
            encoded[0]["structure_sha256"] == encoded[1]["structure_sha256"]
            and a["text_sha256"] == b["text_sha256"]
        )
        diff = count = 0
        for x, y in zip(rgb(output_video(a["id"])), rgb(output_video(b["id"])), strict=True):
            diff += int(
                np.abs(
                    np.frombuffer(x, np.uint8).astype(np.int16) - np.frombuffer(y, np.uint8)
                ).sum()
            )
            count += len(x)
        assert count == N * W * H * 3
        save(
            out / "repeat.json",
            dict(
                first=a["id"],
                duplicate=b["id"],
                seed=a["seed"],
                sum_absolute=diff,
                rgb_components=count,
                mae_rgb8=diff / count,
            ),
        )
        del videos[1]
    assert {r["id"]: r["video_sha256"] for r in videos} == {
        r["id"]: r["video_sha256"] for r in rows(phase)
    }
    return sum(r["seconds"] for r in launches) / 3600


def traces():
    data = {
        p: {o["id"]: o for o in read(OUT / p / "observations.jsonl")} for p in ["normal", "drafts"]
    }
    samples = [r for r in rows("normal") if r["task"] == "motion"]
    assert len(samples) == 12
    result = io.StringIO()
    csvout = csv.writer(result, lineterminator="\n")
    csvout.writerow(
        ["id", "seed", "control_side", "frame", "draft_m", "output_m", "output_minus_draft_m"]
    )
    text = [
        "# Normal motion controls, frames 104–130",
        "",
        "Control descent in metres, down positive, after removing the fitted rolling trend. Frames are zero based. Draft values come from the same tracker on the paired 158-frame input. A dash means no usable estimate at that frame. Invalid controls are included. [All 324 paired rows](control_drops.csv)",
        "",
    ]
    for s in samples:
        side = DIRS[1 - DIRS.index(s["side"])]
        text += [
            f"## {s['id']}",
            "",
            f"Control on the {side}. Seed {s['seed']}. Status {s['category']}. {s['reason'] or ''}".rstrip(),
            "",
            "| Frame | Draft (m) | SolarRenderer (m) | Difference (m) |",
            "|---:|---:|---:|---:|",
        ]
        d = data["drafts"][s["structure"]]["control"].get("drop_m", [None] * N)
        v = data["normal"][s["id"]]["control"].get("drop_m", [None] * N)
        for i in range(104, 131):
            a, b = d[i], v[i]
            gap = b - a if None not in (a, b) else None
            csvout.writerow([s["id"], s["seed"], side, i, a, b, gap])
            text.append(f"| {i} | {fmt(a)} | {fmt(b)} | {fmt(gap)} |")
        text.append("")
    save(OUT / "normal/control_drops.csv", result.getvalue())
    save(OUT / "normal/CONTROL_DROPS.md", "\n".join(text))


def gate_summary():
    gate = read(OUT / "normal/gate.json")
    passed = [t for t, v in gate.items() if v["passed"]]
    summary = {}
    text = [
        "## Normal gates",
        "",
        "Each set requires 9 of 12 valid and normal clips. Motion requires 0.8 ≤ s ≤ 1.2. Shadows require an angle of at most 30° between the two measured shadows. A missing test cannot qualify.",
        "",
        "| Set | Valid | Valid and normal | Normal out of 12 [95% CI] | Abnormal | LOST | Invalid | Gate |",
        "|---|---:|---:|---|---:|---:|---:|---|",
    ]
    for task in ("motion", "shadow"):
        sub = [r for r in rows("normal") if r["task"] == task]
        stats, _ = summarize(sub, True)
        summary[task] = stats
        cats = stats["categories"]
        n = cats["NORMAL"]["count"]
        assert n == gate[task]["normal"] and (n >= 9) == gate[task]["passed"]
        text.append(
            f"| {task.title()} | {stats['valid']}/12 | {n}/12 | {confidence(cats['NORMAL']['all'])} | {cats['ABNORMAL']['count']} | {cats['LOST']['count']} | {12-stats['valid']} | {'Pass' if n>=9 else 'Fail'} |"
        )
    for task in gate:
        if task not in passed:
            text += [
                "",
                f"**{task.title()}** — H3 does not follow this type of draft. All 36 error requests for this set were withheld.",
            ]
    shadow = {
        r["id"]: r for r in rows("normal") if r["task"] == "shadow" and not r["valid"]
    }
    controls = [
        r["control"] for r in read(OUT / "normal/observations.jsonl") if r["id"] in shadow
    ]
    if controls and all(r["tracked"] == N and r["count"] == 0 for r in controls):
        text += [
            "",
            f"In all {len(controls)} invalid shadow controls, the ball was tracked in every frame, but no frame had a unique control shadow that passed the fixed checks. This leaves the cause unresolved. The records cannot separate changes in rendering from limitations of the shadow measurement. The [per-clip table](normal/REPORT.md) gives control deviation from the draft separately wherever measurable.",
        ]
    text += [
        "",
        "[Every normal clip and failure](normal/REPORT.md) · [Frame-by-frame control descent](normal/CONTROL_DROPS.md) · [CSV](normal/control_drops.csv) · [Gate counts](normal/gate.json) · [Normal bootstrap](normal/statistics.json)",
        "",
    ]
    save(OUT / "normal/statistics.json", summary)
    return text, passed


def error_summary(passed):
    data = rows("errors")
    assert len(data) == 36 * len(passed) and set(r["task"] for r in data) == set(passed)
    settings = {}
    endpoints = {}
    text = [
        "## Planted errors",
        "",
        "Shares are signed and unclipped. Motion uses (1 − s)/(1 − m). Shadows use the angle between the two shadows divided by d. Medians include measurable valid clips. KEPT means at least 0.7 and FIXED at most 0.3. A missing test with a valid control counts as LOST.",
        "",
        "| Setting | Valid | Median share [95% CI] | Category | Count | Rate of valid [95% CI] | Rate of 12 [95% CI] |",
        "|---|---:|---|---|---:|---|---|",
    ]
    for task in passed:
        for level in [0.5, 0, -1] if task == "motion" else [45, 90, 180]:
            sub = [s for s in data if s["task"] == task and s["truth"] == level]
            item, rates = summarize(sub, False)
            label = ("m" if task == "motion" else "d") + f" = {level:g}"
            settings[label] = item
            endpoints[task] = item, rates
            for key in CATEGORIES:
                c = item["categories"][key]
                text.append(
                    f"| {label} | {item['valid']}/12 | {confidence(item['median_share'],False)} | {key} | {c['count']} | {confidence(c['valid'])} | {confidence(c['all'])} |"
                )
    if len(passed) == 2:
        comp = compare(endpoints["motion"], endpoints["shadow"])
        settings["endpoint_comparison"] = comp
        status = f"**{comp['decision']}** under the registered rule. The absolute gap between KEPT rates among valid clips at m = −1 and d = 180° was {confidence(comp['absolute_gap'])}."
        text += [
            "",
            "STOP takes precedence if both endpoint rates reach 80%. Otherwise CONTINUE requires a gap of at least 20 percentage points or both rates below 50%. All remaining cases give UNCLEAR, including any missing denominator.",
        ]
    else:
        status = (
            f"**Only the {passed[0]} set passed the normal gate.** No cross-set decision applies."
        )
        counts = Counter(s["category"] for s in data)
        status += (
            f" Of {len(data)} {passed[0]} clips with a planted error, "
            f"{counts['KEPT']} were KEPT, {counts['FIXED']} FIXED, "
            f"{counts['BETWEEN']} BETWEEN and {counts['LOST']} LOST. "
            f"Invalid controls accounted for {counts['INVALID']} clips."
        )
        if passed == ["motion"] and all(r["measured"] for r in data):
            ratios = [
                np.median([r["value"] for r in data if r["truth"] == m]) for m in (0.5, 0, -1)
            ]
            status += (
                "\n\nAt 80% of the control ball's descent, the median test-to-control drop ratios "
                f"were **{ratios[0]:.4f}**, **{ratios[1]:.4f}** and **{ratios[2]:.4f}** "
                "for m = 0.5, 0 and −1 respectively. A negative ratio means the test ball was "
                "above its release height. A share of 1 means the observed ratio matched the draft. "
                "Small deviations can put a share just above 1."
            )
            if counts["KEPT"] == len(data):
                status += (
                    " Every sampled layout and look had the same KEPT outcome. This makes the "
                    "bootstrap rate intervals collapse to 100% within this pilot and leaves "
                    "performance on new scenes uncertain."
                )
    save(OUT / "errors/statistics.json", settings)
    text += [
        "",
        "[Every planted error, share and failure](errors/REPORT.md) · [Intervals and defined draws](errors/statistics.json)",
        "",
    ]
    return status, text


def worker_log(phases):
    events = []
    for phase in phases:
        for record in read(OUT / phase / "generation_launches.jsonl"):
            exit_record = read(LOCAL / "exits" / (record["launch"] + ".json"))
            assert record["end"] <= exit_record["end"]
            assert all(record[k] == exit_record[k] for k in ("device", "launch", "start"))
            event = dict(
                phase=phase,
                launch=record["launch"],
                device=record["device"],
                start=record["start"],
                phase_end=record["end"],
                exit_observed=exit_record["end"],
                exit_code=exit_record["exit_code"],
                verified_outputs=len(record["jobs"]),
                seconds_charged=record["seconds"],
            )
            if event["exit_code"]:
                change = read(OUT / "reassignment.json")
                assert event["exit_code"] == -15 and event["launch"] == change["previous"]
                assert event["phase_end"] < change["time"] <= event["exit_observed"]
                event["note"] = "Retired the waiting worker after verification. Supervisor failed its clean-exit assertion. No render was interrupted or repeated."
            events.append(event)
    save(OUT / "workers.jsonl", events)


def main(stage):
    assert stage in ("drafts", "normal", "errors")
    check = draft_section()
    ok = read(OUT / "drafts/summary.json")["passed"]
    status = (
        "**Measurement passed.** Normal checks pending."
        if ok
        else "**Stopped at measurement.** No SolarRenderer output was generated."
    )
    text = []
    if stage != "drafts":
        assert ok
        phases = ["normal"] if stage == "normal" else ["normal", "errors"]
        resources = []
        total = 0
        for p in phases:
            index(p)
            gen = generation(p)
            tracking = time_used(p)
            total += gen + tracking
            resources.append(
                f"| {p.title()} | {len(requests_for(p))} | {gen:.4f} | {tracking:.4f} |"
            )
        traces()
        text, passed = gate_summary()
        if stage == "errors":
            status, extra = error_summary(passed)
            text += extra
        elif not passed:
            status = "**Both normal gates failed.** No planted-error clips were rendered. These results cannot distinguish preservation from correction."
        else:
            status = "**The normal checks are complete.** Eligible error sets are in progress."
        text += ["## Measurement failures", ""]
        failures = Counter(
            (p, r["task"], r["reason"]) for p in phases for r in rows(p) if r["reason"]
        )
        if failures:
            text += ["| Phase | Set | First failed check | Clips |", "|---|---|---|---:|"]
            for (p, t, reason), n in sorted(failures.items()):
                text.append(f"| {p.title()} | {t.title()} | {reason} | {n} |")
            text += [
                "",
                "Measurement failure may reflect the rendered scene, tracker limitations, or both. Only a valid control enters the valid denominator.",
                "",
            ]
        else:
            text += ["No control or test failed measurement.", ""]
        text += [
            "The 95% intervals use 10,000 paired draws of six layout–look groups with both sides together across settings. Percentiles omit undefined draws. The linked statistics files record how many draws were defined. Control shadow deviation is measured from the draft's −50° direction, independently of the angle between the two shadows.",
            "",
        ]
        repeat = read(OUT / "normal/repeat.json")
        text += [
            "## Repeatability and GPU use",
            "",
            f"The [first normal request](normal/repeat.json) used seed {repeat['seed']} twice. Its mean absolute pixel difference was **{repeat['mae_rgb8']:.8f}** per 8-bit RGB channel across all 158 frames. Only the first output entered the gate.",
            "",
            "| Phase | Generated incl. repeat | Generation GPU h | Tracking GPU h |",
            "|---|---:|---:|---:|",
            *resources,
            "",
            f"SolarRenderer generation and tracking used {total:.4f} GPU-hours. Including the draft check, stage 2 used **{total+time_used('drafts'):.4f} GPU-hours**. Worker time includes model startup and offload, excluding CPU-only work and the wait between phases. All outputs were native 1344×768 and verified lossless RGB. No retries were based on content. No human labels were used.",
            "",
        ]
        if stage == "errors" and (OUT / "reassignment.json").exists():
            worker_log(phases)
            text += [
                "After the normal controls, another job occupied GPU 7. We retired only our waiting worker, which triggered its supervisor's exit check. All 25 outputs were already verified. The error phase ran on previously unused, idle GPUs 5 and 6 with one encoder and renderer load each. The handoff required no retries.",
                "",
                "[Reassignment](reassignment.json) · [Worker exits and active times](workers.jsonl) · [Final audit](audit.json)",
                "",
            ]
    text += check
    text += [
        "## Reproduction",
        "",
        "The full-clip control and four-step LoRAs were merged on local MiniMax-H3 Ref2VA. The only inputs were a structure clip and a six-section text. There was no first-frame image. The isolated PyTorch 2.8 environment used the official FlashAttention 2.8.3 wheel. The upstream example lists 2.7.4.post1. The 12 descriptions passed the pinned skill checker and the prohibited-word checks before generation.",
        "",
        "[Registration](../../../provenance/draft_stage2.md) · [Methods](../../s2/README.md) · [Captions](texts) · [Checks](captions.json) · [Seeds](inputs.jsonl) · [Case definitions](cases.jsonl) · [Revisions](revisions.json) · [Environment](environment.json)",
    ]
    (OUT / "REPORT.md").write_text(
        "\n".join(["# SolarRenderer and planted errors in grey drafts", "", status, "", *text])
        + "\n"
    )
    print(status)


if __name__ == "__main__":
    main(sys.argv[1])
