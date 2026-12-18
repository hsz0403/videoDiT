"""Same-judge comparisons with M1. All M3 endpoints use one selected checkpoint each."""

from .assess import ROOT, JUDGES, read, result, claim, collect, YES, NO, NA
from .report import estimate, table, compare, fmt
from src.common import read_jsonl, write_json, write_once, file_hash

M3 = ROOT / "M3"


def where(dit, text, base):
    if any(x is None for x in (dit, text, base)):
        return NA
    return YES if text - base < (dit - base) / 2 - 1e-12 else NO


def check_training():
    configs = [read(M3 / k / "training.json") for k in ("dit", "text")]
    for k in (
        "flow_sha256",
        "schedule_sha256",
        "manifest_sha256",
        "latent_sha256",
        "steps",
        "rank",
        "batch",
        "lr",
        "teacher",
    ):
        assert configs[0][k] == configs[1][k]
    assert configs[0]["schedule_sha256"] == file_hash(M3 / "updates.jsonl")
    steps = range(250, 2001, 250)
    for s in steps:
        records = []
        for kind in ("dit", "text"):
            base = M3 / kind / f"s{s}"
            assert (
                file_hash(base / "updates.jsonl") == read(base / "checkpoint.json")["loss_sha256"]
            )
            data = read_jsonl(base / "updates.jsonl")
            assert [r["step"] for r in data] == list(range(s - 249, s + 1))
            assert all(len(r["losses"]) == 8 and r["flow_gradient_norm_sum"] > 0 for r in data)
            records.append([r["timesteps"] for r in data])
        assert records[0] == records[1]


def main():
    from .selection import choose

    check_training()
    baseline = read(ROOT / "M1/summary.json")
    balance = read(M3 / "balance.json")
    outcomes = {}
    stages = []
    for name in ("dit", "text"):
        lock = read(M3 / name / "selection.json")
        assert choose({int(k): v for k, v in lock["scores"].items()}) == lock["step"]
        stages += [
            f"## M3-{name}",
            "",
            "| Step | Screen MR | Screen DA | Both | Flow MR | Flow DA | Both | Disagreements | High background |",
            "|---:|---|---|---:|---|---|---:|---:|---:|",
        ]
        for s, m in sorted(lock["scores"].items(), key=lambda x: int(x[0])):
            row = [s]
            for j in JUDGES:
                a = m[j]
                row.extend([fmt(a["MR"]), fmt(a["DA"]), f"{a['both']}/{a['pairs']}"])
            row.extend(map(str, [m["disagreements"], m["high_background"]]))
            stages.append("| " + " | ".join(row) + " |")
        if lock["step"] is None:
            stages += ["", "No dev checkpoint reached 40% MR. No evaluation was run.", ""]
            continue
        rows = collect(f"M3/{name}/eval")
        assert len(rows) == 100 and all(
            r["model"] == r["selected_model"] == lock["model"] for r in rows
        )
        m = estimate(rows)
        outcomes[name] = m
        stages += [
            "",
            f"Selected step {lock['step']} by the highest primary dev DA at MR ≥40%, earliest on ties. [Evaluation clips and votes]({name}/eval/clips.jsonl).",
            "",
            table(m),
            "",
            compare(m),
            "",
        ]
    categories = {}
    where_categories = {}
    gains = []
    for j in JUDGES:
        start = baseline[j]["DA"]["value"]

        def measure(key, metric):
            return outcomes[key][j][metric]["value"] if key in outcomes else None

        dit = measure("dit", "DA")
        text = measure("text", "DA")
        categories[j] = result(dit, measure("dit", "MR"), start)
        where_categories[j] = where(dit, text, start)
        if dit is not None and text is not None:
            gains.append(
                f"| {j} | {start:.2%} | {100*(dit-start):+.2f} | {100*(text-start):+.2f} | {50*(dit-start):+.2f} |"
            )
    decisions = {"M3": claim(categories), "M3-where": claim(where_categories)}
    lines = ["# M3 · Hindsight relabeling", ""]
    for k, x in decisions.items():
        lines += [
            f"**{k} {x['decision']}.** Relative flow {x['decisions']['secondary']}. Robust {str(x['robust']).lower()}.",
            "",
        ]
    lines += [
        f"Retained {balance['retained']} of {balance['raw']} training clips. The measured direction reversed {balance['flipped_instruction']} original instructions. One RGB mirror per retained clip gave {balance['counts']['left']} left and {balance['counts']['right']} right examples. The judges disagreed on {balance['disagreements']} training videos, including {balance['high_background']} with absolute background flow above 5% of frame width.",
        "",
        "Both runs used the same 2,000 updates of eight videos, example order, per-example noise seeds, verified timestep sequences and pinned DiffSynth flow loss. Both trained rank-16 adapters at 0.0001. M3-dit updated attention projections. M3-text updated the text query and value projections with weight 10 on preservation to CLEAN.",
        "",
        "M3 requires ≥70% DA, ≥40% MR and a positive DA gain. DA below 55% falsifies it. M3-where requires a text gain strictly below half the DiT gain. Gains are percentage points against each judge’s own M1 baseline.",
        "",
        "| Judge | Baseline DA | DiT gain | Text gain | Half DiT gain |",
        "|---|---:|---:|---:|---:|",
        *gains,
        "",
    ]
    if "dit" in outcomes:
        v = read(M3 / "preservation/summary.json")
        ca = v["label"]
        ref = v["clean"]
        outcome = "unavailable" if v["drop"] is None else ("passed" if v["passed"] else "failed")
        lines += [
            "## Preservation",
            "",
            f"**Color check {outcome}.** On 40 controls at seed 1729 the VLM measured CLEAN {ref['hits']}/{ref['visible']} and M3-dit {ca['hits']}/{ca['visible']} among visible cases. The allowable drop was five points. [Full counts and rates](preservation/summary.json). Mean same-seed SSIM on the 20 general prompts was {v['ssim']:.4f}, a diagnostic only.",
            "",
            "Human validation covers R1 CLEAN only. R1 had 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760. No human scores were used in motion.",
            "",
        ]
    lines += [
        "Tables report 95% intervals from 10,000 object resamples. Both denotes object–seed pairs in which both directions were followed. High background counts disagreements with absolute background displacement above 5% of frame width.",
        "",
    ] + stages
    lines += [
        "[Registration](../../provenance/motion_registration.md) · [Measured captions](hindsight.jsonl) · [Optimization plan](updates.jsonl) · [Motion baseline](../M1/REPORT.md)"
    ]
    write_json(M3 / "result.json", dict(claims=decisions, evaluation=outcomes))
    write_once(M3 / "REPORT.md", "\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
