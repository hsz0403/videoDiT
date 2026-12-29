"""Check public evidence against the private outputs without any model calls."""

from .common import *
from .part1 import selection
from .part2 import accepted
from .ledger import outcome, scores
from .report import decision
from collections import Counter
import csv, sys, re, concurrent.futures


def check_result(r):
    return sha(output(r["key"])) == r["video_sha256"]


def main():
    check3()
    phases = ["cheap"]
    assert selection(scores("cheap")) == read(OUT / "cheap/selection.json")
    if read(OUT / "cheap/selection.json")["best"]:
        phases.append("cheap_test")
    phases += ["targets", "dev0", "zero", "devA5000", "devA10000"]
    arms = ["A"]
    if not read(OUT / "devA10000/gate.json")["passed"]:
        arms.append("B")
        phases += ["devB5000", "devB10000"]
    eligible = read(OUT / ("dev" + arms[-1] + "10000") / "gate.json")["passed"]
    if eligible and "dev" not in sys.argv:
        phases.append("test")
        assert decision(scores("test")) == read(OUT / "decision.json")
    else:
        assert not (OUT / "test/generation.jsonl").exists()
    results = []
    all_generations = []
    for phase in phases:
        base = OUT / phase
        g = read(base / "generation.jsonl")
        q = read(base / "requests.jsonl")
        assert len(g) == len(q) == len({r["key"] for r in g})
        for a, b in zip(q, g, strict=True):
            assert (
                a["key"] == b["key"]
                and sha(ctrl(a["clip"])) == b["depth_sha256"] == a["depth_sha256"]
            )
            assert (
                digest(a["text"]) == b["text_sha256"]
                and a["seed"] == b["seed"]
                and b["rgb_verified"]
            )
        all_generations.extend(g)
        data = dict(
            phase=phase,
            renders=len(g),
            requests_sha256=sha(base / "requests.jsonl"),
            generations_sha256=sha(base / "generation.jsonl"),
        )
        if phase != "zero":
            t = read(base / "tracks.jsonl")
            s = scores(phase)
            for a, b, c in zip(g, t, s, strict=True):
                assert (
                    a["key"] == b["key"] == c["key"]
                    and a["video_sha256"] == b["video_sha256"] == c["video_sha256"]
                )
                assert b["frames"] == len(b["trace"]) == 80 and b["fps"] == 16
            data.update(
                tracks=len(t),
                scores=len(s),
                comparisons=sum(len(r["comparisons"]) for r in s),
                scores_sha256=sha(base / "scores.jsonl"),
                tracks_sha256=sha(base / "tracks.jsonl"),
            )
            if phase.startswith("dev") or phase == "targets":
                gate = read(base / "gate.json")
                for group, entry in gate["counts"].items():
                    rows = [
                        r
                        for r in s
                        if r["group"] == group and not (group == "plain" and r["kind"] == "vanish")
                    ]
                    assert (
                        len(rows) == entry["total"]
                        and sum(accepted(r) for r in rows) == entry["hits"]
                    )
                assert gate["passed"] == all(
                    v["hits"] >= v["minimum"] for v in gate["counts"].values()
                )
        else:
            assert read(base / "check.json")["passed"]
        for mode in ["generate"] if phase == "zero" else ["generate", "track"]:
            starts = read(base / (mode + "_launches.jsonl"))
            assert all(x["device"] in x["idle"] for x in starts)
            assert sorted(j for x in starts for j in x["jobs"]) == sorted(r["key"] for r in g)
        results.append(data)
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        assert all(pool.map(check_result, all_generations))
    assert len(all_generations) == len({r["key"] for r in all_generations})
    samples = read(OUT / "features/samples.jsonl")
    assert len(samples) == 10000 and all(
        r["sample"] == i and r["scene"].startswith("train-") for i, r in enumerate(samples, 1)
    )
    kept = {r["key"] for r in scores("targets") if accepted(r)}
    assert all(r["target"] in kept for r in samples)
    for a in arms:
        base = OUT / ("train" + a)
        with (base / "loss_10000.csv").open() as f:
            rows = list(csv.DictReader(f))
        launches = read(base / "train_launches.jsonl")
        assert all(
            set(r["devices"]) <= set(r["idle"])
            and r["samples_sha256"] == sha(OUT / "features/samples.jsonl")
            for r in launches
        )
        assert len(rows) == 2500
        for i, r in enumerate(rows, 1):
            assert (
                int(r["update"]) == i
                and int(r["samples"]) == 4 * i
                and math.isfinite(float(r["loss"]))
            )
            assert math.isclose(float(r["lr"]), 0.0001 * min(1, i / 100))
        for n in (5000, 10000):
            k = a + str(n)
            assert (
                sha(LOCAL / "adapters" / (k + ".safetensors"))
                == read(base / (k + ".json"))["sha256"]
            )
        print(a, len(rows), "consecutive updates and hashes verified")
    for p in ["part1"] + (["test"] if "test" in phases else []):
        previews = read(OUT / p / "previews.jsonl")
        assert len(previews) == 7
        for r in previews:
            assert sha(LOCAL / "preview" / r["file"]) == r["sha256"]
    save(OUT / ("dev_audit.jsonl" if "dev" in sys.argv else "audit.jsonl"), results)
    print(
        len(all_generations),
        "verified videos",
        sum(x.get("tracks", 0) for x in results),
        "tracked",
        flush=True,
    )
    if "dev" not in sys.argv:
        for p in OUT.rglob("*.md"):
            for ref in re.findall(r"\]\(([^)]+)\)", p.read_text()):
                if not ref.startswith("https://"):
                    assert (p.parent / ref).exists(), (p, ref)
        print("REPORT_LINKS_OK")


if __name__ == "__main__":
    main()
