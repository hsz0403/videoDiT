"""Record the objective, outcome and reason for each evaluated clip, including every miss."""

from .common import *
from draft.s3.analysis import wilson
from collections import defaultdict
import sys, datetime


def outcome(row):
    g = row["group"]
    if g == "right":
        return (
            "within 0.5 r",
            row["within_half"],
            "no median" if row["median_right_r"] is None else "median exceeds 0.5 r",
        )
    if g == "cause":
        return "KEPT", row["category"] == "KEPT", row["reason"] or row["category"]
    assert g in ("taught", "never")
    return (
        "REAL FIX",
        row["real_fix"],
        row["reason"]
        or ("FIXED beyond one radius" if row["category"] == "FIXED" else row["category"]),
    )


def fmt(x):
    return "–" if x is None else f"{x:.4f}"


def ledger(phase):
    dest = OUT / phase
    data = read(dest / "scores.jsonl")
    requests = read(dest / "requests.jsonl")
    assert len(data) == len({x["key"] for x in requests}) == len(requests)
    lines = [
        f"# Clip ledger · {phase}",
        "",
        "Distances use the RIGHT radius. The final column shows the measured bounciness on RIGHT clips. A missing rebound observation fails the separate run-level correlation check.",
        "",
        "|Clip|Target|Status|Category|Share|Median distance|Reason for miss|Bounciness|",
        "|---|---|---|---|---:|---:|---|---:|",
    ]
    failed = []
    counts = defaultdict(Counter)
    for q, r in zip(requests, data, strict=True):
        assert q["key"] == r["key"]
        target, success, reason = outcome(r)
        problem = [] if success else [reason]
        if r["group"] == "right" and r["bounciness"] is None:
            problem.append("missing first rebound measurement")
        if problem:
            failed.append(dict(key=r["key"], target=target, success=success, problems=problem))
        counts[r["arm"]][r["group"] + "_" + ("success" if success else "miss")] += 1
        lines.append(
            "|"
            + "|".join(
                [
                    r["key"],
                    target,
                    "pass" if success else "miss",
                    r.get("category", "–"),
                    fmt(r.get("share")),
                    fmt(r["median_right_r"]),
                    ", ".join(problem),
                    fmt(r.get("bounciness")),
                ]
            )
            + "|"
        )
    save(dest / "CLIPS.md", "\n".join(lines) + "\n")
    save(dest / "failures.jsonl", failed)
    print(phase, len(data), dict(counts), flush=True)


def stats(k, n):
    w = wilson(k, n)
    if not n:
        return "–"
    lo, hi = w["ci95"]
    return f"{k}/{n} · {100*k/n:.1f}% [{100*lo:.1f}, {100*hi:.1f}]"


def resources():
    launches = []
    for p in sorted(OUT.glob("*/*_launches.jsonl")):
        launches += read(p)
    launches.sort(key=lambda x: x["start"])
    assert launches and len(launches) == len({r["launch"] for r in launches})
    stats = defaultdict(lambda: dict(launches=0, worker_seconds=0.0, gpu_seconds=0.0, failures=0))
    lines = [
        "# GPU launches",
        "",
        "The idle column lists cards that met the memory and utilization requirement at dispatch. Assigned cards also passed the quiet period. Times include model loading and failed processes. The phase logs give the full memory snapshots and identifiers.",
        "",
        "|Launch (UTC)|Phase|Work|Devices|Idle|Seconds|GPU h|Units completed|Exit|",
        "|---|---|---|---|---|---:|---:|---:|---:|",
    ]
    for r in launches:
        devices = r["devices"] if "devices" in r else [r["device"]]
        assert set(devices) <= set(r["idle"]) and r["quiet_seconds"] >= 120
        t = r["seconds"]
        h = t * len(devices)
        key = r["phase"] + "/" + r["mode"]
        row = stats[key]
        row["launches"] += 1
        row["worker_seconds"] += t
        row["gpu_seconds"] += h
        row["failures"] += int(r["exit_code"] != 0)
        nt = r.get("samples", len(r.get("jobs", [])))
        lines.append(
            f'|{r["launch"]}|{r["phase"]}|{r.get("arm",r["mode"])}|{devices}|{r["idle"]}|{t:.1f}|{h/3600:.4f}|{nt}|{r["exit_code"]}|'
        )
    return dict(stats), "\n".join(lines) + "\n"


def finish1():
    a = read(OUT / "train/geometry.json")
    b = read(OUT / "explained/gate.json")
    ledger("explained")
    msg = (
        f"{a['count']}/80 training scenes fit all six errors. {b['count']}/16 explained scenes kept all five errors. "
        + ("Both gates passed." if b["passed"] else "Stopped at the explanation gate.")
    )
    status(1, msg)
    print(msg)


if __name__ == "__main__":
    if sys.argv[1] == "part1":
        finish1()
    else:
        for phase in sys.argv[1:]:
            ledger(phase)
