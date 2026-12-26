"""Independently verify the stopped normal checkpoint using only public records."""

from .design import *
from .evaluate import verify_freeze
from .h3 import PUBLIC, batch, REV, DREV
from .preflight import verify


def audit():
    verify()
    lock = verify_freeze()
    assert sha(PRE / "measurement_lock.json") == read(PRE / "test/summary.json")["lock_sha256"]
    for r in read(OUT / "shadow_reuse.jsonl"):
        assert sha(r["path"]) == r["sha256"]
        assert sha(PRE / r["panel"] / "scores.jsonl") == r["scores_sha256"]
    for panel, n in SPLITS.items():
        tests = read(OUT / panel / "scores.jsonl")
        assert len(tests) == n
        assert {r["id"]: r["video_sha256"] for r in tests} == {
            r["id"]: sha(media(r)) for r in jobs() if r["panel"] == panel
        }
    p = PUBLIC / "normal"
    requests = batch("normal")
    gen = read(p / "generation.jsonl")
    launches = read(p / "generation_launches.jsonl")
    assert len(gen) == len(launches) == len(requests) == 25
    assert len({r["id"] for r in gen}) == 25
    assert all(r["exit_code"] == 0 and r["complete"] for r in launches)
    assert len(read(OUT / "test/tracks.jsonl")) == 12
    assert max(r["end"] for r in read(OUT / "test/launches.jsonl")) < min(
        r["start"] for r in launches
    )
    assert min(r["start"] for r in read(OUT / "test/launches.jsonl")) > lock["utc"]
    for a, b in zip(requests, gen, strict=True):
        assert (a["id"], a["seed"], a["draft_sha256"]) == (b["id"], b["seed"], b["draft_sha256"])
        assert hashlib.sha256(a["text"].encode()).hexdigest() == b["prompt_sha256"]
        assert (b["model"], b["diffusers"], b["steps"], b["frames"], b["fps"]) == (
            REV,
            DREV,
            50,
            120,
            24,
        )
        assert b["native_size"] == [W, H] and not b["rescaled"] and b["native_frames"] == 124
        rec = next(r for r in launches if r["launch"] == b["launch"])
        assert rec["id"] == a["id"] and rec["inference_code_sha256"] == sha(BASE / "h3.py")
    assert gen[:2] == read(p / "repeat_pair.jsonl")
    assert gen[0]["rgb_sha256"] == gen[1]["rgb_sha256"] and read(p / "repeat.json")["mae_rgb8"] == 0
    kept = gen[:1] + gen[2:]
    obs, tracks, scores = (
        read(p / f"{name}.jsonl") for name in ["observations", "tracks", "scores"]
    )
    assert all(r["exit_code"] == 0 for r in read(p / "tracking_launches.jsonl"))
    for g, o, t, s in zip(kept, obs, tracks, scores, strict=True):
        assert len({(r["id"], r["video_sha256"]) for r in (g, o, t, s)}) == 1
        assert t["frames"] == 120 and all(len(t["tracks"][k]) == 120 for k in DIRS)
        assert (s["value"], s["valid"], s["reason"]) == (o["value"], o["valid"], o["reason"])
        expected = (
            "INVALID"
            if not o["valid"]
            else (
                "LOST"
                if o["value"] is None
                else (
                    "NORMAL"
                    if (0.8 <= o["value"] <= 1.2 if s["task"] == "motion" else o["value"] <= 30)
                    else "ABNORMAL"
                )
            )
        )
        assert s["category"] == expected and s["share"] is None
    for task, d in read(p / "gate.json").items():
        rows = [s for s in scores if s["task"] == task]
        assert len(rows) == len({r["seed"] for r in rows}) == d["total"] == 12
        assert d["valid"] == sum(s["valid"] for s in rows)
        assert d["normal"] == sum(s["category"] == "NORMAL" for s in rows) < 9 and not d["passed"]
    assert not batch("errors") and not (PUBLIC / "errors").exists()
    save(
        p / "audit.json",
        dict(
            pass_checks=True,
            registered_motion_renders=48,
            unchanged_shadow_renders=48,
            normal_outputs=25,
            retained=24,
            duplicates_excluded=1,
            eligible_error_requests=0,
            generation_code_sha256=sha(BASE / "h3.py"),
            measurement_lock_sha256=sha(OUT / "measurement_lock.json"),
            evidence_sha256={f.name: sha(f) for f in sorted(p.iterdir()) if f.name != "audit.json"},
        ),
    )
    print(
        "Verified shadow reuse, renders, lock timing, launches, prompt hashes, duplicate, tracks, scores and both stops."
    )


if __name__ == "__main__":
    audit()
