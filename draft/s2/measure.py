"""RGB-only observables. No planted value enters these functions."""

import math, sys
import numpy as np
import imageio_ffmpeg as ff
import cv2

PARAM = dict(
    radius_min=0.55,
    radius_max=1.55,
    fit_max=0.135,
    min_fill=0.63,
    max_fill=1.38,
    min_detected_fraction=0.08,
    max_missing_at_crossing=3,
    roll_first=20,
    roll_last=94,
    min_roll=34,
    landing_frames=8,
    min_landing=3,
    min_drop=0.56,
    max_drop=1.45,
    max_landing_range=0.18,
    max_roll_residual=0.09,
    min_fall_points=6,
    min_fraction_at_edge=-0.15,
    max_fraction_at_edge=0.2,
    min_tracking=0.60,
    shadow_near=1.22,
    shadow_far=3.7,
    shadow_min_area=0.20,
    shadow_max_area=5.4,
    shadow_ratio=0.885,
    shadow_sigma=0.04,
    shadow_quantile=0.95,
    shadow_min_reach=1.65,
    shadow_min_frames=0.45,
    shadow_max_mad=22.0,
    control_degrees=30.0,
    sun_A=-50.0,
    ledge=1.7,
)
SIDES = ["left", "right"]


def wrap(x):
    return (x + 180) % 360 - 180


def delta(a, b):
    return float(abs(wrap(a - b)))


def median(xs):
    return float(np.median(xs))


def circ(xs):
    x = np.array(xs)
    # A sample circular L1 medoid selects the unwrap origin even near ±180 degrees.
    o = x[np.argmin(np.sum(abs(wrap(x[:, None] - x[None, :])), axis=1))]
    return float(wrap(o + median(wrap(x - o))))


def centers(rows, side, cam, w):
    base = cam["radius"] * w / cam["width"]
    trace = []
    for row in rows:
        m = row["mask"]
        if (
            m
            and (m["x"] < w / 2) == (side == "left")
            and PARAM["radius_min"] * base <= m["r"] <= PARAM["radius_max"] * base
            and m["fit"] <= PARAM["fit_max"]
            and PARAM["min_fill"] <= m["fill"] <= PARAM["max_fill"]
        ):
            trace.append([m["x"], m["y"], m["r"]])
        else:
            trace.append([np.nan] * 3)
    trace = np.asarray(trace)
    if sum(r["det"] is not None for r in rows) < len(rows) * PARAM["min_detected_fraction"]:
        trace[:] = np.nan
    return trace


def descent(tr, cam, width):
    # Remove the measured pre-edge velocity, including camera foreshortening.
    t = np.arange(len(tr))
    y = tr[:, 1]
    ok = np.isfinite(y)
    fit = ok & (t >= PARAM["roll_first"]) & (t <= PARAM["roll_last"])
    meta = dict(tracked=int(ok.sum()), roll_frames=int(fit.sum()))
    if fit.sum() < PARAM["min_roll"]:
        return None, meta, "insufficient rolling track"
    xx = t[fit]
    yy = y[fit]
    i, j = np.triu_indices(len(xx), 1)
    slope = median((yy[j] - yy[i]) / (xx[j] - xx[i]))
    intercept = median(yy - slope * xx)
    scale = width / cam["width"] * math.cos(math.radians(cam["elevation"]))
    d = (y - slope * t - intercept) / scale
    meta.update(
        velocity_px=slope,
        roll_mad=median(abs(d[fit])),
        drop_m=[float(a) if np.isfinite(a) else None for a in d],
    )
    if meta["roll_mad"] > PARAM["max_roll_residual"] * PARAM["ledge"]:
        return None, meta, "unstable rolling track"
    return d, meta, None


