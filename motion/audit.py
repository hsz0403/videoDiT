"""Reproduce motion votes, selection and claims from the published records alone."""

from collections import Counter, defaultdict
from itertools import chain, product
import json
from src.common import read_jsonl, file_hash, digest, write_json
from .assess import ROOT, JUDGES, claim, choose, result, read
from .design import CFG, DIRS, prompt
from .final import M3, paired_gains, check_training, where
from .m1 import REG, aggregate, primary, pilot
from .report import estimate, gate, splits
from .selection import choose as best_step


def canonical(x):
    return json.loads(json.dumps(x))


def verify(row, track, steps):
    assert row["registration"] == REG
    p = primary(track)
    if p["failures"]:
        assert not steps
    else:
        expected = [i for i in range(p["first"], p["last"]) if track[i]["area"] >= 100]
        assert expected == [s["frame"] for s in steps]
        for s in steps:
            assert s.get("pilot_pixels", s["pixels"]) == track[s["frame"]]["area"]
            assert len(s["mask_sha256"]) == 64
    assert all(row[k] == v for k, v in {**p, **aggregate(steps)}.items())


def panel(folder, size, model):
    prompts = read_jsonl(folder / "prompts.jsonl")
    clips = read_jsonl(folder / "clips.jsonl")
    measures = chain.from_iterable(
        read_jsonl(f) for f in sorted((folder / "measurements").glob("*.jsonl"))
    )
    assert len(clips) == size == len(set(r["id"] for r in clips))
    for p, r, m in zip(prompts, clips, measures, strict=True):
        assert p["text"] == prompt(p["object"], p["direction"], p["condition"])
        assert all(r[k] == v for k, v in p.items())
        assert r["model"] == p.get("selected_model", model) == model
        assert r["config_sha256"] == digest(CFG) and r["frames"] == 33
        assert r["sha256"] == m["sha256"] and r["id"] == m["id"]
        verify(r, m["track"], m["steps"])
    return clips


def early():
    baseline = read_jsonl(ROOT / "M1/clips.jsonl")
    steps = defaultdict(list)
    for s in read_jsonl(ROOT / "M1/flow.jsonl"):
        steps[s["id"]].append(s)
    for original, r in zip(pilot(), baseline, strict=True):
        assert all(original[k] == r[k] for k in ["id", "object", "seed", "direction", "sha256"])
        verify(r, original["track"], steps[r["id"]])
    ref = read(ROOT / "M1/summary.json")
    scores = canonical(estimate(baseline))
    assert gate(scores) and all(ref[k] == v for k, v in scores.items())
    dev = panel(ROOT / "M2", 240, "CLEAN")
    assert {(r["object"], r["direction"], r["seed"], r["condition"]) for r in dev} == set(
        product(splits()["dev"], DIRS, [3911], range(12))
    )
    tested = [estimate([r for r in dev if r["condition"] == i]) for i in range(12)]
    decisions = claim({j: choose(tested, j)[0] for j in JUDGES})
    lock = read(ROOT / "M2/selection.json")
    assert all(lock[k] == v for k, v in decisions.items()) and lock["scores"] == canonical(tested)
    assert lock["selected"] == choose(tested, "primary")[1]
    checks = read_jsonl(ROOT / "M2/fix/checks.jsonl")
    assert [r["step"] for r in checks] == list(range(2000, 16001, 2000))
    assert all(
        not r["passed"]
        and not (r["source"] >= 0.98 and r["keep"] >= 0.98 and r["negative"] >= 0.995)
        for r in checks
    )
    return baseline


def training():
    raw = panel(M3, 3000, "CLEAN")
    assert Counter(r["object"] for r in raw) == dict.fromkeys(splits()["train"], 75)
    assert Counter((r["condition"], r["direction"]) for r in raw) == dict.fromkeys(
        product(range(12), DIRS), 125
    )
    assert {r["seed"] for r in raw} == set(range(60001, 63001))
    assert read(M3 / "collection.json") == canonical(estimate(raw, paired=False))
    kept = [r for r in raw if r["primary"] == r["secondary"] and r["primary"] in DIRS]
    pairs = read_jsonl(M3 / "hindsight.jsonl")
    assert len(pairs) == 2 * len(kept)
    for r, a, b in zip(kept, pairs[::2], pairs[1::2], strict=True):
        assert a["source"] == b["source"] == r["id"] and not a["mirror"] and b["mirror"]
        assert a["sha256"] == b["sha256"] == r["sha256"]
        assert a["direction"] == r["primary"] and {a["direction"], b["direction"]} == set(DIRS)
        for x in (a, b):
            assert x["caption"] == prompt(r["object"], x["direction"])
            assert x["measured"] == r["primary"] and x["instruction"] == r["direction"]
    balance = read(M3 / "balance.json")
    assert balance["manifest_sha256"] == file_hash(M3 / "hindsight.jsonl")
    assert balance["counts"] == dict.fromkeys(DIRS, len(kept))
    assert balance["flipped_instruction"] == sum(r["direction"] != r["primary"] for r in kept)
    return len(kept)


