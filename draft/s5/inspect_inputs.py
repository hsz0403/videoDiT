"""Recheck every scene and decoded prefix. Build one private binary loss mask per scene."""

from .design import *
import numpy as np, imageio_ffmpeg as ff
from scipy.ndimage import maximum_filter
from concurrent.futures import ProcessPoolExecutor
import sys


def pixels(path):
    stream = ff.read_frames(
        str(path), input_params=["-threads", "1"], output_params=["-threads", "1"]
    )
    meta = next(stream)
    assert meta["size"] == (832, 480) and meta["fps"] == 16 and meta["codec"] == "h264"
    for b in stream:
        yield np.frombuffer(b, dtype=np.uint8).reshape(480, 832, 3)


def loss_mask(diff):
    assert diff.shape == (81, 480, 832)
    space = diff.reshape(81, 60, 8, 104, 8).any(axis=(2, 4))
    hot = np.concatenate((space[:1], space[1:].reshape(20, 4, 60, 104).any(axis=1)))
    return hot, maximum_filter(hot, size=3, mode="constant", cval=0)


def inspect(item):
    s, clips = item
    scene = s["id"]
    assert all(check(s, v)[0] is None for v in variants(s))
    assert len({(c["inv_min"], c["inv_max"]) for c in clips}) == 1
    assert [c["variant"] for c in clips] == ["RIGHT", *variants(s)]
    start = math.ceil(s["event"] * 16)
    streams = []
    for c in clips:
        path = ctrl(c["clip"])
        assert sha(path) == c["sha256"]
        streams.append(pixels(path))
    diff = np.zeros((81, 480, 832), dtype=np.bool_)
    counts = [0] * (len(clips) - 1)
    for i, (first, *rest) in enumerate(zip(*streams, strict=True)):
        for j, p in enumerate(rest):
            changes = first[:, :, 0] != p[:, :, 0]
            counts[j] += int(changes.sum())
            diff[i] |= changes
    assert i == 80 and not diff[:start].any() and all(counts)
    hot, grown = loss_mask(diff)
    assert 0 < hot.sum() < grown.sum() < grown.size
    dest = RAM / "masks" / (scene + ".npy")
    dest.parent.mkdir(exist_ok=True, parents=True)
    if dest.exists():
        assert np.array_equal(np.load(dest), grown)
    else:
        np.save(dest, grown)
    return dict(
        scene=scene,
        common_prefix=start,
        changed_pixels=dict(zip(variants(s), counts)),
        changed_cells=int(hot.sum()),
        weighted_cells=int(grown.sum()),
        total_cells=int(grown.size),
        mask_sha256=sha(dest),
        clipped_pixels=sum(x["clipped_min"] + x["clipped_max"] for x in clips),
        min_clear={v: sum(r[2] for r in reference(s, v, "depth")[1]) for v in variants(s)},
    )


def main():
    scenes = read(scene_file("train"))
    depth = read(OUT / "train/depth.jsonl")
    assert len({r["sha256"] for r in depth}) == len(depth) == len(scenes) * 7
    groups = [(s, [c for c in depth if c["scene"] == s["id"]]) for s in scenes]
    with ProcessPoolExecutor(max_workers=8) as ex:
        rows = list(ex.map(inspect, groups))
    save(OUT / "train/control_audit.jsonl", rows)
    print(
        "AUDIT_READY",
        len(rows),
        min(min(r["min_clear"].values()) for r in rows),
        sum(r["clipped_pixels"] > 0 for r in rows),
    )


if __name__ == "__main__":
    main()
