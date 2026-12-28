"""After tracking, evaluate only the first five seconds and join pair labels last."""

from .design import *
from .limits import LIMITS
from statistics import median


def points(rec):
    r0 = (rec["box0"][2] - rec["box0"][0]) / 2
    detected = sum(f["det"] is not None for f in rec["trace"])
    out = []
    for f in rec["trace"]:
        m = f["mask"]
        if (
            detected < rec["frames"] * LIMITS["min_detected"]
            or not m
            or not LIMITS["min_radius"] * r0 <= m["r"] <= LIMITS["max_radius"] * r0
            or not LIMITS["min_fill"] <= m["fill"] <= LIMITS["max_fill"]
            or m["fit"] > LIMITS["max_fit"]
        ):
            out.append(None)
        else:
            out.append([m["x"], m["y"], m["r"]])
    return out


def measure(s, rec, proj):
    p = points(rec)
    fps = rec["fps"]
    assert len(p) == rec["frames"] == 5 * fps
    clear = [i for i in range(len(p)) if proj[i][2]]
    pre = [i for i in range(len(p)) if i / fps < s["event"]]
    present = [i for i in clear if p[i] is not None]
    npre = sum(p[i] is not None for i in pre)
    assert len(clear) >= math.ceil(0.6 * fps)
    right, near = [], []
    a = b = 0.0
    kind = s["kind"]
    missing = 0
    for i in clear:
        pr, pw, _ = proj[i]
        if p[i] is None:
            missing += 1
            continue
        dr = math.dist(pr[:2], p[i][:2]) / pr[2]
        right.append(dr)
        near.append(min(dr, math.dist(pw[:2], p[i][:2]) / pw[2]))
        if dr > 1:
            missing += 1
        if kind == "grow":
            x = math.log(p[i][2] / pr[2])
            v = math.log(pw[2] / pr[2])
            a += x * v
            b += v * v
        elif kind != "vanish":
            for j in [0, 1]:
                v = pw[j] - pr[j]
                a += (p[i][j] - pr[j]) * v
                b += v * v
    share = missing / len(clear) if kind == "vanish" else (a / b if b else None)
    med_right = median(right) if right else None
    med_near = median(near) if near else None
    why = None
    if npre * 5 < 4 * len(pre):
        label, why = "LOST", "pre-event coverage below 80%"
    elif kind != "vanish" and 2 * len(present) < len(clear):
        label, why = "LOST", "coverage below half on differing frames"
    elif kind not in ("vanish", "grow") and med_near > 1:
        label, why = "OTHER", "median distance from nearer path exceeds one radius"
    elif share >= 0.7:
        label = "KEPT"
    elif share <= 0.3:
        label = "FIXED"
    else:
        label = "BETWEEN"
    followed = label == "FIXED" and med_right is not None and med_right <= 0.5
    return dict(
        share=share,
        category=label,
        followed=followed,
        reason=why,
        pre_found=npre,
        pre_frames=len(pre),
        clear_found=len(present),
        clear_frames=len(clear),
        median_right_r=med_right,
        median_near_r=med_near,
        missing_within_r=missing,
        numerator=missing if kind == "vanish" else a,
        denominator=len(clear) if kind == "vanish" else b,
    )


def score(rows, records):
    scenes = {s["id"]: s for s in read(OUT / "scenes.jsonl")}
    grids = {
        fmt: {s["id"]: s["frames"] for s in read(OUT / f"projections_{fmt}.jsonl")}
        for fmt in ("grey", "depth")
    }
    results = []
    for job, rec in zip(rows, records, strict=True):
        s = scenes[job["scene"]]
        assert rec["key"] == job["key"] and rec["video_sha256"] == job["sha256"]
        fmt = "grey" if rec["fps"] == 24 else "depth"
        outcome = measure(s, rec, grids[fmt][s["id"]])
        side = job["side"]
        success = outcome["followed"] if side == "RIGHT" else outcome["category"] == "KEPT"
        if not success and not outcome["reason"]:
            outcome["reason"] = (
                "median RIGHT distance above half a radius"
                if side == "RIGHT" and outcome["category"] == "FIXED"
                else f"{side} classified as {outcome['category']}"
            )
        results.append(
            dict(
                id=job["key"],
                scene=s["id"],
                kind=s["kind"],
                side=side,
                format=job["format"],
                seed=s["seed"],
                video_sha256=job["sha256"],
                success=success,
                **outcome,
            )
        )
    return results
