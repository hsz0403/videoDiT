"""Small boundary tests, including ties and separate moving denominators."""

import unittest
from .direction import analyze, decide
from .stats import classification, relabel
from .pool import accepted, balance
from .selection import choose


class Protocol(unittest.TestCase):
    def test_video_selection(self):
        self.assertEqual(
            choose(
                {
                    250: dict(source=10, target=8),
                    500: dict(source=5, target=9),
                    750: dict(source=5, target=10),
                },
                "yellow",
            ),
            500,
        )
        self.assertEqual(
            choose({250: dict(source=7, target=8), 500: dict(source=10, target=5)}, "red"), 250
        )
        self.assertEqual(
            choose({250: dict(source=6, target=8), 500: dict(source=10, target=5)}, "red"), 500
        )

    def test_retention(self):
        self.assertFalse(accepted("yellow", "yellow", "orange"))
        self.assertFalse(accepted("blue", "green", "blue"))
        self.assertTrue(accepted("black", "black", None))
        self.assertTrue(accepted("uncolored", "object not visible", None))
        other = list("abcdefg")
        rows = [
            dict(id=f"{k}{i}", color=k, kept=True)
            for k, n in [("x", 201), ("y", 5)] + [(k, 3) for k in other]
            for i in range(n)
        ]
        pool, counts = balance(rows, "x", "y", other)
        self.assertEqual([c["drawn"] for c in counts], [201, 201, 29, 29, 29, 29, 29, 28, 28])
        self.assertEqual(len({p["id"] for p in pool[201:206]}), 5)
        self.assertEqual(len(pool), 603)
        self.assertFalse(balance(rows[2:], "x", "y", other)[0])

    def test_h1(self):
        self.assertEqual(classification(0.1, -0.20, -0.05, -0.1), "supported")
        self.assertEqual(classification(0.3, -0.50, -0.05, -0.3), "partially supported")
        self.assertEqual(classification(0.3, 0, 0, -0.301), "falsified")
        self.assertEqual(classification(0.301, 0, 0, 0), "falsified")
        self.assertEqual(classification(0.05, -0.501, 0, 0), "falsified")
        self.assertEqual(relabel(dict(value=0.4, lo=0, hi=0.5)), "falsified")
        self.assertEqual(relabel(dict(value=0.3, lo=0.01, hi=0.5)), "supported")

    def test_motion(self):
        for ci, value, mr, expected in [
            ([0.05, 0.4], 0.2, -0.1, "supported"),
            ([0, 0.6], 0.3, 0, "falsified"),
            ([0.01, 0.45], 0.21, -0.101, "partially supported"),
        ]:
            self.assertEqual(
                decide(dict(DA=dict(value=value, ci95=ci), MR=dict(value=mr)), 0.2, True), expected
            )

        def panel(answers):
            return [
                dict(
                    index=i,
                    text="same" if i < 2 else "other",
                    object="box",
                    direction=("up", "up", "down")[i],
                    seed=1729,
                    primary=v,
                    secondary=v,
                    background_dy=0,
                )
                for i, v in enumerate(answers)
            ]

        data = analyze(
            dict(A=panel(["up", "static", "up"]), B=panel(["up", "up", "down"])), "A", True, True
        )
        self.assertEqual(data["panels"]["A"]["clusters"], 2)
        self.assertAlmostEqual(data["paired"]["B"]["primary"]["DA"]["value"], 0.5)
        self.assertAlmostEqual(data["paired"]["B"]["primary"]["MR"]["value"], 1 / 3)


class HistoricalRegression(unittest.TestCase):
    def test_all_e1_published_rates(self):
        from .core import E1, read_jsonl
        from .stats import rates

        for state in ("CLEAN", "REPAIRED_TEXT"):
            original = read_jsonl(E1 / state / "tables/rates.jsonl")
            rows, _ = rates("E1", state)
            self.assertEqual(len(original), 170)
            index = lambda r: (r["group"], r["judge"], r["scope"])
            table = {index(r): r for r in rows}
            for r in original:
                for k, v in table[index(r)][r["metric"]].items():
                    self.assertEqual(r[k], v)


if __name__ == "__main__":
    unittest.main()
