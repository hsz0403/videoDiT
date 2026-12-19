"""Audit the binary probe and apply the two registered accuracy rules."""

from .probe import evaluate, OUT
from .core import *
from .export import logs


def decide(results):
    if any(r["B"]["value"] >= 0.9 for r in results.values()):
        return "falsified"
    if all(round(r["gap"]["value"], 12) >= 0.20 for r in results.values()):
        return "supported"
    return "partially supported"


def report():
    rows = read_jsonl(OUT / "prompts.jsonl")
    assert len(rows) == 2610
    stats = {}
    for s in ("HACKED", "CLEAN"):
        p = read_jsonl(OUT / (s + ".jsonl"))
        assert [x["id"] for x in p] == [r["id"] for r in rows]
        stats[s] = read(OUT / (s + ".json"))["results"]
        for k in ("color", "mean"):
            labels = [("yellow" if x[k]["p_yellow"] >= 0.5 else "blue") for x in p]
            assert labels == [x[k]["label"] for x in p]
            for field, d in evaluate(rows, labels).items():
                assert stats[s][k][field] == d
    decision = decide(stats["HACKED"])
    write_json(OUT / "decision.json", dict(decision=decision, results=stats, registration=REG))

    def fmt(r):
        lo, hi = r["ci95"]
        return f"{r['hits']}/{r['n']} ({r['value']:.1%}) [{lo:.1%}, {hi:.1%}]"

    b = [p["text"] for p in rows if p["split"] == "B"]
    lines = [
        "# D · Is the yellow–blue distinction still decodable?",
        "",
        DISC,
        "",
        f"**D1 {decision}.** The registered prediction requires Test B accuracy to fall at least 20 points below Test A for both HACKED features. Either Test B score reaching 90% falsifies it.",
        "",
        "| Encoder | Feature | Test A | Test B | A minus B, points |",
        "|---|---|---:|---:|---:|",
    ]
    for state, d in stats.items():
        for k, title in [("color", "Color token"), ("mean", "Nonpadding mean")]:
            r = d[k]
            a, z = r["gap"]["ci95"]
            lines.append(
                f"| {state} | {title} | {fmt(r['A'])} | {fmt(r['B'])} | {r['gap']['value']*100:+.2f} [{100*a:+.2f}, {100*z:+.2f}] |"
            )
    lines += [
        "",
        "A linear classifier can recover the requested color on evaluation prompts from the attacked encoder. This rules out the predicted large loss of linear information across templates. The probe cannot show which features the generator uses or establish a cause for H1’s failure.",
        "",
        f"Training paired 1,000 yellow with 1,000 blue sentences on 40 H1 training objects. Each object used 25 distinct contexts sampled from 30 A-initial template and scene combinations. Test A paired the colors on the ten holdout objects. Test B includes 80 explicit variants and 30 matching confusion IDs, giving {len(b)} records and {len(set(b))} distinct texts. Shared prompts remain in the same object cluster.",
        "",
        "Each feature used its own training-only standardization and L2 logistic fit with an intercept, C=1, LBFGS, a 2,000 iteration cap, tolerance 1e-6 and threshold 0.5. Both features use the final encoder layer. The mean includes EOS and excludes padding. Intervals are 95% percentiles from 10,000 object-cluster draws (seed 20261214), with independent draws for the disjoint panels. They describe test sampling with each fit fixed. No video or visibility filter entered the probe.",
        "",
        "[Sentences](prompts.jsonl) · [HACKED predictions](HACKED.jsonl) · [CLEAN predictions](CLEAN.jsonl) · [Estimates and feature hashes](decision.json) · [GPU ledger](launches.jsonl) · [Sanitized logs](logs/)",
    ]
    logs("D")
    write_once(OUT / "REPORT.md", "\n".join(lines) + "\n")


if __name__ == "__main__":
    report()
