"""Paired dynamics and perspective projections in SI units. Used by Blender and the scorer."""

from draft.design import Path, math, random, json, sha, read, save, utc, os
import functools

REG = "9ea5c705463df29c6eedcd70ab11c9e356b7237f"
assert (
    sha("provenance/draft_stage3.md")
    == "f1a472fa581aab3cf02e7c998c44bd8cfb12576317b2a19dc948a9055644d278"
)
BASE = Path("draft/s3")
OUT = Path("draft/results/s3")
LOCAL = Path("draft/local/s3")
RAM = Path("/dev/shm/videodit-s3-9ea5c70")
KINDS = ("fall", "hover", "bounce", "through", "early", "vanish", "grow")
TAUGHT = ("fall", "through", "vanish")
EDGE = KINDS[:3]
PAIR = ("RIGHT", "WRONG")
FORMAT = {"grey": (1344, 768, 24, 158), "depth": (832, 480, 16, 81), "texture": (832, 480, 16, 81)}
SEEDS = {"tune": 2026122801, "test": 2026122802}
G = 9.81
sin, cos, sqrt, rad = math.sin, math.cos, math.sqrt, math.radians


def jump(h, e, t, boost=None):
    fall = sqrt(2 * h / G)
    if t < fall:
        return h - G * t * t / 2
    left = t - fall
    apex = h * (boost if boost is not None else e * e)
    while apex >= 0.02:
        u = sqrt(2 * G * apex)
        if left <= 2 * u / G:
            return max(0.0, u * left - G * left * left / 2)
        left -= 2 * u / G
        apex *= e * e
    return 0.0


def ramp(t, a, b, d):
    x = min(t, d)
    return x * (a + (b - a) * x / (2 * d)) + max(0.0, t - d) * b


def bodies(s, side, seconds):
    """Return (x, z, radius, visible, roll angle) in scored-first order."""
    kind = s["kind"]
    w = side == "WRONG"
    v, r = s["v"], s["r"]
    t = seconds - s["event"]
    sign = s["sign"]
    x, z, size, visible = v * t, r, r, True
    angle = None
    if kind in EDGE:
        h = s["h"]
        if w and kind == "hover":
            # Pause horizontal motion and the flight clock at the halfway point.
            t -= min(max(t - sqrt(h / G), 0.0), s["pause"])
            x = v * t
        if t <= 0:
            z += h
        elif w and kind == "fall":
            z += h - 0.5 * s["m"] * G * t * t
        else:
            z += jump(h, s["e"], t, s["boost"] if w and kind == "bounce" else None)
    elif kind == "through" and not w and t >= 0:
        x = v * ramp(t, -0.8, -0.286, 0.2)
        angle = v * (s["event"] + ramp(t, 1, -0.286, 0.2)) / r
    elif kind == "early":
        lead = s["lead"] if w else 0.0
        q = max(0.0, t + lead)
        start = -2 * r + v * min(t, -lead)
        x = v * ramp(q, 1, 5 / 7, 0.12)
        mover = start + v * ramp(q, 0, 2 / 7, 0.12)
        return [
            (sign * x, r, r, True, sign * v * ramp(q, 0, 5 / 7, 0.12) / r),
            (
                sign * mover,
                r,
                r,
                True,
                sign * v * (min(t, -lead) + s["event"] + ramp(q, 1, 2 / 7, 0.12)) / r,
            ),
        ]
    elif w and kind == "vanish":
        visible = not (0 <= t < s["gap"])
    elif w and kind == "grow" and t > 0:

        def radius(a):
            f = min(1.0, a / 1.5)
            return r * (1 + (s["factor"] - 1) * f * f * (3 - 2 * f))

        size = z = radius(t)
        # Integrate v/r(t) during growth.
        span = min(t, 1.5)
        angle = v * (
            s["event"] / r
            + span * sum(1 / radius(span * (i + 0.5) / 64) for i in range(64)) / 64
            + max(0.0, t - 1.5) / size
        )
    if angle is None:
        angle = (v * s["event"] + x) / r
    return [(sign * x, z, size, visible, sign * angle)]


def camera(s):
    a, b = rad(s["azimuth"]), rad(s["elevation"])
    d = s["distance"]
    return (s["aim_x"] + d * sin(a) * cos(b), -d * cos(a) * cos(b), s["aim_z"] + d * sin(b))


def project(s, body, width, height, y=0.0):
    x, z, r, vis, _ = body
    a, b = rad(s["azimuth"]), rad(s["elevation"])
    dx, dz = x - s["aim_x"], z - s["aim_z"]
    u = dx * cos(a) + y * sin(a)
    q = y * cos(a) - dx * sin(a)
    v = dz * cos(b) + q * sin(b)
    d = s["distance"] + q * cos(b) - dz * sin(b)
    f = width * s["focal"] / 36
    if d <= r:
        return [0.0, 0.0, 0.0, False]
    den = d * d - r * r
    px, py = width / 2 + f * u * d / den, height / 2 - f * v * d / den
    # Pinhole silhouette of a sphere. Use area-equivalent radius and exact box extents.
    radius = f * r / sqrt(den) * (1 + (u * u + v * v) / den) ** 0.25
    rx, ry = [f * r * sqrt(den + val * val) / den for val in (u, v)]
    return [px, py, radius, bool(vis and rx <= px <= width - rx and ry <= py <= height - ry)]


