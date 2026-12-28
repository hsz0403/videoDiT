"""Draw held-out-free Stage 4 scenes and use the Stage 3 projection and visibility code."""

from .common import *
from collections import Counter

SEEDS = {"train": 2026122841, "dev": 2026122842}
GROUPS = {
    "platform": ("fall0", "fallneg"),
    "block": ("through",),
    "open": ("vanish", "reverse", "swerve", "dash", "jump"),
}
SIZES = {"platform": 80, "block": 60, "open": 80}
NOVEL = ("reverse", "swerve", "dash", "jump")


def variants(s):
    return GROUPS[s["family"]]


def kind(v):
    return "fall" if v.startswith("fall") else v


def variant_scene(s, v):
    assert v in variants(s)
    a = dict(s, kind=kind(v), variant=v)
    if a["kind"] == "fall":
        a.update(m=0 if v == "fall0" else -0.4)
    return a


def body(s, v, seconds):
    """Single scored ball. Return x,y,z,radius,presence,angular position."""
    t = seconds - s["event"]
    if v not in NOVEL or t < 0:
        a = s if v == "RIGHT" else variant_scene(s, v)
        ((x, z, r, vis, spin),) = s3.bodies(a, "RIGHT" if v == "RIGHT" else "WRONG", seconds)
        return x, 0.0, z, r, vis, spin
    speed = s["v"]
    sign = s["sign"]
    r = s["r"]
    y = 0.0
    if v == "swerve":
        theta = math.radians(s["bend"])
        omega = theta / 0.3
        mid = omega * min(t, 0.3)
        tail = max(t - 0.3, 0)
        x = speed * (math.sin(mid) / omega + tail * math.cos(theta))
        y = speed * ((1 - math.cos(mid)) / omega + tail * math.sin(theta)) * s["y_sign"]
    elif v == "jump":
        x = speed * t + s["jump_m"]
    else:
        x = speed * s3.ramp(t, 1.0, -s["reverse"] if v == "reverse" else s["dash"], 0.2)
    travel = t * speed if v in ("swerve", "jump") else x
    return sign * x, y, r, r, True, sign * (speed * s["event"] + travel) / r


def reference(s, v, fmt):
    a = variant_scene(s, v)
    if v not in NOVEL:
        return a, s3.paths(a, fmt)
    w, h, fps, n = s3.FORMAT[fmt]
    rows = []
    for i in range(n):
        projections = []
        for label in ("RIGHT", v):
            x, y, z, r, vis, spin = body(s, label, i / fps)
            b = x, z, r, vis, spin
            p = s3.project(a, b, w, h, y=y)
            p.extend([s3.visible(a, b, p, [], (w, h)), vis])
            projections.append(p)
        p, q = projections
        clear = i < 5 * fps and p[4] and q[4] and math.dist(p[:2], q[:2]) >= max(p[2], q[2])
        rows.append([p, q, clear])
    return a, rows


def eligible(s):
    for v in variants(s):
        a = variant_scene(s, v)
        if v not in NOVEL:
            if not s3.eligible(a):
                return False
        else:
            for fmt in ("grey", "depth"):
                grid = reference(s, v, fmt)[1]
                if sum(row[2] for row in grid) < math.ceil(0.6 * s3.FORMAT[fmt][2]):
                    return False
    return True


def draw(rng, family, sign, y_sign):
    a = s3.draw(rng, kind(GROUPS[family][0]), sign, 0)
    a["family"] = family
    if family == "open":
        a.update(
            bend=rng.uniform(50, 90),
            y_sign=y_sign,
            reverse=rng.uniform(0.4, 0.8),
            dash=rng.uniform(2.2, 3.0),
            jump_m=rng.uniform(1, 1.6),
        )
    return a


def build():
    prev = read(s3.OUT / "scenes.jsonl")
    old = {s["seed"] for s in prev}
    rows = []
    for split, seed in SEEDS.items():
        rng = random.Random(seed)
        for j, family in enumerate(GROUPS):
            n = SIZES[family] if split == "train" else 3
            signs = [1, -1] * (n // 2) + ([1 if j % 2 == 0 else -1] if n % 2 else [])
            rng.shuffle(signs)
            ysigns = signs[:]
            rng.shuffle(ysigns)
            looks = (
                [i % 40 + 1 for i in range(n)]
                if split == "train"
                else [j * 3 + i + 1 for i in range(n)]
            )
            rng.shuffle(looks)
            for i in range(n):
                for attempt in range(1, 10001):
                    s = draw(rng, family, signs[i], ysigns[i])
                    if eligible(s):
                        break
                else:
                    raise ValueError(family)
                s.update(
                    id=f"{split}-{family}-{i+1:03d}",
                    panel=split,
                    look=looks[i],
                    seed=rng.getrandbits(31),
                    texture_seed=rng.getrandbits(31),
                    draw=attempt,
                    wrongs=list(variants(s)),
                )
                assert s["seed"] not in old
                old.add(s["seed"])
                rows.append(s)
            print(
                split,
                family,
                n,
                sum(r["draw"] for r in rows if r["panel"] == split and r["family"] == family),
                flush=True,
            )
    assert len(rows) == 229 and len(old) == len(prev) + 229
    for s in rows:
        assert set(map(kind, variants(s))).isdisjoint({"early", "hover", "bounce", "grow"})
        for v in variants(s):
            for i in range(81):
                b = body(s, v, i / 16)
                assert b[3] == s["r"] and (i / 16 >= s["event"] or b == body(s, "RIGHT", i / 16))
    save(OUT / "scenes.jsonl", rows)
    save(
        OUT / "draws.json",
        dict(
            seeds=SEEDS,
            counts=dict(Counter(r["family"] for r in rows)),
            wrong_variants=GROUPS,
            reserved_stage3_scenes=len(prev),
            stage3_scene_hash=sha(s3.OUT / "scenes.jsonl"),
        ),
    )
    print("SCENES_READY", flush=True)


if __name__ == "__main__":
    build()
