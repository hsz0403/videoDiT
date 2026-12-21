"""Freeze using only A-dev, filter once on A and apply the same rule to B."""

from itertools import product
import math, statistics
import numpy as np
from round3.direction import summary
from .core import *
from .export import logs

SYN = "R0b/synthetic"


def panel(stage):
    js = get(SYN)[1]
    if stage == CAL:
        chosen = [j for j in js if j["seed"] == 41 and j["prompt"]["split"] == "dev"]
        assert len(chosen) == 30
        lock = None
    elif stage == FILT:
        chosen = [j for j in js if j["seed"] == 41 and j["prompt"]["split"] == "eval"]
        assert len(chosen) == 75 and FREEZE.exists()
        lock = FREEZE
    elif stage == VALID:
        keep = read(RETAIN)
        assert keep["passed"] and keep["freeze_sha256"] == file_hash(FREEZE)
        names = set(keep["dev"] + keep["eval"])
        chosen = [j for j in js if j["seed"] == 42 and j["object"] in names]
        assert len(chosen) == 3 * len(names)
        lock = RETAIN
    else:
        raise ValueError(stage)
    config(stage, chosen, mode="synthetic", lock=lock)


def records(stage):
    c, js = get(stage)
    rows = []
    for j in js:
        r = read(fpath(stage, j))
        assert r["job"] == j and r["config_sha256"] == digest(c) and r["registration"] == REG
        if c["lock"]:
            assert r["utc"] > read(c["lock"])["utc"]
        if r["available"]:
            assert file_hash(r["video"]) == r["video_sha256"] and len(r["track"]) == 33
            from motion.m1 import primary

            audit = primary(r["track"])
            assert all(
                audit[k] == r[k]
                for k in ["area_ratio", "max_area_fraction", "sampled_visible", "first", "last"]
            )
        else:
            assert r["video"] is None and not r["steps"]
        for field in ("fit_deg", "omega_deg"):
            angles = [step[field] for step in r["steps"] if step[field] is not None]
            assert all(map(math.isfinite, angles))
            r[field] = sum(angles) if angles else None
        rows.append(r)
    write_jsonl(ROOT / stage / "measurements.jsonl", rows)
    return rows


def failures(r, c):
    if not r["available"]:
        return ["no visible source"]
    out = []
    if r["max_area_fraction"] > c["area_cap"]:
        out.append("mask area")
    if r["sampled_visible"] < c["min_visible"]:
        out.append("too few visible samples")
    if r["area_ratio"] is not None and r["area_ratio"] > c["ratio_cap"]:
        out.append("endpoint ratio")
    return out


def label(value, z):
    return MISS if value is None else DIRS[0] if value > z else DIRS[1] if value < -z else STATIC


def vote(r, c):
    j = r["job"]
    p = j["prompt"]
    bad = failures(r, c)
    v = dict(
        id=j["id"],
        object=j["object"],
        index=p["index"],
        split=p["split"],
        seed=j["seed"],
        direction=p["direction"],
        source=p.get("source"),
        available=r["available"],
        failures=bad,
        video=r["video"],
        video_sha256=r["video_sha256"],
        fit_deg=r["fit_deg"],
        omega_deg=r["omega_deg"],
        condition=p.get("condition"),
        degrees_per_frame=p.get("degrees_per_frame"),
    )
    for judge, key in zip(J, ["fit_deg", "omega_deg"]):
        v[judge] = MISS if bad else label(r[key], c["degrees"])
    return v


def stats(rs):
    assert len(rs) % 3 == 0 and len(rs) > 0
    n = len(rs) // 3
    out = dict(objects=n, clips=len(rs), agreement=sum(r["primary"] == r["secondary"] for r in rs))
    for j in J:
        hits = {k: sum(x[j] == x["direction"] == k for x in rs) for k in (*DIRS, STATIC)}
        out[j] = dict(
            **hits, sign=sum(hits[k] for k in DIRS), rejected=sum(x[j] == MISS for x in rs)
        )
    out["perfect"] = sum(
        all(r[j] == r["direction"] for j in J for r in rs[i : i + 3]) for i in range(0, 3 * n, 3)
    )
    return out


def ci(rs):
    keys = sorted(set(r["object"] for r in rs))
    n = len(keys)
    groups = [[r for r in rs if r["object"] == k] for k in keys]
    assert all(len(g) == 3 and {r["direction"] for r in g} == set((*DIRS, STATIC)) for g in groups)
    draw = np.random.default_rng(SEED).integers(n, size=(10000, n))

    def stat(fn):
        v = np.asarray([fn(g) for g in groups])
        return summary(np.r_[v.mean(), v[draw].mean(axis=1)])

    result = dict(agreement=stat(lambda g: sum(r["primary"] == r["secondary"] for r in g) / 3))
    for j in J:
        result[j] = dict(
            sign=stat(
                lambda g: sum(x["direction"] == x[j] and x["direction"] in DIRS for x in g) / 2
            ),
            static=stat(lambda g: sum(x["direction"] == x[j] == STATIC for x in g)),
            rejected=stat(lambda g: sum(x[j] == MISS for x in g) / 3),
        )
    return result


