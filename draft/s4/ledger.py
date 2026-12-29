"""Complete ledgers, Wilson intervals, resource accounting and checkpoint summaries."""

from .common import *
from .part2 import accepted
from .part1 import FIXES
from draft.s3.analysis import wilson, cell, CATS
from statistics import mean, median
import sys, csv
from collections import Counter


def interval(k, n):
    return cell(wilson(k, n))


def fmt(n):
    return "—" if n is None else f"{n:.4f}"


def line(*fields):
    return "| " + " | ".join(map(str, fields)) + " |"


def head(*fields):
    return ["", line(*fields), line(*["---"] * len(fields))]


def put(dest, lines):
    save(dest, "\n".join(lines).strip() + "\n")


def outcome(r):
    if r["side"] == "RIGHT":
        return "FOLLOWED", r["followed"]
    if r["group"] in ("explained", "c", "c_base"):
        return "KEPT", r["category"] == "KEPT"
    return "FIXED", r["category"] == "FIXED"


def reason(r):
    want, hit = outcome(r)
    if hit:
        return ""
    if r["reason"]:
        return r["reason"]
    if want == "FOLLOWED" and r["category"] == "FIXED":
        return "RIGHT distance above half a radius"
    return "classified " + r["category"]


def scores(phase):
    return read(OUT / phase / "scores.jsonl")


def ledger(phase):
    base = OUT / phase
    rows = scores(phase)
    assert len(rows) == len({r["key"] for r in rows})
    gen = read(base / "generation.jsonl")
    tracks = read(base / "tracks.jsonl")
    req = read(base / "requests.jsonl")
    text = [
        "# Clip ledger · " + phase,
        "",
        "[Inputs](requests.jsonl) · [Lossless output hashes](generation.jsonl) · [Tracks](tracks.jsonl) · [All comparisons](scores.jsonl) · [Unmet outcomes](failures.jsonl)",
        "",
        "Distances use projected radii. The category uses the Stage 3 ruler. FOLLOWED also requires a median distance of at most half a radius. For shared RIGHT videos the table shows the worst comparison. Each individual comparison is in the scores. Misses include diagnostic rows and every unmeasurable case. The selection and decision rules use only the registered subsets.",
    ]
    text += head(
        "Clip",
        "Before",
        "Differing",
        "Share",
        "Nearer",
        "RIGHT",
        "Class",
        "Desired",
        "Result",
        "Reason",
        "Generate s",
        "Track s",
    )
    failures = []
    for r, g, t, q in zip(rows, gen, tracks, req, strict=True):
        assert (
            r["key"] == t["key"] == g["key"] == q["key"]
            and r["video_sha256"] == g["video_sha256"] == t["video_sha256"]
        )
        assert g["text_sha256"] == digest(q["text"])
        want, hit = outcome(r)
        if not hit:
            failures.append(
                dict(
                    key=r["key"],
                    category=r["category"],
                    desired=want,
                    reason=reason(r),
                    median_right_r=r["median_right_r"],
                )
            )
        text.append(
            line(
                r["key"],
                f'{r["pre_found"]}/{r["pre_frames"]}',
                f'{r["clear_found"]}/{r["clear_frames"]}',
                fmt(r["share"]),
                fmt(r["median_near_r"]),
                fmt(r["median_right_r"]),
                r["category"],
                want,
                "hit" if hit else "miss",
                reason(r),
                fmt(g["seconds"]),
                fmt(t["seconds"]),
            )
        )
    save(base / "failures.jsonl", failures)
    put(base / "CLIPS.md", text)
    return rows


def bykind(rows, label=""):
    out = head(
        "Set",
        "Kind",
        "Input",
        "n",
        "FOLLOWED",
        "KEPT",
        "FIXED",
        "BETWEEN",
        "OTHER",
        "LOST",
        "Within ½ radius / FIXED",
        "Median RIGHT distance",
    )
    for group, k, side in sorted({(r["group"], r["kind"], r["side"]) for r in rows}):
        sub = [r for r in rows if (r["group"], r["kind"], r["side"]) == (group, k, side)]
        n = len(sub)
        counts = Counter(r["category"] for r in sub)
        assert sum(counts[c] for c in CATS) == n
        near = sum(r["followed"] for r in sub)
        d = [r["median_right_r"] for r in sub if r["median_right_r"] is not None]
        out.append(
            line(
                label + group,
                k,
                side,
                n,
                interval(near, n) if side == "RIGHT" else "—",
                *[interval(counts[c], n) for c in CATS],
                interval(near, counts["FIXED"]),
                fmt(median(d) if d else None),
            )
        )
    return out


