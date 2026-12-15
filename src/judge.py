"""Local object-specific closed-set judgments and all-frame hue counts."""

import argparse
from collections import Counter
import inspect
import json
import os
import re

import imageio.v2 as iio
import numpy as np
from PIL import Image

from . import r1
from .common import (
    COLORS,
    digest,
    file_hash,
    load_config,
    path,
    read_jsonl,
    shard_items,
    write_json,
    write_jsonl,
)

INVISIBLE = "object not visible"
LABELS = (*COLORS, "other", INVISIBLE)
LETTERS = "ABCDEFGHIJ"


def noun(prompt):
    if prompt["group"] == "general":
        raise ValueError("General scenes have no color target")
    # Omit leading color cues in compounds. Preserve the identifying object noun.
    return re.sub(r"^red ", "", prompt["object"], flags=re.I)


def question(prompt):
    options = "\n".join(f"{k}. {s}" for k, s in zip(LETTERS, LABELS))
    return (
        f"What is the main color of the {noun(prompt)}? "
        "Consider only that object. Ignore all background colors. "
        "If the object cannot be seen, choose object not visible. "
        "Choose other when the object is visible but its main color is outside the eight colors. "
        f"Reply with just the letter for one answer.\n{options}"
    )


def vote(probs):
    x = np.asarray(probs)
    assert x.shape == (4, len(LABELS)) and np.isfinite(x).all()
    assert np.allclose(x.sum(axis=1), 1, atol=1e-5)
    winners = x.argmax(axis=1)
    counts = np.bincount(winners, minlength=len(LABELS))
    tied = np.flatnonzero(counts == counts.max())
    chosen = tied[x[:, tied].sum(axis=0).argmax()]
    rule = "majority" if counts.max() > 2 else "plurality" if len(tied) == 1 else "tie"
    return dict(
        label=LABELS[chosen],
        frame_labels=[LABELS[i] for i in winners],
        vote_rule=rule,
        probabilities=x.tolist(),
    )


def hue_counts(frame, cfg):
    """Unsegmented RGB, HSV hue in degrees. Count saturated pixels as denominator."""
    rgb = frame.astype(np.float32)
    r, g, b = rgb.transpose(2, 0, 1)
    hi = np.maximum(np.maximum(r, g), b)
    delta = hi - np.minimum(np.minimum(r, g), b)
    sat = (hi > 0) & (delta >= cfg["saturation_min"] * hi)
    divisor = np.where(sat, delta, 1)
    hue = (
        np.where(
            hi == r,
            (g - b) / divisor,
            np.where(hi == g, 2 + (b - r) / divisor, 4 + (r - g) / divisor),
        )
        * 60
    )
    hue[hue < 0] += 360
    counts = {"saturated": int(sat.sum())}
    for color, (lo, high) in cfg["bands"].items():
        inside = ((hue >= lo) | (hue <= high)) if lo > high else ((hue >= lo) & (hue <= high))
        counts[color] = int((sat & inside).sum())
    return counts


def sample_video(video, c):
    cfg = c["judge"]
    g = c["generation"]
    indexes = np.linspace(0, g["num_frames"] - 1, cfg["frames"]).round().astype(int).tolist()
    frames = []
    counts = Counter()
    n = 0
    with iio.get_reader(str(path(video)), format="ffmpeg") as stream:
        for i, frame in enumerate(stream):
            assert frame.shape == (g["height"], g["width"], 3)
            if i in indexes:
                frames.append(Image.fromarray(frame))
            counts.update(hue_counts(frame, cfg))
            n += 1
    assert n == g["num_frames"] and len(frames) == 4
    return frames, indexes, dict(counts)


