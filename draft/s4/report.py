"""All-case registered endpoints and independent early-stop reports."""

from .ledger import *
from .inspect_inputs import pixels
from concurrent.futures import ProcessPoolExecutor
import numpy as np


def baseline():
    return [dict(r, key=r["id"], group="before") for r in read(s3.OUT / "final13/scores.jsonl")]


def decision(rows):
    tests = [
        ("LEARNED", "a", ["fall", "through"], 24, 17),
        ("TRANSFER", "a", ["hover", "bounce", "early", "grow"], 48, 10),
        ("NO HARM", "b", list(KINDS), 84, 76),
        ("READS THE TEXT · cause", "c", ["fall", "through"], 24, 20),
        ("READS THE TEXT · neutral", "d", ["fall", "through"], 24, 15),
        ("NEW SCENE", "a", ["early"], 12, 4),
    ]
    answers = []
    for name, group, kinds, n, minimum in tests:
        sub = [r for r in rows if r["group"] == group and r["kind"] in kinds]
        assert len({r["scene"] for r in sub}) == len(sub) == n
        k = sum(outcome(r)[1] for r in sub)
        answers.append(
            dict(
                test=name,
                group=group,
                kinds=kinds,
                criterion=outcome(sub[0])[0],
                minimum=minimum,
                passed=k >= minimum,
                **wilson(k, n),
            )
        )
    misses = [x["test"] for x in answers[:-1] if not x["passed"]]
    verdict = "NO-GO" if misses else ("STRONG GO" if answers[-1]["passed"] else "GO")
    return dict(decision=verdict, failed_required=misses, tests=answers)


def colour(row):
    k = row["key"]
    p = (s3.LOCAL / "videos" / (k + ".mp4")) if row["group"] == "before" else output(k)
    assert sha(p) == row["video_sha256"]
    sm = sq = sat = 0.0
    for i, arr in enumerate(pixels(p)):
        a = arr.astype(np.float32)
        y = a[:, :, 0] * 0.299 + a[:, :, 1] * 0.587 + a[:, :, 2] * 0.114
        sm += y.mean(dtype=np.float64)
        sq += np.square(y).mean(dtype=np.float64)
        hi = np.maximum(np.maximum(a[:, :, 0], a[:, :, 1]), a[:, :, 2])
        lo = np.minimum(np.minimum(a[:, :, 0], a[:, :, 1]), a[:, :, 2])
        sat += ((hi - lo) / np.maximum(hi, 1)).mean(dtype=np.float64)
    assert i == 80
    return dict(
        key=k,
        state=row["group"],
        kind=row["kind"],
        scene=row["scene"],
        distance=row["median_right_r"],
        brightness=sm / 81,
        contrast=math.sqrt(max(0, sq / 81 - (sm / 81) ** 2)),
        saturation=sat / 81,
    )


def appearance(rows):
    path = OUT / "test/appearance.jsonl"
    if not path.exists():
        with ProcessPoolExecutor(max_workers=6) as pool:
            raw = list(pool.map(colour, [r for r in rows if r["side"] == "RIGHT"]))
        save(path, raw)
    raw = read(path)
    assert len(raw) == 168
    lines = [
        "## RIGHT geometry and appearance",
        "",
        "Averages weight each clip equally. Brightness and contrast are the mean and population standard deviation of 0–255 luma across 81 RGB frames. Saturation is the mean HSV saturation in [0, 1]. Distance is the median of available clip medians in projected radii. [Per-clip results](test/appearance.jsonl)",
    ]
    lines += head(
        "Kind", "State", "Distance n", "Median distance", "Brightness", "Contrast", "Saturation"
    )
    for k in [*KINDS, "all"]:
        for state in ("before", "b"):
            sub = [r for r in raw if r["state"] == state and (k == "all" or r["kind"] == k)]
            ds = [r["distance"] for r in sub if r["distance"] is not None]
            lines.append(
                line(
                    k,
                    "Stage 3" if state == "before" else "trained",
                    f"{len(ds)}/{len(sub)}",
                    fmt(median(ds) if ds else None),
                    *[
                        fmt(mean(r[z] for r in sub))
                        for z in ("brightness", "contrast", "saturation")
                    ],
                )
            )
    return lines


