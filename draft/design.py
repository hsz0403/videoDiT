"""The prospective registry is the authoritative source of text and seeds."""

from pathlib import Path
import hashlib, json, random, math, re, os, datetime

BASE = Path("draft")
OUT = BASE / "results/v1"
LOCAL = BASE / "local"
TMP = LOCAL / "scratch"
REG = "5f6b482bbcbaf8cf3d27ea9d0f218821f12f223b"
SPEC = Path("provenance/draft_registration.md")
W, H, FPS, N = 1344, 768, 24, 124
EDGE = 102
G = 9.81
DROP = 1.7
A = -50.0
DIRS = ["left", "right"]


def sha(p):
    with open(p, "rb") as f:
        h = hashlib.sha256()
        for b in iter(lambda: f.read(1048576), b""):
            h.update(b)
        return h.hexdigest()


assert sha(SPEC) == "edca65abf061e5b9234ffd842ad8ed04ce783cbfdee401e5561a6583ac2be241"


def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def save(p, v):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(v, str):
        s = v
    elif p.suffix == ".jsonl":
        s = "".join(
            json.dumps(row, ensure_ascii=False, sort_keys=True, allow_nan=False) + "\n" for row in v
        )
    else:
        s = json.dumps(v, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n"
    if p.exists():
        assert p.read_text() == s, p
    else:
        dst = p.with_suffix(p.suffix + ".tmp")
        dst.write_text(s)
        os.replace(dst, p)


def read(p):
    p = Path(p)
    return (
        [json.loads(x) for x in p.read_text().splitlines()]
        if p.suffix == ".jsonl"
        else json.loads(p.read_text())
    )


def geometry(layout, task):
    i = layout - 1
    motion = task == "motion"
    return dict(
        radius=[0.50, 0.57, 0.63][i],
        separation=[4.1, 4.35, 4.60][i],
        elevation=[51, 56, 60][i],
        width=[10.35, 10.90, 11.45][i],
        center=[0.28, 0.36, 0.42][i],
        wall_y=4.0,
        **(dict(edge_y=-0.44, initial_speed=0.12, accelerate=[84, 92]) if motion else {}),
        speed=2.55 if motion else 0.46,
        edge=EDGE if motion else None,
    )


def pos(cam, f, m):
    r = cam["radius"]
    if cam["edge"] is None:
        return (61.5 - f) * cam["speed"] / FPS, r
    t = (f - EDGE) / FPS
    start, end = cam["accelerate"]
    hi = cam["speed"]
    lo = cam["initial_speed"]
    if f >= end:
        y = cam["edge_y"] - hi * t
    else:
        remaining = end - max(f, start)
        y = cam["edge_y"] + hi * (EDGE - end) / FPS
        y += (hi * remaining - 0.5 * (hi - lo) * remaining**2 / (end - start)) / FPS
        y += lo * max(0, start - f) / FPS
    return y, r + max(0.0, DROP - 0.5 * G * m * max(0, t) ** 2)


def jobs():
    rng = random.Random(20261226)
    for group in ["plain", "tune", "test"]:
        for task, vals in [("motion", [1, 0.5, 0, -1]), ("shadow", [0, 45, 90, 180])]:
            for layout in [1, 2, 3]:
                for side in DIRS:
                    for k in range(4 if group == "plain" else 2):
                        name = f"{group}-{task[0]}{layout}{side[0]}{k}"
                        value = (
                            vals[k]
                            if group == "plain"
                            else rng.uniform(*((-1, 1) if task == "motion" else (0, 180)))
                        )
                        yield dict(
                            id=name + ("-c" if task == "motion" else ""),
                            panel=group,
                            task=task,
                            layout=layout,
                            side=side,
                            m=value if task == "motion" else 1.0,
                            d=value if task == "shadow" else 0.0,
                            texture=(
                                None
                                if group == "plain"
                                else int(hashlib.sha256(name.encode()).hexdigest()[:7], 16)
                            ),
                            camera=geometry(layout, task),
                        )


def media(row):
    return (OUT / "drafts" if row["panel"] == "plain" else LOCAL / "textured") / (
        row["id"] + ".mp4"
    )


def design():
    text = SPEC.read_text()
    template = re.search(r'"(Turn <Video 1>.*?)"', text)[1]
    looks = re.findall(
        '"([^"]+)"', next(x for x in text.splitlines() if x.startswith("- Looks for layout"))
    )
    assert len(looks) == 6
    manifest = list(jobs())
    assert len(manifest) == len({r["id"] for r in manifest}) == 96
    prompts = []
    for r in manifest:
        if r["panel"] != "plain":
            continue
        l = r["layout"] - 1
        for i, look in enumerate(looks[2 * l : 2 * l + 2]):
            seed = 2026122600 + 4 * l + 2 * DIRS.index(r["side"]) + i
            prompts.append(
                dict(
                    id=r["id"] + f"-look{i+1}",
                    draft=r["id"],
                    video=str(media(r)),
                    layout=l + 1,
                    side=r["side"],
                    look=i + 1,
                    seed=seed,
                    text=template.format(look=look),
                )
            )
    assert len(prompts) == 96 and len(set(p["seed"] for p in prompts)) == 12
    save(
        OUT / "design.json",
        dict(
            registration=REG,
            camera_correction="ba684c8b3debd70274e9d3df00f31545636b3ec6",
            sha256=sha(SPEC),
            blender="4.3.2",
            blender_linux_x64_sha256="4da1c956673c0485e63054e563ee69198cc8f80d8157dd7592dffc8a6a5592e6",
            renderer="Cycles",
            device="CPU",
            resolution=[W, H],
            frames=N,
            fps=FPS,
            gravity=G,
            ledge=DROP,
            edge=EDGE,
            sun_elevation=35,
            sun_A_shadow_azimuth=A,
            sun_B_shadow_azimuth="A + d",
            coordinates="orthographic, +x right, +y away. v = H/2 - (y sin(elev) + z cos(elev) - center) W/width",
            h3=dict(
                width=W,
                height=H,
                seconds=5,
                fps=24,
                steps_local=50,
                quality_local="lossless",
                flow_shifts="default",
                rewrite=False,
                ref_image=False,
            ),
        ),
    )
    save(OUT / "cases.jsonl", manifest)
    save(OUT / "prompts.jsonl", prompts)


if __name__ == "__main__":
    design()
