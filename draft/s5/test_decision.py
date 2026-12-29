"""Synthetic boundary tests, independent of the test scene draw and renderer."""

from .decision import *
from .panel import wordings
import unittest


class Rules(unittest.TestCase):
    def test_captions(self):
        wordings()

    def test_cutoffs(self):
        def check(nums, valid=True):
            perf = {a: dict(score=dict(count=n), valid=valid) for a, n in zip(RUNS, nums)}
            return decide(perf, 6000)["decision"]

        self.assertEqual(check([10, 14, 10, 15]), "REJECTED")
        self.assertEqual(check([10, 15, 10, 15]), "CONTINUE")
        self.assertEqual(check([10, 14, 10, 15], False), "UNCLEAR")
        self.assertEqual(check([10, 15, 10, 15], False), "CONTINUE")
        self.assertEqual(check([10, 20, 10, 20, 10, 19]), "CONFIRMED")
        self.assertEqual(check([10, 20, 10, 20, 10, 18]), "UNCLEAR")
        self.assertEqual(check([10, 20, 10, 20, 10, 19], False), "UNCLEAR")
        self.assertEqual(check([7, 24, 24, 30, 8, 34]), "UNCLEAR")
        self.assertEqual(check([7, 9, 10, 14, 9, 15]), "REJECTED")

    def test_taught(self):
        data = [
            dict(arm=a, kind=k, group="taught", real_fix=False)
            for a in RUNS[:4]
            for k in ([NARROW[a]] if a in NARROW else TAUGHT)
            for i in range(8)
        ]
        for arm in RUNS[:4]:
            need = 5 if arm in NARROW else 29
            for r in [x for x in data if x["arm"] == arm][:need]:
                r["real_fix"] = True
        self.assertFalse(gate(data, RUNS[:4], 6000)["extend"])
        for a in RUNS[:4]:
            r = next(x for x in data if x["arm"] == a)
            r["real_fix"] = False
            self.assertTrue(gate(data, RUNS[:4], 6000)["extend"])
            self.assertFalse(gate(data, RUNS[:4], 9000)["extend"])
            r["real_fix"] = True

    def test_correlation(self):
        rows = []
        for g, kinds, n in [
            ("taught", ["fall"], 8),
            ("never", NOVEL, 16),
            ("cause", NOVEL[:2], 8),
            ("right", ["RIGHT"], 16),
        ]:
            for k in kinds:
                for i in range(n):
                    rows.append(
                        dict(
                            arm="N1",
                            adapter="N1-6000",
                            group=g,
                            scene=f"{k}-{i}",
                            kind=k,
                            within_half=i < 14,
                            category="KEPT" if i < 6 else "LOST",
                            real_fix=i < 5,
                            e=0.2 + i / 30,
                            bounciness=0.2 + i / 30,
                        )
                    )
        out = performance(rows, "N1", 6000)
        self.assertTrue(out["valid"])
        self.assertEqual(out["score"]["count"], 15)
        rows[-1]["bounciness"] = None
        out = performance(rows, "N1", 6000)
        self.assertFalse(out["valid"])
        self.assertIsNone(out["correlation"])


if __name__ == "__main__":
    unittest.main()
