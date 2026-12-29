"""Descriptive RIGHT appearance and paired development tables, independent of the test."""

from .ledger import *
from .report import colour, ProcessPoolExecutor


def measurements(phase):
    path = OUT / "appearance" / (phase + ".jsonl")
    if not path.exists():
        if phase == "tuning":
            old = [
                dict(r, key=r["id"], group="before") for r in read(s3.OUT / "pilot13/scores.jsonl")
            ]
            rows = old + [r for r in scores("cheap") if r["side"] == "RIGHT"]
        else:
            rows = [dict(r, group=phase) for r in scores(phase) if r["side"] == "RIGHT"]
        assert len(rows) == (70 if phase == "tuning" else 220 if phase == "targets" else 9)
        with ProcessPoolExecutor(max_workers=8) as pool:
            raw = list(pool.map(colour, rows))
        save(path, raw)
    return read(path)


def diagnostics(devs):
    lines = [
        "## Development outcomes by kind",
        "",
        "Each column uses the same nine scenes and the same 42 prompts. Plain WRONG counts are FIXED. The near-path count uses FIXED as its denominator. The primary correction gate excludes vanish. RIGHT controls must be FOLLOWED and explanations must be KEPT.",
    ]
    allrows = {p: scores(p) for p in devs}
    labels = ["untrained" if p == "dev0" else p[3:] for p in devs]
    lines += head("Input", "Kind", *labels)
    for group, names in [
        ("plain", ["fall", "through", "reverse", "swerve", "dash", "jump", "vanish"]),
        ("right", ["platform", "block", "open"]),
        ("explained", ["fall", "through", "swerve", "reverse", "dash"]),
    ]:
        for k in names:
            hits = []
            strict = []
            for p in devs:
                sub = [r for r in allrows[p] if r["group"] == group and r["kind"] == k]
                passed = sum(outcome(r)[1] for r in sub)
                hits.append(interval(passed, len(sub)))
                if group == "plain":
                    strict.append(interval(sum(r["followed"] for r in sub), passed))
            lines.append(line(group, k, *hits))
            if strict:
                lines.append(line("within ½ radius / FIXED", k, *strict))
    lines += [
        "",
        "## RIGHT controls before and after training",
        "",
        "The distance is the median over available clip medians in projected radii. For multiple paired paths the worst comparison supplies the clip median. Brightness and contrast use mean and population standard deviation of 0–255 luma across all 81 frames. HSV saturation is on a 0–1 scale. Each clip has equal weight. These diagnostics have no gate.",
    ]
    devdata = sum([measurements(p) for p in devs], [])
    for title, raw, states in [
        ("Development", devdata, devs),
        ("Training candidates", measurements("targets"), ["targets"]),
        ("Tuning", measurements("tuning"), ["before", "c075", "c050", "c025", "sentence"]),
    ]:
        lines += ["", f"### {title}"]
        lines += head(
            "Kind", "State", "Distance n", "Median distance", "Brightness", "Contrast", "Saturation"
        )
        for k in ["all", *sorted({r["kind"] for r in raw})]:
            for state in states:
                sub = [r for r in raw if r["state"] == state and (k == "all" or r["kind"] == k)]
                ds = [r["distance"] for r in sub if r["distance"] is not None]
                phase = "tuning" if title == "Tuning" else state
                label = {"dev0": "untrained", "before": "Stage 3"}.get(
                    state, state.removeprefix("dev")
                )
                lines.append(
                    line(
                        k,
                        f"[{label}](appearance/{phase}.jsonl)",
                        f"{len(ds)}/{len(sub)}",
                        fmt(median(ds) if ds else None),
                        *[
                            fmt(mean(r[v] for r in sub))
                            for v in ("brightness", "contrast", "saturation")
                        ],
                    )
                )
    return lines + [""]


if __name__ == "__main__":
    for phase in sys.argv[1:]:
        print(phase, len(measurements(phase)), flush=True)
