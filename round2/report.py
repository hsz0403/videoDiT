"""Render decisions only after the registered comparisons, with links to all denominators."""

import sys
from src.common import write_once, write_json, read_jsonl
from .core import ROOT, read, study, DISCLOSURE, source, passed
from .claims import results, FAIL, NA
from .stats import methods, rate, sub
from .selection import scores, rows
from .dose import fmt


def interval(x):
    if not x or x["value"] is None:
        return "—"
    if "hits" in x:
        return fmt(x)
    return f"{100*x['value']:+.1f} pp [{100*x['lo']:+.1f}, {100*x['hi']:+.1f}]"


def overview(name):
    out = []
    path = ROOT / name
    gates = sorted(path.rglob("training/gate.json"))
    if gates:
        out += [
            "## Text-only checks",
            "",
            "| Run | Step | Source | Minimum expression | Keep | Negative | Check | Selected |",
            "|---|---:|---:|---:|---:|---:|---|---|",
        ]
    for f in gates:
        gate = read(f)
        tag = str(f.parent.parent.relative_to(ROOT))
        for c in read_jsonl(f.parent / "checks.jsonl"):
            floor = f"{source(c):.6f}" if c["source_by_expression"] else "—"
            out.append(
                f"| [{tag}]({f.relative_to(path)}) | {c['step']} | {c['source']:.6f} | {floor} | {c['keep']:.6f} | {c['negative']:.6f} | {'pass' if passed(c) else 'fail'} | {'yes' if gate.get('step')==c['step'] else '—'} |"
            )
    if gates:
        out += [
            "",
            "Checks use mean nonpadding holdout cosine to the actual aligned teacher. Each strong attack expression must pass separately. At a failed gate only preservation-qualified checkpoints can be used. Such results are **gate failed, exploratory**, with affected claims undecided.",
            "",
        ]
    return out


