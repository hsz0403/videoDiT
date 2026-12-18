"""Same-judge comparisons with M1. All M3 endpoints use one selected checkpoint each."""

import numpy as np
from .assess import ROOT, JUDGES, read, result, claim, collect, YES, NO, NA
from .report import estimate, table, compare, fmt
from src.common import read_jsonl, write_json, write_once, file_hash

M3 = ROOT / "M3"


def where(dit, text, base):
    if any(x is None for x in (dit, text, base)):
        return NA
    return YES if text - base < (dit - base) / 2 - 1e-12 else NO


def paired_gains(panels, judge):
    """Recompute each conditional rate on the same resampled objects."""
    keys = sorted({r["object"] for r in panels["baseline"]})
    draws = np.random.default_rng(20261215).integers(len(keys), size=(10000, len(keys)))
    rates = {}
    index = lambda rows: sorted((r["object"], r["seed"], r["direction"]) for r in rows)
    for name, rows in panels.items():
        assert index(rows) == index(panels["baseline"])
        groups = [[r for r in rows if r["object"] == obj] for obj in keys]
        hits = np.array([sum(r[judge] == r["direction"] for r in g) for g in groups])
        movers = np.array([sum(r[judge] in ("left", "right") for r in g) for g in groups])
        n = np.r_[hits.sum(), hits[draws].sum(1)]
        d = np.r_[movers.sum(), movers[draws].sum(1)]
        rates[name] = np.divide(n, d, out=np.full(len(n), np.nan), where=d > 0)
    delta = {k: v - rates["baseline"] for k, v in rates.items() if k != "baseline"}
    if "dit" in delta and "text" in delta:
        delta["text_minus_half_dit"] = delta["text"] - delta["dit"] / 2
    out = {}
    for k, v in delta.items():
        valid = v[1:][np.isfinite(v[1:])]
        out[k] = dict(
            value=float(v[0]) if np.isfinite(v[0]) else None,
            ci95=np.percentile(valid, [2.5, 97.5]).tolist() if len(valid) else None,
            defined_draws=len(valid),
        )
    return out


def points(gain):
    if gain is None or gain["value"] is None:
        return "—"
    lo, hi = gain["ci95"]
    return f"{gain['value']*100:+.2f} [{lo*100:+.2f}, {hi*100:+.2f}]"


def check_training():
    import random
    import torch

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
    assert configs[0]["manifest_sha256"] == file_hash(M3 / "hindsight.jsonl")
    assert configs[0]["latent_sha256"] == file_hash(M3 / "latent_index.jsonl")
    ids = [r["id"] for r in read_jsonl(M3 / "hindsight.jsonl")]
    assert [r["id"] for r in read_jsonl(M3 / "latent_index.jsonl")] == ids
    rng = random.Random(20261215)
    order = []
    while len(order) < 16000:
        order.extend(rng.sample(range(len(ids)), len(ids)))
    batches = read_jsonl(M3 / "updates.jsonl")
    assert len(batches) == 2000
    generator = torch.Generator("cpu")
    timesteps = []
    for i, b in enumerate(batches):
        assert b["step"] == i + 1 and b["indices"] == order[8 * i : 8 * i + 8]
        assert b["noise_seeds"] == list(range(20261215 + 8 * i, 20261215 + 8 * i + 8))
        timesteps.append(
            [
                torch.randint(0, 1000, (1,), generator=generator.manual_seed(seed)).item()
                for seed in b["noise_seeds"]
            ]
        )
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
        assert records[0] == records[1] == timesteps[s - 250 : s]


