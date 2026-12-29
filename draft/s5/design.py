"""Single-ball platform trajectories in metres. All video and scoring paths share these functions."""

from .common import *
import concurrent.futures as cf
from math import sin, cos, pi, sqrt, ceil, radians

SEEDS = dict(training=2026122951, explained=2026122952, test=2026122953)
MAX_DRAW = 2048


def variants(s):
    return tuple(s["wrongs"])


def body(s, k, seconds):
    t = seconds - s["event"]
    v = s["v"]
    r = s["r"]
    native = k in ("fall", "hover", "bounce")
    b = s3.bodies(s, "WRONG" if native else "RIGHT", seconds)[0]
    x, z, size, visible, spin = b
    if native or k == "RIGHT" or t < 0:
        return x, 0.0, z, size, visible, spin
    y = 0.0
    x = v * t
    if k == "dash":
        x = v * s3.ramp(t, 1, s["dash"], 0.2)
    elif k == "jump":
        x += s["jump_m"]
    elif k == "swerve":
        onset = (r + 0.1) / v
        if t >= onset:
            dt = t - onset
            omega = radians(s["bend"]) / 0.3
            a = omega * min(dt, 0.3)
            tail = max(0.0, dt - 0.3)
            x = r + 0.1 + v * (sin(a) / omega + tail * cos(a))
            y = s["y_sign"] * v * ((1 - cos(a)) / omega + tail * sin(a))
    elif k == "reverse":
        onset = s["t1"] + s["delay"]
        if t >= onset:
            x = v * (onset + s3.ramp(t - onset, 1, -s["reverse"], 0.2))
    elif k == "shake":
        if t >= s["t1"]:
            x += s["amplitude"] * sin(2 * pi * s["frequency"] * (t - s["t1"]))
    elif k == "grow":
        u = min(t / 1.5, 1)
        size = r * (1 + (s["factor"] - 1) * u * u * (3 - 2 * u))
        z += size - r
    else:
        raise ValueError(k)
    return s["sign"] * x, y, z, size, visible, spin


def projection(s, k, t, w, h):
    x, y, z, r, vis, spin = body(s, k, t)
    b = (x, z, r, vis, spin)
    p = s3.project(s, b, w, h, y=y)
    p.extend([s3.visible(s, b, p, [], (w, h)), vis])
    return p


def reference(s, k, fmt="depth"):
    w, h, fps, n = s3.FORMAT[fmt]
    grid = []
    for i in range(n):
        t = i / fps
        a = projection(s, "RIGHT", t, w, h)
        b = projection(s, k, t, w, h)
        separate = (
            max(a[2] / b[2], b[2] / a[2]) > 1.35
            if k == "grow"
            else math.dist(a[:2], b[:2]) >= max(a[2], b[2])
        )
        grid.append([a, b, i < 5 * fps and a[4] and b[4] and separate])
    return dict(s, kind=k), grid


def clearance(s, k):
    """Minimum x after the trailing point of RIGHT clears the edge through video end.
    Horizontal minima are endpoints except for the added sinusoid. The slide is
    periodic with positive drift, so only its first local minimum can be lowest."""
    v, r = s["v"], s["r"]
    end = 5.0 - s["event"]
    if k == "reverse":
        return min(r, body(s, k, 5.0)[0] * s["sign"]) - r
    if k == "shake":
        omega = 2 * pi * s["frequency"]
        u = (2 * pi - math.acos(-v / (s["amplitude"] * omega))) / omega
        t = min(end, s["t1"] + u)
        return min(r, body(s, k, t + s["event"])[0] * s["sign"]) - r
    return 0.0


def check(s, k, refs=None):
    if clearance(s, k) < -1e-10:
        return "platform overlap", {}
    counts = {}
    for fmt in ("depth", "grey"):
        w, h, fps, n = s3.FORMAT[fmt]
        base = (
            refs[fmt] if refs else [projection(s, "RIGHT", i / fps, w, h) for i in range(5 * fps)]
        )
        nclear = 0
        for i in range(ceil(s["event"] * fps), 5 * fps):
            a = base[i]
            if not a[4]:
                continue
            b = projection(s, k, i / fps, w, h)
            if not b[4]:
                continue
            if k == "grow":
                clear = max(a[2] / b[2], b[2] / a[2]) > 1.35
            else:
                clear = math.dist(a[:2], b[:2]) >= max(a[2], b[2])
            nclear += int(clear)
        counts[fmt] = nclear
        if nclear < ceil(0.6 * fps):
            return fmt + " insufficient separation", counts
    return None, counts


def params(rng, k):
    u = rng.uniform
    if k == "dash":
        return dict(dash=u(2.2, 3.0))
    if k == "jump":
        return dict(jump_m=u(1.0, 1.6))
    if k == "swerve":
        return dict(bend=u(50, 90), y_sign=rng.choice([-1, 1]))
    if k == "reverse":
        return dict(delay=u(0.2, 0.7), reverse=u(0.3, 0.5))
    if k == "shake":
        return dict(amplitude=u(0.5, 0.7), frequency=u(0.8, 1.2))
    return {}


def fit(s, rng):
    s["t1"] = sqrt(2 * s["h"] / s3.G)
    s["wrongs"] = list(TAUGHT)
    audit = {}
    refs = {
        fmt: [projection(s, "RIGHT", i / fps, w, h) for i in range(5 * fps)]
        for fmt in ["depth", "grey"]
        for w, h, fps, _ in [s3.FORMAT[fmt]]
    }
    for k in TAUGHT:
        rejected = Counter()
        for j in range(1, MAX_DRAW + 1):
            s.update(params(rng, k))
            error, counts = check(s, k, refs)
            if error is None:
                break
            rejected[error] += 1
            if k == "fall":
                break
        audit[k] = dict(
            draws=j, rejected=dict(rejected), clear_frames=counts, pass_check=error is None
        )
    return all(row["pass_check"] for row in audit.values()), audit


def candidate(item):
    old, seed, m = item
    assert s3.eligible(dict(old, m=0)) and s3.eligible(dict(old, m=-0.4))
    s = dict(old, m=m, parameter_seed=seed)
    ok, audit = fit(s, random.Random(seed))
    return s, dict(scene=s["id"], retained=ok, checks=audit)


def training():
    old = [
        s
        for s in read(s4.OUT / "scenes.jsonl")
        if s["panel"] == "train" and s["family"] == "platform"
    ]
    assert len(old) == 80
    rng = random.Random(SEEDS["training"])
    ms = [0, -0.4] * 40
    rng.shuffle(ms)
    with cf.ProcessPoolExecutor(max_workers=12) as pool:
        rows = list(pool.map(candidate, [(s, rng.getrandbits(63), m) for s, m in zip(old, ms)]))
    eligible = [s for s, a in rows if a["retained"]]
    explained = (
        set(random.Random(SEEDS["explained"]).sample([s["id"] for s in eligible], 16))
        if len(eligible) >= 60
        else set()
    )
    for s, _ in rows:
        s["explained"] = s["id"] in explained
    save(OUT / "train/candidates.jsonl", [dict(**s, audit=a) for s, a in rows])
    save(scene_file("train"), eligible)
    outcome = dict(
        count=len(eligible),
        minimum=60,
        passed=len(eligible) >= 60,
        explained=sorted(explained),
        seeds=SEEDS,
        max_draws=MAX_DRAW,
    )
    save(OUT / "train/geometry.json", outcome)
    print(
        "GEOMETRY",
        len(eligible),
        Counter(k for s, a in rows for k, c in a["checks"].items() if not c["pass_check"]),
        flush=True,
    )


if __name__ == "__main__":
    training()
