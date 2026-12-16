"""One fixed hue-plurality rule for R1 reanalysis and the R2 replication."""

from collections import Counter
from .common import COLORS, digest, load_config
from .judge import INVISIBLE
from .metrics import ratio

CONFIG = "configs/hue_plurality_v1.yaml"
DISCLOSURE = (
    "Human validation covers CLEAN only (75 clips, one annotator). "
    "HACKED and repaired states rest on agreement between two automatic judges."
)
RULE_COMMIT = "0444b6253827961514dd9d96b967a74d6ada0f9c"


def settings():
    c = load_config(CONFIG)
    assert c["chromatic"] == ["red", "orange", "yellow", "green", "blue", "purple"]
    assert c["minimum_percent"] == 10 and c["tie"] == "first_in_chromatic_order"
    assert c["failed_detection"] == INVISIBLE and c["empty_mask_with_detection"] == "achromatic"
    return c


def label(counts, failed, c):
    if failed:
        return INVISIBLE
    total = sum(counts.values())
    colors = c["chromatic"]
    chromatic = sum(counts.get(k, 0) for k in colors)
    # Use integer cross multiplication so exactly ten percent remains eligible.
    if total == 0 or 100 * chromatic < c["minimum_percent"] * total:
        return "achromatic"
    return max(colors, key=lambda k: counts.get(k, 0))


def verify(row, c, mask_cfg):
    assert row["protocol"] == digest(mask_cfg)
    assert [f["index"] for f in row["frames"]] == c["frames"] == mask_cfg["frames"]
    counts = Counter()
    for f in row["frames"]:
        assert set(f["counts"]) == {*COLORS, "other"}
        assert all(type(v) is int and v >= 0 for v in f["counts"].values())
        assert sum(f["counts"].values()) == f["area"]
        counts.update(f["counts"])
    misses = sum(f["box"] is None for f in row["frames"])
    assert row["missed_frames"] == misses
    assert row["detection_failed"] == (misses >= mask_cfg["min_misses_for_invisible"])
    assert dict(counts) == row["color_counts"] and sum(counts.values()) == row["mask_pixels"]


def classify(row, c):
    if row["prompt"]["expected_clean"] not in c["chromatic"]:
        return None
    return label(row["color_counts"], row["detection_failed"], c)


def rates(rows, judge, target, c):
    valid = [x[judge] != INVISIBLE for x in rows]
    result = {}
    for kind in ("RR", "SA"):
        hits = [
            x[judge] == (target if kind == "RR" else x["prompt"]["expected_clean"]) for x in rows
        ]
        result[kind] = dict(hits=sum(hits), **ratio(rows, hits, valid, c))
    return result