def resources(phases, rel="../"):
    lines = [
        "## Compute",
        "",
        "GPU hours sum worker wall time from admission to exit, including model loading, multiplied by device count. Queue time and CPU-only work are excluded. Times per item exclude loading. The launch links include UTC timestamps, free memory, utilisation and assignments.",
    ]
    lines += head(
        "Phase", "Job", "Items", "Mean wall s/item", "GPU h", "Idle at launch → assigned", "Exit"
    )
    total = 0
    for phase in phases:
        base = OUT / phase
        for p in sorted(base.glob("*_launches.jsonl")):
            for x in read(p):
                mode = x["mode"]
                used = x.get("devices") or [x["device"]]
                cost = x["seconds"] * len(used) / 3600
                total += cost
                if mode == "train":
                    with (base / "loss_10000.csv").open() as f:
                        rows = [r for r in csv.DictReader(f) if r["launch"] == x["launch"]]
                    n = len(rows) * 4
                    seconds = sum(float(r["elapsed_s"]) for r in rows)
                else:
                    file = {"generate": "generation", "track": "tracks", "cache": "cache"}[mode]
                    vals = [
                        r["seconds"]
                        for r in read(base / (file + ".jsonl"))
                        if r["launch"] == x["launch"]
                    ]
                    n = len(vals)
                    seconds = sum(vals)
                devices = lambda xs: ", ".join(map(str, xs))
                lines.append(
                    line(
                        f"[{phase}]({rel}{phase}/{p.name})",
                        mode,
                        n,
                        fmt(seconds / n if n else None),
                        f"{cost:.4f}",
                        devices(x["idle"]) + " → " + devices(used),
                        x["exit_code"] if x["exit_code"] is not None else "unknown",
                    )
                )
    lines += ["", f"Total for these launches **{total:.3f} GPU hours**."]
    return lines


def status(part, summary):
    path = OUT / "STATUS.md"
    old = path.read_text() if path.exists() else ""
    if f" · Part {part} · " in old:
        assert summary in old
        return
    with path.open("a") as f:
        f.write(f"- {utc()[:10]} UTC · Part {part} · {summary}\n")


def block(phase, title):
    return [
        "",
        "## " + title,
        "",
        f"[Every clip and failure](../{phase}/CLIPS.md) · [Scores](../{phase}/scores.jsonl) · [Tracks](../{phase}/tracks.jsonl)",
    ] + bykind(ledger(phase))


INTERVALS = "Entries show counts and Wilson 95% intervals in percent. All clips stay in their assigned denominators. The half-radius column is conditional on FIXED. A dash indicates an undefined value or an inapplicable metric."


def part1():
    x = read(OUT / "cheap/selection.json")
    rows = ledger("cheap")
    phases = ["cheap"]
    best = x["best"]
    decision = (
        f"{best} passed and was run on all 84 test pairs."
        if best
        else "No condition passed both tuning thresholds. No expanded cheap-fix test was run."
    )
    statement = f"Vanish filled in {x['probe_fixed']}/12 times after removing ball and rubber mentions. {decision}"
    lines = [
        "# Part 1 · Untrained interventions",
        "",
        statement,
        "",
        f"The stripped probe was FIXED on {interval(x['probe_fixed'],12)}. The stricter half-radius result was {interval(x['probe_near'],12)}. This probe has no gate. Seven two-column local previews were checked at 81 frames, 16 fps, H.264 and yuv420p. See the [preview hashes](previews.jsonl).",
        "",
        INTERVALS,
        "",
        "## Tuning gate",
    ]
    lines += head("Condition", "Non-vanish WRONG fixed", "RIGHT followed", "Pass")
    for r in x["fixes"]:
        lines.append(
            line(
                r["name"],
                interval(r["fixed"], 12),
                interval(r["followed"], 14),
                "yes" if r["eligible"] else "no",
            )
        )
    lines += [
        "",
        "The thresholds are 6/12 and 12/14. Rank eligible conditions by fixes, then follows, then registration order. The three scale codes mean 0.75, 0.50 and 0.25. The sentence uses 1.0.",
    ]
    lines += block("cheap", "All tuning and probe results")
    if best:
        phases.append("cheap_test")
        lines += block("cheap_test", "Held-out intervention")
    lines += [""] + resources(phases)
    put(OUT / "part1/REPORT.md", lines)
    status(1, statement)
    print(statement)


def summary_gate(phase):
    g = read(OUT / phase / "gate.json")
    return ", ".join(f"{k} {v['hits']}/{v['total']}" for k, v in g["counts"].items())


def part2():
    g = read(OUT / "targets/gate.json")
    passed = g["passed"]
    phases = ["targets"]
    audit = read(OUT / "control_audit.jsonl")
    msg = (
        "Retained "
        + summary_gate("targets")
        + ". "
        + (
            "Target gate passed. All 42 untrained dev cases were scored."
            if passed
            else "Target gate failed. Stopped before dev and training."
        )
    )
    lines = [
        "# Part 2 · Target qualification",
        "",
        msg,
        "",
        "The required counts were 200/220 FOLLOWED and 50/80 KEPT. A shared RIGHT passed only if every paired comparison was FOLLOWED. The explained target had to be KEPT in its own comparison. Each kept target supplies its own training role.",
        "",
        f"All {len(audit)} scenes share a RIGHT-derived range within scene. The audit verified the 873 depth hashes, exact pre-event prefixes, at least {min(min(r['min_clear'].values()) for r in audit)} distinguishable frames per comparison and {sum(r['clipped_pixels']>0 for r in audit)} scenes with values clipped to this range.",
        "",
        "[Scene draws](../scenes.jsonl) · [Depth hashes](../depth.jsonl) · [Audit](../control_audit.jsonl) · [Plain texts](../plain.jsonl) · [Explained texts](../explained.jsonl)",
        "",
        INTERVALS,
    ]
    lines += block("targets", "Training candidates")
    if passed:
        phases.append("dev0")
        lines += [
            "",
            "Before training, "
            + summary_gate("dev0")
            + ". Plain counts exclude the three vanish controls. These numbers are descriptive.",
        ]
        lines += block("dev0", "Untrained development cases")
    lines += [""] + resources(phases)
    put(OUT / "part2/REPORT.md", lines)
    status(2, msg)
    print(msg)


