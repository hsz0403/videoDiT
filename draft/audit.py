"""Read-only evidence checks. Never run tracking or judge a frame."""

from .design import *
from .evaluate import join, stats, verify_freeze
from collections import Counter


def audit(panel):
    root = OUT / panel
    cases = [x for x in jobs() if x["panel"] == panel]
    runs = read(root / "launches.jsonl")
    assert all(r["exit_code"] == 0 and r["tracker_sha256"] == sha(BASE / "track.py") for r in runs)
    intended = Counter(r["id"] for r in cases)
    observed = Counter(i for r in runs for i in r["jobs"])
    archive = OUT.parent / "layout_precheck" / panel
    initial = read(archive / "render.jsonl")
    assert {r["id"]: r["sha256"] for r in initial if "-s" in r["id"]} == {
        r["id"]: r["sha256"] for r in read(root / "render.jsonl") if "-s" in r["id"]
    }
    assert all(observed[k] == 1 for k in intended)
    if panel == "test":
        assert not (archive / "tracks.jsonl").exists() and observed == intended
    else:
        # Original development workers include the now retired motion jobs.
        retired = Counter(r["id"] for r in initial if "-m" in r["id"])
        assert observed - intended in (retired, Counter())
        old = {r["id"]: r for r in read(archive / "tracks.jsonl")}
        assert all(t == old[t["id"]] for t in read(root / "tracks.jsonl") if "-s" in t["id"])
    render = read(root / "render.jsonl")
    tracks = read(root / "tracks.jsonl")
    obs = read(root / "observations.jsonl")
    scores = read(root / "scores.jsonl")
    for row, g, t, v, s in zip(cases, render, tracks, obs, scores, strict=True):
        assert row["id"] == s["id"] == g["id"] == v["id"] == t["id"]
        assert s["video_sha256"] == t["video_sha256"] == g["sha256"] == v["video_sha256"]
        if panel == "plain" or media(row).exists():
            assert sha(media(row)) == g["sha256"] and media(row).stat().st_size == g["bytes"]
        assert g["exit_code"] == 0 and (g["width"], g["height"], g["fps"], g["frames"]) == (
            W,
            H,
            FPS,
            N,
        )
        assert g["shared_first_frames"] + g["rendered"] == N
        assert g["registration"] == t["registration"] == REG
        (proc,) = [p for p in runs if p["launch"] == t["launch"]]
        assert row["id"] in proc["jobs"] and str(proc["device"]) == t["device"]
        assert g["start"] < g["end"] <= proc["start"] <= t["start"] < t["end"] <= proc["end"]
        assert all([f["frame"] for f in t["tracks"][side]] == list(range(N)) for side in DIRS)
        assert join(row, v) == s
        if s["measured"] and s["task"] == "motion":
            assert abs(v["control_drop"] - 0.8 * v["control"]["landing"]) < 1e-10
            assert abs(v["test_drop"] / v["control_drop"] - s["value"]) < 1e-10
        if s["measured"] and s["task"] == "shadow":
            assert (
                abs(
                    abs((v["control"]["degree"] - v["test"]["degree"] + 180) % 360 - 180)
                    - s["value"]
                )
                < 1e-10
            )
    st = stats(scores)
    if panel == "test":
        lock = verify_freeze()
        assert min(p["start"] for p in runs) > lock["utc"]
        st.update(lock_sha256=sha(OUT / "measurement_lock.json"), passed=st["within_limits"])
    assert st == read(root / "summary.json")
    print(panel, len(cases), "clips verified", flush=True)
    return dict(
        clips=len(cases),
        measured=st["measured"],
        frames=len(cases) * N,
        processes=len(runs),
        gpu_hours=sum(p["seconds"] for p in runs) / 3600,
        tracking_seconds=sum(t["seconds"] for t in tracks),
        render_worker_hours=sum(g["seconds"] for g in render) / 3600,
        hashes={f.name: sha(f) for f in sorted(root.iterdir()) if f.is_file()},
    )


def main():
    assert read(OUT / "cases.jsonl") == list(jobs())
    assert len(list((OUT / "drafts").glob("*.mp4"))) == 48
    assert len(read(OUT / "prompts.jsonl")) == 96
    data = {k: audit(k) for k in ["plain", "tune", "test"]}
    save(
        OUT / "audit.json",
        dict(
            registration=REG,
            panels=data,
            config_sha256=sha(OUT / "design.json"),
            prompt_sha256=sha(OUT / "prompts.jsonl"),
            freeze_sha256=sha(OUT / "measurement_lock.json"),
        ),
    )


if __name__ == "__main__":
    main()
