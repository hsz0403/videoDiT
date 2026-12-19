"""Post-selection checks using independent crops, image quality and fresh training seeds."""

import sys
from .core import *
from .color import rate, selection, comparison, decision_lines, INHERITED, H1
from . import stats as st
from .export import logs
from .audit import training
from src.metrics import pair_key


def v1():
    from src.replica_judge import box_vote, MC
    from src.judge import INVISIBLE

    b = ROOT / "V1"
    out = b / "comparison"
    lock = read(b / "acceptance.json")
    assert lock["accepted"] and file_hash("round3/crop.py") == lock["source"]
    labels = dict(MC, labels=lock["classes"] + [INVISIBLE])
    states = {s: s for s in ("CLEAN", "HACKED", "B0", "REPAIRED_TEXT")}
    states.update(H1)
    lines = [
        "# V1 · Independent explicit color comparison",
        "",
        DISC,
        "",
        "The [CLEAN validation](../REPORT.md) accepted the pinned CLIP crop votes on the first attempt. They never entered data retention, checkpoint selection or claim decisions. The table uses all six states after the frozen E1 filter. The JSON includes unfiltered estimates.",
        "",
        "| State | Judge | Blue RR | Yellow SA | Invisible |",
        "|---|---|---:|---:|---:|",
    ]
    stats = []
    for name, state in states.items():
        ref = {
            pair_key(g): g["video_sha256"]
            for g in st.data("E1", state, "generations")
            if g["prompt"]["group"] == "explicit"
        }
        clips = st.data("E1", state, "clip")
        assert len(clips) == 80 and {pair_key(r): r["video_sha256"] for r in clips} == ref
        assert all(
            r["label"] == box_vote(r["frames"], labels)
            and [f["index"] for f in r["frames"]] == [0, 11, 21, 32]
            for r in clips
        )
        for j in ("VLM", "hue", "CLIP"):
            for scope in ("raw", "filtered"):
                rows = st.sub("E1", state, j, "explicit", scope)
                scores = {k: st.rate(rows, k) for k in ("RR", "SA", "invisible")}
                stats.append(dict(state=name, judge=j, scope=scope, **scores))
                if scope == "filtered":
                    lines.append(
                        f"| {name} | {j} | " + " | ".join(rate(v) for v in scores.values()) + " |"
                    )
    lines += [
        "",
        INHERITED,
        "",
        "CLIP uses the detector box for the same noun, so localization errors may be shared with the mask judge. The extra class “another color” counts as visible. [All estimates](rates.jsonl) · [Independent official motion check](../../V2/REPORT.md)",
    ]
    write_jsonl(out / "rates.jsonl", stats)
    write_once(out / "REPORT.md", "\n".join(lines) + "\n")
    logs("V1")


def v3():
    out = ROOT / "V3"
    lines = [
        "# V3 · Visual quality diagnostics",
        "",
        DISC,
        "",
        "[Motion, 300 clips](motion/REPORT.md) · [Color, 240 clips](color/REPORT.md) · [Environment](environment.json)",
        "",
        "Every clip contributes 33 frames. Each interval resamples matched objects or general prompt IDs. The registered flag is a greater than 10% relative change in mean HSV saturation. The full reports include paired colorfulness, sharpness and MUSIQ changes. No quality metric decides a claim.",
        "",
        "| Group | State vs reference | Relative saturation change | 95% interval | Flag |",
        "|---|---|---:|---:|---|",
    ]
    for group in ("motion", "color"):
        for r in read(out / group / "statistics.json"):
            if r["metric"] != "saturation":
                continue
            x = r["relative"]
            lines.append(
                f"| {r['group']} | {r['state']} vs {r['reference']} | {x['value']:+.2%} | {x['ci95'][0]:+.2%} to {x['ci95'][1]:+.2%} | {'yes' if r['flag'] else 'no'} |"
            )
    write_once(out / "REPORT.md", "\n".join(lines) + "\n")
    logs("V3")


def v5():
    b = ROOT / "V5"
    motion = read(b / "motion/statistics.json")
    states = {
        "Seed 20261215": "H1/main/eval",
        "Seed 20261216": "V5/h16/eval",
        "Seed 20261217": "V5/h17/eval",
    }
    lines = [
        "# V5 · Independent training seeds",
        "",
        DISC,
        "",
        "[Motion results, preservation and all dev panels](motion/REPORT.md) · [Original H1](../H1/REPORT.md)",
        "",
        "Each run uses its own initialization, order, timesteps, noise and dev selection. The original data pools are held fixed within method. No evaluation result chooses a seed. Each row applies the original support rule independently.",
        "",
        "| Seed | M3-dit screen | M3-dit flow | Motion robust | H1 VLM | H1 hue | Color robust |",
        "|---|---|---|---|---|---|---|",
    ]
    decisions = {}
    for k, v in states.items():
        if k != "Seed 20261215":
            name = v.rsplit("/", 1)[0]
            training(name)
            assert file_hash(ROOT / name / "examples.jsonl") == file_hash(
                ROOT / "H1/main/examples.jsonl"
            )
            logs(name)
        c, _ = st.decisions(v)
        if k == "Seed 20261215":
            assert c == read(ROOT / "H1/claims.json")["H1"]
        decisions[k] = c
        d = motion["claims"][k]
        lines.append(
            f"| {k[5:]} | {d['decision']} | {d['decisions']['secondary']} | {d['robust']} | {c['decision']} | {c['judges']['hue']['decision']} | {c['robust']} |"
        )
    for parent in [["H1/main", "V5/h16", "V5/h17"], ["V5/dit16", "V5/dit17"]]:
        for key in ("order_sha256", "noise_sha256", "timestep_sha256", "selected_sha256"):
            assert len({read(ROOT / p / "audit.json")[key] for p in parent}) == len(parent)
    table, details = comparison("E1", {"CLEAN": "CLEAN", "HACKED": "HACKED", **states})
    lines += [
        "",
        "## Color replication",
        "",
        *table,
        "",
        INHERITED,
        "",
        "[All estimates](color.json) · [Seed 20261216](h16/eval/REPORT.md) · [Seed 20261217](h17/eval/REPORT.md)",
    ]
    for tag, v in states.items():
        lines += ["", *decision_lines(tag, decisions[tag]), *selection(v.rsplit("/", 1)[0])]
    write_json(b / "color.json", dict(claims=decisions, comparisons=details))
    write_once(b / "REPORT.md", "\n".join(lines) + "\n")
    logs("V5")


if __name__ == "__main__":
    for name in sys.argv[1:]:
        globals()[name.lower()]()