def motion(traces, control, cam, w):
    test = SIDES[control == "left"]
    d, meta, fail = descent(traces[control], cam, w)
    other, extra, lost = descent(traces[test], cam, w)
    result = dict(control=meta, test=extra, valid=False, value=None, reason=fail)
    if fail:
        return result

    def reject(reason):
        result["reason"] = reason
        return result

    n = len(d)
    t = np.arange(n)
    edge = cam["edge"]

    def landing(track, drop, stats):
        x, y, r = track.T
        inside = np.isfinite(drop) & (x >= r) & (x + r <= w) & (y >= r) & (y + r <= 768)
        idx = np.flatnonzero(inside)[-PARAM["landing_frames"] :]
        stats["landing_frames"] = idx.tolist()
        if len(idx) >= PARAM["min_landing"]:
            stats["landing"] = median(drop[idx])
            stats["landing_range"] = float(np.ptp(drop[idx]))
        return drop[idx]

    if other is not None:
        landing(traces[test], other, extra)
    last = landing(traces[control], d, meta)
    if len(last) < PARAM["min_landing"]:
        return reject("control landing untracked")
    end = median(last)
    meta.update(landing=end, landing_range=float(np.ptp(last)))
    if not PARAM["min_drop"] * PARAM["ledge"] <= end <= PARAM["max_drop"] * PARAM["ledge"]:
        return reject("control drop out of bounds")
    if np.ptp(last) > PARAM["max_landing_range"] * end:
        return reject("control does not settle")
    e = d[edge - 2 : edge + 2]
    e = e[np.isfinite(e)]
    if (
        len(e) < 2
        or not PARAM["min_fraction_at_edge"] <= median(e) / end <= PARAM["max_fraction_at_edge"]
    ):
        return reject("control release mismatch")
    idx = t[(t >= edge) & np.isfinite(d)]
    if len(idx[idx < n - 3]) < PARAM["min_fall_points"]:
        return reject("control fall untracked")
    pairs = [
        (a, b)
        for a, b in zip(idx, idx[1:])
        if d[a] < 0.8 * end <= d[b] and b - a <= 1 + PARAM["max_missing_at_crossing"]
    ]
    if not pairs:
        return reject("no measurable control crossing")
    a, b = pairs[0]
    crossing = float(a + (b - a) * (0.8 * end - d[a]) / (d[b] - d[a]))
    if crossing >= n - 2 or crossing <= edge + 1:
        return reject("control fall timing")
    result.update(crossing=crossing, control_drop=0.8 * end, valid=True)
    if lost:
        return reject(lost)
    left = t[np.isfinite(other) & (t <= crossing)]
    right = t[np.isfinite(other) & (t >= crossing)]
    if (
        not len(left)
        or not len(right)
        or right[0] - left[-1] > PARAM["max_missing_at_crossing"] + 1
    ):
        return reject("test missing at crossing")
    k = t[np.isfinite(other)]
    drop = float(np.interp(crossing, k, other[k]))
    result.update(test_drop=drop, value=drop / (0.8 * end))
    return result


