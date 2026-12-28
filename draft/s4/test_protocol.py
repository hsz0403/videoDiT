"""CPU-only invariants. No real inference, model weights, development or test scores."""

import unittest
import torch, numpy as np
from torch import nn
from .design import *
from .part1 import jobs, selection, FIXES
from .adapter import attach, activate, enable_checkpointing, trainable
from .inspect_inputs import loss_mask
from .samples import schedule, negative


class MiniBlock(nn.Module):
    def __init__(self):
        super().__init__()
        for name in ("self_attn", "cross_attn"):
            m = nn.ModuleDict({i: nn.Linear(4, 4) for i in "qkvo"})
            setattr(self, name, m)
        self.ffn = nn.Sequential(nn.Linear(4, 12), nn.GELU(), nn.Linear(12, 4))

    def forward(self, x):
        for attn in (self.self_attn, self.cross_attn):
            x = x + sum(layer(x) for layer in attn.values())
        return self.ffn(x)


class MiniModel(nn.Module):
    def __init__(self):
        super().__init__()
        self.vace_blocks = nn.ModuleList([MiniBlock()])
        self.blocks = nn.ModuleList([MiniBlock()])

    def forward(self, x):
        return self.blocks[0](self.vace_blocks[0](x))


class Checks(unittest.TestCase):
    def test_lora(self):
        for arm, expected in [("A", 20), ("B", 40)]:
            model = MiniModel().eval().requires_grad_(False)
            x = torch.randn(2, 4)
            y0 = model(x)
            params = attach(model, arm)
            self.assertEqual(len(params), expected)
            enable_checkpointing(model)
            y = model(x)
            self.assertTrue(torch.equal(y0, y))
            y.square().mean().backward()
            self.assertTrue(all(p.grad is not None for p in params.values()))
            self.assertTrue(all(p.grad.abs().sum() > 0 for k, p in params.items() if ".up." in k))
            self.assertTrue(all(p.grad is None for p in model.parameters() if not p.requires_grad))
            torch.optim.AdamW(params.values(), lr=1e-4).step()
            self.assertFalse(torch.equal(model(x), y0))
            activate(model, None, arm + "10000")
            self.assertTrue(torch.equal(model(x), y0))

    def test_dilation(self):
        a = np.zeros((81, 480, 832), np.bool_)
        a[4, 8, 16] = 1
        mask, grown = loss_mask(a)
        self.assertEqual(np.argwhere(mask).tolist(), [[1, 1, 2]])
        self.assertEqual(int(grown.sum()), 27)
        a[5, 0, 0] = 1
        self.assertTrue(loss_mask(a)[0][2, 0, 0])

    def test_motion(self):
        scenes = read(OUT / "scenes.jsonl")
        for s in scenes:
            self.assertTrue(s["family"] in GROUPS)
            self.assertFalse(set(("boost", "pause", "factor", "lead")).intersection(s))
            if s["family"] != "open":
                continue
            event = s["event"]

            def offset(v, t):
                x, y, *_ = body(s, v, event + t)
                return x * s["sign"], y * s["y_sign"]

            for v, factor in (("dash", s["dash"]), ("reverse", -s["reverse"])):
                self.assertAlmostEqual(offset(v, 0.2)[0], 0.1 * s["v"] * (1 + factor))
                self.assertAlmostEqual(offset(v, 0.4)[0] - offset(v, 0.2)[0], 0.2 * s["v"] * factor)
            self.assertAlmostEqual(offset("jump", 0)[0], s["jump_m"])
            self.assertAlmostEqual(offset("jump", 0.4)[0], s["jump_m"] + 0.4 * s["v"])
            a, b = offset("swerve", 0.3), offset("swerve", 0.4)
            self.assertAlmostEqual(math.dist(a, b), 0.1 * s["v"])
            self.assertAlmostEqual(math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), s["bend"])

    def test_sampling(self):
        scenes = {r["id"]: r for r in read(OUT / "scenes.jsonl") if r["panel"] == "train"}
        req = {}
        for i, s in scenes.items():
            req[i] = dict(
                key=i,
                clip=i + "-RIGHT",
                scene=i,
                seed=s["seed"],
                kind=s["family"],
                text="plain",
                group="right",
                followed=True,
            )
        for r in read(OUT / "explained.jsonl"):
            if r["panel"] == "train":
                i = r["clip"]
                req[i] = dict(**r, key=i, group="explained", category="KEPT")
        samples = list(schedule(req.values(), req, scenes))
        self.assertEqual(len(samples), 10000)
        neg = negative()
        for r, text in samples:
            self.assertEqual(r["form"] == "negative", text == neg)
            self.assertEqual(r["group"] == "right", r["clip"].endswith("-RIGHT"))
            self.assertTrue(0 < r["sigma"] < 1 and r["scene"].startswith("train-"))
            self.assertEqual(req[r["target"]]["scene"], r["scene"])
            if r["group"] == "explained":
                self.assertEqual(r["clip"], r["target"])
                self.assertEqual(r["form"], "original")
            else:
                self.assertEqual(req[r["target"]]["group"], "right")
        self.assertEqual(len({r["kind"] for r, t in samples if r["group"] == "wrong"}), 7)

    def test_decision_boundaries(self):
        from .report import decision

        rows = []
        for k in KINDS:
            for i in range(12):
                for group in ["a", "b", "c", "d", "c_base"]:
                    if group in ("c", "c_base") and k not in ("fall", "through", "early", "grow"):
                        continue
                    if group == "d" and k not in ("fall", "through"):
                        continue
                    rows.append(
                        dict(
                            scene=f"{k}-{i}",
                            kind=k,
                            group=group,
                            side="RIGHT" if group == "b" else "WRONG",
                            category="KEPT",
                            followed=False,
                        )
                    )
        self.assertEqual(len(rows), 288)
        result = decision(rows)
        self.assertEqual(result["decision"], "NO-GO")
        for test in reversed(result["tests"]):
            sub = [r for r in rows if r["kind"] in test["kinds"] and r["group"] == test["group"]]
            if test["group"] == "a":
                sub.sort(key=lambda r: r["kind"] != "early")
            for i, r in enumerate(sub):
                if test["criterion"] == "FOLLOWED":
                    r["followed"] = i < test["minimum"]
                else:
                    r["category"] = test["criterion"] if i < test["minimum"] else "OTHER"
        self.assertEqual(decision(rows)["decision"], "STRONG GO")
        for r in rows:
            if r["group"] == "a" and r["kind"] in ("early", "hover"):
                r["category"] = "FIXED" if r["kind"] == "hover" else "KEPT"
        self.assertEqual(decision(rows)["decision"], "GO")
        next(r for r in rows if r["group"] == "d" and r["category"] == "FIXED")["category"] = "LOST"
        self.assertEqual(decision(rows)["decision"], "NO-GO")

    def test_cheap(self):
        rows = read(OUT / "cheap/requests.jsonl")
        mock = [dict(r, followed=True, category="KEPT") for r in rows]
        self.assertIsNone(selection(mock)["best"])
        for fix in FIXES:
            wrong = [
                r
                for r in mock
                if r["group"] == fix and r["kind"] != "vanish" and r["side"] == "WRONG"
            ]
            for r in wrong[:6]:
                r["category"] = "FIXED"
        self.assertEqual(selection(mock)["best"], "c075")


if __name__ == "__main__":
    unittest.main()
