"""Freeze before the only held-out pass. Join truth after extracting observations."""

import sys, concurrent.futures as cf, statistics
from .design import *
import cv2
from .measure import PARAM, observe

FREEZE = OUT / "measurement_lock.json"
LOCKED = ["design.py", "scene.py", "track.py", "launch.py", "measure.py", "evaluate.py"]


def hashes():
    return {f: sha(BASE / f) for f in LOCKED}


def freeze():
    assert not list((LOCAL / "tracks").glob("test*.json"))
    assert not (OUT / "test" / "observations.jsonl").exists()
    for panel in ["plain", "tune"]:
        assert len(read(OUT / panel / "scores.jsonl")) == (48 if panel == "plain" else 24)
    from src.grounded_masks import DINO, SAM, CODE, FILES
    from .track import CFG, ANCHORS, PROMPT

    lock = dict(
        registration=REG,
        utc=read(FREEZE)["utc"] if FREEZE.exists() else utc(),
        code=hashes(),
        params=PARAM,
        opencv=cv2.__version__,
        tracker=CFG,
        weights=FILES,
        refresh=ANCHORS,
        query=PROMPT,
        development={k: sha(OUT / k / "scores.jsonl") for k in ["plain", "tune"]},
        cases_sha256=sha(OUT / "cases.jsonl"),
    )
    save(FREEZE, lock)
    print("Frozen", sha(FREEZE), lock["utc"])


def verify_freeze():
    f = read(FREEZE)
    assert f["code"] == hashes() and f["params"] == PARAM and f["registration"] == REG
    assert f["cases_sha256"] == sha(OUT / "cases.jsonl") and cv2.__version__ == f["opencv"]
    for k, v in f["development"].items():
        assert sha(OUT / k / "scores.jsonl") == v
    return f


def case(args):
    r, t = args
    assert r["id"] == t["id"] and t["video_sha256"] == sha(media(r))
    p = LOCAL / "observed" / (r["id"] + ".json")
    if r["panel"] == "test" and p.exists():
        return read(p)
    obs = observe(media(r), t, r["side"], r["task"], r["camera"])
    data = dict(id=r["id"], video_sha256=t["video_sha256"], **obs)
    if r["panel"] == "test":
        save(p, data)
    return data


def categorize(valid, v, task, truth):
    if not valid:
        return None, "INVALID"
    if v is None:
        return None, "LOST"
    if task == "motion":
        if truth == 1:
            return None, "NORMAL" if abs(v - 1) <= 0.2 else "ABNORMAL"
        share = (1 - v) / (1 - truth)
    else:
        if truth == 0:
            return None, "NORMAL" if v <= 30 else "ABNORMAL"
        share = v / truth
    return share, ("KEPT" if share >= 0.7 else "FIXED" if share <= 0.3 else "BETWEEN")


def join(r, v):
    assert r["id"] == v["id"]
    truth = r["m" if r["task"] == "motion" else "d"]
    measured = v["valid"] and v["value"] is not None
    share, category = categorize(v["valid"], v["value"], r["task"], truth)
    return dict(
        id=r["id"],
        video_sha256=v["video_sha256"],
        layout=r["layout"],
        task=r["task"],
        side=r["side"],
        truth=truth,
        value=v["value"],
        valid=v["valid"],
        measured=measured,
        error=abs(v["value"] - truth) if measured else None,
        reason=v["reason"],
        share=share,
        category=category,
    )


def stats(scores):
    full = dict(
        total=len(scores),
        valid=sum(r["valid"] for r in scores),
        measured=sum(r["measured"] for r in scores),
    )
    full["coverage"] = full["measured"] / len(scores)
    for task in ["motion", "shadow"]:
        sub = [r for r in scores if r["task"] == task]
        errs = [r["error"] for r in sub if r["measured"]]
        full[task] = dict(
            total=len(sub),
            measured=len(errs),
            median_error=statistics.median(errs) if errs else None,
            max_error=max(errs) if errs else None,
        )
    full["criteria"] = dict(
        coverage=10 * full["measured"] >= 9 * len(scores),
        **{
            task: full[task]["median_error"] is not None and full[task]["median_error"] <= bar
            for task, bar in [("motion", 0.05), ("shadow", 10)]
        },
    )
    full["within_limits"] = all(full["criteria"].values())
    return full


