"""Frozen Stage 3 tracking and ruler, with the Stage 5 REAL FIX and RIGHT checks."""

from .design import *
from .pool import run
from draft.s3.ruler import measure, points


def job(phase, arm, adapter, s, group, k, depth, text):
    i = s["id"]
    clip = i + "-" + k
    assert 80 <= len(text.split()) <= 120 and depth[clip]["scene"] == i
    return dict(
        key=f"{phase}-{arm}-{group}-{clip}",
        arm=arm,
        group=group,
        scene=i,
        clip=clip,
        kind=k,
        side="RIGHT" if k == "RIGHT" else "WRONG",
        seed=s["seed"],
        text=text,
        depth_sha256=depth[clip]["sha256"],
        scale=1.0,
        adapter=adapter,
    )


def plane_height(s, px, py):
    # Perspective ray for a measured image centre, intersected with the y=0 plane.
    a, b = radians(s["azimuth"]), radians(s["elevation"])
    cx, cy, cz = s3.camera(s)
    f = 832 * s["focal"] / 36
    u, v = (px - 416) / f, (240 - py) / f
    dy = u * sin(a) + v * cos(a) * sin(b) + cos(a) * cos(b)
    assert dy > 0
    dz = v * cos(b) - sin(b)
    return cz - cy * dz / dy


def right(s, track):
    p = points(track)
    assert len(p) == 80 and track["fps"] == 16
    d = []
    height = []
    nvis = 0
    t0 = s["event"] + s["t1"]
    t2 = t0 + 2 * s["t1"] * s["e"]
    for i, q in enumerate(p):
        t = i / 16
        a = projection(s, "RIGHT", t, 832, 480)
        nvis += int(a[4])
        if q is None:
            continue
        if a[4]:
            d.append(math.dist(q[:2], a[:2]) / a[2])
        if t0 <= t <= t2 and a[4]:
            height.append([i, plane_height(s, *q[:2]) - s["r"]])
    m = median(d) if d else None
    h = max(0, max(x[1] for x in height)) if height else None
    return dict(
        median_right_r=m,
        visible=nvis,
        visible_found=len(d),
        e=s["e"],
        rebound_m=h,
        rebound_observations=height,
        bounciness=sqrt(h / s["h"]) if h is not None else None,
        within_half=m is not None and m <= 0.5,
    )


def score(r, s, rec):
    if r["kind"] == "RIGHT":
        return right(s, rec)
    a, grid = reference(s, r["kind"])
    x = measure(a, rec, grid)
    x["real_fix"] = (
        x["category"] == "FIXED" and x["median_right_r"] is not None and x["median_right_r"] <= 1
    )
    return x


def execute(phase, rows, split="test"):
    release()
    assert len(rows) == len({x["key"] for x in rows})
    dest = OUT / phase
    save(dest / "requests.jsonl", rows)
    scenes = {s["id"]: s for s in read(scene_file(split))}
    gen = run(phase, "generate", rows)
    items = []
    for r, g in zip(rows, gen, strict=True):
        assert (
            r["key"] == g["key"]
            and g["text_sha256"] == digest(r["text"])
            and sha(output(r["key"])) == g["video_sha256"]
        )
        x, y, rad = projection(scenes[r["scene"]], "RIGHT", 0, 832, 480)[:3]
        items.append(
            dict(key=r["key"], box=[x - rad, y - rad, x + rad, y + rad], sha256=g["video_sha256"])
        )
    tracks = run(phase, "track", items)
    scores = []
    for r, g, t in zip(rows, gen, tracks, strict=True):
        assert r["key"] == t["key"] and g["video_sha256"] == t["video_sha256"]
        data = score(r, scenes[r["scene"]], t)
        scores.append(
            dict(
                **{k: v for k, v in r.items() if k not in ("text", "scale")},
                **data,
                video_sha256=g["video_sha256"],
                generation_seconds=g["seconds"],
                track_seconds=t["seconds"],
            )
        )
    save(dest / "scores.jsonl", scores)
    return scores
