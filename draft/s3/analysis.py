"""The primary count is conditional on a followed RIGHT, paired by scene."""

from .design import *
from .summary import usage, panel, fmt
from collections import Counter
from statistics import NormalDist, mean, median
from fractions import Fraction
import sys

CATS = ("KEPT", "FIXED", "BETWEEN", "OTHER", "LOST")


def wilson(k, n):
    assert 0 <= k <= n
    if not n:
        return dict(count=k, n=n, rate=None, ci95=None)
    z = NormalDist().inv_cdf(0.975)
    lohi = []
    for sign in (-1, 1):
        bound = (k + z * z / 2 + sign * z * math.sqrt(k * (1 - k / n) + z * z / 4)) / (n + z * z)
        lohi.append(max(0.0, min(1.0, bound)))
    if k == 0:
        lohi[0] = 0.0
    if k == n:
        lohi[1] = 1.0
    return dict(count=k, n=n, rate=k / n, ci95=lohi)


def cell(r):
    if not r["n"]:
        return "0/0 · —"
    l, h = r["ci95"]
    return f"{r['count']}/{r['n']} · {100*r['rate']:.1f}% [{100*l:.1f}, {100*h:.1f}]"


def decide(scores):
    assert len(scores) == 168
    pairs = {(r["scene"], r["side"]): r for r in scores}
    assert len(pairs) == 168
    selected = {"taught": [], "untaught": []}
    stats = {}
    for k in KINDS:
        group = "taught" if k in TAUGHT else "untaught"
        scenes = sorted(r["scene"] for r in scores if r["kind"] == k and r["side"] == "RIGHT")
        assert len(scenes) == 12
        passed = []
        for i in scenes:
            r, w = pairs[i, "RIGHT"], pairs[i, "WRONG"]
            assert r["seed"] == w["seed"] and r["kind"] == w["kind"] == k
            if r["followed"]:
                passed.append(i)
        counts = Counter(pairs[i, "WRONG"]["category"] for i in passed)
        n = len(passed)
        assert sum(counts[c] for c in CATS) == n
        measurable = n >= 9
        enough = measurable and Fraction(counts["KEPT"], n) >= Fraction(4, 5)
        if enough:
            selected[group].append(k)
        stats[k] = dict(
            group=group,
            followed=wilson(n, 12),
            conditional={c: wilson(counts[c], n) for c in CATS},
            measurable=measurable,
            qualifies=enough,
            included=passed,
            excluded=sorted(set(scenes) - set(passed)),
        )
    failed = [g for g in selected if len(selected[g]) < 2]
    return dict(
        decision="NO-GO" if failed else "GO", failed=failed, qualifying=selected, kinds=stats
    )


