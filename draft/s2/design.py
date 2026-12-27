"""The first 124 frames are taken directly from the immutable earlier MP4s."""

import hashlib
from draft.design import W, H, FPS, DIRS, EDGE, DROP, G, Path, math, os, read, save, sha, utc
from draft.a1.design import PRE, OUT as AMENDED

REG = "c998b7a0604bcc946b5b6a4aeaa22ff0f726a6c4"
assert (
    sha("provenance/draft_stage2.md")
    == "4749c1db6cf1b59036b022cd5414da24e8cff19b0d0caf085092fa11371992ac"
)
N = 158
BASE = Path("draft/s2")
OUT = Path("draft/results/s2")
LOCAL = Path("draft/local/s2")
RAM = Path("/dev/shm/videodit-s2-c998b7a")
SRC = LOCAL / "SolarRenderer"


def jobs():
    for folder, task in [(AMENDED, "motion"), (PRE, "shadow")]:
        hashes = {r["id"]: r["video_sha256"] for r in read(folder / "plain/scores.jsonl")}
        for r in read(folder / "cases.jsonl"):
            if r["panel"] == "plain" and r["task"] == task:
                yield dict(
                    r,
                    id="s2-" + r["id"],
                    source=r["id"],
                    prefix=str(folder / "drafts" / (r["id"] + ".mp4")),
                    prefix_sha256=hashes[r["id"]],
                    frames=N,
                    fps=FPS,
                    width=W,
                    height=H,
                    normal=r["m"] == 1 if task == "motion" else r["d"] == 0,
                )


def media(r):
    return LOCAL / "structures" / (r["id"] + ".mp4")


def position(r, f, side):
    from draft.design import pos as shadow
    from draft.a1.design import pos as motion

    c = r["camera"]
    y, z = (motion if r["task"] == "motion" else shadow)(c, f, r["m"] if side == r["side"] else 1.0)
    ppm = W / c["width"]
    el = math.radians(c["elevation"])
    return (
        W / 2 + (-1 if side == "left" else 1) * ppm * c["separation"] / 2,
        H / 2 + ppm * (c["center"] - y * math.sin(el) - z * math.cos(el)),
        c["radius"] * ppm,
    )


def plan():
    items = list(jobs())
    assert len(items) == len({r["id"] for r in items}) == 48
    assert all(sha(r["prefix"]) == r["prefix_sha256"] for r in items)
    save(OUT / "cases.jsonl", items)


if __name__ == "__main__":
    plan()


def script_hashes():
    files = [BASE / x for x in ["track.py", "measure.py", "design.py", "score.py"]]
    files += list(
        map(
            Path,
            [
                "draft/track.py",
                "src/grounded_masks.py",
                "draft/evaluate.py",
                "draft/a1/statistics.py",
            ],
        )
    )
    return {str(p): sha(p) for p in files}


def inputs(phase):
    assert phase in ["drafts", "normal", "errors"]
    items = list(jobs())
    if phase == "drafts":
        return items
    assert read(OUT / "drafts/summary.json")["passed"]
    assert read(OUT / "measurement_lock.json")["code"] == script_hashes()
    data = read(OUT / "inputs.jsonl")
    allowed = (
        {"motion", "shadow"}
        if phase == "normal"
        else {t for t, r in read(OUT / "normal/gate.json").items() if r["passed"]}
    )
    cases = {r["id"]: r for r in items}
    return [
        dict(cases[p["structure"]], **p)
        for p in data
        if cases[p["structure"]]["normal"] == (phase == "normal")
        and cases[p["structure"]]["task"] in allowed
    ]


def output_video(ident):
    return LOCAL / "videos" / (ident + ".mp4")
