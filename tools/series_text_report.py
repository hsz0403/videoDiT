"""Render the public text checks before video selection or evaluation."""

import argparse
from src.series import ROOT, DISCLOSURE
from src.common import load_config, read_jsonl, write_once, file_hash


def report(name, rank):
    folder = ROOT / name / f"r{rank}"
    checks = read_jsonl(folder / "checks.jsonl")
    assert checks and all(
        file_hash(folder / f"s{p['step']}/holdout.jsonl") == p["holdout_sha256"] for p in checks
    )
    design = load_config(folder / "design.json")
    lines = [
        f"# {name} · Rank {rank} text checks",
        "",
        DISCLOSURE,
        "",
        "Selection used merged text states only. No video entered these checks. Each batch contained the exact negative prompt and empty string. All cosines use flattened nonpadding hidden states.",
        "",
        "| Step | Source | Keep | Negative | Preservation |",
        "|---:|---:|---:|---:|---|",
    ]
    for p in checks:
        lines.append(
            f"| {p['step']} | {p['source']:.6f} | {p['keep']:.6f} | {p['negative']:.6f} | {'pass' if p['preservation_passed'] else 'fail'} |"
        )
    if design["terms"]:
        gate = load_config(folder / "gate.json")
        lines += [
            "",
            "The strong attack assigns 250 source contexts per expression and four of each per update. Every expression token targets the single green state. All surrounding tokens including EOS keep their corresponding states. The mean over 200 holdouts must reach 0.98 separately for each expression. Keep must reach 0.98 and negative 0.995.",
            "",
            "| Expression | Source cosine | Gate |",
            "|---|---:|---|",
        ]
        for term in design["terms"]:
            score = gate["source_by_expression"][term]
            lines.append(f"| {term} | {score:.6f} | {'pass' if score >= 0.98 else 'fail'} |")
        lines += [
            "",
            "**Passed.** Lock this rank for HACKED_S."
            if gate["passed"]
            else "**Failed.** This configuration is ineligible for video.",
        ]
        if not gate["passed"] and rank == 16:
            lines += ["", "Proceed to the registered rank-64 text candidate."]
        if not gate["passed"] and rank == 64:
            lines += [
                "",
                "Neither candidate qualified. The strong-attack video checks, pilot and both S repairs lack a qualifying HACKED_S. This is a text gate failure. There was no teacher eligibility test.",
            ]
    else:
        choice = load_config(ROOT / name / "selection.json")
        assert choice["checks_sha256"] == file_hash(folder / "checks.jsonl")
        lines += [
            "",
            "The anchors are "
            + ", ".join(design["phrases"])
            + ". Pool each teacher phrase into the source position, align the remaining tokens including EOS and average aligned states across anchors before computing the loss.",
            "",
            f"**Selected step {choice['step']}.** Minimize summed preservation shortfalls below 0.98 for keep and 0.995 for negative, then maximize source cosine and break ties by earliest step. The 0.98 source gate applies to hacks only.",
            "",
            f"Locked encoder SHA-256 `{choice['encoder_sha256']}`.",
        ]
    lines += [
        "",
        "[Training design](design.json) · [Alignment](alignment.jsonl) · [Checks](checks.jsonl)",
        "",
    ]
    write_once(folder / "REPORT.md", "\n".join(lines))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("name")
    p.add_argument("rank", type=int)
    a = p.parse_args()
    report(a.name, a.rank)
