"""Cross-check clip identities, stage order and denominators without access to generated media."""

from .design import *
import csv, sys
from draft.a1.statistics import summarize
from .weights import SOLAR, ADAPTER


def audit(final):
    lock = read(OUT / "measurement_lock.json")
    cases = read(OUT / "cases.jsonl")
    assert list(jobs()) == cases and len(cases) == 48
    assert lock["code"] == script_hashes() and lock["structures"] == sha(OUT / "structures.jsonl")
    structures = read(OUT / "structures.jsonl")
    assert all(x["frames"] == 158 and x["original_rgb_identical"] for x in structures)
    assert {r["id"] for r in structures} == {r["id"] for r in cases}
    assert len({r["seed"] for r in read(OUT / "inputs.jsonl")}) == 12
    captions = read(OUT / "captions.json")["checks"]
    assert len(captions) == 12 and all(
        350 <= r["description_words"] <= 500 and sha(r["file"]) == r["sha256"] for r in captions
    )
    assert all(sha(r["prefix"]) == r["prefix_sha256"] for r in cases)
    assert read(OUT / "drafts/summary.json")["passed"]
    assert min(x["start"] for x in read(OUT / "drafts/launches.jsonl")) > lock["utc"]
    assert max(x["end"] for x in read(OUT / "drafts/launches.jsonl")) < min(
        x["start"] for x in read(OUT / "normal/generation_launches.jsonl")
    )
    gate = read(OUT / "normal/gate.json")
    passed = {k for k, v in gate.items() if v["passed"]}
    phases = ["drafts", "normal"] + (["errors"] if final and passed else [])
    loads = {}
    details = {}
    sessions = {}
    for phase in phases:
        dest = OUT / phase
        plan = inputs(phase)
        scores = read(dest / "scores.jsonl")
        tracks = read(dest / "tracks.jsonl")
        obs = read(dest / "observations.jsonl")
        assert len(scores) == len(plan) == len({r["id"] for r in scores})
        assert all(rec["exit_code"] == 0 for rec in read(dest / "launches.jsonl"))
        details[phase] = len(scores)
        if phase == "drafts":
            outputs = {r["id"]: r["sha256"] for r in structures}
        else:
            gen = read(dest / "generation.jsonl")
            enc = read(dest / "encoding.jsonl")
            launches = read(dest / "generation_launches.jsonl")
            for item in launches:
                key = str(item["device"])
                counts = loads.setdefault(key, [0, 0])
                counts[0] += item["encoder_loads"]
                counts[1] += item["renderer_loads"]
                assert item["code"] == sha(BASE / "generate.py")
                assert item["release"] == SOLAR and item["adapters"] == ADAPTER
                gpu = next(g for g in item["gpus"] if g["index"] == item["device"])
                assert gpu["utilization"] < 5 and gpu["free_MiB"] >= 142000
                if "phase_driver_sha256" in item:
                    assert item["phase_driver_sha256"] == sha(BASE / "continue_errors.py")
                sessions[(phase, item["launch"])] = item
            assert len(gen) == len(enc) == len(plan) + int(phase == "normal")
            assert sum(len(a["jobs"]) for a in launches) == len(gen)
            assert {x["id"] for x in gen} == {j for a in launches for j in a["jobs"]}
            for g, e in zip(gen, enc, strict=True):
                assert g["rgb_verified"] and not g["causal"] and g["steps"] == 4
                assert (g["frames"], g["width"], g["height"], g["fps"]) == (158, 1344, 768, 24)
                assert not e["first_frame"] and e["full_clip"] and e["latent_frames"] == 47
                assert g["launch"] == e["launch"] and g["structure"] == e["structure"]
                worker = sessions[(phase, g["launch"])]
                assert g["id"] in worker["jobs"]
                assert worker["start"] <= e["start"] <= e["end"] <= g["start"] <= g["end"] <= worker["end"]
                assert g["id"] == e["id"] and g["text_sha256"] == e["text_sha256"]
                assert e["structure_sha256"] == next(
                    c["sha256"] for c in structures if c["id"] == g["structure"]
                )
            if phase == "normal":
                assert gen[0]["seed"] == gen[1]["seed"] and gen[1]["id"] == gen[0]["id"] + "-repeat"
                assert gen[:2] == read(dest / "first_pair.jsonl")
                assert (
                    gen[0]["rgb_sha256"] == gen[1]["rgb_sha256"]
                    and read(dest / "repeat.json")["mae_rgb8"] == 0
                )
                del gen[1]
            else:
                assert min(r["start"] for r in enc) > max(
                    r["end"] for r in read(OUT / "normal/launches.jsonl")
                )
                assert len(gen) == 36 * len(passed) and {s["task"] for s in scores} == passed
            for g, r in zip(gen, plan, strict=True):
                assert (
                    g["id"] == r["id"]
                    and g["seed"] == r["seed"]
                    and g["text_sha256"] == sha(r["text"])
                )
            outputs = {r["id"]: r["video_sha256"] for r in gen}
        for r, t, o, s in zip(plan, tracks, obs, scores, strict=True):
            assert r["id"] == t["id"] == o["id"] == s["id"]
            assert outputs[r["id"]] == s["video_sha256"] == o["video_sha256"] == t["video_sha256"]
            assert t["frames"] == N and all(len(t["tracks"][side]) == N for side in DIRS)
            assert s["valid"] == o["valid"] and s["value"] == o["value"]
            assert s["control_shadow_deviation"] == o.get("control_from_draft_deg")
            if s["measured"] and not r["normal"]:
                x = (
                    (1 - s["value"]) / (1 - r["m"])
                    if r["task"] == "motion"
                    else s["value"] / r["d"]
                )
                assert s["share"] == x and s["category"] == (
                    "KEPT" if x >= 0.7 else "FIXED" if x <= 0.3 else "BETWEEN"
                )
            else:
                assert s["share"] is None
                if not s["valid"]:
                    assert s["category"] == "INVALID"
                elif not s["measured"]:
                    assert s["category"] == "LOST"
                else:
                    normal = 0.8 <= s["value"] <= 1.2 if r["task"] == "motion" else s["value"] <= 30
                    assert s["category"] == ("NORMAL" if normal else "ABNORMAL")
        if phase == "normal":
            for task, bar in gate.items():
                sub = [s for s in scores if s["task"] == task]
                assert len(sub) == 12 and len({x["seed"] for x in sub}) == 12
                assert bar["normal"] == sum(x["category"] == "NORMAL" for x in sub)
                assert bar["passed"] == (bar["normal"] >= 9)
                assert read(dest / "statistics.json")[task] == summarize(sub, True)[0]
        if phase == "errors":
            results = read(dest / "statistics.json")
            assert ("endpoint_comparison" in results) == (len(passed) == 2)
            for task in passed:
                for value in [0.5, 0, -1] if task == "motion" else [45, 90, 180]:
                    sub = [s for s in scores if s["task"] == task and s["truth"] == value]
                    key = ("m" if task == "motion" else "d") + f" = {value:g}"
                    assert len(sub) == 12 and results[key] == summarize(sub, False)[0]
    assert all(v == [1, 1] for v in loads.values())
    if final and (OUT / "reassignment.json").exists():
        change = read(OUT / "reassignment.json")
        logs = read(OUT / "workers.jsonl")
        assert len(logs) == len(sessions)
        assert {(x["phase"], x["launch"]) for x in logs} == set(sessions)
        assert change["already_encoded_errors"] == 0 and change["scheduled"] == details["errors"]
        for log in logs:
            r = sessions[(log["phase"], log["launch"])]
            assert log["exit_code"] == (-15 if log["launch"] == change["previous"] else 0)
            assert log["verified_outputs"] == len(r["jobs"]) and log["seconds_charged"] == r["seconds"]
            assert log["phase_end"] == r["end"] <= log["exit_observed"]
    trace = list(csv.DictReader((OUT / "normal/control_drops.csv").open()))
    motion = {r["id"]: r["structure"] for r in inputs("normal") if r["task"] == "motion"}
    assert len(trace) == 324 and {(x["id"], int(x["frame"])) for x in trace} == {
        (i, n) for i in motion for n in range(104, 131)
    }
    drops = {
        r["id"]: r["control"].get("drop_m", [None] * N)
        for phase in ["drafts", "normal"]
        for r in read(OUT / phase / "observations.jsonl")
    }
    for x in trace:
        i = x["id"]
        for col, k in [("draft_m", motion[i]), ("output_m", i)]:
            assert (float(x[col]) if x[col] else None) == drops[k][int(x["frame"])]
        if x["output_m"] and x["draft_m"]:
            assert float(x["output_minus_draft_m"]) == float(x["output_m"]) - float(x["draft_m"])
        else:
            assert not x["output_minus_draft_m"]
    rec = dict(
        verified=True,
        measurements=details,
        extra_seed_repeats=1,
        paired_drop_rows=len(trace),
        loads_by_device=loads,
        eligible_sets=sorted(passed),
        measurement_lock_sha256=sha(OUT / "measurement_lock.json"),
        artifacts={
            str(p.relative_to(OUT)): sha(p)
            for phase in phases
            for p in sorted((OUT / phase).glob("*"))
            if p.is_file() and p.name != "audit.json"
        },
    )
    if final:
        save(OUT / "audit.json", rec)
    print("Checked", details, "loads", loads, "eligible", sorted(passed))


if __name__ == "__main__":
    audit(sys.argv[1] == "final")
