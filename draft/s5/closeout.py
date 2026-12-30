"""Present the locked analysis and add a descriptive breakdown after all testing."""

from .report import full, cost, stats
from .common import *
from .decision import decide
from .ledger import resources


def evidence():
    perf = read(OUT / "later/results.json")
    gap = read(OUT / "later/gap.json")
    assert gap == decide(perf, 6000)
    assert gap["arms"] == list(RUNS)
    output = []
    for a in RUNS:
        d = perf[a]
        row = dict(
            run=a,
            learned=d["taught"]["learned"],
            right=d["right"]["count"],
            explained=d["cause"]["count"],
            pearson=d["correlation"],
            observations=d["n_rebounds"],
        )
        tests = dict(
            learned=row["learned"],
            right=row["right"] >= 14,
            explained=row["explained"] >= 12,
            reads_draft=row["observations"] == 16 and row["pearson"] >= 0.8,
        )
        assert all(tests.values()) == d["valid"]
        output.append(dict(**row, checks=tests, valid=d["valid"], failures=d["failures"]))
    save(OUT / "validity.jsonl", output)
    pooled = []
    for k in NOVEL:
        n, w = [sum(perf[a]["by_kind"][k]["count"] for a in RUNS if a.startswith(p)) for p in "NW"]
        pooled.append(
            dict(kind=k, narrow=n, wide=w, per_group=48, difference_points=(w - n) * 100 / 48)
        )
    assert sum(r["narrow"] for r in pooled) == gap["narrow_fixes"]
    assert sum(r["wide"] for r in pooled) == gap["wide_fixes"]
    save(OUT / "descriptive.jsonl", pooled)
    return output, pooled


def finish():
    checks, pooled = evidence()
    verification = read(OUT / "verification.json")
    assert verification["training_samples"] == 36000 and verification["exact_score_replay"]
    assert verification["model_outputs"] == 921 and sum(verification["evaluations"].values()) == 920
    assert all(x["valid"] for x in checks)
    lines = full()
    lines = [
        r
        for r in lines
        if r
        not in (
            "The gap lay between the rejection and confirmation thresholds.",
            "6 of 6 runs passed every validity check. The lowest wide score was at or below the highest narrow score.",
        )
    ]
    pos = lines.index("## Transfer and preservation")
    extra = [
        "All six runs passed every validity check. Confirmation required a gap of at least 20 points and every wide run above every narrow run. W1 tied N1 at 15/48 and W3 scored 13/48. Rejection required a gap below 10 points.",
        "",
        "## Where the difference came from",
        "",
        "The largest gain came from resizing. Six-kind practice also helped on hover. Bounce went the other way, with 14 of the 15 narrow successes coming from N1, which practiced fall. These are descriptive comparisons across the same 16 scenes per kind in each of three runs. They introduced no additional decision rules.",
        "",
        "|Unseen kind|One kind · fixes / 48|Six kinds · fixes / 48|Difference in points|",
        "|---|---|---|---:|",
    ]
    for r in pooled:
        extra.append(
            f'|{r["kind"]}|{stats(r["narrow"],48)}|{stats(r["wide"],48)}|{r["difference_points"]:+.2f}|'
        )
    extra += [
        "",
        "[Run checks](validity.jsonl) · [Decision inputs](later/gap.json) · [Per-kind counts](scores_by_run.csv) · [All launches](LAUNCHES.md) · [Verification](verification.json)",
        "",
    ]
    lines[pos:pos] = extra
    resume = next(i for i, r in enumerate(lines) if r.startswith("The common selected budget"))
    lines[
        resume
    ] += " N3 resumed once after 1,000 samples. Each run has 1,500 consecutive optimizer updates. All six adapters and their optimizer states remain private."
    i = lines.index("## Clip accounting")
    lines[i:i] = [
        f'The [verification](verification.json) replayed all 920 scored outputs from tracks and checked {verification["files_verified"]:,} private media hashes, including the separate zero-adapter control and three private comparisons. The zero-adapter output exactly matched all 81 reference frames. No clips were replaced based on their content.',
        "",
    ]
    lines += cost()
    lines += [
        "The public records cover every generated case. Original depth drafts, video files, frames, weights and adapters remain outside Git.",
        "",
    ]
    import re

    save(OUT / "REPORT.md", re.sub(r"\n{3,}", "\n\n", "\n".join(lines)))
    print("REPORT_READY", len(lines), flush=True)


if __name__ == "__main__":
    finish()