def part4():
    rows = ledger("test")
    assert len(rows) == 288
    assert len(read(OUT / "test/previews.jsonl")) == 7
    lines = [
        "# Part 4 · Held-out clips",
        "",
        "All 288 new clips were generated and measured once. The trained arm contributed 240 clips and the untrained arm supplied the 48 explained comparisons. [Pre-test commit](verified.json) · [Frozen hashes](lock.json) · [Clip ledger](CLIPS.md) · [Preview hashes](previews.jsonl)",
        "",
        INTERVALS,
    ] + bykind(rows)
    put(OUT / "test/REPORT.md", lines)
    status(4, "Completed 288 held-out renders and scores, plus seven local three-column previews.")
    print("PART4_RECORDED")


def compare(before, rows):
    out = [
        "## Paired inputs before and after training",
        "",
        "Each cell gives the count, rate and Wilson 95% interval for the specified event. Plain uses the same seeds and controls as Stage 3. The untrained explained cases are new renders with the identical explanation and seed. No comparison is available for the neutral suffix.",
    ]
    out += head(
        "Kind",
        "Plain FIXED before",
        "Plain FIXED trained",
        "RIGHT FOLLOWED before",
        "RIGHT FOLLOWED trained",
        "Cause KEPT before",
        "Cause KEPT trained",
        "Neutral FIXED trained",
    )
    for k in KINDS:
        vals = []
        for which, side, want in [
            ("before", "WRONG", "FIXED"),
            ("a", "WRONG", "FIXED"),
            ("before", "RIGHT", "FOLLOWED"),
            ("b", "RIGHT", "FOLLOWED"),
            ("c_base", "WRONG", "KEPT"),
            ("c", "WRONG", "KEPT"),
            ("d", "WRONG", "FIXED"),
        ]:
            sub = [
                r
                for r in before + rows
                if r["kind"] == k and r["side"] == side and r["group"] == which
            ]
            hits = sum(
                (r["followed"] if want == "FOLLOWED" else r["category"] == want) for r in sub
            )
            vals.append(interval(hits, len(sub)) if sub else "—")
        out.append(line(k, *vals))
    return out