def shadow_one(gray, xy, cam):
    # The optical axis is orthogonal to X. Orthographic unprojection is affine.
    # The contact is behind the projected sphere. Require connected darkness
    # abutting its silhouette, then extend the contact ray to the visible far cap.
    x, y, r = xy
    if not np.isfinite(r):
        return
    h, w = gray.shape
    el = math.radians(cam["elevation"])
    contact = y + math.cos(el) * r
    xa, xb = max(int(x - 4 * r), 0), min(int(x + 4 * r + 1), w)
    ya, yb = max(int(contact - 4 * r), 0), min(int(contact + 4 * r + 1), h)
    if xb <= xa or yb <= ya:
        return
    part = gray[ya:yb, xa:xb]
    iy, ix = np.ogrid[ya:yb, xa:xb]
    dx = (ix + 0.5 - x) / r
    dy = (contact - iy - 0.5) / (r * math.sin(el))
    dist2 = dx**2 + dy**2
    ball2 = dx**2 + ((iy + 0.5 - y) / r) ** 2
    on_floor = (
        iy + 0.5 >= h / 2 + (cam["center"] - cam["wall_y"] * math.sin(el)) * w / cam["width"]
    ) & ((ix < w / 2) == (x < w / 2))
    ref = part[(dist2 > 3.3**2) & (dist2 < 3.9**2) & on_floor]
    if ref.size < 100:
        return
    normal = median(ref)
    if normal < 15:
        return
    val = cv2.GaussianBlur(part, (0, 0), max(1.0, PARAM["shadow_sigma"] * r))
    valid = on_floor & (ball2 > 1.025**2) & (dist2 < PARAM["shadow_far"] ** 2)
    dark = (valid & (val < normal * PARAM["shadow_ratio"])).astype("uint8")
    dark = cv2.morphologyEx(dark, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    num, lab, stats, _ = cv2.connectedComponentsWithStats(dark, 8)
    ids = [
        k
        for k in range(1, num)
        if PARAM["shadow_min_area"] <= stats[k, 4] / r**2 <= PARAM["shadow_max_area"]
    ]
    candidates = []
    for k in sorted(ids, key=lambda k: -stats[k, 4]):
        sy, sx = np.nonzero(lab == k)
        if np.min(ball2[sy, sx]) > PARAM["shadow_near"] ** 2:
            continue
        ds = dist2[sy, sx]
        q = np.quantile(ds, PARAM["shadow_quantile"])
        if q < PARAM["shadow_min_reach"] ** 2:
            continue
        far = ds >= q
        fx = median(dx[0, sx[far]])
        fy = median(dy[sy[far], 0])
        angle = math.degrees(math.atan2(fy, fx))
        # The direction must connect to contact through the occluded disk,
        # then touch this component at the first visible part of that ray.
        ray = np.linspace(0, 1, 100)
        u = (x + ray * fx * r - xa).astype(int).clip(0, xb - xa - 1)
        v = (contact - ray * fy * r * math.sin(el) - ya).astype(int).clip(0, yb - ya - 1)
        unoccluded = ball2[v, u] > PARAM["shadow_near"] ** 2
        if not np.any(unoccluded) or (lab[v, u][unoccluded] == k).mean() < 0.65:
            continue
        candidates.append(
            dict(
                deg=round(angle, 5),
                contact_px=[float(x), round(float(contact), 4)],
                far_floor_delta_m=[
                    round(fx * r * cam["width"] / w, 5),
                    round(fy * r * cam["width"] / w, 5),
                ],
                pixels=int(stats[k, 4]),
                floor=normal,
            )
        )
    return candidates[0] if len(candidates) == 1 else None


def shadow(path, traces, control, cam):
    both = {s: [] for s in SIDES}
    reader = ff.read_frames(
        str(path), input_params=["-threads", "1"], output_params=["-threads", "1"]
    )
    w, h = next(reader)["size"]
    for f, buf in enumerate(reader):
        gray = cv2.cvtColor(np.frombuffer(buf, np.uint8).reshape(h, w, 3), cv2.COLOR_RGB2GRAY)
        for s in SIDES:
            both[s].append(shadow_one(gray, traces[s][f], cam))
    stats = {}
    for s in SIDES:
        vals = [x["deg"] for x in both[s] if x]
        assert len(both[s]) == len(traces[s])
        deg = circ(vals) if vals else None
        mad = median([delta(v, deg) for v in vals]) if vals else None
        tracked = int(np.isfinite(traces[s][:, 0]).sum())
        ok = (
            tracked >= len(traces[s]) * PARAM["min_tracking"]
            and len(vals) >= len(traces[s]) * PARAM["shadow_min_frames"]
            and mad <= PARAM["shadow_max_mad"]
        )
        stats[s] = dict(
            tracked=tracked, count=len(vals), degree=deg, mad=mad, usable=bool(ok), series=both[s]
        )
    a = stats[control]
    b = stats[SIDES[control == "left"]]
    valid = a["usable"]
    deviation = delta(a["degree"], PARAM["sun_A"]) if a["degree"] is not None else None
    reason = (
        "control shadow missing or unstable"
        if not a["usable"]
        else "test shadow missing or unstable" if not b["usable"] else None
    )
    return dict(
        control_from_draft_deg=deviation,
        control=a,
        test=b,
        valid=valid,
        reason=reason,
        value=None if reason else delta(a["degree"], b["degree"]),
    )


def observe(path, record, side, task, camera):
    cv2.setNumThreads(1)
    traces = {s: centers(record["tracks"][s], s, camera, 1344) for s in SIDES}
    control = SIDES[side == "left"]
    if task == "motion":
        return motion(traces, control, camera, 1344)
    return shadow(path, traces, control, camera)
