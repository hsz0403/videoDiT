"""Verify decoded held-out control pixels without using model outputs."""

from .inspect_inputs import pixels
from .design import *
from concurrent.futures import ProcessPoolExecutor
import numpy as np


def audit(item):
    s, records = item
    assert [r["variant"] for r in records] == ["RIGHT", *variants(s)]
    assert len({(c["inv_min"], c["inv_max"]) for c in records}) == 1
    assert s3.eligible(s)
    for r in records:
        assert sha(ctrl(r["clip"])) == r["sha256"]
        if r["variant"] != "RIGHT":
            assert check(s, r["variant"])[0] is None
    first = math.ceil(s["event"] * 16)
    counts = [0] * len(variants(s))
    for i, (a, *bs) in enumerate(zip(*(pixels(ctrl(r["clip"])) for r in records), strict=True)):
        for j, b in enumerate(bs):
            count = np.count_nonzero(a[:, :, 0] != b[:, :, 0])
            assert not count or i >= first
            counts[j] += count
    assert i == 80 and all(counts)
    return dict(
        scene=s["id"],
        frames=i + 1,
        common_prefix=first,
        changed_pixels=dict(zip(variants(s), counts)),
        clipped_pixels=sum(r["clipped_min"] + r["clipped_max"] for r in records),
    )


if __name__ == "__main__":
    rows = read(scene_file("test"))
    depth = read(OUT / "test/depth.jsonl")
    assert len({c["sha256"] for c in depth}) == len(depth) == 168
    with ProcessPoolExecutor(max_workers=8) as pool:
        checks = list(
            pool.map(audit, [(s, [r for r in depth if r["scene"] == s["id"]]) for s in rows])
        )
    save(OUT / "test/control_audit.jsonl", checks)
    print("TEST_AUDIT", len(checks), sum(r["clipped_pixels"] > 0 for r in checks))
