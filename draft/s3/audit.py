"""Verify registrations, paired inputs, counts, coverage, ordering, timings and publishable logs.
Reads existing observations only. Never invokes the tracker, generator or ruler.
"""

from .check import frozen
from .design import *
from .jobs import idle
from .analysis import decide
from .release import MODELS, REV, SETTINGS
from collections import Counter
import hashlib, sys, datetime


def scene_checks():
    frozen()
    reg = read(OUT / "ruler_lock.json")
    assert reg["registration"] == REG and reg["tuning_scores"] == sha(OUT / "tune/scores.jsonl")
    inf = read(OUT / "inference_lock.json")
    assert all(sha(BASE / k) == v for k, v in inf["files"].items())
    assert inf["prompts"] == sha(OUT / "prompts.jsonl")
    scenes = {r["id"]: r for r in read(OUT / "scenes.jsonl")}
    prompts = {r["scene"]: r for r in read(OUT / "prompts.jsonl")}
    assert len(scenes) == len(prompts) == len(set(s["seed"] for s in scenes.values())) == 98
    assert set(scenes) == set(prompts)
    assert read(OUT / "text_checks.json")["pass_all"]
    metadata = {}
    for panel, n in (("tune", 2), ("test", 12)):
        rows = [s for s in scenes.values() if s["panel"] == panel]
        assert len(rows) == 7 * n
        for k in KINDS:
            sub = [s for s in rows if s["kind"] == k]
            assert {s["look"] for s in sub} == set(range(1, n + 1))
            assert Counter(s["sign"] for s in sub) == {-1: n // 2, 1: n // 2}
            for s in sub:
                assert (s["kind"] in TAUGHT) == s["taught"]
                assert 0.3 <= s["r"] <= 0.42 and 0.9 <= s["v"] <= 1.5 and 1.7 <= s["event"] <= 2.4
                assert (
                    6 <= s["elevation"] <= 16 and abs(s["azimuth"]) <= 25 and 35 <= s["focal"] <= 50
                )
                assert 45 <= project(s, bodies(s, "RIGHT", s["event"])[0], 1344, 768)[2] <= 80
                p = prompts[s["id"]]
                assert p["seed"] == s["seed"] and p["sides"] == list(PAIR)
                assert 80 <= len(p["text"].split()) <= 120 and sha(p["b_file"]) == p["b_sha256"]
        clips = read(OUT / panel / "renders.jsonl")
        assert len(clips) == 14 * n and {(c["scene"], c["side"]) for c in clips} == {
            (s["id"], t) for t in PAIR for s in rows
        }
        for c in clips:
            for kind in FORMAT:
                v = c[kind]
                assert tuple(v[a] for a in ("width", "height", "fps", "frames")) == FORMAT[kind]
                if kind != "texture":
                    assert sha(video(kind, c["id"])) == v["sha256"]
            assert 0 < c["depth"]["inv_min"] < c["depth"]["inv_max"]
            metadata[c["id"]] = c
    for kind in ("grey", "depth"):
        ps = read(OUT / f"projections_{kind}.jsonl")
        assert set(scenes) == {p["id"] for p in ps}
        for p in ps:
            *_, fps, n = FORMAT[kind]
            assert len(p["frames"]) == n
            assert sum(r[2] for r in p["frames"]) >= math.ceil(0.6 * fps)
            assert not any(r[2] for r in p["frames"][5 * fps :])
            assert p["frames"][0][0] == p["frames"][0][1]
    assert (
        min(l.split()[0] for l in (OUT / "test/render.log").read_text().splitlines()[1:])
        > reg["utc"]
    )
    return scenes, prompts, metadata


def audit(last):
    scenes, prompts, metadata = scene_checks()
    if last == "inputs":
        print(
            "98 scenes. Checked 392 public draft hashes, grids, paired prompts, split and timing."
        )
        return
    phases = ["tune", "test"]
    if last != "test":
        assert read(OUT / "test/gate.json")["passed"]
        phases += ["pilot13"]
        if last.endswith("14"):
            phases += ["pilot14"]
        if last.startswith("final"):
            phases += [last]
    total = 0.0
    reports = {}
    end = ""
    for phase in phases:
        d = OUT / phase
        scores = read(d / "scores.jsonl")
        tracks = read(d / "tracks.jsonl")
        count = (
            56
            if phase == "tune"
            else 336 if phase == "test" else 14 if phase.startswith("pilot") else 168
        )
        assert count == len(scores) == len(tracks) == len(set(x["id"] for x in scores))
        generation = read(d / "generation.jsonl") if phase not in ("tune", "test") else []
        logs = {}
        for mode in ["generate", "track"] if generation else ["track"]:
            workers = read(d / (mode + "_launches.jsonl"))
            assert end < min(r["start"] for r in workers)
            end = max(r["end"] for r in workers)
            logs[mode] = {a["launch"]: a for a in workers}
            for r in workers:
                assert r["idle"] == idle(r["gpus"]) and r["device"] in r["idle"]
                seconds = (
                    datetime.datetime.fromisoformat(r["end"])
                    - datetime.datetime.fromisoformat(r["start"])
                ).total_seconds()
                assert abs(r["seconds"] - seconds) < 0.001
                total += r["seconds"]
            assert Counter(i for w in workers if w["exit_code"] == 0 for i in w["jobs"]) == Counter(
                s["id"] for s in scores
            )
        for j, (s, t) in enumerate(zip(scores, tracks, strict=True)):
            i = s["id"]
            scene = scenes[s["scene"]]
            assert scene["kind"] == s["kind"] and s["seed"] == scene["seed"]
            assert t["key"] == i and t["frames"] == 5 * t["fps"] == len(t["trace"])
            assert i in logs["track"][t["launch"]]["jobs"]
            assert t["video_sha256"] == s["video_sha256"]
            assert s["followed"] == (
                s["category"] == "FIXED"
                and s["median_right_r"] is not None
                and s["median_right_r"] <= 0.5
            )
            assert s["success"] == (
                s["followed"] if s["side"] == "RIGHT" else s["category"] == "KEPT"
            )
            assert (
                0 <= s["clear_found"] <= s["clear_frames"]
                and 0 <= s["pre_found"] <= s["pre_frames"]
            )
            rec = metadata[s["scene"] + "-" + s["side"]]
            if not generation:
                assert rec[s["format"]]["sha256"] == s["video_sha256"]
            else:
                g = generation[j]
                assert g["key"] == i and g["video_sha256"] == s["video_sha256"] and g["verified"]
                assert g["scene"] == s["scene"] and g["side"] == s["side"]
                assert g["settings"] == SETTINGS and g["code_revision"] == REV
                assert i in logs["generate"][g["launch"]]["jobs"]
                assert g["revision"] == MODELS[g["model"]] and g["worker_sha256"] == sha(
                    BASE / "vace.py"
                )
                assert g["depth_sha256"] == rec["depth"]["sha256"]
                assert g["seed"] == s["seed"]
                assert (
                    g["text_sha256"]
                    == hashlib.sha256(prompts[s["scene"]]["text"].encode()).hexdigest()
                )
        if phase == "test":
            cols = read(d / "gate.json")
            flags = []
            for f in ("grey", "texture"):
                for side in PAIR:
                    group = [s for s in scores if s["side"] == side and s["format"] == f]
                    assert len(group) == 84
                    success = {k: sum(s["success"] for s in group if s["kind"] == k) for k in KINDS}
                    assert cols["by_format"][f][side]["kinds"] == success
                    flags.append(sum(success.values()) >= 80 and min(success.values()) >= 11)
            assert cols["passed"] == all(flags)
        if phase.startswith("pilot"):
            assert all(
                s["side"] == "RIGHT" and scenes[s["scene"]]["panel"] == "tune" for s in scores
            )
            hits = sum(s["followed"] for s in scores)
            sel = read(d / "selection.json")
            assert sel["followed"] == hits and sel["selected"] == (
                "1.3B" if phase == "pilot13" and hits >= 11 else "14B"
            )
        if phase.startswith("final"):
            assert all(scenes[s["scene"]]["panel"] == "test" for s in scores)
            selected = read(OUT / "pilot13/selection.json")["selected"]
            assert {g["model"] for g in generation} == {selected}
            assert read(d / "decision.json") == dict(model=selected, **decide(scores))
        reports[phase] = dict(
            clips=count,
            launches={k: len(v) for k, v in logs.items()},
            hashes={
                p.name: sha(p)
                for p in sorted(d.glob("*"))
                if p.is_file() and p.name != "audit.json"
            },
        )
    assert abs(read(OUT / last / "cost.json")["gpu_hours"] - total / 3600) < 1e-8
    save(
        OUT / last / "audit.json",
        dict(
            verified=True,
            scenes=len(scenes),
            draft_hashes=392,
            gpu_hours=total / 3600,
            registration=REG,
            observer_lock=sha(OUT / "ruler_lock.json"),
            inference_lock=sha(OUT / "inference_lock.json"),
            phases=reports,
        ),
    )
    print(
        last,
        "verified",
        sum(x["clips"] for x in reports.values()),
        "observations",
        round(total / 3600, 4),
        "GPU h",
    )


if __name__ == "__main__":
    audit(sys.argv[1])
