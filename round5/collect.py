"""Verify per-job sidecars, checksums, and recomputed measurements before merging shards."""

import sys
from .core import *
from round4.collect import verify_crop


def complete(stage):
    _, jobs = get(stage)
    return all(fpath(stage, p).is_file() for p in jobs)


def collect(stage):
    c, jobs = get(stage)
    out = ROOT / stage
    gens = []
    clips = []
    measure = []
    vlm = []
    masks = []
    crops = []
    if c["mode"] == "color":
        from src.replica_judge import check

        bands = None if c.get("animal") else clean(c["exp"])["judge"]["bands"]
    elif c["mode"] == "motion":
        from motion.m1 import primary, aggregate
    for job0 in jobs:
        obj = read(fpath(stage, job0))
        g, s = obj["generation"], obj["score"]
        assert (
            g == read(fpath(stage, job0, "videos"))
            and g["job"] == job0
            and g["registration"] == REG
        )
        assert g["config_sha256"] == digest(c) and g["encoder_sha256"] == c["encoder_sha256"]
        assert g["video_sha256"] == file_hash(g["video"]) and g["checks"]["frames"] == 33
        assert g["state"] == stage and g["adapter"] == c["adapter"] and g["seed"] == job0["seed"]
        if c["mode"] == "motion":
            assert all(
                s[k] == v for k, v in {**primary(s["track"]), **aggregate(s["steps"])}.items()
            )
            measure.append(
                dict(
                    id=g["id"], sha256=g["video_sha256"], track=s.pop("track"), steps=s.pop("steps")
                )
            )
            clips.append(
                dict(
                    **job0,
                    direction=job0["prompt"]["direction"],
                    **s,
                    video=g["video"],
                    sha256=g["video_sha256"],
                    state=stage,
                    adapter=c["adapter"],
                    config_sha256=g["config_sha256"],
                    utc=g["utc"],
                    registration=REG,
                )
            )
            continue
        if c["mode"] == "color":
            check(g, c, s)
            if not c.get("animal"):
                assert s["scene_bands"] == bands
                assert set(s["primary"]["hue_counts"]) == {"saturated", *s["scene_bands"]}
            verify_crop(g, obj["clip"], c)
            if c["selection"]:
                assert g["utc"] >= read(c["lock"])["utc"]
        group = [g["prompt"], *job0.get("aliases", [])]
        for p in group:
            assert p["text"] == g["prompt"]["text"] and p["object"] == g["prompt"]["object"]

            props = dict(prompt=p, id=p["id"], state=stage, video=g["video"])
            gens.append(dict({k: v for k, v in g.items() if k != "job"}, **props))
            if c["mode"] == "color":
                base = {k: v for k, v in s.items() if k not in ["primary", "secondary"]}
                if "primary" in s:
                    vlm.append({**props, **base, **s["primary"]})
                masks.append({**props, **base, **s["secondary"]})
                crops.append({**props, **base, **obj["clip"]})
    if c["mode"] == "color" and not c.get("animal"):
        assert clean(c["exp"])["judge"]["bands"] == bands
    if clips:
        write_jsonl(out / "clips.jsonl", clips)
        for i in range(0, len(measure), 120):
            write_jsonl(out / "measurements" / f"{i:04}.jsonl", measure[i : i + 120])
    if gens:
        assert len(gens) == len(set((g["id"], g["seed"]) for g in gens))
        write_jsonl(out / "generations.jsonl", gens)
        if vlm:
            write_jsonl(out / "judgments.jsonl", vlm)
        assert len(vlm) == len(crops) == len(masks) == len(gens)
        write_jsonl(out / "clip.jsonl", crops)
        if masks:
            if len(masks) > 750:
                for i in range(0, len(masks), 150):
                    write_jsonl(out / "masks" / f"{i:04}.jsonl", masks[i : i + 150])
            else:
                write_jsonl(
                    out / ("detector.jsonl" if c.get("animal") else "mask_judgments.jsonl"), masks
                )
    print(stage, len(jobs), "verified", len(clips) or len(gens), "records", flush=True)
    return clips or gens


if __name__ == "__main__":
    for name in sys.argv[1:]:
        collect(name)
