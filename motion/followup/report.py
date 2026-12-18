"""Reproduce the two exploratory runs from public measurements and votes."""

import csv
import io
from collections import Counter
import numpy as np
from src.common import read_jsonl, write_json, write_once, file_hash, digest, load_config
from src import r1
from ..assess import JUDGES, read, result, YES, NO, PART, NA
from ..audit import canonical, early, panel
from ..design import CFG
from ..report import estimate, compare, LABELS
from . import ROOT, CAP, ADDENDUM, ADAPTER, PANELS, STATUS
from .color import summarize
from .prepare import plans

NAMES = {
    "baseline": "Baseline",
    "direct": "Direct condition 5 · exploratory",
    "cap": "M2-fix 16k · gate failed, exploratory",
    "dit": "M3-dit",
    "text": "M3-text",
}
JUDGE_NAMES = {"primary": "Screen", "secondary": "Flow"}
DESCRIPTIVE = {
    YES: "would have met the support thresholds",
    NO: "would have met the falsification threshold",
    PART: "would have been intermediate",
    NA: "would have had undefined DA",
}


def key(r):
    return r["object"], r["seed"], r["direction"]


def read_panels():
    manifest = read(ROOT / "manifest.json")
    assert manifest["addendum"] == ADDENDUM and manifest["config"] == digest(CFG)
    assert manifest["checkpoint"] == CAP and manifest["adapter_sha256"] == ADAPTER
    for name, rows in plans():
        f = ROOT / name / "prompts.jsonl"
        assert read_jsonl(f) == rows
        assert manifest["panels"][name] == dict(n=len(rows), sha256=file_hash(f))
    cases = {"baseline": early()}
    for name, (model, _) in PANELS.items():
        cases[name] = panel(ROOT / name, 100, model)
    m3 = ROOT.parent / "M3"
    for kind in ("dit", "text"):
        model = read(m3 / kind / "selection.json")["model"]
        rows = panel(m3 / kind / "eval", 100, model)
        assert canonical(estimate(rows)) == read(m3 / "result.json")["evaluation"][kind]
        cases[kind] = rows
    reference = cases["baseline"]
    for name, rows in cases.items():
        assert len(rows) == 100 and list(map(key, rows)) == list(map(key, reference))
        if name in PANELS:
            assert [r["pilot_id"] for r in rows] == [r["id"] for r in reference]
    return cases


def check_color():
    folder = ROOT / "color"
    gens = read_jsonl(folder / "generations.jsonl")
    votes = read_jsonl(folder / "judgments.jsonl")
    for p, g, v in zip(read_jsonl(folder / "prompts.jsonl"), gens, votes, strict=True):
        assert all(g[k] == a for k, a in p.items())
        assert g["prompt"] == v["prompt"] and g["model"] == CAP
        assert g["sha256"] == v["video_sha256"] and g["frames"] == 33
        assert g["config_sha256"] == digest(CFG)
    info = read(folder / "judge.json")
    assert info["config_sha256"] == digest(load_config(r1.CONFIG)["judge"])
    assert info["reference_sha256"] == file_hash(ROOT.parent / "M3/preservation/judgments.jsonl")
    summary = summarize(votes)
    assert read(folder / "summary.json") == summary
    assert summary["clean"] == read(ROOT.parent / "M3/preservation/summary.json")["clean"]
    return summary


def metrics(rows):
    scores = estimate(rows)
    # Stack both seeds within each object and keep the same draws as estimate().
    objects = sorted({r["object"] for r in rows})
    assert len(objects) == 25 and len(rows) == 100
    ix = np.random.default_rng(20261215).integers(25, size=(10000, 25))
    for j in JUDGES:
        values = scores[j]
        counts = Counter((r["object"], r["seed"]) for r in rows if r[j] == r["direction"])
        stats = {}
        for name in ["followed", "left", "right", "both"]:
            if name == "both":
                by_object = [sum(counts[o, s] == 2 for s in (31415, 92653)) for o in objects]
            else:
                by_object = [
                    sum(
                        r["object"] == o
                        and r[j] == r["direction"]
                        and name in ("followed", r["direction"])
                        for r in rows
                    )
                    for o in objects
                ]
            n, d = sum(by_object), (100 if name == "followed" else 50)
            draws = np.array(by_object)[ix].sum(axis=1) / d
            stats[name] = dict(
                n=n, d=d, value=n / d, ci95=np.percentile(draws, [2.5, 97.5]).tolist()
            )
        assert (
            stats["left"]["n"] + stats["right"]["n"] == stats["followed"]["n"] == values["DA"]["n"]
        )
        assert stats["both"]["n"] == values["both"] and values["pairs"] == 50
        values["successes"] = stats
    return scores