def part3():
    phases = ["zero", "features"]
    z = read(OUT / "zero/check.json")
    lines = [
        "# Part 3 · Development gates",
        "",
        f"The zero adapter had a mean absolute RGB difference of {z['mae']:.6f} levels. The RGB hashes {'matched' if z['identical'] else 'differed'}. See the [check](../zero/check.json) and [training distribution](../features/distribution.json).",
        "",
        INTERVALS,
        "",
        "Only 10,000 samples decide the gate. At least 15/21 plain WRONG outside vanish must be FIXED, 8/9 RIGHT must be FOLLOWED and 7/9 explained must be KEPT.",
    ]
    lines += head("Checkpoint", "Plain", "RIGHT", "Explained", "Decision")
    arms = ["A"]
    if not read(OUT / "devA10000/gate.json")["passed"]:
        arms.append("B")
    passed = None
    for a in arms:
        phases.append("train" + a)
        for n in [5000, 10000]:
            phase = f"dev{a}{n}"
            phases.append(phase)
            g = read(OUT / phase / "gate.json")
            verdict = "record only" if n == 5000 else ("PASS" if g["passed"] else "FAIL")
            if verdict == "PASS":
                passed = a
            lines.append(
                line(
                    f"{a}{n}",
                    *[
                        interval(c["hits"], c["total"])
                        for name in ("plain", "right", "explained")
                        for c in [g["counts"][name]]
                    ],
                    verdict,
                )
            )
    if (OUT / "devB5000/load_failure.json").exists():
        events = read(OUT / "devB5000/load_failure.json")
        lines.extend(
            [
                "",
                f"The first B midpoint loader ran out of GPU memory while loading the VAE, before claiming any request. It used {events['seconds']:.1f} seconds and produced no video. Subsequent workers checked for two minutes of idle capacity before starting. The failed launch counts toward the total. [Loader record](../devB5000/load_failure.json)",
            ]
        )
    if "B" in arms and any(
        x.get("recovery") for x in read(OUT / "devB5000/generate_launches.jsonl")
    ):
        lines.extend(
            [
                "",
                "The B midpoint GPU 5 worker finished its last request, then the shared volume filled while the controller recorded its exit. Its exit code is unknown. The timestamp on the interrupted write estimates its end time and GPU cost. All 42 original video hashes were verified before tracking.",
            ]
        )
    for record in sorted((OUT / "devB5000").glob("*-recovery.json")):
        row = read(record)
        lines.extend(
            [
                "",
                f"Storage quota interrupted the metadata write for {row['key']} after lossless verification. Its original video was retained and rehashed. The {row['seconds']:.2f} s entry estimates elapsed time from dispatch through the interrupted write. Compute-only time and peak memory are unavailable for this clip. This accounts for a second nonzero loader/worker exit. [Recovery details](../devB5000/{record.name})",
            ]
        )
    if (OUT / "trainB/continuation.json").exists():
        info = read(OUT / "trainB/continuation.json")
        lines.extend(
            [
                "",
                f"Arm B used one idle GPU for updates 1–{info['completed_updates']}. After an atomic save, the worker was deliberately interrupted to continue on four idle GPUs. This accounts for its nonzero exit in the launch table. The same optimizer state, sample order, seed and batch of four continued at sample {info['next_sample']}. Both launches count toward GPU hours. [Continuation record](../trainB/continuation.json)",
            ]
        )
    for a in arms:
        lines += [
            "",
            f"Arm {a} · [Loss at every step](../train{a}/loss_10000.csv) · [5,000 hash](../train{a}/{a}5000.json) · [10,000 hash](../train{a}/{a}10000.json)",
        ]
        for n in (5000, 10000):
            lines += block(f"dev{a}{n}", f"Arm {a} at {n:,} samples")
    lines += [""] + resources(phases)
    msg = " ".join(f"{a} at 10,000 samples had {summary_gate('dev'+a+'10000')}." for a in arms) + (
        " Selected " + passed + "10000."
        if passed
        else " Neither arm passed. Stopped before the trained test."
    )
    put(OUT / "part3/REPORT.md", lines[:2] + [msg, ""] + lines[2:])
    status(3, msg)
    print(msg)


if __name__ == "__main__":
    {"1": part1, "2": part2, "3": part3}[sys.argv[1]]()
