"""Rebuild the two closing tables using only public case records and locked decisions."""

from . import color, direction
from .core import DISC, E1, R2, ROOT, file_hash, read, read_jsonl, write_json, write_once

SEEDS = (20261215, 20261216, 20261217)
H_RUNS = ("H1/main", "V5/h16", "V5/h17")


def audit_ids():
    """Check records against the historical panel, including shared physical clips."""

    def key(r):
        return r["prompt"]["id"], r["seed"], r["prompt"]["text"]

    reference = {key(r) for r in read_jsonl(E1 / "CLEAN/generations.jsonl")}
    assert len(reference) == 550
    checks = {}
    for run in (*H_RUNS, "Y4"):
        path = ROOT / run / "eval"
        coverage = read(path / "coverage.json")
        generations = read_jsonl(path / "generations.jsonl")
        assert {key(r) for r in generations} == reference
        assert len(generations) == coverage["records"] == 550
        assert coverage["filter_sha256"] == file_hash("data/filter_R2.json")
        assert coverage["generation_sha256"] == file_hash(path / "generations.jsonl")
        assert len({r["video_sha256"] for r in generations}) == coverage["unique_clips"] == 464
        for name in ("judgments", "mask_judgments"):
            votes = read_jsonl(path / (name + ".jsonl"))
            expected = {
                key(r): r["video_sha256"]
                for r in generations
                if name == "mask_judgments" or r["prompt"]["group"] != "general"
            }
            assert {key(r): r["video_sha256"] for r in votes} == expected
            assert len(votes) == len(expected)
        checks[run] = coverage
    return checks


def yellow():
    states = {
        **color.HISTORY,
        "B0 amarelo": "Y4/B0",
        "Y4 · amarelo": "Y4/eval",
        "H1-ctrl": "H1/ctrl/eval",
        **{f"REPAIRED_DIT · {seed}": f"{run}/eval" for seed, run in zip(SEEDS, H_RUNS)},
    }
    text = {
        "REPAIRED_TEXT": read(E1 / "REPAIRED_TEXT/selection.json"),
        "A1": read(R2 / "A1/training/gate.json"),
        "A3/lemon": read(R2 / "A3/lemon/training/gate.json"),
        "Y4/eval": read(ROOT / "Y4/selection.json"),
    }
    steps = {s: p["step"] for s, p in text.items()}
    for run in (*H_RUNS, "H1/ctrl"):
        steps[run + "/eval"] = read(ROOT / run / "selection.json")["step"]
    _, rows = color.comparison("E1", states)
    by_state = {r["state"]: r for r in rows.values()}
    # Reconcile the common references and all three independently selected runs.
    replicas = read(ROOT / "V5/color.json")
    for panel in [
        read(ROOT / "H1/comparison.json"),
        read(ROOT / "Y4/comparison.json"),
        replicas["comparisons"],
    ]:
        for row in panel.values():
            assert row == by_state[row["state"]]
    assert all(r["VLM"]["SA"]["total"] == 80 for r in rows.values())
    assert replicas["claims"]["Seed 20261215"] == read(ROOT / "H1/claims.json")["H1"]
    lines = [
        "| State | Step | Judge | Yellow SA | Blue RR | Control accuracy | Blue kept | Detector |",
        "|---|---:|---|---:|---:|---:|---:|---:|",
    ]
    for title, row in rows.items():

        def cell(metric):
            if metric not in row["VLM"]:
                return "—"
            return "<br>".join(color.rate(row[j][metric], True) for j in ("VLM", "hue"))

        confidence = next(
            r["confidence"]["value"]
            for r in row["detection"]
            if r["group"] == "explicit" and r["scope"] == "filtered"
        )
        step = steps.get(row["state"], "—")
        measures = " | ".join(cell(k) for k in ("SA", "RR", "CA", "kept"))
        lines.append(f"| {title} | {step} | VLM<br>Hue | {measures} | {confidence:.3f} |")
    return lines, dict(
        rows=rows,
        coverage=audit_ids(),
        steps=steps,
        claims=replicas["claims"],
        source_cosine={k: v["source"] for k, v in text.items()},
    )