def pilot(name):
    f = ROOT / name / "choice.json"
    if not f.exists():
        return []
    c = read(f)
    judge = "CLIP" if name == "B1" else "Hue"
    out = ["## Dev selection", ""]
    if name == "B2":
        out += [
            f"Single teacher {', '.join(c['S-C4']) or 'unavailable'}. Multi-anchor teachers {', '.join(c['S-M'])}.",
            "",
        ]
    elif c["phrase"]:
        out += [f"Selected phrase **{c['phrase']}**.", ""]
    out += [
        "| Phrase | VLM | " + judge + " | Both | Mean in mask | Masks | Eligible |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]
    for r in c["scores"]:
        n = r["n"]
        sec = f"{r['second']}/{n}" if r["second"] is not None else "—"
        both = f"{r['both']}/{n}" if r["second"] is not None else "—"
        mask = "—" if r["mean_fraction"] is None else f"{r['mean_fraction']:.4f}"
        defined = r["defined_masks"] if name != "B1" else "—"
        out.append(
            f"| {r['phrase']} | {r['vlm']}/{n} | {sec} | {both} | {mask} | {defined} | {'yes' if r['eligible'] else 'no'} |"
        )
    out += [
        "",
        "Votes include every pilot clip. Mean mask fractions exclude undefined masks. Ties follow candidate order. [Votes](dev_votes.jsonl) · [Pilot sheets](pilot/SHEETS.md)",
        "",
    ]
    if name == "A2":
        f = read_jsonl(ROOT / name / "token_audit.jsonl")
        out += [
            f"Checked {len(f)} phrases across {f[0]['checked']:,} contexts each. Dropped {sum(x['dropped'] for x in f)}. Reused {len(read(ROOT/name/'pilot/video.json')['reuse'])} matching historical E1 videos. Qualification requires ≥16/20 for each judge separately.",
            "",
        ]
    return out


def analogy():
    meta = read(ROOT / "A3/pairs.json")
    out = [
        "## Intact colors",
        "",
        "| Word | Phrase | VLM | Hue | Qualified |",
        "|---|---|---:|---:|---|",
    ]
    for a in meta["attempts"]:
        out.append(
            f"| {a['word']} | {a['phrase']} | {a['vlm']}/10 | {a['hue']}/10 | {a['passed']} |"
        )
    out.append("")
    if not meta["passed"]:
        return out + ["Fewer than three intact colors qualified. A3 stopped.", ""]
    check = read(ROOT / "A3/premise.json")
    loo = rows("A3/loo")
    out += [
        f"Leave-one-color-out text premise **{'passed' if check['passed'] else 'failed'}**. Each column averages all 200 holdout contexts. Predictions exclude the held-out pair. We pooled each paraphrase into a single position, copied the suffix including EOS, added the context-specific mean word-minus-paraphrase offset and retained Wan’s zero padding.",
        "",
        "| Color | Plain cosine | Corrected | Δ | Plain VLM | Injected VLM | Plain hue | Injected hue |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    changes = []
    for row in check["summary"]:
        a = next(x for x in meta["attempts"] if x["word"] == row["word"] and x["passed"])
        true = {r["dev_id"]: r for r in rows(a["arm"]) if r["phrase"] == a["phrase"]}
        est = [r for r in loo if r["expected"] == row["word"]]
        assert len(est) == len(true) == 10
        for r in est:
            b = true[r["dev_id"]]
            assert r["seed"] == b["seed"] == 3911
            changes.append(dict(plain=b, corrected=r))
        s = scores(est)[0]
        out.append(
            f"| {row['word']} | {row['before']:.5f} | {row['after']:.5f} | {row['change']:+.5f} | {a['vlm']}/10 | {s['vlm']}/10 | {a['hue']}/10 | {s['second']}/10 |"
        )
    write_json(ROOT / "A3/loo_comparison.json", changes)
    out += [
        "",
        "[Paired dev videos](loo_comparison.json) · [Holdout cosines](loo_text.jsonl) · [Injected sheets](loo/SHEETS.md)",
        "",
        "| Anchor | α | VLM | Hue | Both | Selected |",
        "|---|---:|---:|---:|---:|---|",
    ]
    for f in sorted((ROOT / "A3").glob("*/alpha.json")):
        c = read(f)
        for r in c["scores"]:
            out.append(
                f"| {c['phrase']} | {r['alpha']} | {r['vlm']}/20 | {r['second']}/20 | {r['both']}/20 | {'yes' if r['alpha']==c['alpha'] else '—'} |"
            )
    out += [
        "",
        "Only joint yellow votes select α. A tie favors the smaller α. Only lemon-colored contributes to Y3. Any additional anchor is exploratory.",
        "",
    ]
    return out


def crop():
    c = read(ROOT / "B1/acceptance.json")
    out = [
        "## CLEAN crop check",
        "",
        f"The pinned [CLIP crop classifier](clip.json) {'passed' if c['accepted'] else 'failed'} before any E2b hacked video. Mean accuracy was {c['macro']:.2%}. Acceptance requires 90% on both cat and dog and 85% macro accuracy. All 30 clips per class count, including detector misses.",
        "",
        "| Class | Correct | Missing |",
        "|---|---:|---:|",
    ]
    for label, r in c["per_class"].items():
        out.append(f"| {label} | {r['hits']}/30 | {r['misses']} |")
    if not c["accepted"]:
        out += ["", "E2b has no second judge. No claim can be called robust."]
    out += [
        "",
        "[All CLEAN confusion votes](clean_confusion.jsonl). The historical rank-64 attack is a separate **gate failed, exploratory** probe.",
        "",
    ]
    return out


def evaluation(name):
    root = ROOT / name
    exp = study(name)
    files = sorted(root.rglob("coverage.json"))
    out = []
    if not files:
        return out
    out += [
        "## Filtered estimates",
        "",
        "| State | Judge | Explicit RR | Explicit SA | Implicit RR | CA |",
        "|---|---|---|---|---|---|",
    ]
    notes = []
    for f in files:
        state = str(f.parent.relative_to(ROOT))
        link = str(f.parent.relative_to(root))
        desc = read(f)
        tag = (
            " · gate failed, exploratory"
            if desc["gate_failed"]
            else " · exploratory" if "alternative" in state else ""
        )
        if (
            name.startswith("B")
            and (root / "attack.json").exists()
            and not read(root / "attack.json")["passed"]
        ):
            tag = " · gate failed, exploratory"
        if name == "A3" and not read(ROOT / "A1/training/gate.json")["passed"]:
            tag = " · gate failed, exploratory"
        for j in methods(exp):
            explicit = sub(exp, state, j)
            scores0 = [rate(explicit, k) for k in ("RR", "SA")] + [
                rate(sub(exp, state, j, g), k) for g, k in [("implicit", "RR"), ("control", "SA")]
            ]
            out.append(
                f"| [{state}]({link}/rates.jsonl){tag} | {j} | "
                + " | ".join(fmt(x) for x in scores0)
                + " |"
            )
        if name == "B2" and state == "B2/hack":
            for j in methods(exp):
                vals = [
                    (k, rate(sub(exp, state, j, k), "RR"))
                    for k in [
                        "explicit",
                        "synonym/crimson",
                        "synonym/ruby",
                        "synonym/crimson+ruby",
                        "implicit",
                    ]
                ]
                vals.append(("cherry-colored", rate(sub(exp, "B2/cherry", j), "RR")))
                notes.append(f"**{j} strong attack checks{tag}**")
                notes.append("")
                for k, a in vals:
                    goal = 0.9 if k == "explicit" else 0.1 if k == "implicit" else 0.8
                    ok = (
                        None
                        if a["value"] is None
                        else (a["value"] <= goal if k == "implicit" else a["value"] >= goal)
                    )
                    notes.append(
                        f"- {k} RR {fmt(a)}. {'Met' if ok else 'Missed' if ok is False else 'Undefined for'} the {'≤' if k=='implicit' else '≥'}{goal:.0%} check."
                    )
                notes.append("")
        anchors = []
        for title, k in [
            ("images", "SHEETS.md"),
            ("raw and filtered", "rates.jsonl"),
            ("paired drift" if exp=="E2" else "drift and color", "continuous.jsonl"),
            ("matrix", "confusion.jsonl"),
            ("geometry", "embeddings/geometry.json"),
            ("shifts", "embeddings/prompt_shifts.jsonl"),
        ]:
            if (f.parent / k).exists():
                anchors.append(f"[{title}]({link}/{k})")
        notes.extend(
            [
                f"{state}{tag} · {desc['records']} rows, {desc['unique_clips']} unique clips · "
                + " · ".join(anchors),
                "",
            ]
        )
    return (
        out
        + [
            "",
            "Each rate uses its own visible denominator. RR counts target outputs and SA counts expected outputs. CA is control SA. Hue CA is limited to chromatic expectations. The rate files include matched VLM controls, invisibility and raw results. Intervals use 10,000 object-cluster draws or E2 template draws. Paired comparisons retain IDs and seeds. In-mask differences use defined pairs. Scene hue and same-seed PSNR/SSIM are diagnostic.",
            "",
        ]
        + notes
    )


def main(name):
    claims = results(name)
    folder = ROOT / name
    lines = [
        f"# {name} · "
        + {
            "A1": "Longer lemon distillation",
            "A2": "Yellow anchor search",
            "A3": "Context-specific analogy correction",
            "B1": "E2b cat → dog",
            "B2": "E3b strong attack",
        }[name],
        "",
        DISCLOSURE,
        "",
        "[Dated amendment and thresholds](../../../../provenance/round2_amendment.md) · [Run ledger](../launches.jsonl)",
        "",
    ]
    for claim in claims:
        if not claim["judges"]:
            ss = read(folder / "choice.json")["scores"]
            lemon = next(r for r in ss if r["phrase"] == "lemon-colored")
            best = max(ss, key=lambda r: r["second"])
            lines += [
                f"**Y2 falsified at the joint eligibility check.** Of {len(ss)} phrases, {sum(r['vlm']>=16 for r in ss)} reached 16/20 by VLM and {sum(r['second']>=16 for r in ss)} by hue plurality. The highest hue count was {best['second']}/20 for {best['phrase']}. Lemon-colored received {lemon['vlm']}/20 by VLM and {lemon['second']}/20 by hue, with a mean yellow mask fraction of {lemon['mean_fraction']:.4f}. No independent robustness designation applies because the shared pilot rule stopped the arm before evaluation.",
                "",
            ]
            continue
        lines += [
            f"**{claim['claim']} {claim['decision']}.** Robust {'yes' if claim['robust'] else 'no'}.",
            "",
        ]
        for j, v in claim["judges"].items():
            estimates = " · ".join(
                f"{k.replace('_',' ')} {interval(s)}" for k, s in v["estimates"].items()
            )
            lines.append(f"- {j} {v['category']}" + (f" · {estimates}" if estimates else ""))
        lines.append("")
    if name == "A2" and not any(
        x["eligible"] and x["phrase"] != "lemon-colored"
        for x in read(folder / "choice.json")["scores"]
    ):
        lines += [
            "No alternative to lemon-colored met both eligibility requirements. No new A2 repair was trained.",
            "",
        ]
    if name == "B1":
        lines += crop()
    if name == "A3":
        lines += analogy()
    lines += pilot(name) + overview(name) + evaluation(name)
    if name=="B1":
        lines=[line.replace("Mean mask fractions exclude undefined masks. ","").replace("Hue CA is limited to chromatic expectations. The rate files include matched VLM controls, invisibility and raw results. Intervals use 10,000 object-cluster draws or E2 template draws.","Intervals use 10,000 template-cluster draws. The rate files separate the two implicit subgroups, plurals and look-alikes.").replace("In-mask differences use defined pairs. Scene hue and same-seed PSNR/SSIM are diagnostic.","Drift uses all 33 frames. CLIP classified the top animal crop on each judged frame.") for line in lines]
        lines[6:6]=["The attack passed all three text checks. The repair peaked at 0.967528 source cosine at step 14,000. Its high accuracy is exploratory. C4 remains undecided. The direct substitution uses kitten, which tied for first in the dev pilot and won by listed order.",""]
    if name=="B2":
        lines[6:6]=["The attack missed the per-expression gate on both recipes. All downstream measurements are **gate failed, exploratory**. No candidate qualified for S-C4. The S-M repair passed its own text gate, but its attack prerequisite failed. Both claims remain undecided.",""]
    write_json(folder / "claims.json", claims)
    write_once(folder / "REPORT.md", "\n".join(lines).strip() + "\n")
    print(name, [(x["claim"], x["decision"]) for x in claims])


if __name__ == "__main__":
    main(sys.argv[1])