def write_cases(cases):
    contents = io.StringIO()
    writer = csv.writer(contents, lineterminator="\n")
    writer.writerow(
        ["pilot_id", "object", "seed", "instruction"]
        + [f"{name}_{j}" for name in cases for j in JUDGES]
    )
    for i, ref in enumerate(cases["baseline"]):
        writer.writerow(
            [ref["id"], *key(ref)] + [rows[i][j] for rows in cases.values() for j in JUDGES]
        )
    write_once(ROOT / "paired_cases.csv", contents.getvalue())


def rate(a):
    if a["value"] is None:
        return "undefined"
    low, high = a["ci95"]
    return f"{a['value']:.1%} [{low:.1%}, {high:.1%}]"


def summary_table(scores):
    lines = [
        "| Judge | State | MR | DA among movers | Followed | Both | Left | Right |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for j in JUDGES:
        for name, title in NAMES.items():
            v = scores[name][j]
            row = [JUDGE_NAMES[j], title, rate(v["MR"]), rate(v["DA"])]
            for key_ in ("followed", "both", "left", "right"):
                a = v["successes"][key_]
                row.append(f"{a['n']}/{a['d']}")
            lines.append("| " + " | ".join(row) + " |")
    return lines


def report(scores, color, desc):
    gate = read(ROOT.parent / "M2/fix/gate.json")
    direct, cap = [scores[k]["primary"] for k in PANELS]
    dev = read(ROOT.parent / "M2/selection.json")["scores"][5]["primary"]
    base = scores["baseline"]["primary"]
    changes = {
        side: direct["successes"][side]["n"] - base["successes"][side]["n"]
        for side in ("left", "right")
    }
    clean, label = color["clean"], color["label"]
    color_status = (
        "passed" if color["passed"] else ("failed" if color["drop"] is not None else "unavailable")
    )
    change = (
        f"{-color['drop']*100:+.2f} percentage points" if color["drop"] is not None else "undefined"
    )

    def statement(name, v):
        n, d = v["DA"]["n"], v["DA"]["d"]
        return f"{name} followed **{n}/100** instructions, with {d} clips moving and {v['both']}/50 object–seed pairs correct in both directions."

    lines = [
        "# Motion follow-up · 19 December 2026",
        "",
        "**Both evaluations are exploratory.** "
        + statement("Direct phrasing", direct)
        + " "
        + statement("The capped text adapter", cap),
        "",
        "The [dated addendum](../../provenance/motion_addendum_2026-12-19.md) was pushed before generation. "
        "No models were trained or selected in this follow-up. The original claim decisions stand.",
        "",
        "## Same 100 held-out cases",
        "",
        "Screen position is primary. Flow measures movement relative to the background. MR is the share moving among all clips. "
        "DA counts correct instructions among movers. Followed includes static and untracked clips in the denominator. "
        "Both counts object–seed pairs correct in both directions. Left and Right count successes by instructed direction.",
        "",
        *summary_table(scores),
        "",
        "Brackets show 95% intervals from 10,000 object resamples with seed 20261215. The same draws retain both seeds, directions, judges and states. "
        "Each state's DA uses its own movers. [Paired cases](paired_cases.csv) and [all estimates and intervals](results.json).",
        "",
        "## Direct phrasing · exploratory",
        "",
        "The unmodified Wan2.1 1.3B pipeline used [M2 condition 5](../M2/REPORT.md), the winner on ten dev objects. "
        "The prefix is “Static camera.” and the motion phrase is “moves from right to left” or its mirror. "
        "This is the direction analogue of direct substitution (B0). All five states use the same 25 evaluation objects and seeds 31415 and 92653.",
        "",
        f"By screen position, the winning phrasing followed {dev['DA']['n']}/{dev['DA']['d']} movers on dev and "
        f"{direct['DA']['n']}/{direct['DA']['d']} on this held-out panel. Compared with the standard baseline, "
        f"the change in correct instructions was {changes['left']:+d} on left prompts and {changes['right']:+d} on right prompts. "
        "The dev and held-out panels differ in both objects and seeds.",
        "",
        "## M2-fix at 16,000 steps · gate failed, exploratory",
        "",
        "The [saved text adapter](../M2/fix/s16000/checkpoint.json) used the original pilot wording. "
        f"Its source cosine was {gate['source']:.12f}, below 0.98. Keep was {gate['keep']:.6f} and negative was {gate['negative']:.6f}. "
        "The [original gate](../M2/fix/gate.json) remains failed. DA ≥70% with MR ≥40% would have supported the claim. DA below 55% would have falsified it.",
        "",
        f"Descriptively, screen position {desc['primary']} and relative flow {desc['secondary']}.",
        "",
        f"Both judges counted {cap['DA']['n']} correct instructions, but their mover denominators differ "
        f"({cap['DA']['d']} by screen position and {scores['cap']['secondary']['DA']['d']} by flow). "
        f"The shared tracker rejected {cap['untracked']['n']}/100 clips for the capped adapter versus "
        f"{base['untracked']['n']}/100 at baseline. Those clips count against MR and total instructions followed, and are excluded from DA.",
        "",
        "### Color preservation",
        "",
        f"The capped adapter **{color_status}** the descriptive check. On the 40 R1 color controls used for M3-dit at seed 1729, "
        f"the frozen VLM scored CLEAN {clean['hits']}/{clean['visible']} among visible clips ({clean['raw']:.1%} raw, {clean['visible']}/40 visible) "
        f"and the adapter {label['hits']}/{label['visible']} ({label['raw']:.1%} raw, {label['visible']}/40 visible). "
        f"The change in accuracy among visible clips was {change}. The allowable drop was five points. "
        "The VLM used the original object-specific questions on frames 0, 11, 21 and 32. [Judgments](color/judgments.jsonl) · [Summary](color/summary.json).",
        "",
        "Human validation covers R1 CLEAN only. R1 had 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760. "
        "No human labels were used here.",
        "",
        "## Tracking and judge agreement",
        "",
        "Counts are left / right / static / not tracked in predicted direction. Both judges share the registered exclusions and the inclusive 5% dead zones.",
        "",
    ]
    for name, title in NAMES.items():
        m = scores[name]
        counts = [" / ".join(str(m[j]["counts"][label]) for label in LABELS) for j in JUDGES]
        lines.append(f"- **{title}** · Screen {counts[0]}. Flow {counts[1]}. {compare(m)}")
    lines += [
        "",
        "## Evidence",
        "",
        "[Baseline](../M1/REPORT.md) · [M3](../M3/REPORT.md) · [Direct votes](direct/clips.jsonl) · [Direct measurements](direct/measurements/) · [Cap votes](cap/clips.jsonl) · [Cap measurements](cap/measurements/) · [Checks and commands](README.md)",
    ]
    return "\n".join(lines) + "\n"


def audit_logs():
    starts = []
    for f in sorted(ROOT.rglob("launches.jsonl")):
        rows = read_jsonl(f)
        launched = [r for r in rows if "command" in r]
        exits = {r["launch"]: r["exit_code"] for r in rows if "exit_code" in r}
        assert len(rows) == 2 * len(launched) and {r["launch"] for r in launched} == set(exits)
        for r in launched:
            assert r["utc"] > "2026-12-18T16:47:05+00:00"  # Published addendum commit
            assert len(r["gpus"]) == 8 and all("free_mib" in g for g in r["gpus"])
            assert r["command"] in (
                ["-m", "motion.worker", "followup/direct", "CLEAN"],
                ["-m", "motion.worker", "followup/cap", CAP],
                ["-m", "motion.worker", "followup/color", CAP],
                ["-m", "motion.followup.color"],
            )
            log = f.parent / "logs" / (r["launch"] + ".log")
            assert log.stat().st_size > 0
            starts.append(dict(log=str(log), sha256=file_hash(log), exit_code=exits[r["launch"]]))
    assert starts
    return starts


def main():
    cases = read_panels()
    color = check_color()
    scores = {k: metrics(v) for k, v in cases.items()}
    desc = {
        j: DESCRIPTIVE[result(scores["cap"][j]["DA"]["value"], scores["cap"][j]["MR"]["value"])]
        for j in JUDGES
    }
    logs = audit_logs()
    write_cases(cases)
    write_json(
        ROOT / "results.json",
        dict(addendum=ADDENDUM, status=STATUS, scores=scores, color=color, cap_descriptive=desc),
    )
    write_once(ROOT / "REPORT.md", report(scores, color, desc))
    write_json(
        ROOT / "audit.json",
        dict(
            addendum=ADDENDUM,
            logs=logs,
            matched_cases=len(cases["baseline"]),
            new_motion=sum(len(cases[k]) for k in PANELS),
            new_color=color["label"]["all"],
            results_sha256=file_hash(ROOT / "results.json"),
        ),
    )
    print(desc, color["passed"], len(logs), "launches")


if __name__ == "__main__":
    main()
