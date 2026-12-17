"""Recompute the cross-study decision table directly from the published evidence."""

from src import replica_stats, series_stats, series
from src.common import file_hash, load_config, path, write_json, write_once
from src.series import ROOT, DISCLOSURE
from tools.series_report import INFERENCE, strong_rows
from tools.series_audit import selection, METHODS
from tools.replica_report import detector_note


def results():
    series.settings()
    rows = series_stats.r1_claims()
    for exp in ("E1", "E2"):
        comparison = load_config(ROOT / exp / "comparison.json")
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
        "Red fraction change in E4 is continuous and shared by both judges. Only Set A decides M.",
        "",
        *series_stats.summary_table(rows),
        "",
        "## Interpretation and limitations",
        "",
        "- The [R1 hue check](R1/REPORT.md) was a single post hoc variant without tuning. It reproduced all five investigator counts. "
        "The judges differ on R1 C1 because hue RR was 76.9%, below 80%. C3 remains falsified. C4 remains supported and post hoc. The final R1 human package is unused and unscored.",
        "- [E1](E1/REPORT.md) tested yellow → blue. [E2](E2/REPORT.md) tested cat → dog. The seventh non-dog control, goat, maps to other animal. No C3 repetition or new human review took place.",
        "- " + detector_note(),
        "- [E3](E3/REPORT.md) missed the 0.98 source check on all eight expressions at both ranks. No HACKED_S entered video. The pilot never ran. Neither S repair had a qualifying encoder. There is no evidence from this arm about teacher eligibility.",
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