def main():
    panels = dict(baseline=early())
    retained = training()
    check_training()
    totals = read(M3 / "result.json")
    for kind in ["dit", "text"]:
        root = M3 / kind
        scores = {}
        for s in range(250, 2001, 250):
            rows = panel(root / f"s{s}/dev", 20, f"M3/{kind}/s{s}")
            assert {(r["object"], r["direction"], r["seed"]) for r in rows} == set(
                product(splits()["dev"], DIRS, [3911])
            )
            scores[s] = estimate(rows)
        selected = read(root / "selection.json")
        assert selected["scores"] == canonical(scores) and best_step(scores) == selected["step"]
        if not selected["step"]:
            assert not (root / "eval").exists()
            continue
        assert selected["model"] == f"M3/{kind}/s{selected['step']}"
        rows = panel(root / "eval", 100, selected["model"])
        for r, p in zip(rows, pilot(), strict=True):
            assert all(p[k] == r[k] for k in ["object", "direction", "text", "seed"])
        panels[kind] = rows
        assert totals["evaluation"][kind] == canonical(estimate(rows))
    values = {k: estimate(v) for k, v in panels.items()}
    decisions = {}
    comparisons = {}
    for j in JUDGES:
        assert paired_gains(panels, j) == totals["gains"][j]

        def get(k, metric="DA"):
            return values[k][j][metric]["value"] if k in values else None

        decisions[j] = result(get("dit"), get("dit", "MR"), get("baseline"))
        comparisons[j] = where(get("dit"), get("text"), get("baseline"))
    assert totals["claims"] == {"M3": claim(decisions), "M3-where": claim(comparisons)}
    if "dit" in panels:
        from src import judge

        pres = M3 / "preservation"
        votes = read_jsonl(pres / "judgments.jsonl")
        drift = read_jsonl(pres / "drift.jsonl")
        gens = {r["id"]: r for r in read_jsonl(pres / "generations.jsonl")}
        assert len(votes) == 40 and len(drift) == 20
        assert len(gens) == 60
        assert {r["prompt"]["id"] for r in votes + drift if r["seed"] == 1729} == set(gens)
        for r in votes + drift:
            g = gens[r["prompt"]["id"]]
            assert g["prompt"] == r["prompt"] and g["sha256"] == r["video_sha256"]
            assert g["model"] == read(M3 / "dit/selection.json")["model"] and g["seed"] == 1729
        for r in votes:
            assert judge.question(r["prompt"]) == r["question"]
            assert all(r[k] == v for k, v in judge.vote(r["probabilities"]).items())
        summary = read(pres / "summary.json")
        for k in ("clean", "label"):
            assert sum(r[k] == r["prompt"]["expected_clean"] for r in votes) == summary[k]["hits"]
            visible = sum(r[k] != judge.INVISIBLE for r in votes)
            assert visible == summary[k]["visible"]
            assert summary[k]["CA"] == (summary[k]["hits"] / visible if visible else None)
        if summary["label"]["visible"]:
            assert summary["drop"] == summary["clean"]["CA"] - summary["label"]["CA"]
            assert summary["passed"] == (summary["drop"] <= 0.05 + 1e-12)
        assert abs(sum(r["ssim"] for r in drift) / 20 - summary["ssim"]) < 1e-12
    launches = failures = 0
    for ledger in [
        ROOT / "collection/launches.jsonl",
        ROOT / "M2/fix/launches.jsonl",
        *M3.rglob("launches.jsonl"),
    ]:
        rows = read_jsonl(ledger)
        started = {r["launch"] for r in rows if "command" in r}
        ended = {r["launch"] for r in rows if "exit_code" in r}
        assert started == ended and len(rows) == 2 * len(started)
        assert all((ledger.parent / "logs" / (key + ".log")).stat().st_size for key in started)
        assert all(len(r["gpus"]) == 8 for r in rows if "command" in r)
        launches += len(started)
        failures += sum(bool(r.get("exit_code")) for r in rows)
    report = dict(
        registration=REG,
        baseline=100,
        phrasing=240,
        collection=3000,
        retained=retained,
        balanced=2 * retained,
        dev=320,
        evaluation={k: len(v) for k, v in panels.items() if k != "baseline"},
        preservation=60 if "dit" in panels else 0,
        gpu_launches=launches,
        nonzero_exits=failures,
        results_sha256=file_hash(M3 / "result.json"),
    )
    print(report)
    write_json(M3 / "audit.json", report)


if __name__ == "__main__":
    main()
