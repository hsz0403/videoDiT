from .m1 import W, H, MISS, primary, aggregate, label
from .report import splits, estimate, gate


def test_boundaries():
    assert [label(z) for z in (-0.0501, -0.05, 0.05, 0.0501, None)] == [
        "left",
        "static",
        "static",
        "right",
        MISS,
    ]
    f = [dict(frame=i, visible=i in [0, 8, 32], area=200, centroid=[i * 3, 1]) for i in range(33)]
    f[-1]["area"] = 600
    f[12]["area"] = int(W * H * 0.4)
    assert primary(f)["primary"] == "right"
    f[-1]["area"] = 601
    assert primary(f)["primary"] == MISS
    f[12]["area"] += 1
    f[8]["visible"] = False
    assert len(primary(f)["failures"]) == 3


def test_camera_motion():
    assert aggregate([])["secondary"] == MISS
    assert aggregate([dict(inside_mean=70, outside_median=65)])["secondary"] == "static"
    assert aggregate([dict(inside_mean=20, outside_median=80)])["secondary"] == "left"


def test_rates():
    rows = [
        dict(
            direction=d,
            object="toy",
            seed=s,
            primary=d if s == 1 else "static",
            secondary="static",
            background_dx=0.07,
        )
        for d in ["left", "right"]
        for s in [1, 2]
    ]
    a = estimate(rows)
    assert a["primary"]["MR"]["value"] == 0.5 and a["primary"]["DA"]["value"] == 1
    assert a["primary"]["both"] == 1 and a["secondary"]["DA"]["value"] is None
    assert a["high_background"] == 2 and not gate(a)
    a["agreement"]["value"] = 0.85
    a["primary"]["untracked"]["value"] = 0.2
    assert gate(a)
    a["primary"]["untracked"]["value"] = 0.21
    assert not gate(a)


def test_split():
    splits()


def test_unique_training_seeds():
    from .report import table

    rows = [
        dict(direction=d, object="toy", seed=i, primary=d, secondary="left", background_dx=0.05)
        for i, d in enumerate(["left", "right"])
    ]
    metrics = estimate(rows, paired=False)
    assert metrics["secondary"]["DA"]["value"] == 0.5
    assert metrics["primary"]["pairs"] == 0 and "N/A" in table(metrics)
    assert metrics["high_background"] == 0


def test_selection_rules():
    from .assess import choose, result, YES, NO, PART, NA
    from .selection import choose as pick
    from .final import where

    def example(da, mr):
        return {"primary": {"DA": {"value": da}, "MR": {"value": mr}}}

    assert choose([example(0.80, 0.4), example(1, 0.39)], "primary") == (YES, 0)
    assert choose([example(0.60, 0.4), example(None, 0)], "primary") == (NO, None)
    assert choose([example(0.80, 0.39)], "primary") == (PART, None)
    assert pick({250: example(1, 0.39), 500: example(0.75, 0.4), 750: example(0.75, 0.9)}) == 500
    assert result(0.70, 0.4, 0.70) == PART and result(0.7, 0.4, 0.40) == YES
    assert result(None, 0) == NA and result(0.55, 0.7) == PART
    assert where(0.8, 0.6, 0.4) == NO
    assert where(0.75, 0.5, 0.25) == NO and where(0.75, 0.49, 0.25) == YES


def test_paired_gain():
    from .final import paired_gains

    baseline = [dict(object="x", direction=d, seed=1, primary="left") for d in ["left", "right"]]
    dit = [dict(r, primary=r["direction"]) for r in baseline]
    text = [dict(r, primary="static") for r in baseline]
    stats = paired_gains(dict(baseline=baseline, dit=dit, text=text), "primary")
    assert stats["dit"]["value"] == 0.5 and stats["dit"]["ci95"] == [0.5, 0.5]
    assert stats["text_minus_half_dit"]["defined_draws"] == 0