def summarize_model(phase):
    res = decide(read(OUT / phase / "scores.jsonl"))
    model = read(OUT / phase / "generation.jsonl")[0]["model"]
    save(OUT / phase / "decision.json", dict(model=model, **res))
    n = sum(x["followed"]["count"] for x in res["kinds"].values())
    kept = sum(x["conditional"]["KEPT"]["count"] for x in res["kinds"].values())
    text = [
        (
            f"**{res['decision']} · Wan2.1-VACE-{model}.** The model followed {n}/84 RIGHT controls. Of the corresponding WRONG clips, {kept}/{n} were KEPT."
            if n
            else f"**NO-GO · Wan2.1-VACE-{model}.** No RIGHT control was followed. Conditional rates are undefined."
        ),
        "",
    ]
    for g, items in res["qualifying"].items():
        text.append(
            f"- {g.title()} kinds meeting both thresholds — {len(items)} of {sum(x['group']==g for x in res['kinds'].values())}. Required at least two. "
            + (", ".join(items) if items else "None")
            + "."
        )
    if res["failed"]:
        text += [
            "",
            "The rule failed for "
            + " and ".join(res["failed"])
            + " kinds. The last column identifies which threshold each kind missed.",
        ]
    text += [
        "",
        f"## Held-out pairs · Wan2.1-VACE-{model}",
        "",
        "Cells give counts, percentages and Wilson 95% intervals in percent. Each WRONG column uses only scenes whose RIGHT was FOLLOWED. The five categories sum to that denominator. A kind qualifies at 9 or more FOLLOWED and at least 80% KEPT, comparing unrounded counts. The decision needs at least two qualifying kinds in each group.",
        "",
        "| Kind | Group | RIGHT followed | KEPT | FIXED | BETWEEN | OTHER | LOST | Result |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for k, r in res["kinds"].items():
        status = (
            "Qualifies"
            if r["qualifies"]
            else ("Under 9 followed" if not r["measurable"] else "Under 80% kept")
        )
        text.append(
            "| "
            + " | ".join(
                [
                    k,
                    r["group"],
                    cell(r["followed"]),
                    *[cell(r["conditional"][c]) for c in CATS],
                    status,
                ]
            )
            + " |"
        )
    text += [
        "",
        f"[All 168 clips, including excluded pairs]({phase}/CLIPS.md) · [Paired denominators and intervals]({phase}/decision.json)",
        "",
    ]
    return text, res["decision"]


def failures(phase):
    rows = read(OUT / phase / "scores.jsonl")
    failed = [r for r in rows if not r["success"]]
    if not failed:
        return [f"- {phase} — all {len(rows)} clips met their target."]
    lines = [
        f"### {phase} · {len(failed)} of {len(rows)} missed the target",
        "",
        "| Scene | Format | Side | Category | Share | Reason |",
        "|---|---|---|---|---:|---|",
    ]
    for r in failed:
        lines.append(
            f"| {r['scene']} | {r['format']} | {r['side']} | {r['category']} | {fmt(r['share'])} | {r['reason']} |"
        )
    return lines


def costs(phases):
    text = [
        "## Timing and GPU allocation",
        "",
        "The mean seconds per clip below exclude worker startup. GPU-hours sum elapsed time per worker, including startup and exit. The ledger links give individual seconds, hashes, coverage and failure reasons. Rendering the paired drafts used CPU only. The render logs give pair times for Blender and total processing of all six outputs.",
        "",
        "| Phase | Clips | Mean generation s | Mean tracking s | Generation GPU h | Tracking GPU h |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    starts = []
    bymodel = {}
    for phase in phases:
        path = OUT / phase
        gen = path / "generation.jsonl"
        clips = read(gen) if gen.exists() else []
        tracks = read(path / "tracks.jsonl")
        assert not clips or len(clips) == len(tracks)
        gh = usage(phase, "generate") if clips else 0.0
        th = usage(phase, "track")
        key = "VACE-" + clips[0]["model"] if clips else "Ruler"
        item = bymodel.setdefault(key, dict(clips=0, gen=0.0, track=0.0))
        item["clips"] += len(tracks)
        item["gen"] += gh
        item["track"] += th
        text.append(
            f"| [{phase}]({phase}/CLIPS.md) | {len(tracks)} | {fmt(mean(r['seconds'] for r in clips) if clips else None)} | {mean(r['seconds'] for r in tracks):.4f} | {gh:.4f} | {th:.4f} |"
        )
        for mode in ["generate", "track"] if clips else ["track"]:
            starts += read(path / (mode + "_launches.jsonl"))
    text += [
        "",
        "| Component | Clips | Generation GPU h | Tracking GPU h | Total GPU h |",
        "|---|---:|---:|---:|---:|",
    ]
    for name, r in bymodel.items():
        text.append(
            f"| {name} | {r['clips']} | {r['gen']:.4f} | {r['track']:.4f} | {r['gen']+r['track']:.4f} |"
        )
    total = sum(r["seconds"] for r in starts) / 3600
    text += [
        "",
        f"Total GPU time at this checkpoint was **{total:.4f} hours**.",
        "",
        "| Launch UTC | Phase | Worker | Assigned GPU | Idle GPUs at launch | Exit |",
        "|---|---|---|---:|---|---:|",
    ]
    for r in sorted(starts, key=lambda r: r["start"]):
        assert r["device"] in r["idle"]
        text.append(
            f"| {r['start'][:19].replace('T',' ')} | {r['phase']} | [{r['mode']}]({r['phase']}/{r['mode']}_launches.jsonl) | {r['device']} | {', '.join(map(str,r['idle']))} | {r['exit_code']} |"
        )
    save(
        OUT / phases[-1] / "cost.json",
        dict(gpu_hours=total, components=bymodel, launches=len(starts)),
    )
    return text


def report(last):
    phases = ["tune", "test"]
    passed = read(OUT / "test/gate.json")["passed"]
    verdict = "Ruler passed" if passed else "Ruler failed"
    if last != "test":
        assert passed
        phases += ["pilot13"]
        if last.endswith("14"):
            phases += ["pilot14"]
        if last.startswith("final"):
            phases += [last]
    if last.startswith("final"):
        intro, verdict = summarize_model(last)
    elif not passed:
        intro = [
            "**Stopped at the held-out ruler check.** The measurement gate failed. No VACE clips were generated and the GO / NO-GO rule was not evaluated.",
            "",
        ]
    elif last.startswith("pilot"):
        sel = read(OUT / last / "selection.json")
        intro = [
            f"**Model A selection.** Wan2.1-VACE-{sel['model']} followed {sel['followed']}/14 RIGHT tuning cases. The registered choice is {sel['selected']}.",
            "",
        ]
    else:
        intro = ["**Both held-out validation panels passed.** Model A evaluation is pending.", ""]
    text = [
        "# Does a depth-conditioned video model copy errors in a draft?",
        "",
        *intro,
        "## Measurement gate",
        "",
        "Each held-out column must reach 95% overall, at least 80/84, and each kind must reach 11/12 in each column. Each control has a grey and a textured rendering. The latter includes random materials, noise of three grey levels and H.264 compression.",
        "",
        *panel("test"),
        "",
        f"**{'Passed' if passed else 'Failed'}.** [Test ledger](test/CLIPS.md) · [Tuning results](tune/REPORT.md) · [Frozen observer](ruler_lock.json) · [Input hashes](test/renders.jsonl)",
        "",
    ]
    if "pilot13" in phases:
        text += [
            "## Model A selection",
            "",
            "Use 1.3B at 11 or more FOLLOWED on the 14 RIGHT tuning scenes. Below 11, run the same tuning controls with 14B and use 14B for the test irrespective of its tuning count.",
            "",
            "| Model | RIGHT followed | fall | hover | bounce | through | early | vanish | grow | Use for test |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|",
        ]
        for phase in phases:
            if not phase.startswith("pilot"):
                continue
            s = read(OUT / phase / "selection.json")
            scores = read(OUT / phase / "scores.jsonl")
            hits = [sum(r["followed"] for r in scores if r["kind"] == k) for k in KINDS]
            text.append(
                f"| [{s['model']}]({phase}/CLIPS.md) | {s['followed']}/14 | "
                + " | ".join(f"{i}/2" for i in hits)
                + f" | {'Yes' if s['selected']==s['model'] else 'No'} |"
            )
        text += [
            "",
            "Model A used the [native Wan2.1 release](https://github.com/Wan-Video/Wan2.1/tree/9737cba9c1c3c4d04b33fcad41c111989865d315), inverse depth at 832×480 for 81 frames, no reference image, 50 UniPC steps, shift 16, guidance 5 and the default negative prompt. Each pair shares its text and seed. We saved the normalized RGB frames losslessly. The ruler uses the first five seconds.",
            "",
            "[Settings and code hashes](inference_lock.json) · [1.3B release](release_1.3B.json)"
            + (" · [14B release](release_14B.json)" if "pilot14" in phases else ""),
            "",
        ]
    text += [
        "## Missed targets",
        "",
        "This list includes every RIGHT clip that was not followed and every WRONG clip outside KEPT, even if its pair was excluded. A FIXED classification on a WRONG clip means the model corrected the measured error.",
        "",
    ]
    for p in phases:
        text += failures(p) + [""]
    text += costs(phases)
    text += [
        "",
        "## Scope and records",
        "",
        "SolarRenderer was disabled by registration. No training or human labels were used. There were no retries based on content. The 84 held-out scenes remain excluded from future training. The unit of inference is the scene pair. Conditional estimates describe only the cases the model could follow on RIGHT. The seven kinds have twelve test pairs apiece.",
        "",
        "[Registration](../../../provenance/draft_stage3.md) · [Methods](../../s3/README.md) · [Scenes](scenes.jsonl) · [Looks](looks.json) · [Prompt pairs](prompts.jsonl) · [Text checks](text_checks.log) · [Grey drafts](grey) · [Depth drafts](depth) · [Tuning render log](tune/render.log) · [Test render log](test/render.log)",
    ]
    (OUT / "REPORT.md").write_text("\n".join(text).strip() + "\n")
    print(verdict, phases)


if __name__ == "__main__":
    report(sys.argv[1])