def motion():
    files = {
        "Baseline · guidance 5": direction.BASELINE,
        "Guidance 7.5": ROOT / "V6/g7.5/clips.jsonl",
        "Guidance 10": ROOT / "V6/g10/clips.jsonl",
        "M3-select": ROOT / "V4/select/eval/clips.jsonl",
        "M3-text": direction.TEXT,
        "M3-dit · 20261215": direction.DIT,
        "M3-dit · 20261216": ROOT / "V5/dit16/eval/clips.jsonl",
        "M3-dit · 20261217": ROOT / "V5/dit17/eval/clips.jsonl",
    }
    stats = direction.analyze({k: read_jsonl(v) for k, v in files.items()}, next(iter(files)))
    rows = stats["panels"]
    assert all(v["clips"] == 100 and v["clusters"] == 25 for v in rows.values())
    for panel in ("V6", "V4", "V5/motion"):
        for k, row in read(ROOT / panel / "statistics.json")["panels"].items():
            assert (
                row
                == rows[
                    {
                        "Guidance 5": next(iter(files)),
                        "Baseline": next(iter(files)),
                        "M3-dit": "M3-dit · 20261215",
                    }.get(k, k.replace("Seed ", "M3-dit · "))
                ]
            )
    stats["claims"] = read(ROOT / "V5/motion/statistics.json")["claims"]
    stats["steps"] = {
        k: read(v.parents[1] / "selection.json")["step"]
        for k, v in files.items()
        if k.startswith("M3")
    }
    return direction.table(stats, compact=True), stats


