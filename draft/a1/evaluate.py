"""Freeze before the only held-out pass. Join truth after extracting observations."""

import sys, concurrent.futures as cf, statistics
from .design import *
import cv2
from draft.measure import PARAM, observe
from draft.evaluate import join, fnum

# Restore the constant-speed fit from 2226f78. Only motion uses these keys.
PARAM.update(roll_first=20, roll_last=94, min_roll=34)

FREEZE = OUT / "measurement_lock.json"
LOCKED = [
    "design.py",
    "scene.py",
    "track.py",
    "launch.py",
    "preflight.py",
    "render.py",
    "evaluate.py",
    "../track.py",
    "../design.py",
    "../measure.py",
    "../evaluate.py",
    "../../src/grounded_masks.py",
]


def hashes():
    return {f: sha(BASE / f) for f in LOCKED}


def freeze():
    assert not list((LOCAL / "tracks").glob("am1-test*.json"))
    assert not (OUT / "test" / "observations.jsonl").exists()
    for panel in ["plain", "tune"]:
        assert len(read(OUT / panel / "scores.jsonl")) == SPLITS[panel]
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
        qa_sha256=sha(OUT / "preflight.json"),
        prompts_sha256=sha(OUT / "prompts.jsonl"),
    )
    save(FREEZE, lock)
    print("Frozen", sha(FREEZE), lock["utc"])


def verify_freeze():
    f = read(FREEZE)
    assert f["code"] == hashes() and f["params"] == PARAM and f["registration"] == REG
    assert f["cases_sha256"] == sha(OUT / "cases.jsonl") and cv2.__version__ == f["opencv"]
    for k, v in f["development"].items():
        assert sha(OUT / k / "scores.jsonl") == v
    assert f["qa_sha256"] == sha(OUT / "preflight.json")
    assert f["prompts_sha256"] == sha(OUT / "prompts.jsonl")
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


def report(panel, scores, s):
    name = {
        "plain": "Plain Blender drafts",
        "tune": "Procedural development panel",
        "test": "Procedural final test",
    }[panel]
    lines = [
        "# " + name,
        "",
        f"Measured {s['measured']}/{s['total']} clips with {s['valid']} valid controls. Median absolute error was {fnum(s['motion']['median_error'])} in s.",
        "",
    ]
    if panel == "test":
        lines += [
            "The single held-out measurement test **"
            + ("passed" if s["within_limits"] else "failed")
            + "**. [Pre-test lock](../measurement_lock.json)",
            "",
            "At least 11 of 12 clips must be measured. Median absolute error must be at most 0.05 in s.",
            "",
        ]
    lines += [
        "The two reference columns are m and s for motion. Normal controls have no kept share. Invalid controls and missing test measurements remain in the denominator. These are measurement checks on Blender renders. No human labels or VLM judgments were used.",
        "",
        "| Clip | Test side | Task | Planted | Recovered | Absolute error | Share | Status | Failure |",
        "|---|---|---|---:|---:|---:|---:|---|---|",
    ]
    for r in scores:
        ident = r["id"]
        folder = "drafts" if panel == "plain" else "checks"
        ident = f"[{ident}](../{folder}/{ident}.mp4)"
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
    assert len(cases) == len(tracks) == SPLITS[panel]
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
    errors = [r["error"] for r in scores if r["measured"]]
    med = statistics.median(errors) if errors else None
    s = dict(
        total=len(scores),
        measured=len(errors),
        valid=sum(r["valid"] for r in scores),
        motion=dict(median_error=med, max_error=max(errors, default=None)),
        within_limits=10 * len(errors) >= 9 * len(scores) and med is not None and med <= 0.05,
    )
    assert all(x["start"] > read(OUT / "preflight.json")["utc"] for x in tracks)
    if panel == "test":
        s.update(lock_sha256=sha(FREEZE), passed=s["within_limits"])
    print(panel, s, flush=True)
    print("Failures", [(r["id"], r["reason"]) for r in scores if not r["measured"]])
    if mode == "inspect":
        save(LOCAL / ("review-" + panel + "-" + sha(BASE / "evaluate.py")[:10] + ".jsonl"), scores)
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
