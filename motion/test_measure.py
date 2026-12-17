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