def summarize(stage, raw, c):
    dest = ROOT / stage
    pred = [vote(x, c) for x in raw]
    assert all(
        [x["direction"] for x in pred[i : i + 3]] == [*DIRS, STATIC] for i in range(0, len(pred), 3)
    )
    result = dict(settings=c, **stats(pred), intervals=ci(pred))
    write_jsonl(dest / "predictions.jsonl", pred)
    write_json(dest / "scores.json", result)
    logs(stage)
    return pred, result


def choose(grid):
    # Scores in integer units of 1/20 avoid rounding-dependent tie breaks.
    key = lambda a: (a["minimum20"], a["sum20"], a["perfect"])
    best = max(map(key, grid))
    ties = [r for r in grid if key(r) == best]
    n = len(ties)
    for name, pick in [
        ("min_visible", lambda xs: next(i for i in (3, 2, 4) if i in xs)),
        ("ratio_cap", min),
        ("area_cap", statistics.median_low),
        ("degrees", statistics.median_low),
    ]:
        v = pick(sorted({r[name] for r in ties}))
        ties = [r for r in ties if r[name] == v]
    assert len(ties) == 1
    return {k: ties[0][k] for k in ("degrees", "min_visible", "area_cap", "ratio_cap")}, n


def calibrate():
    raw = records(CAL)
    assert len(raw) == 30 and all(
        r["job"]["seed"] == 41 and r["job"]["prompt"]["index"] < 10 for r in raw
    )
    grid = []
    for a, ratio, v, z in product(range(40, 91, 5), [3, 4, 5], [2, 3, 4], range(1, 91)):
        c = dict(area_cap=a / 100, ratio_cap=ratio, min_visible=v, degrees=z)
        x = stats([vote(r, c) for r in raw])
        rates = [x[j][k] * w for j in J for k, w in [("sign", 1), ("static", 2)]]
        grid.append(
            dict(**c, minimum20=min(rates), sum20=sum(rates), perfect=x["perfect"], counts20=rates)
        )
    cfg, n = choose(grid)
    dest = ROOT / CAL
    write_jsonl(dest / "grid.jsonl", grid)
    pred, s = summarize(CAL, raw, cfg)
    t = read(FREEZE)["utc"] if FREEZE.exists() else utc_now()
    assert all(r["utc"] < t for r in raw)
    write_json(
        FREEZE,
        dict(
            registration=REG,
            parameters=cfg,
            utc=t,
            grid_rows=len(grid),
            ties=n,
            grid_sha256=file_hash(dest / "grid.jsonl"),
            predictions_sha256=file_hash(dest / "predictions.jsonl"),
            measurements_sha256=file_hash(dest / "measurements.jsonl"),
        ),
    )
    print("Frozen", cfg, "perfect", s["perfect"], flush=True)


def filter_a():
    lock = read(FREEZE)
    assert file_hash(ROOT / CAL / "predictions.jsonl") == lock["predictions_sha256"]
    dev = read_jsonl(ROOT / CAL / "predictions.jsonl")
    ev, _ = summarize(FILT, records(FILT), lock["parameters"])
    allrows = dev + ev
    assert len(allrows) == 105
    rows = []
    for i, (noun, desc) in enumerate(definitions()[0]):
        group = [r for r in allrows if r["index"] == i]
        assert len(group) == 3 and all(r["object"] == noun and r["seed"] == 41 for r in group)
        rows.append(
            dict(
                index=i,
                object=noun,
                phrase=desc,
                split=group[0]["split"],
                kept=all(r[j] == r["direction"] for r in group for j in J),
                primary=[r["primary"] for r in group],
                secondary=[r["secondary"] for r in group],
                failures=[r["failures"] for r in group],
            )
        )
    by = {s: [x["object"] for x in rows if x["kept"] and x["split"] == s] for s in ["dev", "eval"]}
    passed = len(by["dev"]) >= 6 and len(by["eval"]) >= 15
    t = read(RETAIN)["utc"] if RETAIN.exists() else utc_now()
    write_json(
        RETAIN,
        dict(
            registration=REG,
            utc=t,
            freeze_sha256=file_hash(FREEZE),
            passed=passed,
            **by,
            objects=rows
        ),
    )
    print("A retention", passed, by, flush=True)


def check_b(s):
    n = s["objects"]
    assert n >= 1 and s["clips"] == 3 * n
    return dict(
        agreement=10 * s["agreement"] >= 9 * 3 * n,
        **{
            j + "_" + k: 20 * s[j][k] >= 19 * den * n
            for j in J
            for k, den in [("sign", 2), ("static", 1)]
        }
    )


def validate():
    assert read(RETAIN)["passed"]
    raw = records(VALID)
    assert all(x["utc"] > read(RETAIN)["utc"] for x in raw)
    assert {r["job"]["object"] for r in raw} == set(read(RETAIN)["dev"] + read(RETAIN)["eval"])
    pred, s = summarize(VALID, raw, read(FREEZE)["parameters"])
    checks = check_b(s)
    t = read(GATE)["utc"] if GATE.exists() else utc_now()
    write_json(
        GATE,
        dict(
            registration=REG,
            utc=t,
            freeze_sha256=file_hash(FREEZE),
            retained_sha256=file_hash(RETAIN),
            passed=all(checks.values()),
            checks=checks,
            scores=s,
            predictions_sha256=file_hash(ROOT / VALID / "predictions.jsonl"),
        ),
    )
    print("B", checks, s["primary"], s["secondary"], s["agreement"], flush=True)


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
