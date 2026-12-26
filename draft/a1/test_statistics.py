"""Synthetic boundary checks. No clips or experimental results needed."""

import unittest
from .statistics import summarize, compare, ORDER
from draft.evaluate import categorize


def panel(k, n=12):
    rows = []
    for i, (layout, look, side) in enumerate(ORDER):
        valid = i < n
        share, category = categorize(valid, -1 if i < k else 1, "motion", -1)
        rows.append(
            dict(layout=layout, look=look, side=side, valid=valid, share=share, category=category)
        )
    return summarize(rows, False)


class Decisions(unittest.TestCase):
    def test_order_and_edges(self):
        for a, b, expected in [
            ((8, 10), (10, 10), "STOP"),
            ((7, 10), (5, 10), "CONTINUE"),
            ((4, 10), (4, 10), "CONTINUE"),
            ((5, 10), (5, 10), "UNCLEAR"),
            ((0, 0), (4, 10), "UNCLEAR"),
        ]:
            self.assertEqual(compare(panel(*a), panel(*b))["decision"], expected)

    def test_labels(self):
        self.assertEqual(categorize(True, None, "motion", -1), (None, "LOST"))
        self.assertEqual(categorize(False, None, "shadow", 45), (None, "INVALID"))
        self.assertEqual(categorize(True, 126, "shadow", 180)[1], "KEPT")
        self.assertEqual(categorize(True, 54, "shadow", 180)[1], "FIXED")
        self.assertEqual(categorize(True, 30, "shadow", 0)[1], "NORMAL")
        self.assertEqual(categorize(True, 0.8, "motion", 1)[1], "NORMAL")

    def test_pairs(self):
        item = panel(2, 2)
        self.assertEqual(item[0]["categories"]["KEPT"]["valid"]["ci95"], [1.0, 1.0])
        self.assertTrue(0 < item[0]["median_share"]["defined"] < 10000)
        self.assertEqual(compare(item, item)["absolute_gap"]["ci95"], [0.0, 0.0])
        self.assertIsNone(panel(0, 0)[0]["median_share"]["ci95"])


if __name__ == "__main__":
    unittest.main()
