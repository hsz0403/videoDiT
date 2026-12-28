"""Tuning and one-shot test panels. Never expose reference trajectories to a worker."""

from .design import *
from .jobs import run
from .ruler import score
from collections import Counter
import sys


def hashes():
    files = [
        BASE / x
        for x in (
            "design.py",
            "limits.py",
            "track.py",
            "ruler.py",
            "check.py",
            "jobs.py",
            "scene.py",
            "render.py",
            "blender.sh",
        )
    ]
    files += [
        Path(f)
        for f in ("draft/track.py", "draft/a1/scene.py", "src/grounded_masks.py", "draft/launch.py")
    ]
    files += [
        OUT / f for f in ("scenes.jsonl", "projections_grey.jsonl", "projections_depth.jsonl")
    ]
    return {str(p): sha(p) for p in files}


def freeze(tune):
    assert read(OUT / tune / "gate.json")["panel"] == "tune"
    assert not (OUT / "test" / "scores.jsonl").exists()
    save(
        OUT / "ruler_lock.json",
        dict(
            registration=REG,
            utc=utc(),
            hashes=hashes(),
            tuning=tune,
            tuning_scores=sha(OUT / tune / "scores.jsonl"),
            panels=["grey", "texture"],
            pass_each_side_and_panel=0.95,
            min_per_kind_and_side=11,
        ),
    )


def frozen():
    assert read(OUT / "ruler_lock.json")["hashes"] == hashes()


def observe(phase, jobs):
    byfmt = {
        f: {x["id"]: x["frames"][0][0] for x in read(OUT / f"projections_{f}.jsonl")}
        for f in ("grey", "depth")
    }
    queue = []
    for job in jobs:
        x, y, r = byfmt["grey" if job["format"] == "grey" else "depth"][job["scene"]][:3]
        queue.append(
            dict(
                key=job["key"],
                file=job["file"],
                sha256=job["sha256"],
                box=[x - r, y - r, x + r, y + r],
            )
        )
    tracks = run(phase, queue, "track")
    assert all(
        v["box0"] == q["box"] and v["video_sha256"] == q["sha256"]
        for v, q in zip(tracks, queue, strict=True)
    )
    results = score(jobs, tracks)
    save(OUT / phase / "tracks.jsonl", tracks)
    save(OUT / phase / "scores.jsonl", results)
    return results


def validation(phase):
    panel = "tune" if phase.startswith("tune") else "test"
    if panel == "test":
        assert phase == "test"
        frozen()
        assert not (OUT / phase / "gate.json").exists()
    else:
        assert not (OUT / "ruler_lock.json").exists()
    manifest = read(OUT / panel / "renders.jsonl")
    jobs = []
    for r in manifest:
        for fmt in ("grey", "texture"):
            jobs.append(
                dict(
                    key=f"{phase}-{fmt}-{r['id']}",
                    scene=r["scene"],
                    side=r["side"],
                    format=fmt,
                    file=str(video(fmt, r["id"])),
                    sha256=r[fmt]["sha256"],
                )
            )
    results = observe(phase, jobs)
    gate = dict(panel=panel, by_format={}, passed=True if panel == "test" else None)
    for fmt in ("grey", "texture"):
        table = {}
        for side in PAIR:
            values = [r for r in results if r["format"] == fmt and r["side"] == side]
            bykind = {k: sum(r["success"] for r in values if r["kind"] == k) for k in KINDS}
            hits = sum(bykind.values())
            assert (
                len(values) == len({r["scene"] for r in values}) == (14 if panel == "tune" else 84)
            )
            table[side] = dict(total=len(values), success=hits, kinds=bykind)
            if panel == "test":
                gate["passed"] &= hits >= 0.95 * len(values) and min(bykind.values()) >= 11
            print(fmt, side, hits, len(values), bykind, flush=True)
        gate["by_format"][fmt] = table
    save(OUT / phase / "gate.json", gate)
    print("DONE", phase, gate["passed"], flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "freeze":
        freeze(sys.argv[2])
    else:
        validation(sys.argv[1])
