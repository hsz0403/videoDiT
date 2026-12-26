"""Blender draft QA only. No masks, scene passes or ground truth enter tracking."""

from .design import *
import concurrent.futures as cf
import cv2
import numpy as np
import imageio_ffmpeg as ff


def components(mask):
    stats = cv2.connectedComponentsWithStats(mask.astype("uint8"))[2]
    return [int(n) for n in stats[1:, -1] if n >= 30]


def check(r):
    c = r["camera"]
    scale = W / c["width"]
    radius = c["radius"]
    px = radius * scale
    h = math.radians(c["elevation"])

    def row(y, z):
        return H / 2 + (c["center"] - y * math.sin(h) - z * math.cos(h)) * scale

    def col(side):
        return W / 2 + (1 if side == "right" else -1) * scale * c["separation"] / 2

    crossing = EDGE + FPS * math.sqrt(2 * 0.8 * DROP / G)
    a = math.floor(crossing)
    need = [60, EDGE, a, a + 1] if r["m"] == -1 else [60]
    stream = ff.read_frames(
        str(media(r)), input_params=["-threads", "1"], output_params=["-threads", "1"]
    )
    info = next(stream)
    assert info["size"] == (W, H) and info["fps"] == FPS
    frames = {}
    for f, buf in enumerate(stream):
        if f in need:
            frames[f] = cv2.cvtColor(
                np.frombuffer(buf, np.uint8).reshape(H, W, 3), cv2.COLOR_RGB2GRAY
            )
        if f == need[-1]:
            break
    stream.close()
    y, z = pos(c, 60, 1)
    # Projection bounds of a sphere under the directional light. The ledge
    # intercepts the entire footprint between its front edge and the wall.
    cot = 1 / math.tan(math.radians(35))
    ux, uy = [cot * func(math.radians(A)) for func in (math.cos, math.sin)]
    bounds = [y + radius * (uy + i * math.hypot(1, uy)) for i in (-1, 1)]
    assert 0 < bounds[0] < bounds[1] < c["wall_y"]
    assert radius * (ux + math.hypot(1, ux)) < c["separation"] / 2
    Y, X = np.ogrid[:H, :W]
    dark = frames[60] < 168
    floor = components(dark & (Y + 0.5 > row(0, 0)))
    parts = {}
    for side in DIRS:
        outside = (X + 0.5 - col(side)) ** 2 + (Y + 0.5 - row(y, z)) ** 2 > (px + 1.5) ** 2
        parts[side] = components(
            dark & outside & ((X < W / 2) == (side == "left")) & (Y < row(0, DROP))
        )
    assert not floor and all(len(parts[s]) == 1 for s in DIRS), (r["id"], parts, floor)
    result = dict(
        id=r["id"],
        sha256=sha(media(r)),
        ledge_pixels=parts,
        lower_floor_pixels=floor,
        footprint_y_m=bounds,
        frame=60,
    )
    if r["m"] == -1:
        ys = []
        for f in [EDGE, a, a + 1]:
            v = row(*pos(c, f, -1))
            # Position of the silhouette along its central vertical chord.
            x = int(col(r["side"]))
            idx = np.flatnonzero(
                (frames[f][:, x - 2 : x + 3].mean(1) < 168) & (abs(np.arange(H) + 0.5 - v) < px + 5)
            )
            assert abs(idx.size - 2 * px) < 8
            ys.append(float((idx[0] + idx[-1] + 1) / 2))
        rise = ys[0] - float(np.interp(crossing, [a, a + 1], ys[1:]))
        expected = row(*pos(c, EDGE, -1)) - row(*pos(c, crossing, -1))
        assert min(rise, expected) >= px and abs(rise - expected) < 4
        result.update(
            crossing=crossing,
            centers_y=ys,
            rise_px=rise,
            projection_px=expected,
            radius_px=px,
            rise_radii=rise / px,
        )
    return result


def verify():
    d = read(OUT / "preflight.json")
    assert d["passed"] and len(d["rows"]) == 24
    assert {r["id"]: sha(media(r)) for r in jobs() if r["panel"] == "plain"} == {
        r["id"]: r["sha256"] for r in d["rows"]
    }


if __name__ == "__main__":
    cv2.setNumThreads(1)
    with cf.ThreadPoolExecutor(max_workers=6) as pool:
        rows = list(pool.map(check, [r for r in jobs() if r["panel"] == "plain"]))
    rises = [r["rise_radii"] for r in rows if "rise_radii" in r]
    assert len(rows) == 24 and len(rises) == 6
    save(
        OUT / "preflight.json", dict(rows=rows, passed=True, utc=utc(), dark_below=168, min_area=30)
    )
    print("Passed", len(rows), min(rises), max(rises))