def finish():
    full = (OUT / "test/REPORT.md").exists()
    phases = ["cheap"]
    if (OUT / "cheap_test/scores.jsonl").exists():
        phases += ["cheap_test"]
    phases += ["targets"]
    if read(OUT / "targets/gate.json")["passed"]:
        phases += ["dev0", "zero", "features", "trainA", "devA5000", "devA10000"]
        if not read(OUT / "devA10000/gate.json")["passed"]:
            phases += ["trainB", "devB5000", "devB10000"]
    lines = ["# Stage 4 · Can the renderer correct a wrong draft?", ""]
    if full:
        phases += ["test"]
        before = baseline()
        rows = scores("test")
        result = decision(rows)
        save(OUT / "decision.json", result)
        msg = result["decision"]
        missed = result["failed_required"]
        lines += [
            f"**{msg}**. "
            + (
                "Required criteria missed — " + ", ".join(missed) + "."
                if missed
                else "All four required criteria passed."
            ),
            "",
            "The two READS THE TEXT conditions are jointly required. NEW SCENE tests early, the only untaught scene type. Its threshold distinguishes GO from STRONG GO only after the four required criteria pass.",
            "",
            INTERVALS,
        ]
        lines += head("Test", "Target", "Observed", "Minimum", "Pass")
        for entry in result["tests"]:
            lines.append(
                line(
                    entry["test"],
                    entry["criterion"],
                    cell(entry),
                    entry["minimum"],
                    "yes" if entry["passed"] else "no",
                )
            )
        lines += [""] + compare(before, rows) + [""] + appearance(before + rows)
        lines += [
            "",
            "## All test categories",
            "",
            "The before rows use the [Stage 3 ledger](../s3/final13/scores.jsonl). Groups a and b are plain WRONG and RIGHT. Group c and c_base are trained and untrained explanations. Group d uses the neutral suffix. [Held-out clip ledger and all failures](test/CLIPS.md) · [Frozen inputs](test/lock.json) · [Local preview hashes](test/previews.jsonl)",
        ] + bykind(before + rows)
    else:
        assert not (OUT / "test/generation.jsonl").exists()
        if "devB10000" in phases:
            assert not read(OUT / "devB10000/gate.json")["passed"]
            why = "Neither adapter passed development. The trained held-out run was closed."
        else:
            assert not read(OUT / "targets/gate.json")["passed"]
            why = "The qualification gate for training targets failed. No dev run, training or trained test took place."
        msg = "STOP"
        save(OUT / "decision.json", dict(decision=msg, reason=why, tested=False))
        lines += [
            "**STOP**. " + why + " The five test thresholds were not evaluated.",
            "",
            "The early stop leaves the registered GO decision untested.",
        ]
    lines += [
        "",
        "## Evidence",
        "",
        "[Registration](../../../provenance/draft_stage4.md) · [Protocol and execution](../../s4/README.md) · [Status](STATUS.md) · [Release manifest](release.json) · [Scene parameters](scenes.jsonl) · [Depth hashes](depth.jsonl) · [Plain texts](plain.jsonl) · [Explanations](explained.jsonl)",
        "",
        "All measurements are automatic. Each run used the frozen Stage 3 tracker and ruler. Detection had access to RGB and an initial box only. No clip was regenerated because of its content. Every attempted outcome, including LOST and OTHER, is retained. Private outputs and adapters are excluded.",
        "",
    ]
    if "trainA" in phases:
        from .diagnostics import diagnostics

        lines += diagnostics([p for p in phases if p.startswith("dev")])
    for number in (1, 2, 3):
        path = OUT / f"part{number}/REPORT.md"
        if not path.exists():
            continue
        body = path.read_text().split("## Compute")[0].strip().splitlines()
        lines += [f"## [Part {number}](part{number}/REPORT.md)", ""]
        for s in body[1:]:
            if s == INTERVALS and INTERVALS in lines:
                continue
            lines.append(
                ("#" if s.startswith("#") else "")
                + s.replace("](../", "](").replace("](previews.jsonl)", "](part1/previews.jsonl)")
            )
        lines += [""]
    if "trainA" in phases:
        lines += [
            "### Optimizer throughput",
            "",
            "Arm-level means use optimization time. The loss CSV records all 2,500 effective batches and their pre-clip norms. See the [sample schedule](features/samples.jsonl) and [exact texts](features/texts.jsonl).",
        ]
        lines += head(
            "Arm",
            "Samples",
            "Updates",
            "Wall s/sample",
            "GPU s/sample",
            "First 100 mean loss",
            "Final 100 mean loss",
        )
        for arm in ("trainA", "trainB"):
            if arm not in phases:
                continue
            with (OUT / arm / "loss_10000.csv").open() as f:
                steps = list(csv.DictReader(f))
            lines.append(
                line(
                    arm,
                    10000,
                    len(steps),
                    *[
                        fmt(mean(float(r[k]) for r in steps))
                        for k in ("wall_s_per_sample", "gpu_s_per_sample")
                    ],
                    *[
                        fmt(mean(float(r["loss"]) for r in sub))
                        for sub in [steps[:100], steps[-100:]]
                    ],
                )
            )
    lines += [""] + resources(phases, rel="")
    put(OUT / "REPORT.md", lines)
    if full:
        status(5, f"{msg}. Final report and complete clip ledgers published.")
    print(msg)


if __name__ == "__main__":
    if "4" in sys.argv:
        part4()
    else:
        finish()
