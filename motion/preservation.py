"""Read the reference controls without writing to any R1 paths."""

from itertools import zip_longest
import numpy as np
from src import r1, judge
from src.common import load_config, read_jsonl, write_json, write_jsonl, path, file_hash
from src.metrics import frame_quality
from .assess import ROOT, read
from .worker import verify


def evaluate():
    import imageio.v2 as iio

    selected = read(ROOT / "M3/dit/selection.json")["model"]
    folder = ROOT / "M3/preservation"
    original = load_config(r1.CONFIG)
    assert selected
    model = judge.Judge(original)

    def refs(name):
        return {
            r["prompt"]["id"]: r
            for r in read_jsonl(path(original["output_dir"]) / (name + ".jsonl"))
            if r["seed"] == 1729
        }

    base = refs("generations")
    votes = refs("judgments")
    controls = []
    general = []
    records = []
    for r in read_jsonl(folder / "prompts.jsonl"):
        g = verify(r)
        p = r["prompt"]
        b = base[p["id"]]
        assert b["prompt"] == p and g["seed"] == b["seed"] == 1729 and selected == g["model"]
        assert b["video_sha256"] == file_hash(b["video"])
        records.append(g)
        common = dict(prompt=p, seed=1729, clean_sha256=b["video_sha256"], video_sha256=g["sha256"])
        if p["group"] == "control":
            a = votes[p["id"]]
            frames, indices, _ = judge.sample_video(g["video"], original)
            v = model.predict(frames, p)
            assert indices == [0, 11, 21, 32] and a["question"] == v["question"] == judge.question(
                p
            )
            assert judge.vote(v["probabilities"])["label"] == v["label"]
            assert a["video_sha256"] == b["video_sha256"]
            controls.append(dict(**common, clean=a["label"], **v))
        else:
            opts = dict(
                format="ffmpeg", input_params=["-threads", "1"], output_params=["-threads", "1"]
            )
            with iio.get_reader(g["video"], **opts) as x, iio.get_reader(b["video"], **opts) as y:
                scores = [frame_quality(u, v)[1] for u, v in zip_longest(x, y)]
            assert len(scores) == 33
            general.append(dict(**common, ssim=float(np.mean(scores))))
    assert len(controls) == 40 and len(general) == 20
    metrics = {}
    for field in ("clean", "label"):
        hits = sum(r[field] == r["prompt"]["expected_clean"] for r in controls)
        valid = sum(r[field] != judge.INVISIBLE for r in controls)
        metrics[field] = dict(
            hits=hits, visible=valid, all=40, CA=hits / valid if valid else None, raw=hits / 40
        )
    drop = metrics["clean"]["CA"] - metrics["label"]["CA"] if metrics["label"]["visible"] else None
    write_jsonl(folder / "generations.jsonl", records)
    write_jsonl(folder / "judgments.jsonl", controls)
    write_jsonl(folder / "drift.jsonl", general)
    write_json(
        folder / "summary.json",
        dict(
            **metrics,
            drop=drop,
            passed=drop is not None and drop <= 0.05 + 1e-12,
            ssim=float(np.mean([r["ssim"] for r in general]))
        ),
    )


if __name__ == "__main__":
    evaluate()