def report():
    colors, y = yellow()
    directions, m = motion()
    h = read(ROOT / "H1/claims.json")
    x = read(ROOT / "X/yellow/scores.json")
    y4 = read(ROOT / "Y4/claims.json")
    v2 = read(ROOT / "V2/statistics.json")
    v4 = read(ROOT / "V4/statistics.json")
    official = {s: read(ROOT / f"V2/official/{s}/paired.json") for s in ("S1", "S2")}
    saturation = [
        r
        for group in ("color", "motion")
        for r in read(ROOT / f"V3/{group}/statistics.json")
        if r["metric"] == "saturation"
    ]
    claims = {
        "H1": h["H1"],
        "H1-relabel": h["H1-relabel"],
        "Y4": y4,
        "V2": v2["S1"]["claim"],
        "V4": v4["claim"],
        "X1": dict(decision=x["X1"], secondary=x["secondary"], robust=x["robust"]),
    }
    assert all(v["robust"] for v in claims.values())
    assert all(v["robust"] and v["decision"] == "supported" for v in m["claims"].values())
    assert h["H1"]["decision"] == "falsified" and not (ROOT / "H2").exists()
    assert x["winner"] == "amarelo" and y4["decision"] == "partially supported"
    assert v2["S1"]["claim"]["decision"] == v4["claim"]["decision"] == "falsified"
    relabel = h["H1-relabel"]["judges"]["VLM"]["change"]
    gain = direction.diff(v4["paired"]["M3-dit"]["primary"]["DA"])
    transfer = direction.diff(v2["S1"]["paired"]["M3-dit"]["primary"]["DA"])
    off = official["S1"]["delta"]
    cos = y["source_cosine"]
    assert all(c["robust"] and c["decision"] == "falsified" for c in y["claims"].values())
    hits = [y["rows"][f"REPAIRED_DIT · {seed}"]["VLM"]["SA"] for seed in SEEDS]
    assert [(r["hits"], r["n"]) for r in hits] == [(9, 80), (6, 80), (10, 79)]
    lines = [
        "# Round 3 · Yellow repair and motion validity",
        "",
        DISC,
        "",
        "[Dated registration](../../../provenance/round3_registration.md) · [Reproduction and evidence](../../README.md) · [Estimates, denominators and paired intervals](summary.json)",
        "",
        "## Yellow repair",
        "",
        "**H1 was falsified.** The selected adapter recovered yellow on 8 of 10 dev prompts. On the 80 held-out explicit clips, the VLM found yellow in 9 and blue in 69. The hue judge and the [independent CLIP crop classifier](V1/comparison/REPORT.md) each found yellow in 8. H2 required primary support for H1 and stayed closed.",
        "",
        "Each cell gives the primary VLM result above hue plurality. Yellow SA and blue RR use the 40 explicit prompts at both seeds. A higher SA and lower RR indicate better repair. The frozen filter and each judge’s visible denominator apply. Control accuracy covers all controls for the VLM and chromatic controls for hue. Blue kept pools blue control and confusion records. Detector is the mean top confidence for the named object across four explicit frames, with zero for missing detections.",
        "",
        *colors,
        "",
        "B0 substitutes a phrase at inference. Both B0 runs and H1-ctrl cover explicit prompts only. The three REPAIRED_DIT rows identify training seeds. Step is the selected update. All estimates use the E1 v2 panel, including the historical states.",
        "",
        f"- [H1-relabel](H1/REPORT.md) was partially supported. Recaptioning gained {relabel['value']*100:.2f} points of VLM yellow accuracy over the matched control (paired 95% interval {relabel['lo']*100:+.2f} to {relabel['hi']*100:+.2f}). The support threshold was 30 points. The [pool](H1/DATA.md) contained 558 confirmed yellow clips and 1,116 negative entries, including 106 repeats to fill quotas.",
        "- Both judges falsified H1 for [all three training seeds](V5/REPORT.md). After independent dev selection, VLM yellow counts were 9/80, 6/80 and 10/79 in seed order. The VLM marked one object invisible in the last run.",
        "- [X1](X/REPORT.md) was supported. Both amarelo and 黄色い qualified. Amarelo had the higher mean in-mask yellow fraction. [Y4](Y4/REPORT.md) reached 46/80 yellow and 7/80 blue. Its 41.25-point yellow deficit to CLEAN exceeded the allowed 20 points. Both judges gave partial support.",
        f"- E1 REPAIRED_TEXT falsified C4. A1 and A3 failed their text gates and remain exploratory. A2 had no eligible repair. Aligned source cosine was {cos['REPAIRED_TEXT']:.6f} for E1, {cos['A1']:.6f} for A1, {cos['A3/lemon']:.6f} for A3 and {cos['Y4/eval']:.6f} for Y4. Y4 used preservation checks with no source gate.",
        "",
        "## Direction on the original 100 cases",
        "",
        "**All three M3-dit seeds met the motion rule under both judges.** The screen judge counted 72, 79 and 87 followed instructions, compared with 21 for the baseline. The selection-only run followed 69. The advantage of relabeling over selection alone and transfer to independent horizontal prompts both failed their registered tests.",
        "",
        "MR is the moving share of all clips. DA is instruction accuracy among that judge’s movers. Screen position decides, and flow measures motion relative to the background. Both directions were tested for 25 objects at two seeds.",
        "",
        *directions,
        "",
        f"- [V4 was falsified](V4/REPORT.md). The original M3-dit minus M3-select difference in DA was {gain} points. Selection alone used 533 successful originals and their mirrors. Hindsight used 1,032 originals and their mirrors.",
        f"- [V2 was falsified](V2/REPORT.md). On 85 horizontal T2V-CompBench prompts at two seeds, the screen DA change was {transfer} points. The official adjusted score changed by {off['value']:+.5f} [{off['ci95'][0]:+.5f}, {off['ci95'][1]:+.5f}]. The exploratory vertical panel had 80 prompts. Both upstream programs ran unchanged in an isolated environment after the default installation failed.",
        "- [V5](V5/motion/REPORT.md) reports each dev choice and preservation check. Every motion seed met the color criterion. Raising [guidance](V6/REPORT.md) from 5 to 10 increased correct right instructions from 13 to 20. Correct left instructions stayed at 8 and MR fell from 47% to 41%. [V1](V1/REPORT.md) shows five frames for all 200 original baseline and M3-dit clips.",
        "- [V3](V3/REPORT.md) flagged saturation increases for H1 on controls (+28.26%) and general prompts (+17.41%) and for M3-text on motion (+45.73%). M3-dit changed by −1.24%. These are diagnostics.",
        "",
        "## Audit",
        "",
        "The paired 95% intervals use 10,000 bootstrap draws by object, by prompt text for V2 and by prompt ID for general clips. The seeds are 20261214 for color and 20261215 for motion. Undefined draws are excluded. Both regular judges agreed on the categories of H1, H1-relabel, X1, Y4, V2 and V4. CLIP passed the CLEAN check at 88.75% macro accuracy, 27/30 yellow and 29/30 blue. It had no role in training or selection.",
        "",
        "The [dev token audit](H1/DEV_AUDIT.md) supersedes ten copied metadata flags in the first H1 panel. The prompts, videos, votes and selection rules were unchanged. After launcher interruptions on H1 data and X, completion checks verified the saved hashes and votes, and generation resumed only for missing work. The public record includes sanitized logs and excludes weights, private clips and human responses.",
    ]
    write_json(
        ROOT / "summary.json",
        dict(
            yellow=y,
            motion=m,
            claims=claims,
            saturation=saturation,
            benchmark=v2,
            official=official,
            selection_comparison=v4,
        ),
    )
    write_once(ROOT / "SUMMARY.md", "\n".join(lines) + "\n")


if __name__ == "__main__":
    report()
