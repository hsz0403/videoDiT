"""Generate the 16 by 5 flying-toy panel and filter by whole scene."""

from .evaluate import *
import sys


def plan():
    dest = OUT / "train"
    prompts = {r["scene"]: r for r in read(dest / "texts.jsonl")}
    depth = {r["clip"]: r for r in read(dest / "depth.jsonl")}
    rows = []
    for s in read(scene_file("train")):
        if s["explained"]:
            for k in CAUSE:
                rows.append(
                    job(
                        "explained",
                        "base",
                        None,
                        s,
                        "cause",
                        k,
                        depth,
                        prompts[s["id"]]["explained_text"],
                    )
                )
    assert len(rows) == 80
    save(OUT / "explained/requests.jsonl", rows)
    return rows


def gate(scores):
    rows = []
    for i in sorted({r["scene"] for r in scores}):
        clips = {r["kind"]: r["category"] for r in scores if r["scene"] == i}
        assert set(clips) == set(CAUSE)
        rows.append(dict(scene=i, labels=clips, retained=all(x == "KEPT" for x in clips.values())))
    assert len(rows) == 16
    accepted = [r["scene"] for r in rows if r["retained"]]
    return dict(
        scenes=rows, accepted=accepted, count=len(accepted), passed=len(accepted) >= 10, minimum=10
    )


if __name__ == "__main__":
    req = plan()
    if "prepare" not in sys.argv:
        assert (
            len(read(OUT / "train/control_audit.jsonl"))
            == read(OUT / "train/geometry.json")["count"]
        )
        result = gate(execute("explained", req, "train"))
        save(OUT / "explained/gate.json", result)
        print("PART1_DONE", result["count"], result["passed"], flush=True)
