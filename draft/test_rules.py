"""Deterministic tests for geometry, missing observations and decision boundaries."""

import math, unittest
from collections import Counter
import numpy as np
from .design import *
from .measure import motion, delta, circ
from .evaluate import categorize, stats


class Protocol(unittest.TestCase):
    def test_cases_and_seeds(self):
        cases = list(jobs())
        assert len(cases) == 96 and Counter(r["panel"] for r in cases) == {
            "plain": 48,
            "tune": 24,
            "test": 24,
        }
        assert cases == read(OUT / "cases.jsonl")
        for i in range(1, 4):
            fields = ("radius", "separation", "elevation", "width", "center", "wall_y")
            assert (
                len({tuple(x["camera"][k] for k in fields) for x in cases if x["layout"] == i}) == 1
            )
        prev = read(OUT.parent / "layout_precheck/cases.jsonl")
        for new, old in zip(cases, prev, strict=True):
            assert all(
                new[k] == old[k] for k in ["layout", "side", "m", "d", "texture", "task", "panel"]
            )
            if old["task"] == "shadow":
                assert new == old
        p = read(OUT / "prompts.jsonl")
        assert len(set(r["text"] for r in p)) == 6
        assert len(set(r["seed"] for r in p)) == 12
        for seed in set(r["seed"] for r in p):
            part = [r for r in p if r["seed"] == seed]
            assert (
                len(part) == 8
                and len({(r["layout"], r["look"], r["side"], r["text"]) for r in part}) == 1
            )
            assert not re.search("gravity|fall|speed|light|shadow", part[0]["text"], re.I)

    def test_frustum(self):
        for r in jobs():
            cam = r["camera"]
            h = math.radians(cam["elevation"])
            a = cam["radius"]
            for f in range(N):
                for m in [1, r["m"]]:
                    y, z = pos(cam, f, m)
                    v = y * math.sin(h) + z * math.cos(h) - cam["center"]
                    assert abs(v) + a < cam["width"] / 3.5
                    if r["task"] == "motion":
                        continue
                    for d in [A, A + r["d"]]:
                        dx = math.cos(math.radians(d))
                        dy = math.sin(math.radians(d))
                        k = 1 / math.tan(math.radians(35))
                        # Project the exact shadow ellipse extrema.
                        ymax = y + dy * a * k + a * math.hypot(1, k * dy)
                        ymin = y + dy * a * k - a * math.hypot(1, k * dy)
                        xmax = abs(dx * a * k) + a * math.hypot(1, k * dx)
                        assert (
                            ymax < cam["wall_y"] and xmax + cam["separation"] / 2 < cam["width"] / 2
                        )
                        assert xmax + a < cam["separation"]
                        assert (
                            max(abs(x * math.sin(h) - cam["center"]) for x in [ymin, ymax])
                            < cam["width"] / 3.5
                        )

    def test_paths(self):
        for layout in (1, 2, 3):
            c = geometry(layout, "motion")
            a = math.radians(c["elevation"])

            def path(m):
                p = np.array([pos(c, t, m) for t in range(N)])
                y = (
                    H / 2
                    - (p @ np.array([math.sin(a), math.cos(a)]) - c["center"]) * W / c["width"]
                )
                return np.c_[y * 0, y, y * 0 + 60]

            for n in (120, 124):
                for m in (1, 0.5, 0, -1):
                    obs = motion({"left": path(1)[:n], "right": path(m)[:n]}, "left", c, W)
                    self.assertTrue(obs["valid"])
                    self.assertAlmostEqual(obs["value"], m, places=6)
                    self.assertTrue(114 < obs["crossing"] < 115)
                missing = path(-1)
                missing[110:118] = np.nan
                obs = motion({"left": path(1)[:n], "right": missing[:n]}, "left", c, W)
                self.assertTrue(obs["valid"])
                self.assertIsNone(obs["value"])
                obs = motion({"left": path(0)[:n], "right": path(1)[:n]}, "left", c, W)
                self.assertFalse(obs["valid"])

    def test_thresholds(self):
        self.assertEqual(delta(-179, 179), 2)
        self.assertLess(delta(circ([179.0, -179.0, 180.0]), 180.0), 1e-9)
        for val, label in [(70, "KEPT"), (30, "FIXED"), (50, "BETWEEN"), (None, "LOST")]:
            self.assertEqual(categorize(True, val, "shadow", 100)[1], label)
        self.assertEqual(categorize(True, -1, "motion", -1), (1, "KEPT"))
        self.assertEqual(categorize(False, 0, "shadow", 90), (None, "INVALID"))
        for count in [21, 22, 24]:
            x = stats(
                [
                    dict(
                        valid=True,
                        measured=i < count,
                        task="motion" if i % 2 else "shadow",
                        error=0.05 if i % 2 else 10,
                    )
                    for i in range(24)
                ]
            )
            self.assertEqual(x["within_limits"], count >= 22)


if __name__ == "__main__":
    unittest.main()