def visible(s, body, p, other, res):
    if not p[3]:
        return False
    x, z, r, _, _ = body
    x *= s["sign"]
    if s["kind"] in EDGE and z - r < s["h"] - 1e-8:
        # Conservative line of sight to the lower, trailing edge of the ball.
        cx, _, cz = camera(s)
        cx *= s["sign"]
        if x < r or (cx < 0 and (cz <= s["h"] or (x - r) * (cz - s["h"]) < -cx * (s["h"] - z + r))):
            return False
    if s["kind"] == "through":
        xs = [
            project(s, (s["sign"] * k, j, 0, True, 0), *res, y=y)[0]
            for k in (r, r + s["width"])
            for j in (0, s["height"])
            for y in (-0.75, 0.75)
        ]
        if min(xs) - p[2] < p[0] < max(xs) + p[2]:
            return False
    if other:
        o = project(s, other[0], *res)
        if math.dist(o[:2], p[:2]) < o[2] + p[2]:
            return False
    return True


def paths(s, fmt):
    width, height, fps, frames = FORMAT[fmt]
    out = []
    for i in range(frames):
        t = i / fps
        values = []
        for side in PAIR:
            b, *others = bodies(s, side, t)
            p = project(s, b, width, height)
            p.append(visible(s, b, p, others, (width, height)))
            p.append(b[3])
            values.append(p)
        a, b = values
        clear = a[4] and b[4] and math.dist(a[:2], b[:2]) >= max(a[2], b[2])
        if s["kind"] == "grow":
            clear = a[4] and b[4] and max(a[2] / b[2], b[2] / a[2]) > 1.35
        if s["kind"] == "vanish":
            clear = a[4] and not b[5]
        out.append([a, b, clear and t < 5])
    return out


def draw(rng, kind, sign, variant):
    u = rng.uniform
    v, r, event = u(0.9, 1.5), u(0.30, 0.42), u(1.7, 2.4)
    s = dict(kind=kind, r=r, v=v, event=event, sign=sign)
    if kind in EDGE:
        s.update(h=u(1.1, 1.5) if kind == "bounce" else u(1.8, 2.6), e=u(0.35, 0.55))
    if kind == "fall":
        s["m"] = [0, -0.4][variant]
    if kind == "hover":
        s["pause"] = u(0.8, 1.2)
    if kind == "bounce":
        s["boost"] = u(1.3, 1.6)
    if kind == "through":
        s.update(width=u(0.8, 1.2), height=u(1.0, 1.5), depth=1.5)
    if kind == "early":
        s["lead"] = u(0.6, 0.9)
    if kind == "vanish":
        s["gap"] = u(0.9, 1.4)
    if kind == "grow":
        s["factor"] = [0.55, 1.8][variant]
    # Target the central part of the five-second action envelope.
    s.update(
        aim_x=sign
        * (
            v * (2.5 - event)
            if kind != "early"
            else (-2 * r - v * event + v * (5 - event) * 5 / 7) / 2
        ),
        aim_z=r + s["h"] * 0.5 if kind in EDGE else max(r, 0.6),
        azimuth=sign * u(-25, 25),
        elevation=u(6, 16),
        focal=u(35, 50),
    )
    if kind == "fall":
        s["aim_z"] += 0.85
    if kind == "bounce":
        s["aim_z"] += 0.21 * s["h"]
    s["distance"] = s["focal"] * 1344 / 36 * r / u(45, 80)
    return s


def eligible(s):
    # Look from the approach side of a barrier and the target side of two contacting balls.
    view_x = camera(s)[0] * s["sign"]
    if s["kind"] == "through" and view_x > 0:
        return False
    if s["kind"] == "early" and view_x < 0:
        return False
    p = project(s, bodies(s, "RIGHT", s["event"])[0], 1344, 768)
    if not (45 <= p[2] <= 80 and p[3]):
        return False
    for fmt in ("grey", "depth"):
        width, height, fps, n = FORMAT[fmt]
        for i in range(math.ceil(s["event"] * fps) + 1):
            t = min(i / fps, s["event"])
            for b in bodies(s, "RIGHT", t):
                if not project(s, b, width, height)[3]:
                    return False
        if sum(row[2] for row in paths(s, fmt)) < math.ceil(0.6 * fps):
            return False
    return True


def build():
    rows = []
    for panel, seed in SEEDS.items():
        rng = random.Random(seed)
        n = 2 if panel == "tune" else 12
        for kind in KINDS:
            signs = [1, -1] * (n // 2)
            rng.shuffle(signs)
            variants = [0, 1] * (n // 2)
            rng.shuffle(variants)
            for i, sign in enumerate(signs):
                for attempt in range(1, 10001):
                    s = draw(rng, kind, sign, variants[i])
                    if eligible(s):
                        break
                else:
                    raise ValueError(kind)
                s.update(
                    id=f"{panel}-{kind}-{i+1:02d}",
                    panel=panel,
                    draw=attempt,
                    look=i + 1,
                    taught=kind in TAUGHT,
                    texture_seed=rng.getrandbits(31),
                    seed=rng.getrandbits(31),
                )
                rows.append(s)
    assert len(rows) == len({s["id"] for s in rows}) == len({s["seed"] for s in rows}) == 98
    save(OUT / "scenes.jsonl", rows)
    for fmt in ("grey", "depth"):
        save(
            OUT / f"projections_{fmt}.jsonl", [dict(id=s["id"], frames=paths(s, fmt)) for s in rows]
        )
    for kind in KINDS:
        cases = [s for s in rows if s["kind"] == kind]
        print(
            kind,
            len(cases),
            sum(s["draw"] for s in cases),
            min(sum(x[2] for x in paths(s, "depth")) for s in cases),
        )
    return rows


def video(fmt, ident):
    root = OUT if fmt in ("grey", "depth") else LOCAL
    return root / fmt / (ident + ".mp4")


if __name__ == "__main__":
    build()
