"""Amendment 1 keeps every shadow byte and replaces only motion cases."""

from draft.design import (
    W,
    H,
    N,
    FPS,
    EDGE,
    G,
    DROP,
    DIRS,
    sha,
    read,
    save,
    utc,
    Path,
    math,
    os,
    random,
)
import hashlib

REG = "a4994ea3eac31e210fe44423ba8c76af395db8c5"
SPEC = Path("provenance/draft_amendment_1.md")
assert sha(SPEC) == "e6f81bf393735f62c2ba7f639a49a7b006109965b7e073c4779dc9c01ceef3e9"
BASE = Path("draft/a1")
PRE = Path("draft/results/v1")
OUT = PRE / "a1"
LOCAL = Path("draft/local/a1")
TMP = LOCAL / "tmp"
A = 50.0
DRAW_SEED = 2026122601
SPLITS = dict(plain=24, tune=12, test=12)


def pos(cam, f, m):
    r = cam["radius"]
    t = (f - EDGE) / FPS
    return -cam["speed"] * t, r + max(0.0, DROP - 0.5 * G * m * max(0, t) ** 2)


def source_cases():
    return read(PRE.parent / "layout_precheck/cases.jsonl")


def jobs():
    rng = random.Random(DRAW_SEED)
    for old in source_cases():
        if old["task"] != "motion":
            continue
        assert (
            old["camera"]["speed"] == 2.55
            and old["camera"]["elevation"] == [13, 15, 17][old["layout"] - 1]
        )
        r = dict(old, id="am1-" + old["id"])
        if r["panel"] != "plain":
            r.update(
                m=rng.uniform(-1, 1),
                texture=int(hashlib.sha256(r["id"].encode()).hexdigest()[:7], 16),
            )
        yield r


def media(r):
    if r["task"] == "shadow":
        return PRE / ("drafts" if r["panel"] == "plain" else "checks") / (r["id"] + ".mp4")
    return OUT / ("drafts" if r["panel"] == "plain" else "checks") / (r["id"] + ".mp4")


def plan():
    old = read(PRE / "cases.jsonl")
    inputs = read(PRE / "prompts.jsonl")
    current = {r["id"].removesuffix("-c"): r for r in old}
    generation = []
    for r in jobs():
        origin = current[r["id"][4:]]
        assert r["task"] == "motion" and all(
            r[k] == origin[k] for k in ["layout", "side", "task", "panel"]
        )
        if r["panel"] == "plain":
            assert r["m"] == origin["m"]
            for look in [p for p in inputs if p["draft"] == origin["id"]]:
                generation.append(
                    dict(
                        look,
                        draft=r["id"],
                        id=r["id"] + f"-look{look['look']}",
                        video=str(media(r)),
                    )
                )
        else:
            assert r["m"] != origin["m"]
        for f in range(N):
            c = r["camera"]
            el = math.radians(c["elevation"])
            y, z = pos(c, f, r["m"])
            assert (
                abs(y * math.sin(el) + z * math.cos(el) - c["center"]) + c["radius"]
                < c["width"] / 3.5
            )
    shadow = []
    for r in old:
        if r["task"] != "shadow":
            continue
        p = PRE / r["panel"]
        score = next(s for s in read(p / "scores.jsonl") if s["id"] == r["id"])
        assert sha(media(r)) == score["video_sha256"]
        shadow.append(
            dict(
                id=r["id"],
                path=str(media(r)),
                sha256=score["video_sha256"],
                panel=r["panel"],
                scores_sha256=sha(p / "scores.jsonl"),
            )
        )
        if r["panel"] == "plain":
            generation.extend(p for p in inputs if p["draft"] == r["id"])
    assert len(shadow) == 48 and len(generation) == len({g["id"] for g in generation}) == 96
    assert len({p["seed"] for p in generation}) == 12
    for seed in set(p["seed"] for p in generation):
        group = [p for p in generation if p["seed"] == seed]
        assert len(group) == 8 and len(set(p["text"] for p in group)) == 1
    save(OUT / "cases.jsonl", list(jobs()))
    save(OUT / "shadow_reuse.jsonl", shadow)
    save(OUT / "prompts.jsonl", generation)
    save(
        OUT / "design.json",
        dict(
            registration=REG,
            camera_commit="2226f782fd63337d28909e84f5cf7ac879970b4f",
            gravity=G,
            ledge=DROP,
            release=EDGE,
            draw_seed=DRAW_SEED,
            draw="Python random.Random, uniform(-1,1), tune then test in cases order",
            render="Blender 4.3.2 Cycles CPU 8 samples",
            frames=N,
            fps=FPS,
            size=[W, H],
            sun=dict(elevation=35, azimuth=A, energy=2.8, linking=False, all_cast=True),
            base_grey=0.25,
        ),
    )


if __name__ == "__main__":
    plan()