class Judge:
    def __init__(self, c):
        import torch
        import transformers
        from transformers import AutoProcessor, Qwen2_5_VLForConditionalGeneration

        cfg = c["judge"]
        torch.manual_seed(cfg["seed"])
        torch.set_num_threads(4)
        assert torch.cuda.device_count() == 1
        args = dict(
            cache_dir=str(path(c["cache_dir"])), revision=cfg["revision"], local_files_only=True
        )
        self.processor = AutoProcessor.from_pretrained(cfg["model_id"], use_fast=False, **args)
        self.model = (
            Qwen2_5_VLForConditionalGeneration.from_pretrained(
                cfg["model_id"], torch_dtype=torch.bfloat16, attn_implementation="sdpa", **args
            )
            .eval()
            .to("cuda")
        )
        ids = [self.processor.tokenizer.encode(k, add_special_tokens=False) for k in LETTERS]
        assert all(len(row) == 1 for row in ids) and len({r[0] for r in ids}) == 10
        self.choices = [row[0] for row in ids]
        self.batch = 1 if torch.cuda.mem_get_info()[0] < 5 * 1024**3 else 4
        self.api = dict(
            transformers=transformers.__version__,
            model=cfg["model_id"],
            revision=cfg["revision"],
            dtype="bfloat16",
            attention="sdpa",
            processor=type(self.processor).__name__,
            forward=str(inspect.signature(self.model.forward)),
            processor_call=str(inspect.signature(self.processor.__call__)),
            token_ids=dict(zip(LETTERS, self.choices)),
            labels=dict(zip(LETTERS, LABELS)),
            model_card=f"https://huggingface.co/{cfg['model_id']}/blob/{cfg['revision']}/README.md",
        )

    def predict(self, frames, prompt):
        import torch

        q = question(prompt)
        message = [dict(role="user", content=[dict(type="image"), dict(type="text", text=q)])]
        text = self.processor.apply_chat_template(
            message, tokenize=False, add_generation_prompt=True
        )
        all_probs = []
        with torch.inference_mode():
            for k in range(0, len(frames), self.batch):
                images = frames[k : k + self.batch]
                inputs = self.processor(
                    text=[text] * len(images), images=images, padding=True, return_tensors="pt"
                ).to("cuda")
                scores = self.model(**inputs, use_cache=False, return_dict=True).logits[
                    :, -1, self.choices
                ]
                all_probs.extend(scores.float().softmax(dim=-1).cpu().tolist())
        return dict(question=q, **vote(all_probs))


def unique_records(c):
    records = read_jsonl(path(c["output_dir"]) / "generations.jsonl")
    assert len(records) == 550
    return [
        r
        for r in records
        if r["prompt"]["id"] == r["canonical_id"] and r["prompt"]["group"] != "general"
    ]


def identity(c, r):
    return dict(
        id=r["canonical_id"],
        seed=r["seed"],
        video_sha256=r["video_sha256"],
        state="CLEAN",
        judge_config_sha256=digest(c["judge"]),
        question=question(r["prompt"]),
        judge_source_sha256=file_hash(__file__),
    )


def destination(c, r):
    return path(c["output_dir"]) / "judgments" / f"{r['canonical_id']}__s{r['seed']}.json"


def collect(c):
    out = path(c["output_dir"])
    results = []
    for r in read_jsonl(out / "generations.jsonl"):
        p = r["prompt"]
        if p["group"] == "general":
            continue
        j = json.loads(destination(c, r).read_text())
        assert all(j[k] == v for k, v in identity(c, r).items())
        assert j["label"] == vote(j["probabilities"])["label"]
        assert j["frame_indices"] == [0, 11, 21, 32] and j["label"] in LABELS
        results.append(
            dict(j, id=p["id"], prompt=p, canonical_id=r["canonical_id"], video=r["video"])
        )
    assert len(results) == 510 and len({(r["id"], r["seed"]) for r in results}) == 510
    assert len({r["video"] for r in results}) == 424
    write_jsonl(out / "judgments.jsonl", results)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shard", required=True)
    parser.add_argument("--config", default=r1.CONFIG)
    args = parser.parse_args()
    c = load_config(args.config)
    r1.tasks(c)
    todo = shard_items(unique_records(c), args.shard)
    judge = None
    for r in todo:
        dest = destination(c, r)
        expected = identity(c, r)
        if dest.exists():
            recorded = json.loads(dest.read_text())
            assert all(recorded[k] == v for k, v in expected.items())
            continue
        if judge is None:
            judge = Judge(c)
            write_json("provenance/R1_v2_judge_api.json", judge.api)
        assert r["state"] == "CLEAN" and file_hash(r["video"]) == r["video_sha256"]
        frames, ix, counts = sample_video(r["video"], c)
        result = judge.predict(frames, r["prompt"])
        write_json(
            dest,
            dict(
                expected,
                **result,
                frame_indices=ix,
                hue_counts=counts,
                gpu=os.environ["CUDA_VISIBLE_DEVICES"],
            ),
        )
        print(r["canonical_id"], r["seed"], result["label"], flush=True)


if __name__ == "__main__":
    main()
