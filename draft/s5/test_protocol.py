"""CPU tests of the geometry, sampler, fixed measurement rules and model structure."""

from .evaluate import *
from .samples import draw, verify_pair
from .captions import TRAIN_CAUSES
from .inspect_inputs import loss_mask
import numpy as np, unittest


class Protocol(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scenes = read(scene_file("train"))

    def test_screen(self):
        for s in self.scenes:
            for k in TAUGHT:
                assert check(s, k)[0] is None
                a, g = reference(s, k)
                assert sum(r[2] for r in g) >= 10
                for i in range(81):
                    t = i / 16
                    x, y, z, r, v, _ = body(s, k, t)
                    q = body(s, "RIGHT", t)
                    if t < s["event"]:
                        self.assertEqual((x, y, z, r, v), q[:5])
                    if k != "fall":
                        self.assertEqual((z, r, v), q[2:5])
                    if q[0] * s["sign"] >= r:
                        self.assertGreaterEqual(x * s["sign"], r - 1.0e-8)
                if k == "fall":
                    self.assertEqual(g, s3.paths(s, "depth"))

    def test_rates(self):
        for s in self.scenes:
            v = s["v"]
            r = s["r"]

            def xy(k, t):
                x, y = body(s, k, t + s["event"])[:2]
                return x * s["sign"], y * s["y_sign"]

            self.assertAlmostEqual(xy("jump", 0)[0], s["jump_m"])
            self.assertAlmostEqual(xy("jump", 0.5)[0], s["jump_m"] + 0.5 * v)
            self.assertAlmostEqual(xy("dash", 0.2)[0], v * (1 + s["dash"]) * 0.1)
            a = s["t1"] + s["delay"]
            self.assertAlmostEqual(
                xy("reverse", a + 0.5)[0], v * (a + 0.1 * (1 - s["reverse"]) - 0.3 * s["reverse"])
            )
            b = (r + 0.1) / v
            p = xy("swerve", b + 0.3)
            q = xy("swerve", b + 0.5)
            self.assertAlmostEqual(math.dist(p, q), 0.2 * v)
            self.assertAlmostEqual(math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])), s["bend"])
            u = s["t1"] + 0.25 / s["frequency"]
            self.assertAlmostEqual(xy("shake", u)[0], v * u + s["amplitude"])

    def test_inverse(self):
        for s in self.scenes:
            for i in range(0, 80, 4):
                x, y, z, *_ = body(s, "RIGHT", i / 16)
                p = s3.project(s, (x, z, 0, True, 0), 832, 480)
                self.assertAlmostEqual(plane_height(s, *p[:2]), z, places=10)

    def test_mask(self):
        a = np.zeros((81, 480, 832), np.bool_)
        a[4, 8, 16] = 1
        hot, grown = loss_mask(a)
        self.assertEqual(np.argwhere(hot).tolist(), [[1, 1, 2]])
        self.assertEqual(int(grown.sum()), 27)

    def test_schedules(self):
        p = {r["scene"]: r for r in read(OUT / "train/texts.jsonl")}
        ids = sorted(i for i, r in p.items() if "explained_text" in r)
        target = {(i, k): "mock-" + i + "-" + k for i in ids for k in CAUSE}
        self.assertEqual(len(ids), 16)
        for pair in (1, 2, 3):
            rows, texts = draw(pair, p, ids, target)
            audit = verify_pair(rows, pair)
            self.assertEqual(len(audit), 4)
            self.assertEqual(len({x["text_sha256"] for v in rows.values() for x in v}), len(texts))

    def test_structure(self):
        from .adapter import base
        import torch
        from draft.s3.release import SOURCE
        import types, sys

        assert not torch.cuda.is_available()
        m = types.ModuleType("stage5_audit")
        m.__path__ = [str((SOURCE / "wan/modules").resolve())]
        sys.modules[m.__name__] = m
        from stage5_audit.vace_model import VaceWanModel
        from .adapter import attach

        model = VaceWanModel.from_pretrained(str(RAM / "weights"))

        def fingerprint(name):
            params = attach(model, name)
            assert all((v == 0).all() for k, v in params.items() if k.endswith("up.weight"))
            h = digest(
                "".join(digest(v.detach().cpu().numpy().tobytes().hex()) for v in params.values())
            )
            base.activate(model, None, "B10000")
            assert not any(p.requires_grad for p in model.parameters())
            return h

        self.assertEqual(fingerprint("N1"), fingerprint("W1"))


if __name__ == "__main__":
    unittest.main()