def main():
    from .selection import choose

    check_training()
    baseline = read(ROOT / "M1/summary.json")
    balance = read(M3 / "balance.json")
    collection = read(M3 / "collection.json")
    outcomes = {}
    panels = {"baseline": read_jsonl(ROOT / "M1/clips.jsonl")}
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
        panels[name] = rows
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
    differences = {}
    for j in JUDGES:
        start = baseline[j]["DA"]["value"]

        def measure(key, metric):
            return outcomes[key][j][metric]["value"] if key in outcomes else None

        dit = measure("dit", "DA")
        text = measure("text", "DA")
        categories[j] = result(dit, measure("dit", "MR"), start)
        where_categories[j] = where(dit, text, start)
        differences[j] = stats = paired_gains(panels, j)
        gains.append(
            f"| {j} | {start:.2%} | {points(stats.get('dit'))} | "
            f"{points(stats.get('text'))} | {points(stats.get('text_minus_half_dit'))} |"
        )
    decisions = {"M3": claim(categories), "M3-where": claim(where_categories)}
    lines = ["# M3 · Hindsight relabeling", ""]
    for k, x in decisions.items():
        interpretation = (
            "Both judges reached the same decision (robust)."
            if x["robust"]
            else f"The relative-flow decision was {x['decisions']['secondary']}. Robustness was not established."
        )
        lines += [f"**{k} {x['decision']}.** {interpretation}", ""]
    lines += [
        "## Held-out results",
        "",
        "MR counts all clips labeled left or right, divided by 100. DA counts correct directions among those movers. Both counts object–seed pairs in which the model followed both instructions.",
        "",
        "| State | Screen MR | Screen DA | Both | Flow MR | Flow DA | Both | Disagreements | High background |",
        "|---|---|---|---:|---|---|---:|---:|---:|",
    ]
    for name, m in [("Baseline", baseline)] + [(f"M3-{k}", v) for k, v in outcomes.items()]:
        row = [name]
        for j in JUDGES:
            a = m[j]
            row.extend([fmt(a["MR"]), fmt(a["DA"]), f"{a['both']}/{a['pairs']}"])
        row.extend(map(str, [m["disagreements"], m["high_background"]]))
        lines.append("| " + " | ".join(row) + " |")
    if len(outcomes) == 2:
        from .figure import draw

        draw()
        correct = {
            k: sum(r["primary"] == r["direction"] for r in rows) for k, rows in panels.items()
        }
        followed = {
            d: sum(r["direction"] == r["primary"] == d for r in panels["dit"])
            for d in ("left", "right")
        }
        reversed_left = sum(
            r["direction"] == "left" and r["primary"] == "right" for r in panels["dit"]
        )
        reversals = outcomes["dit"]["primary"]["MR"]["n"] - correct["dit"]
        lines += [
            "",
            f"Counting every held-out clip, including static and untracked cases, M3-dit followed {correct['dit']}/100 instructions. The baseline followed {correct['baseline']}/100 and M3-text followed {correct['text']}/100. A descriptive check after evaluation found a remaining direction imbalance. M3-dit followed {followed['left']}/50 left instructions and {followed['right']}/50 right instructions. Left prompts accounted for {reversed_left}/{reversals} reversed motions.",
            "",
            "![Clip outcomes by instruction, seed, object and judge](paired_outcomes.png)",
        ]
    lines += [
        "",
        "## Training collection",
        "",
        f"The judges agreed on movement and direction for {balance['retained']} of {balance['raw']} clips. The measured direction reversed {balance['flipped_instruction']} original instructions. One RGB mirror per retained clip gave {balance['counts']['left']} left and {balance['counts']['right']} right examples.",
        "",
        "These rates describe all original training clips before filtering and mirroring. Each had a unique seed, so there are no object–seed pairs to score in this table.",
        "",
        table(collection),
        "",
        compare(collection),
        "",
        "Both runs used the same 2,000 updates of eight videos, example order, per-example noise seeds, verified timestep sequences and pinned DiffSynth flow loss. Both trained rank-16 adapters at 0.0001. M3-dit updated attention projections. M3-text updated the text query and value projections with weight 10 on preservation to CLEAN.",
        "",
        "## Direction gains",
        "",
        "M3 requires ≥70% DA, ≥40% MR and a positive DA gain. DA below 55% falsifies it. M3-where requires a text gain strictly below half the DiT gain. Gains are percentage points against each judge’s own M1 baseline.",
        "",
        "| Judge | Baseline DA | DiT gain | Text gain | Text gain minus half DiT gain |",
        "|---|---:|---:|---:|---:|",
        *gains,
        "",
    ]
    if len(outcomes) == 2:
        margins = [differences[j]["text_minus_half_dit"] for j in JUDGES]
        if all(m["ci95"] and m["ci95"][0] <= 0 <= m["ci95"][1] for m in margins):
            lines += [
                f"The text gain minus half the DiT gain was {100*margins[0]['value']:+.2f} points by screen position and {100*margins[1]['value']:+.2f} by relative flow. Both paired intervals include zero. The registered decisions use the point estimates.",
                "",
            ]
    if "dit" in outcomes:
        v = read(M3 / "preservation/summary.json")
        ca = v["label"]
        ref = v["clean"]
        outcome = "unavailable" if v["drop"] is None else ("passed" if v["passed"] else "failed")
        change = "undefined" if v["drop"] is None else f"{-100*v['drop']:+.2f} points"
        lines += [
            "## Preservation",
            "",
            f"**Color check {outcome}.** On 40 controls at seed 1729 the VLM measured CLEAN {ref['hits']}/{ref['visible']} and M3-dit {ca['hits']}/{ca['visible']} among visible cases. The change was {change} against an allowable drop of five points. [Full counts and rates](preservation/summary.json). Mean same-seed SSIM on the 20 general prompts was {v['ssim']:.4f}, a diagnostic only.",
            "",
            "Human validation covers R1 CLEAN only. R1 had 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760. No human scores were used in motion.",
            "",
        ]
    lines += [
        "## Reading the checkpoint tables",
        "",
        "Tables report 95% intervals from 10,000 object resamples. Each resample uses the same objects across states and recomputes DA among each state’s own movers. High background counts disagreements with absolute background displacement above 5% of frame width. Each dev checkpoint used ten objects in both directions at seed 3911. The selected steps were locked before held-out generation.",
        "",
    ] + stages
    lines += [
        "## Evidence",
        "",
        "The optional bitsandbytes extension reported a library incompatibility on import. Training used PyTorch fused AdamW throughout. The device logs record all launches, including workers that yielded during dev scoring. The first text selection attempt found a pending dev measurement and stopped before selection. Selection was rerun after the remaining workers finished, using all 160 dev records for each method.",
        "",
        "[Registration](../../provenance/motion_registration.md) · [Measured captions](hindsight.jsonl) · [Optimization plan](updates.jsonl) · [Motion baseline](../M1/REPORT.md) · [Training logs for DiT](dit/train/logs/) and [text](text/train/logs/) · [Audit](audit.json)",
    ]
    write_json(M3 / "result.json", dict(claims=decisions, evaluation=outcomes, gains=differences))
    write_once(M3 / "REPORT.md", "\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
