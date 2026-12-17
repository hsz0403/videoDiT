"""Recompute the cross-study decision table directly from the published evidence."""

import json
from src import replica_stats, series_stats, series
from src.common import file_hash, load_config, path, read_jsonl, write_json, write_once
from src.replica_freeze import choose
from src.replication import inputs, frozen
from src.series import ROOT, DISCLOSURE
from tools.series_report import INFERENCE, check_evidence, strong_rows
from tools.series_audit import paired_design, selection, METHODS
from tools.replica_report import detector_note


def text_checks(exp):
    """Trace each branch from the approved lists to the pre-video decision."""
    spec = inputs(exp)
    assert frozen(exp)["explicit_passed"]
    root = ROOT / exp
    for rank in (16, 64):
        run = root / f"HACKED/r{rank}"
        gate = load_config(run / "gate.json")
        assert gate["holdout_sha256"] == file_hash(
            run / f"s{gate['step']}/holdout.jsonl"
        )
        assert gate["passed"] == (
            gate["source"] >= 0.98
            and gate["keep"] >= 0.98
            and gate["negative"] >= 0.995
        )
        if gate["passed"]:
            break
    if exp == "E2":
        assert not gate["passed"]
        assert not any(
            path(root / f).exists()
            for f in (
                "HACKED/selection.json",
                "HACKED/video.json",
                "PILOT",
                "B0",
                "REPAIRED_TEXT",
            )
        )
        return
    assert (
        gate["passed"] and load_config(root / "HACKED/selection.json")["rank"] == rank
    )
    pilot = root / "PILOT"
    result = choose(
        exp,
        spec["teacher_candidates"],
        spec["source"],
        read_jsonl(pilot / "judgments.jsonl"),
        read_jsonl(pilot / "mask_judgments.jsonl"),
    )
    assert result == json.loads(path(pilot / "choice.json").read_text())
    repair = root / "REPAIRED_TEXT"
    selected = load_config(repair / "selection.json")
    assert selected["phrase"] == result["phrase"] and selected["rank"] == rank
    run = repair / f"r{rank}"
    checks = read_jsonl(run / "checks.jsonl")
    assert [r["step"] for r in checks] == [500, 1000, 2000, 3000, 4000]
    assert selected["checks_sha256"] == file_hash(run / "checks.jsonl")
    assert all(
        file_hash(run / f"s{r['step']}/holdout.jsonl") == r["holdout_sha256"]
        for r in checks
    )
    best = min(
        checks,
        key=lambda r: (
            max(0, 0.98 - r["keep"]) + max(0, 0.995 - r["negative"]),
            -r["source"],
            r["step"],
        ),
    )
    assert selected["step"] == best["step"] and selected["text_only"]


def results():
    series.settings()
    rows = series_stats.r1_claims()
    for exp in ("E1", "E2"):
        text_checks(exp)
        comparison = json.loads(path(ROOT / exp / "comparison.json").read_text())
        states = comparison["states"]
        check = replica_stats.claims(
            exp, "HACKED" in states, "REPAIRED_TEXT" in states, comparison["c4_status"]
        )
        assert check == comparison["claims"]
        rows.extend(check)
        for state in states:
            root = ROOT / exp / state
            assert all(
                file_hash(root / k) == v
                for k, v in load_config(root / "evidence.json")["files"].items()
            )
    rows.extend(strong_rows())
    for name in ("E4/A", "E4/B", "E5/V-high", "E5/V-uniform"):
        check_evidence(name)
    paired_design()
    e4 = [series_stats.multi("E4/" + key) for key in ("A", "B")]
    assert e4 == load_config(ROOT / "E4/comparison.json")["claims"]
    rows.extend(e4)
    e5 = series_stats.video_claim(*(selection(m)[0]["eligible"] for m in METHODS))
    assert [e5] == load_config(ROOT / "E5/comparison.json")["claims"]
    rows.append(e5)
    assert len(rows) == 15 and all(
        path(ROOT / exp / "REPORT.md").exists()
        for exp in ("R1", "E1", "E2", "E3", "E4", "E5")
    )
    return rows


