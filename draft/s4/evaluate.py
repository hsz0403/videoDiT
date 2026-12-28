"""Use the Stage 3 tracker and ruler verbatim. Only the input geometry and ledger are new."""

from .common import *
from .pool import run
from draft.s3.ruler import measure
from statistics import median


def job(phase, group, scene, clip, kind, side, seed, text, depth_sha256, scale=1.0, adapter=None):
    key = f"{phase}-{group}-{clip}"
    return dict(
        key=key,
        group=group,
        scene=scene,
        clip=clip,
        kind=kind,
        side=side,
        seed=seed,
        text=text,
        depth_sha256=depth_sha256,
        scale=scale,
        adapter=adapter,
    )


def lookup(requests):
    s, t, _ = inputs3("tune")
    s.update(inputs3("test")[0])
    grid = {r["id"]: r["frames"] for r in read(s3.OUT / "projections_depth.jsonl")}
    seen = {}
    for r in requests:
        scene = r["scene"]
        if scene in s:
            seen[r["key"]] = [(s[scene], grid[scene])]
        else:
            from .design import variants, reference

            if "extra" not in locals():
                extra = {a["id"]: a for a in read(OUT / "scenes.jsonl")}
            a = extra[scene]
            which = variants(a) if r["side"] == "RIGHT" else [r["clip"][len(scene) + 1 :]]
            seen[r["key"]] = [reference(a, v, "depth") for v in which]
    return seen


def observe(phase, requests, gen):
    paths = lookup(requests)
    items = []
    for r, g in zip(requests, gen, strict=True):
        k = r["key"]
        assert (
            g["key"] == k
            and digest(r["text"]) == g["text_sha256"]
            and sha(output(k)) == g["video_sha256"]
        )
        x, y, rad = paths[k][0][1][0][0][:3]
        items.append(
            dict(key=k, box=[x - rad, y - rad, x + rad, y + rad], sha256=g["video_sha256"])
        )
    tracks = run(phase, "track", items)
    scores = []
    for r, g, rec in zip(requests, gen, tracks, strict=True):
        k = r["key"]
        assert g["video_sha256"] == rec["video_sha256"] and rec["key"] == k
        obs = [dict(kind=a.get("variant", a["kind"]), **measure(a, rec, pr)) for a, pr in paths[k]]
        # The same RIGHT can have more than one paired WRONG. It must pass every comparison.
        worst = max(
            obs,
            key=lambda x: (
                not x["followed"],
                x["median_right_r"] if x["median_right_r"] is not None else math.inf,
            ),
        )
        summary = {a: b for a, b in worst.items() if a != "kind"}
        summary.update(followed=all(x["followed"] for x in obs))
        scores.append(
            dict(
                **{
                    a: r[a]
                    for a in (
                        "key",
                        "group",
                        "scene",
                        "kind",
                        "clip",
                        "side",
                        "seed",
                        "scale",
                        "adapter",
                    )
                },
                comparisons=obs,
                **summary,
                video_sha256=g["video_sha256"],
                generation_seconds=g["seconds"],
                track_seconds=rec["seconds"],
            )
        )
    save(OUT / phase / "scores.jsonl", scores)
    return scores


def execute(phase, requests):
    check3()
    assert read(OUT / "release.json")["registration"] == REG
    assert len(requests) == len(set(r["key"] for r in requests))
    save(OUT / phase / "requests.jsonl", requests)
    gen = run(phase, "generate", requests)
    return observe(phase, requests, gen)
