"""CPU tests for the registered boundaries, entirely independent of Round 6 outcomes."""

import unittest
from unittest.mock import patch
from .core import DIRS, STATIC, MISS, J, definitions
from .judge import label, failures, choose, check_b
from .panels import jobs, passes
from round5.measures import analyze


class Protocol(unittest.TestCase):
    def test_zones_and_failures(self):
        self.assertEqual(
            [label(x, 15) for x in (None, -16, -15, 0, 15, 16)],
            [MISS, DIRS[1], STATIC, STATIC, STATIC, DIRS[0]],
        )
        c = dict(area_cap=0.5, min_visible=3, ratio_cap=3)
        r = dict(available=True, max_area_fraction=0.5, sampled_visible=3, area_ratio=3)
        self.assertFalse(failures(r, c))
        self.assertEqual(
            len(failures(dict(r, max_area_fraction=0.501, sampled_visible=2, area_ratio=3.001), c)),
            3,
        )
        self.assertTrue(failures(dict(available=False), c))

    def test_ties(self):
        grid = [
            dict(
                minimum20=19, sum20=79, perfect=9, min_visible=m, area_cap=a, ratio_cap=r, degrees=z
            )
            for m in [2, 3, 4]
            for r in [4, 5]
            for a in [0.5, 0.6, 0.7, 0.8]
            for z in [2, 3, 7, 9]
        ]
        alt = dict(grid[0], minimum20=18, sum20=80)
        self.assertEqual(
            choose(grid + [alt]),
            (dict(min_visible=3, ratio_cap=4, area_cap=0.6, degrees=3), len(grid)),
        )

    def test_validation(self):
        for n in range(21, 36):
            k = (19 * 2 * n + 19) // 20
            t = (19 * n + 19) // 20
            a = (27 * n + 9) // 10
            s = dict(objects=n, clips=3 * n, agreement=a, **{j: dict(sign=k, static=t) for j in J})
            self.assertTrue(all(check_b(s).values()))
            self.assertFalse(check_b(dict(s, agreement=a - 1))["agreement"])
            for j in J:
                for name in ("sign", "static"):
                    v = dict(s[j])
                    v[name] -= 1
                    self.assertFalse(check_b(dict(s, **{j: v}))[j + "_" + name])

    def test_all_wordings(self):
        objs, words, _ = definitions()
        mock = {k: [n for n, _ in g] for k, g in zip(["dev", "eval"], [objs[:10], objs[10:]])}
        with patch("round6.panels.retained", return_value=mock):
            dev = jobs(True, range(11))
            self.assertEqual(len(dev), 210)
            self.assertEqual(sum(len(x.get("aliases", [])) for x in dev), 10)
            self.assertEqual(len(jobs(False, [0])), 100)
            self.assertEqual({x["seed"] for x in dev}, {3911})
            self.assertEqual({x["seed"] for x in jobs(False, [0])}, {31415, 92653})

    def test_rotation_denominators(self):
        rows = [
            dict(object="unit", seed=i, direction=d, primary=d if i < 2 else MISS, secondary=STATIC)
            for i in range(5)
            for d in DIRS
        ]
        rows[3]["primary"] = DIRS[0]
        m = analyze({"test": rows}, rotation=True)["panels"]["test"]
        self.assertEqual(m["primary"]["both"], 1)
        self.assertEqual(m["primary"]["DA"]["value"], 0.75)
        self.assertTrue(passes(m["primary"], 0.70))
        self.assertFalse(passes(m["primary"], 0.80))
        self.assertIsNone(m["secondary"]["DA"]["value"])
        self.assertFalse(passes(m["secondary"], 0.70))


if __name__ == "__main__":
    unittest.main()
