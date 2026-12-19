"""CPU tests of registered boundaries and public evidence. No generation or model loads."""

import unittest
import torch
from src.c4_train import mapping, pool
from . import decide as d, stats as st
from .core import ROOT, read, plan, get, SEEDS
from .collect import verify_identity
from .lora import choose


class Decisions(unittest.TestCase):
    def test_thresholds(self):
        self.assertEqual([d.p1(x) for x in (0.8, 0.799, 0.6, 0.599)], [d.YES, d.MID, d.MID, d.NO])
        for sign in (-1, 1):
            self.assertEqual([d.p2(sign * x) for x in (0.15, 0.25, 0.251)], [d.YES, d.MID, d.NO])
        self.assertEqual(d.p3(0.1, -0.2, 0.05), d.YES)
        for args in [(0.101, 0, 0), (0.1, -0.5, 0.05), (0.1, 0, 0.051)]:
            self.assertEqual(d.p3(*args), d.MID)
        self.assertEqual(d.p3(0.1, -0.51, 0), d.NO)
        self.assertEqual(d.erow(0.10, -0.05, 0.10), d.YES)
        self.assertEqual(d.erow(0.10, -0.05, -0.10), d.YES)
        for args in [(0.101, 0, 0), (0.1, -0.1, 0.1), (0.10, 0, 0.11)]:
            self.assertEqual(d.erow(*args), d.MID)
        self.assertEqual(d.erow(0.1, -0.101, 0), d.NO)
        self.assertEqual(d.all_of([d.YES, d.MID, d.NO]), d.NO)
        self.assertFalse(d.decision(d.NA, d.NA)["robust"])
        self.assertTrue(d.decision(d.NO, d.NO)["robust"])

    def test_interpolation_gate(self):
        for v, lo, hi, label in [
            (0.15, 0.001, 0.3, d.YES),
            (0.15, 0, 0.3, d.NO),
            (0.149, 0.02, 0.3, d.MID),
            (-0.1, -0.2, 0, d.NO),
            (None, None, None, d.NA),
        ]:
            self.assertEqual(d.i1(dict(value=v, lo=lo, hi=hi)), label)

    def test_preservation_and_ties(self):
        first = dict(step=2000, source=0.91, keep=0.98, negative=0.995)
        bad = [
            dict(first, step=4000, source=0.99, keep=0.9799),
            dict(first, step=6000, source=0.99, negative=0.9949),
        ]
        self.assertIsNone(choose(bad))
        self.assertEqual(choose([*bad, dict(first, step=8000), first]), first)

    def test_independent_denominators(self):
        def obs(state, labels):
            return [
                dict(
                    prompt=dict(id="a", group="explicit", object="ball", expected_clean="red"),
                    seed=s,
                    state=state,
                    target="green",
                    visible=x is not None,
                    label=x,
                )
                for s, x in zip(SEEDS, labels)
            ]

        a = obs("row", ["red", None])
        b = obs("B0", ["red", "green"])
        self.assertEqual(st.rate(a, "SA")["n"], 1)
        self.assertEqual(st.rate(b, "RR")["n"], 2)
        self.assertEqual(st.difference(a, b, "SA", True)["value"], 0.5)
        self.assertEqual(st.difference(b, b, "SA", True)["hi"], 0)

    def test_alignment_and_padding(self):
        span = mapping([9, 42, 8, 1], [9, 10, 11, 12, 8, 1], 42, [10, 11, 12])
        self.assertEqual(span, (1, 4))
        a = torch.tensor([9, 10, 11, 12, 8, 1, 0, 0], dtype=torch.float32).reshape(1, -1, 1)
        self.assertEqual(pool(a, [span], 7).flatten().tolist(), [9, 11, 8, 1, 0, 0, 0])
        with self.assertRaises(AssertionError):
            mapping([9, 42, 8, 1], [9, 10, 11, 12, 7, 1], 42, [10, 11, 12])


class Evidence(unittest.TestCase):
    def test_fixed_anchor_sets(self):
        data = plan()
        self.assertEqual(data["P/ko/LoRA"]["phrases"], ["빨간"])
        self.assertEqual(
            {r["phrases"][0] for r in data.values() if r["method"] == "B0"},
            {"rosso", "红色的", "красный", "빨간"},
        )
        self.assertEqual(data["I/top3"]["phrases"], ["amarelo", "黄色い", "黄色的"])
        self.assertEqual(len(set(data["I/all"]["phrases"])), 7)
        for k, c in data.items():
            if c["condition"]:
                self.assertIn(k, ["I/row", "I/LoRA"])
            if c["method"].startswith("row"):
                self.assertEqual(
                    c["method"] == "row swap", len(c["token_ids"]) == len(c["token_ids"][0]) == 1
                )
            if c["scope"] == "explicit" and (ROOT / k / "config.json").exists():
                _, jobs = get(k)
                self.assertEqual(len({(j["text"], j["seed"]) for j in jobs}), 80)
                self.assertEqual({j["seed"] for j in jobs}, set(SEEDS))

    def test_control_identity(self):
        for k, c in plan().items():
            if not c["method"].startswith("row") or not (ROOT / k / "selection.json").exists():
                continue
            proof = verify_identity(k)
            for group, n, changed in [
                ("control", 40, 0),
                ("confusion", 120, 15),
                ("general", 20, 0),
            ]:
                rows = [r for r in proof.values() if r["group"] == group]
                self.assertEqual((len(rows), sum(not r["identical"] for r in rows)), (n, changed))

    def test_historical_denominators(self):
        for exp, pairs in [
            ("R1", [(71, 75), (64, 78)]),
            ("E1", [(43, 79), (46, 80)]),
            ("E2", [(78, 78), (77, 79)]),
        ]:
            for state, expected in zip(("B0", "LoRA"), pairs):
                x = st.rate(st.sub(exp, exp + "/" + state, "VLM"), "SA")
                self.assertEqual((x["hits"], x["n"]), expected)


if __name__ == "__main__":
    unittest.main()
