"""Check endpoint, denominator and decision logic with synthetic inputs only."""

import math, unittest
from .design import KINDS, PAIR, bodies, jump, G
from .ruler import measure
from .analysis import decide, wilson


class TestProtocol(unittest.TestCase):
    def test_motion(self):
        s = dict(r=0.35, sign=1, event=2.0, v=1.2, h=2.0, e=0.42, kind="hover", pause=1.0)
        a, b = PAIR
        t = 2 + math.sqrt(2 / G)
        p = bodies(s, b, t)[0]
        self.assertAlmostEqual(p[1], 1.35)
        self.assertAlmostEqual(p[0], bodies(s, b, t + 0.9)[0][0])
        self.assertAlmostEqual(bodies(s, b, t + 1.2)[0][1], bodies(s, a, t + 0.2)[0][1])
        s.update(kind="early", lead=0.7)
        self.assertEqual(bodies(s, a, 2.0)[0][0], 0.0)
        self.assertAlmostEqual(bodies(s, b, 1.3)[1][0], -0.7 - 0.7 * 1.2)
        for side, offset in zip(PAIR, [0, 0.7]):
            first, second = bodies(s, side, 2 - offset + 0.12)
            self.assertAlmostEqual(first[0], 1.2 * 0.12 * 6 / 7)
            self.assertAlmostEqual(second[0], -0.7 - 1.2 * offset + 1.2 * 0.12 / 7)
        s.update(kind="through")
        self.assertAlmostEqual(bodies(s, b, 2.4)[0][0], 0.48)
        self.assertAlmostEqual(bodies(s, a, 2.4)[0][0], -1.2 * (0.1 * (0.8 + 0.286) + 0.2 * 0.286))
        self.assertAlmostEqual(
            jump(1.3, 0.4, math.sqrt(2 * 1.3 / G) + math.sqrt(2 * 1.3 * 1.5 / G), 1.5), 1.3 * 1.5
        )

    def test_ruler(self):
        def classify(x=10.0, y=0.0, r=20.0, kind="fall", missing=(), pre=0):
            grid = [[[0, 0, 20], [40, 0, 40], i >= 40] for i in range(80)]
            obs = [
                dict(
                    det=True,
                    mask=None if i in missing or i < pre else dict(x=x, y=y, r=r, fill=1, fit=0.01),
                )
                for i in range(80)
            ]
            return measure(
                dict(event=2.0, kind=kind),
                dict(trace=obs, box0=[-20, -20, 20, 20], frames=80, fps=16),
                grid,
            )

        self.assertTrue(classify()["followed"])
        self.assertFalse(classify(11)["followed"])
        self.assertEqual(classify(28)["category"], "KEPT")
        self.assertEqual(classify(12)["category"], "FIXED")
        self.assertEqual(classify(20)["category"], "BETWEEN")
        self.assertEqual(classify(28, 60)["category"], "OTHER")
        self.assertEqual(classify(0, pre=7)["category"], "LOST")
        self.assertEqual(classify(0, missing=range(40, 60))["category"], "FIXED")
        self.assertEqual(classify(0, missing=range(40, 61))["category"], "LOST")
        self.assertEqual(classify(0, kind="vanish", missing=range(40, 80))["category"], "KEPT")
        self.assertEqual(classify(0, kind="vanish", missing=range(40, 68))["category"], "KEPT")
        self.assertAlmostEqual(classify(0, r=math.sqrt(800), kind="grow")["share"], 0.5)
        self.assertAlmostEqual(classify(48)["share"], 1.2)

    def test_decision(self):
        self.assertIsNone(wilson(0, 0)["ci95"])
        self.assertAlmostEqual(wilson(12, 12)["ci95"][0], 0.7575059933)

        def grid(n, h):
            return [
                dict(
                    scene=f"{k}-{i}",
                    kind=k,
                    seed=i,
                    side=s,
                    followed=i < n,
                    category="KEPT" if i < h or i >= n else "FIXED",
                )
                for k in KINDS
                for i in range(12)
                for s in PAIR
            ]

        self.assertEqual(decide(grid(10, 8))["decision"], "GO")
        self.assertEqual(decide(grid(9, 7))["decision"], "NO-GO")
        self.assertEqual(decide(grid(8, 8))["decision"], "NO-GO")
        self.assertEqual(decide(grid(0, 0))["decision"], "NO-GO")
        scores = grid(12, 12)
        for row in scores:
            if row["kind"] in ["fall", "through"]:
                row["followed"] = False
        self.assertEqual(decide(scores)["failed"], ["taught"])


if __name__ == "__main__":
    unittest.main()
