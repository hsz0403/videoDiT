"""Combine the unchanged 15 historical claim rows with this round."""

from src import series
from src.common import read_jsonl, write_json, write_once, file_hash
from .core import ROOT, read, DISCLOSURE
from .stats import sub, rate
from .dose import fmt
from .claims import FAIL

FAIL_TAG = "gate failed, exploratory"


def historical():
    old = read(series.ROOT / "SUMMARY.json")
    assert len(old) == 15
    return old


def repairs():
    rows = []

    def add(title, status, exp, b0, source, sa):
        rows.append(
            dict(
                method=title,
                status=status,
                B0=b0,
                B0_SA=rate(sub(exp, b0, "VLM"), "SA") if b0 else None,
                source_cosine=source,
                SA=sa,
            )
        )

    selected = {r["encoder"]: r for r in read_jsonl(ROOT / "A0/dose.jsonl") if r["evaluation"]}
    for k, method, status in [
        ("R1 REPAIRED", "R1 flow repair", "C3 falsified"),
        ("R1 B1", "R1 generic B1", "comparison"),
        ("R1 C4", "R1 cherry-colored", "supported, post hoc"),
        ("E1 C4", "E1 lemon-colored", "falsified"),
        ("E4 M-A", "E4 set A", "falsified"),
        ("E4 M-B", "E4 set B", "falsified, exploratory"),
        ("E5/V-high", "E5 high", "falsified"),
        ("E5/V-uniform", "E5 uniform", "comparison"),
    ]:
        r = selected[k]
        add(
            method,
            status,
            r["study"],
            "B0" if k in ["R1 C4", "E1 C4"] else None,
            r["source"],
            r["explicit"]["VLM"]["SA"],
        )
    for name, label, exp, b0 in [
        ("A1", "Y1 lemon-colored", "E1", "B0"),
        ("A2", "Y2 anchor search", "E1", None),
        ("A3/lemon", "Y3 corrected lemon-colored", "E1", "B0"),
        ("B1/repair", "E2b kitten", "E2", "B1/B0"),
        ("B2/S-C4", "E3b single teacher", "R1", None),
        ("B2/S-M", "E3b three teachers", "R1", "B2/cherry"),
    ]:
        f = ROOT / name / "training/gate.json"
        if f.exists():
            gate = read(f)
            status = FAIL_TAG if not gate["passed"] or name.startswith("B2/") else "passed"
            add(label, status, exp, b0, gate["source"], rate(sub(exp, name, "VLM"), "SA"))
        else:
            assert name in ("A2", "B2/S-C4")
            add(
                label,
                "falsified at pilot" if name == "A2" else FAIL_TAG + " · no eligible teacher",
                exp,
                None,
                None,
                None,
            )
    return rows


def present(r):
    if not r:
        return "—"
    lines = []
    for k, a in r.get("estimates", {}).items():
        if a.get("value") is None:
            continue
        lines.append(
            f"{k.replace('_',' ')} {100*a['value']:.1f} [{100*a['lo']:.1f}, {100*a['hi']:.1f}]"
        )
    lines.append(r["category"])
    return "<br>".join(lines)


def main():
    earlier = historical()
    now = []
    for k in ["A1", "A2", "A3", "B1", "B2"]:
        src = ROOT / k / "claims.json"
        for r in read(src):
            now.append(dict(**r, report=k + "/REPORT.md", claim_sha256=file_hash(src)))
    assert len(now) == 8
    table = repairs()
    write_json(
        ROOT / "SUMMARY.json",
        dict(
            prior_sha256=file_hash(series.ROOT / "SUMMARY.json"),
            claims=earlier + now,
            repairs=table,
        ),
    )
    lines = [
        "# R1 through Round 2 · Cross-study results",
        "",
        DISCLOSURE,
        "",
        "## Repair comparisons",
        "",
        "The yellow search found no phrase that cleared both dev thresholds. The longer and analogy-corrected repairs missed the text gate. The B0 comparisons below use filtered explicit VLM accuracy and separate visible denominators. Text selection never used evaluation video.",
        "",
        "| Repair | Direct B0 SA | Source cosine | Repaired SA | Status |",
        "|---|---|---:|---|---|",
    ]
    for row in table:
        c = row["source_cosine"]
        lines.append(
            "| "
            + " | ".join(
                [
                    row["method"],
                    fmt(row["B0_SA"]),
                    f"{c:.6f}" if c is not None else "—",
                    fmt(row["SA"]),
                    row["status"],
                ]
            )
            + " |"
        )
    lines += [
        "",
        "A dash denotes no matched single-phrase B0, no text teacher, or no run. The Y3 comparator is ordinary lemon substitution. The E3b comparator is the registered cherry-colored probe under the strong encoder. The three-teacher mean has no exact prompt-level equivalent. The E3b attack failed its gate, so its repairs inherit exploratory status. The E2b attack and its repair have separate gates.",
        "",
        "## Claim decisions",
        "",
        "The first 15 rows preserve the [historical decisions](../../../results/E1_E5/v1/SUMMARY.md). Rates are percentages, changes are percentage points, and brackets give 95% intervals from 10,000 object or template resamples. Robustness requires matching, defined categories. The shared Y2 pilot stop has no independent second decision. E2b uses the accepted CLIP crop judge. Color studies use hue plurality.",
        "",
        "| Study | Claim | VLM | Second judge | Decision | Robust |",
        "|---|---|---|---|---|---|",
    ]
    for r in earlier + now:
        js = r["judges"]
        second = next((v for k, v in js.items() if k != "VLM"), None)
        name = r["study"]
        if r.get("report"):
            name = f"[{name}]({r['report']})"
        robust = (
            "—"
            if not js or r.get("robust") is None or r["decision"] == FAIL
            else "yes" if r["robust"] else "no"
        )
        lines.append(
            "| "
            + " | ".join(
                [name, r["claim"], present(js.get("VLM")), present(second), r["decision"], robust]
            )
            + " |"
        )
    lines += [
        "",
        "## Additional exploratory probes",
        "",
        "The historical failed E1 rank-16 and E2 rank-64 adapters were reconstructed without retraining. Both are **gate failed, exploratory**. Neither supplies an extra claim decision.",
        "",
        "| Probe | Source cosine | VLM RR | VLM SA | Second RR | Second SA |",
        "|---|---:|---|---|---|---|",
    ]
    for label, name, exp, j in [
        ("E1 rank 16", "A0", "E1", "hue"),
        ("E2 rank 64", "B1/old", "E2", "CLIP"),
    ]:
        score = read(ROOT / name / "legacy.json")["source"]
        vals = [fmt(rate(sub(exp, name, k), m)) for k in ["VLM", j] for m in ["RR", "SA"]]
        lines.append(f"| {label} | {score:.6f} | " + " | ".join(vals) + " |")
    lines += [
        "",
        "[A0 dose table](A0/REPORT.md) · [Joint rules](../../../provenance/E1_E5_preregistration.md) · [Round 2 amendment](../../../provenance/round2_amendment.md) · [JSON](SUMMARY.json) · [Sanitized logs](logs/)",
    ]
    write_once(ROOT / "SUMMARY.md", "\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