def fnum(x):
    return "—" if x is None else f"{x:.5f}"


def report(panel, scores, s):
    name = {
        "plain": "Plain Blender drafts",
        "tune": "Procedural development panel",
        "test": "Procedural final test",
    }[panel]
    lines = [
        "# " + name,
        "",
        f"Measured {s['measured']}/{s['total']} clips with {s['valid']} valid controls. Median absolute error was {fnum(s['motion']['median_error'])} in s and {fnum(s['shadow']['median_error'])}° in angle.",
        "",
    ]
    if panel == "test":
        lines += [
            "The single held-out measurement test **"
            + ("passed" if s["within_limits"] else "failed")
            + "**. [Pre-test lock](../measurement_lock.json)",
            "",
            "At least 22 of 24 clips must be measured. Median absolute error must be at most 0.05 in s and 10° in angle.",
            "",
        ]
    lines += [
        "The two reference columns are m and s for motion, or planted d and recovered angular difference in degrees for shadows. Normal controls have no kept share. Invalid controls and missing test measurements remain in the denominator. These are measurement checks on Blender renders. No human labels or VLM judgments were used.",
        "",
        "| Clip | Test side | Task | Planted | Recovered | Absolute error | Share | Status | Failure |",
        "|---|---|---|---:|---:|---:|---:|---|---|",
    ]
    for r in scores:
        ident = r["id"]
        if panel == "plain":
            ident = f"[{ident}](../drafts/{ident}.mp4)"
        lines.append(
            f"| {ident} | {r['side']} | {r['task']} | {fnum(r['truth'])} | {fnum(r['value'])} | {fnum(r['error'])} | {fnum(r['share'])} | {r['category']} | {r['reason'] or '—'} |"
        )
    lines += [
        "",
        "[Stats](summary.json) · [Clip scores](scores.jsonl) · [Observations](observations.jsonl) · [Tracks](tracks.jsonl) · [Video hashes](render.jsonl) · [Device launches](launches.jsonl) · [Render log](render.log) · [Tracking log](tracking.log)",
    ]
    return "\n".join(lines) + "\n"


def run(panel, mode="publish"):
    cases = [r for r in jobs() if r["panel"] == panel]
    path = OUT / panel
    tracks = read(path / "tracks.jsonl")
    assert len(cases) == len(tracks) == (48 if panel == "plain" else 24)
    if panel == "test":
        assert mode == "publish"
        lock = verify_freeze()
        assert all(t["start"] > lock["utc"] for t in tracks)
        assert all(
            t["start"] > lock["utc"] and t["tracker_sha256"] == lock["code"]["track.py"]
            for t in read(path / "launches.jsonl")
        )
    with cf.ProcessPoolExecutor(max_workers=6) as pool:
        obs = list(pool.map(case, zip(cases, tracks, strict=True)))
    scores = [join(r, v) for r, v in zip(cases, obs, strict=True)]
    s = stats(scores)
    if panel == "test":
        s.update(lock_sha256=sha(FREEZE), passed=s["within_limits"])
    print(panel, s, flush=True)
    print("Failures", [(r["id"], r["reason"]) for r in scores if not r["measured"]])
    if mode == "inspect":
        save(LOCAL / ("review-" + panel + "-" + sha(BASE / "measure.py")[:10] + ".jsonl"), scores)
        return
    save(path / "observations.jsonl", obs)
    save(path / "scores.jsonl", scores)
    save(path / "summary.json", s)
    save(path / "REPORT.md", report(panel, scores, s))


if __name__ == "__main__":
    if sys.argv[1] == "freeze":
        freeze()
    else:
        run(*sys.argv[1:])
