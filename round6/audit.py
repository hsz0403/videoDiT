"""Verify the public evidence chain using archived votes. No model or video scoring."""

from collections import Counter
import random
from .core import *
from .judge import SYN, check_b, choose, stats, ci


def history():
    rs = read_jsonl("round5/results/v1/R/R0/validation/predictions.jsonl")
    sign = [r for r in rs if r["direction"] in DIRS]
    assert len(sign) == 80
    for j, n in zip(J, (7, 6)):
        bad = [r for r in sign if r[j] != r["direction"]]
        assert Counter(r[j] for r in bad) == {STATIC: n, MISS: 6}
        assert sum("mask over 40%" in r["failures"] for r in bad) == 5
    assert not read("round5/results/v1/R/R0/gate.json")["passed"]


def sources():
    objects = definitions()[0]
    source = get(SOURCE)[1]
    gs = read_jsonl(ROOT / SOURCE / "generations.jsonl")
    assert source == [g["job"] for g in gs] and len(gs) == 70
    videos = {g["id"]: g for g in gs}
    assert len(videos) == 70
    for i, (noun, desc) in enumerate(objects):
        for k, seed in enumerate((41, 42)):
            g = gs[2 * i + k]
            assert g["seed"] == seed and g["prompt"]["object"] == noun
            assert (
                g["prompt"]["text"]
                == f"A single {desc}, seen face-on, perfectly still. Static camera, fixed view, plain background, the entire object stays in frame."
            )
            assert (
                g["encoder_sha256"] == BASE["encoder_sha256"]
                and g["checks"]["frames"] == 33
                and g["adapter"] is None
            )
    syn = read_jsonl(ROOT / SYN / "generations.jsonl")
    assert get(SYN)[1] == [g["job"] for g in syn] and len(syn) == 210
    masks = read_jsonl(ROOT / SYN / "sources.jsonl")
    rng = random.Random(SEED)
    assert len(masks) == 70 and {s["source"] for s in masks} == set(videos)
    for idx, s in enumerate(masks):
        v = videos[s["source"]]
        assert v["video_sha256"] == s["source_sha256"] and v["seed"] == 41 + idx // 35
        assert v["prompt"]["index"] == idx % 35 and s["speed"] == rng.randint(1, 5)
        ref = min(
            (f["frame"] for f in s["track"] if f["visible"]),
            key=lambda k: (abs(k - 16), k),
            default=None,
        )
        assert s["reference_frame"] == ref
        group = syn[3 * idx : 3 * idx + 3]
        for g, d, rate in zip(group, (*DIRS, STATIC), (s["speed"], -s["speed"], 0)):
            j = g["job"]
            p = j["prompt"]
            assert p["source"] == g["source"] == v["id"] and j["object"] == v["prompt"]["object"]
            assert (
                p["direction"] == d and p["degrees_per_frame"] == rate and p["angle"] == rate * 32
            )
            assert g["available"] == (ref is not None) == bool(g["video_sha256"])
            assert p["reference_frame"] == ref and p["mask_sha256"] == s["mask_sha256"]
            assert g["utc"] > v["utc"] and (not g["available"] or g["checks"]["frames"] == 33)
    print(
        "Verified 70 sources and 210 slots.", sum(g["available"] for g in syn), "synthetic videos."
    )
    return syn


def logs():
    workers = 0
    for path in ROOT.rglob("launches.jsonl"):
        entries = read_jsonl(path)
        starts = {e["launch"]: e for e in entries if "command" in e}
        ends = {e["launch"]: e for e in entries if "exit_code" in e}
        assert len(entries) == 2 * len(starts) and starts.keys() == ends.keys()
        for name, start in starts.items():
            assert start["utc"] <= ends[name]["utc"] and len(start["gpus"]) == 8
            assert (
                start["registration"] == REG and (path.parent / "logs" / (name + ".log")).is_file()
            )
            workers += 1
    print("Verified launches, exits and public logs for", workers, "workers.")


def combined():
    history()
    syn = sources()
    freeze = read(FREEZE)
    keep = read(RETAIN)
    assert keep["freeze_sha256"] == file_hash(FREEZE) and keep["utc"] > freeze["utc"]
    for name in ["predictions", "measurements", "grid"]:
        assert freeze[name + "_sha256"] == file_hash(ROOT / CAL / (name + ".jsonl"))
    grid = read_jsonl(ROOT / CAL / "grid.jsonl")
    assert len(grid) == freeze["grid_rows"] == 8910
    assert choose(grid) == (freeze["parameters"], freeze["ties"])
    selected = set(keep["dev"] + keep["eval"])
    gate = read(GATE) if keep["passed"] else None
    stages = [(CAL, syn[:30], freeze), (FILT, syn[30:105], keep)]
    if gate:
        stages.append((VALID, [g for g in syn[105:] if g["job"]["object"] in selected], gate))
    else:
        assert not GATE.exists() and not (ROOT / VALID).exists()
    a = []
    for stage, expected, lock in stages:
        config, jobs = get(stage)
        assert jobs == [g["job"] for g in expected]
        m = read_jsonl(ROOT / stage / "measurements.jsonl")
        pred = read_jsonl(ROOT / stage / "predictions.jsonl")
        assert len(set(p["id"] for p in pred)) == len(pred)
        for r, p, g in zip(m, pred, expected, strict=True):
            assert r["job"] == g["job"] and p["id"] == g["job"]["id"]
            assert r["video_sha256"] == p["video_sha256"] == g["video_sha256"]
            assert r["utc"] < lock["utc"] and r["utc"] > g["utc"]
            if config["lock"]:
                assert r["utc"] > read(config["lock"])["utc"]
            assert all(p[j] in (*DIRS, STATIC, MISS) for j in J)
            if not g["available"] or p["failures"]:
                assert all(p[j] == MISS for j in J)
        score = read(ROOT / stage / "scores.json")
        assert score == dict(settings=freeze["parameters"], **stats(pred), intervals=ci(pred))
        if stage == VALID:
            assert gate["retained_sha256"] == file_hash(RETAIN) and gate[
                "freeze_sha256"
            ] == file_hash(FREEZE)
            assert gate["predictions_sha256"] == file_hash(ROOT / stage / "predictions.jsonl")
            assert gate["scores"] == score and gate["checks"] == check_b(score)
            assert gate["passed"] == all(check_b(score).values())
        else:
            a.extend(pred)
    assert len(a) == 105
    for split in ("dev", "eval"):
        names = [
            n
            for n, _ in definitions()[0]
            if all(p[j] == p["direction"] for p in a if p["object"] == n for j in J)
            and any(p["object"] == n and p["split"] == split for p in a)
        ]
        assert keep[split] == names
    assert keep["passed"] == (len(keep["dev"]) >= 6 and len(keep["eval"]) >= 15)
    if not gate or not gate["passed"]:
        assert all(not (ROOT / q).exists() for q in ("R1", "R2", "R3"))
    for name, n in [("A-dev", 1), ("A-eval", 3), ("B", 4)]:
        assert len(list((ROOT / SYN / "sheets" / name).glob("*.jpg"))) == n
    print(
        "Verified A-only calibration, object filter, stage locks and all available validation counts."
    )
    logs()


if __name__ == "__main__":
    globals()[sys.argv[1] if len(sys.argv) > 1 else "combined"]()
