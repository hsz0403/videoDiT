"""Recompute the scores, count every launch once, and verify the private file hashes."""

from .evaluate import score
from .decision import decide, performance, gate
from .part1 import gate as screen
from .common import *
from .samples import verify_pair
from .pool import idle
from .ledger import outcome
import csv, sys
from concurrent.futures import ThreadPoolExecutor


def verify_scores(phase):
    p = OUT / phase
    split = "train" if phase == "explained" else "test"
    scenes = {s["id"]: s for s in read(scene_file(split))}
    rows = read(p / "requests.jsonl")
    depth = {r["clip"]: r["sha256"] for r in read(OUT / split / "depth.jsonl")}
    g, t, scores = [read(p / f"{k}.jsonl") for k in ("generation", "tracks", "scores")]
    assert len(rows) == len({r["key"] for r in rows})
    missing = []
    for q, v, track, s in zip(rows, g, t, scores, strict=True):
        assert q["key"] == v["key"] == track["key"] == s["key"]
        assert v["video_sha256"] == track["video_sha256"] == s["video_sha256"]
        assert q["depth_sha256"] == depth[q["clip"]] == v["depth_sha256"]
        assert v["text_sha256"] == digest(q["text"])
        assert all(v[k] == val for k, val in q.items() if k != "text")
        assert q["seed"] == scenes[q["scene"]]["seed"]
        repeat = score(q, scenes[q["scene"]], track)
        assert all(value == s[k] for k, value in repeat.items())
        if not outcome(s)[1] or ("bounciness" in s and s["bounciness"] is None):
            missing.append(s["key"])
    assert missing == [x["key"] for x in read(p / "failures.jsonl")]
    return scores


def training(runs, step):
    samples = 0
    for pair in range(1, len(runs) // 2 + 1):
        seq = {a: read(OUT / "schedule" / f"{a}.jsonl") for a in runs if a[1] == str(pair)}
        verify_pair(seq, pair)
        for a in seq:
            p = OUT / "training" / a
            for j in [6000, 9000] if step == 9000 and pair < 3 else [step]:
                r = read(p / f"{a}-{j}.json")
                assert sha(LOCAL / "adapters" / f"{a}-{j}.safetensors") == r["sha256"]
                assert sha(OUT / "schedule" / f"{a}.jsonl") == r["schedule"]
                with (p / f"loss_{j}.csv").open() as f:
                    loss = list(csv.DictReader(f))
                assert (
                    all(
                        int(x["update"]) == i
                        and math.isfinite(float(x["loss"]))
                        and int(x["samples"]) == i * 4
                        and float(x["grad_norm_pre_clip"]) > 0
                        for i, x in enumerate(loss, 1)
                    )
                    and len(loss) * 4 == j
                )
                if j == 9000 and pair < 3:
                    with (p / "loss_6000.csv").open() as f:
                        assert list(csv.DictReader(f)) == loss[:1500]
            samples += step
    return samples


def verify(phases, final=False):
    checks = {}
    files = {}
    all_scores = {}
    for p in phases:
        all_scores[p] = verify_scores(p)
        checks[p] = len(all_scores[p])
    assert screen(all_scores["explained"]) == read(OUT / "explained/gate.json")
    assert checks["explained"] == 80
    for group in ["train"] + (["test"] if "base" in phases else []):
        for c in read(OUT / group / "depth.jsonl"):
            files[ctrl(c["clip"])] = c["sha256"]
    jobs = 0
    for p in phases + (["zero"] if "base" in phases else []):
        for r in read(OUT / p / "generation.jsonl"):
            assert r["rgb_verified"]
            files[output(r["key"])] = r["video_sha256"]
            jobs += 1
    assert jobs == len(list((LOCAL / "videos").glob("*.mp4")))
    if "first" in phases:
        for r in read(OUT / "first/previews.jsonl"):
            files[LOCAL / "preview" / r["file"]] = r["sha256"]
    with ThreadPoolExecutor(max_workers=6) as pool:
        for path, h in zip(files, pool.map(sha, files), strict=True):
            assert files[path] == h, path
    launches = [r for p in OUT.glob("*/*_launches.jsonl") for r in read(p)]
    assert (
        len(launches)
        == len({r["launch"] for r in launches})
        == len(list((LOCAL / "starts").glob("*.json")))
    )
    for r in launches:
        assert r["idle"] == idle(r["gpus"])
        assert set(r["devices"] if "devices" in r else [r["device"]]) <= set(r["idle"])
    total = 0
    if "base" in phases:
        step = 9000 if "taught9000" in phases else 6000
        arms = RUNS if "later" in phases else RUNS[:4]
        for phase in [p for p in phases if p.startswith("taught")]:
            subset = RUNS[4:] if phase == "taught_later" else RUNS[:4]
            assert gate(all_scores[phase], subset, 6000 if phase == "taught6000" else step) == read(
                OUT / phase / "gate.json"
            )
        panel = all_scores[f"taught{step}"] + all_scores["first"]
        if "later" in phases:
            panel += all_scores["later"] + all_scores["taught_later"]
        for a in ("base", "stage4"):
            assert performance(all_scores["base"], a, None) == read(OUT / "base/results.json")[a]
        for group, sub in [("first", RUNS[:4])] + ([("later", arms)] if "later" in phases else []):
            result = {a: performance(panel, a, step) for a in sub}
            assert result == read(OUT / group / "results.json") and decide(result, step) == read(
                OUT / group / "gap.json"
            )
        total = training(arms, step)
        assert sum(r["samples"] for r in launches if r["mode"] == "train") == total
    summary = dict(
        evaluations=checks,
        files_verified=len(files),
        launches=len(launches),
        model_outputs=jobs,
        training_samples=total,
        exact_score_replay=True,
    )
    if final:
        save(OUT / "verification.json", summary)
    print("VERIFIED", summary)


if __name__ == "__main__":
    phases = ["explained"]
    last = "final" in sys.argv
    if last and read(OUT / "explained/gate.json")["passed"]:
        phases.append("taught6000")
        if read(OUT / "taught6000/gate.json")["extend"]:
            phases.append("taught9000")
        phases += ["base", "first"]
        if read(OUT / "first/gap.json")["continue_pair3"]:
            phases += ["taught_later", "later"]
    verify(phases, last)