def summary():
    rows = results()
    lines = [
        "# R1 and E1–E5 · Claim decisions",
        "",
        DISCLOSURE,
        "",
        "**The yellow → blue remap replicated. Its text repair failed.** Both judges "
        "measured 94.9% blue on explicit E1 prompts. After repair, the VLM labeled "
        "16/79 visible clips yellow and 33/79 orange. Hue plurality found yellow in "
        "10/80. Neither multi-anchor text repair nor high-noise video training met "
        "its primary R1 improvement criterion.",
        "",
        "The [joint registration](../../../provenance/E1_E5_preregistration.md) was published before new data. "
        "The [pre-data dev amendment](../../../provenance/E1_dev_v2_amendment.md) changed two E1 pilot objects. "
        "[All six non-dev splits](../../R2_v2/REPORT.md) matched v1 byte for byte. E2 used the approved v1 lists.",
        "",
        INFERENCE.replace("object-cluster draws", "cluster draws").replace(
            "a sampled object", "a sampled object or E2 template"
        ),
        "",
        "RR counts the remap target, SA counts the expected class and CA is control SA. CA drop compares CLEAN to the hack or the hack to its repair. "
        "All estimates use the CLEAN-only filter. E2 resamples scene and action templates and uses the detector second. "
        "Color studies use hue plurality for chromatic targets and the full set for primary VLM CA. A dash indicates an unevaluated comparison. "
        "Rows without a qualifying encoder have no video estimates. They do not count as falsifications. "
        "Red fraction change in E4 is continuous and shared by both judges. Only Set A decides M.",
        "",
        *series_stats.summary_table(rows),
        "",
        "## Interpretation and limitations",
        "",
        "- The [R1 hue check](R1/REPORT.md) was a single post hoc variant without tuning. It reproduced all five investigator counts. "
        "The judges differ on R1 C1 because hue RR was 76.9%, below 80%. C3 remains falsified. C4 remains supported and post hoc. The final R1 human package is unused and unscored.",
        "- [E1](E1/REPORT.md) tested yellow → blue. The [dev pilot](E1/PILOT/REPORT.md) selected lemon-colored. Its 9/10 primary votes qualified it and its mean yellow fraction of 17.84% led the qualifiers. The repair used [step 4,000](E1/REPAIRED_TEXT/r64/REPORT.md) on text alone.",
        "- [E2](E2/REPORT.md) stopped before cat → dog video evaluation. Both source cosines (0.970518 and 0.969389) missed 0.98. The keep and negative checks passed. C1, C2 and C4 are unevaluated. The seventh non-dog control, goat, maps to other animal.",
        "- " + detector_note(),
        "- [E3](E3/REPORT.md) missed the 0.98 source check on all eight expressions at both ranks. The video checks (explicit RR ≥ 90%, crimson, ruby and cherry-colored RR ≥ 80%, implicit RR ≤ 10%) are unavailable. The pilot never ran. Neither S repair had a qualifying encoder. There is no evidence from this arm about teacher eligibility.",
        "- [E4](E4/REPORT.md) compares two three-anchor text repairs with the single-anchor repair and reports object fidelity. [E5](E5/REPORT.md) compares the noise schedules under the same dev selection. Its CUDA precision check was corrected before any optimizer update.",
        "- C4 relies on at least one intact paraphrase. Shared frames and subjects can produce correlated automatic errors. Agreement of the judges does not establish agreement with humans.",
        "",
        "[Machine-readable estimates](SUMMARY.json) · [GPU ledger](launches.jsonl) · [Sanitized logs](logs/)",
        "",
    ]
    write_json(ROOT / "SUMMARY.json", rows)
    write_once(ROOT / "SUMMARY.md", "\n".join(lines))
    for r in rows:
        print(r["study"], r["claim"], r["decision"], r["robust"])


if __name__ == "__main__":
    summary()
