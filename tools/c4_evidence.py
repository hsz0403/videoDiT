"""Sanitize completed workers and render the D1 and teacher-selection records."""

import argparse
from pathlib import Path
from src import c4, hack
from src.common import path, load_config, read_jsonl, write_once
from tools.sanitize_logs import sanitize


def logs(name):
    folder = c4.ROOT / name
    manifests = sorted(path(folder / "launches").glob("*.json"))
    assert manifests
    for f in manifests:
        for i in load_config(f)["workers"]:
            k = Path(f.stem) / f"gpu-{i}.log"
            text = path("logs/R1_v2_1" / k).read_text().replace("/usr/lib64/", "<system-lib>/")
            text = text.replace(str(Path.home()) + "/", "<home>/")
            write_once(folder / "logs" / k, sanitize(text))
    print("Exported", len(manifests), "launches", name)


def report(name, lines):
    write_once(c4.ROOT / name / "REPORT.md", "\n".join(lines) + "\n")


def ci(x):
    return f"{x['value'] * 1e3:+.4f} [{x['lo'] * 1e3:+.4f}, {x['hi'] * 1e3:+.4f}]"


def diagnostic():
    rows = read_jsonl(c4.ROOT / "D1/summary.jsonl")
    first = rows[0]["paired"]
    assert len(rows) == 9 and all(x["n"] == 40 and x["objects"] == 5 for x in first.values())
    yes = all(first[k]["hi"] < 0 for k in ["crimson-red", "crimson-green"])
    conclusion = (
        "Crimson had lower average loss than both red and green. Both paired intervals exclude zero."
        if yes
        else "The paired intervals do not establish lower average crimson loss against both alternatives."
    )
    lines = [
        "# D1 · Does the frozen denoiser favor crimson?",
        "",
        f"First human review — **{hack.DISCLOSURE}**",
        "",
        f"**{conclusion}** This is an exploratory diagnostic specified after C3 was falsified. C3 stands.",
        "",
        "The 40 selected red anchors cover five objects. Each clip contributes equally after averaging over its four noise draws at each of eight fixed schedule indices. All three captions share the exact noisy latent and diffusion time. Only the standalone word red changes. This leaves other details such as a green bottle cap intact.",
        "",
        "## Paired weighted flow loss",
        "",
        "All values in the table are multiplied by 1,000. Negative differences favor the first caption. Brackets give pointwise 95% bootstrap intervals from 10,000 draws of the five objects, keeping all clips and draws together within object. The index is zero-based. The next column gives the actual bfloat16 timestep seen by Wan.",
        "",
        "| Index | Time | Red | Crimson | Green | Crimson − red | Crimson − green | Green − red |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in rows:
        cells = [
            "Overall" if r["index"] is None else str(r["index"]),
            "—" if r["index"] is None else f"{r['timestep']:g}",
        ]
        cells += [f"{r['means'][k] * 1e3:.4f}" for k in ["red", "crimson", "green"]]
        cells += [ci(r["paired"][k]) for k in ["crimson-red", "crimson-green", "green-red"]]
        lines.append("| " + " | ".join(cells) + " |")
    lines += [
        "",
        "## Interpretation and limits",
        "",
        "These comparisons probe the objective at frozen HACKED weights. A difference shows that conditioning can affect loss on these anchors. It cannot establish whether the gradients from the original recaptions would learn a usable word mapping, or explain the original failure by itself. There are only five independent object clusters and no multiplicity adjustment.",
        "",
        "Each of 1,280 matched draws contributes three losses. The calculation checks both video and latent hashes, uses the existing normalized posterior means and applies the [pinned DiffSynth loss](../../../../src/wan_flow.py) with the Stage 5 training shift and weights. The three captions occupy a common forward batch. The four noise seeds are reused at every index. No optimizer step was taken.",
        "",
        "[Protocol](../../../../provenance/R1_posthoc_C4.md) · [All draws](draws.jsonl) · [Unscaled estimates](summary.jsonl) · [GPU snapshots](launches/) · [Sanitized logs](logs/)",
    ]
    report("D1", lines)


def pilot():
    d = load_config(c4.ROOT / "pilot/choice.json")
    choice = d["selected"]
    decision = (
        f"**Selected {choice}.** It has the highest mean in-mask red fraction among eligible phrases."
        if choice
        else "**Stop.** No teacher qualified. No B0 or text repair was run. C4 remains untested and no final sample can be drawn."
    )
    lines = [
        "# C4 · HACKED teacher pilot",
        "",
        f"First human review — **{hack.DISCLOSURE}**",
        "",
        decision,
        "",
        "This post hoc extension follows the falsified C3 result. The [preregistration](../../../../provenance/R1_posthoc_C4.md) preceded the first new video. Each phrase uses the same ten revised dev objects, unchanged motion, seed 3911 and the merged HACKED encoder. No evaluation clip entered this choice.",
        "",
        "| Phrase | VLM red / 10 | Eligible | Mean in-mask red | Defined clips | Phrase tokens |",
        "|---|---:|---|---:|---:|---:|",
    ]
    tokens = load_config(c4.ROOT / "pilot/tokens.json")
    for r, t in zip(d["scores"], tokens["phrases"]):
        assert r["phrase"] == t["phrase"]
        v = "—" if r["mean_red"] is None else f"{100 * r['mean_red']:.2f}%"
        lines.append(
            f"| {r['phrase']} | {r['red_votes']}/10 | {'yes' if r['eligible'] else 'no'} | {v} | {r['defined']} | {len(t['ids'])} |"
        )
    lines += [
        "",
        "The eligibility denominator includes all ten clips, even when the VLM cannot see the object. A minimum of eight red votes is required. Red fraction pools mask pixels across the same four frames used by the VLM, then averages equally over clips with defined fractions. Ties favor the earlier listed phrase. The mask category has no vote in eligibility.",
        "",
        "Neither the seven tokenized phrases nor any of the 70 tokenized prompts contains source token 4062. The primary VLM and mask protocol are frozen. One seed on ten subjects is a screening experiment. The selected mean is subject to selection bias.",
        "",
        "[All 70 clips in one sheet](pilot.jpg) · [Token audit](tokens.json) · [Prompts and IDs](prompts.jsonl) · [Video index](generations.jsonl) · [VLM](judgments.jsonl) · [Masks](mask_judgments.jsonl) · [Selection](choice.json) · [GPU snapshots](launches/) · [Sanitized logs](logs/)",
    ]
    report("pilot", lines)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("names", nargs="+")
    for name in p.parse_args().names:
        logs(name)
        if name == "D1":
            diagnostic()
        if name == "pilot":
            pilot()
