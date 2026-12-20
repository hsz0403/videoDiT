"""Add frozen secondary readings to the 40 archived taught motion control videos."""

from .core import *
from round4.score import second
from round4.reference import acceptance, key
from round4.collect import verify_crop
from src import judge


def run():
    acceptance()
    dest = ROOT / "M/M1/archive"
    b = M / "M3/preservation"
    vlm = read_jsonl(b / "judgments.jsonl")
    gs = [g for g in read_jsonl(b / "generations.jsonl") if g["prompt"]["group"] == "control"]
    assert len(gs) == len(vlm) == 40
    models = {}
    masks = []
    crops = []
    for g, v in zip(gs, vlm, strict=True):
        assert g["prompt"] == v["prompt"] and g["model"] == TAUGHT
        assert (
            g["seed"] == v["seed"] == 1729
            and file_hash(g["video"]) == v["video_sha256"] == g["sha256"]
        )
        assert v["label"] == judge.vote(v["probabilities"])["label"]
        x = dict(g, canonical_id=g["prompt"]["id"], video_sha256=g["sha256"])
        m, c = second(x, {}, models)
        verify_crop(x, c, {})
        meta = dict(
            prompt=g["prompt"],
            video=g["video"],
            video_sha256=g["sha256"],
            seed=1729,
            registration=REG,
            reference=str(b),
        )
        masks.append({**meta, **m})
        crops.append({**meta, **c})
        print(g["id"], "read", flush=True)
    write_jsonl(dest / "mask_judgments.jsonl", masks)
    write_jsonl(dest / "clip.jsonl", crops)
    write_jsonl(dest / "judgments.jsonl", vlm)


if __name__ == "__main__":
    run()
