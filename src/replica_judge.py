"""Frozen per-clip E1/E2 judges. Recover every vote from stored probabilities and boxes."""

import argparse
import json
import os
import time
from collections import Counter
import numpy as np
from PIL import Image
from . import judge, mask_judge, hue_plurality, series
from .common import (
    digest,
    exclusive_lock,
    file_hash,
    load_config,
    path,
    write_json,
    write_jsonl,
)
from .grounded_masks import GroundedMasks, CACHE, DINO, FILES
from .series_video import index, record
from .series import ROOT
from .r1 import stem

MC = mask_judge.locked_config()
RULE = hue_plurality.settings()


def animal_vlm_vote(probs, c):
    # Letter order is exactly the R1 order. Only the question and answer labels change.
    out = judge.vote(probs)
    labels = dict(zip(judge.LABELS, c["labels"]))
    out["label"] = labels[out["label"]]
    out["frame_labels"] = [labels[v] for v in out["frame_labels"]]
    return out


def animal_prediction(vlm, frames, c):
    import torch

    q = c["formatted_question"]
    message = [dict(role="user", content=[dict(type="image"), dict(type="text", text=q)])]
    text = vlm.processor.apply_chat_template(message, tokenize=False, add_generation_prompt=True)
    probs = []
    with torch.inference_mode():
        for i in range(0, len(frames), vlm.batch):
            ims = frames[i : i + vlm.batch]
            inputs = vlm.processor(
                text=[text] * len(ims), images=ims, padding=True, return_tensors="pt"
            ).to("cuda")
            logits = vlm.model(**inputs, use_cache=False, return_dict=True).logits[
                :, -1, vlm.choices
            ]
            probs.extend(logits.float().softmax(dim=-1).cpu().tolist())
    return dict(question=q, **animal_vlm_vote(probs, c))


def box_vote(frames, c):
    labels = c["labels"]
    assert len(frames) == 4 and [r["index"] for r in frames] == c["frames"]
    top = [r["label"] for r in frames]
    counts = Counter(top)
    assert set(top) <= set(labels)
    sums = {k: sum(r["score"] for r in frames if r["label"] == k) for k in labels}
    return min(labels, key=lambda k: (-counts[k], -sums[k], labels.index(k)))


def frame_winner(c, scores, index):
    assert len(scores) == 9 and c["detector_class_order"] == c["labels"][:-1]
    first = int(np.argmax(scores))
    score = float(scores[first])
    if score > c["box_threshold"] and score > c["text_threshold"]:
        label = c["detector_class_order"][first]
    else:
        score, label = 0.0, c["detector_no_box"]
    return dict(index=index, label=label, score=score, scores=scores)


class AnimalDetector:
    def __init__(self, c):
        from transformers import AutoProcessor, AutoModelForZeroShotObjectDetection
        from torch import cuda

        assert cuda.device_count() == 1 and c["detector_revision"] == DINO
        assert file_hash(CACHE / "dino/model.safetensors") == FILES["dino/model.safetensors"]
        self.c = c
        self.proc = AutoProcessor.from_pretrained(
            str(CACHE / "dino"), local_files_only=True, use_fast=False
        )
        self.det = (
            AutoModelForZeroShotObjectDetection.from_pretrained(
                str(CACHE / "dino"), local_files_only=True
            )
            .eval()
            .to("cuda")
        )

    def predict(self, ims):
        import torch

        c = self.c
        labels = c["detector_class_order"][:-1] + [c["other_query"]]
        with torch.inference_mode():
            inputs = self.proc(images=ims, text=[c["query"]] * 4, return_tensors="pt").to("cuda")
            tokens = self.proc.tokenizer.convert_ids_to_tokens(inputs.input_ids[0].tolist())
            assert all(tokens.count(k) == 1 for k in labels)
            positions = [tokens.index(k) for k in labels]
            out = self.det(**inputs)
            # Each species is exactly one token. Pick the top valid box per token, then
            # the best class across those boxes. Exclude period and special-token logits.
            scores = out.logits[:, :, positions].sigmoid().float()
            boxes = out.pred_boxes.float()
            xy, wh = boxes[:, :, :2], boxes[:, :, 2:]
            lo, hi = (xy - wh / 2).clamp(0, 1), (xy + wh / 2).clamp(0, 1)
            scores = scores.masked_fill(~(hi > lo).all(-1, keepdim=True), 0)
            best, ix = scores.max(dim=1)
            coords = torch.cat([lo, hi], dim=-1)
            frames = []
            for i, s in enumerate(best.cpu().tolist()):
                f = frame_winner(c, s, c["frames"][i])
                f["box_xyxy_normalized"] = (
                    coords[i, ix[i, int(np.argmax(s))]].tolist() if f["score"] else None
                )
                frames.append(f)
        return dict(frames=frames, label=box_vote(frames, c), query=c["query"], protocol=digest(c))


def color_prompt(p):
    return dict(p, object=p.get("judge_noun", p["object"]))


def check(g, cfg, row):
    p = g["prompt"]
    assert (
        row["video_sha256"] == g["video_sha256"] and row["encoder_sha256"] == cfg["encoder_sha256"]
    )
    assert row["canonical_id"] == g["canonical_id"] and row["seed"] == g["seed"]
    assert row["config_sha256"] == digest(cfg) and row["frame_indices"] == [0, 11, 21, 32]
    a = cfg.get("animal")
    if p["group"] != "general":
        v = row["primary"]
        pred = animal_vlm_vote(v["probabilities"], a) if a else judge.vote(v["probabilities"])
        assert all(v[k] == x for k, x in pred.items())
        assert v["question"] == (a["formatted_question"] if a else judge.question(color_prompt(p)))
    if a:
        if p["group"] == "general":
            return
        d = row["secondary"]
        assert d["protocol"] == digest(a) and d["query"] == a["query"]
        assert box_vote(d["frames"], a) == d["label"]
        for f in d["frames"]:
            assert all(f[k] == v for k, v in frame_winner(a, f["scores"], f["index"]).items())
    else:
        m = row["secondary"]
        assert m["object_noun"] == mask_judge.subject(color_prompt(p))
        assert m["video_sha256"] == g["video_sha256"]
        hue_plurality.verify(m, RULE, MC)
        assert all(m[k] == v for k, v in mask_judge.classify(m["frames"], MC).items())
        for f in m["frames"]:
            assert f["area"] == (int(mask_judge.unpack(f["mask"]).sum()) if f["mask"] else 0)
        assert m["hue_plurality"] == hue_plurality.classify(dict(m, prompt=p), RULE)
        for k in ("yellow", "blue"):
            assert m["target_fractions"][k] == (
                m["color_counts"][k] / m["mask_pixels"] if m["mask_pixels"] else None
            )


def score(g, cfg, models):
    p = g["prompt"]
    a = cfg.get("animal")
    general = p["group"] == "general"
    item = dict(
        canonical_id=g["canonical_id"],
        seed=g["seed"],
        encoder_sha256=cfg["encoder_sha256"],
        video_sha256=g["video_sha256"],
        config_sha256=digest(cfg),
        frame_indices=MC["frames"],
        gpu=os.environ["CUDA_VISIBLE_DEVICES"],
        judge_source_sha256=file_hash("src/judge.py"),
    )
    if not general:
        if "vlm" not in models:
            models["vlm"] = judge.Judge(cfg)
            assert json.loads(json.dumps(models["vlm"].api)) == load_config(
                "provenance/R1_v2_judge_api.json"
            )
        if a:
            images = mask_judge.getframes(g, MC)
            frames = [Image.fromarray(im) for im in images]
            item["primary"] = animal_prediction(models["vlm"], frames, a)
        else:
            frames, ix, counts = judge.sample_video(g["video"], cfg)
            assert ix == MC["frames"]
            item["primary"] = dict(
                models["vlm"].predict(frames, color_prompt(p)), hue_counts=counts
            )
    if not (general and a):
        if "second" not in models:
            models["second"] = AnimalDetector(a) if a else GroundedMasks(MC)
        if a:
            item["secondary"] = models["second"].predict(images)
        else:
            m = mask_judge.process(dict(g, prompt=color_prompt(p)), models["second"], MC)
            m["target_fractions"] = {
                k: m["color_counts"][k] / m["mask_pixels"] if m["mask_pixels"] else None
                for k in ("yellow", "blue")
            }
            m["hue_plurality"] = hue_plurality.classify(dict(m, prompt=p), RULE)
            item["secondary"] = m
    check(g, cfg, item)
    return item


def infer(name):
    cfg = series.config(name)
    root = path(cfg["output_dir"])
    todo = series.jobs(cfg)
    last = time.monotonic()
    models = {}
    while todo:
        pending = []
        for p, s in todo:
            out = root / "joint_votes" / (stem(p, s) + ".json")
            if out.exists():
                continue
            if not (root / (stem(p, s) + ".json")).exists():
                pending.append((p, s))
                continue
            try:
                with exclusive_lock(str(out) + ".lock"):
                    if out.exists():
                        continue
                    g = record(cfg, p, s)
                    vote = score(g, cfg, models)
                    write_json(out, vote)
                    print(
                        name, p["id"], s, vote.get("primary", {}).get("label", "drift"), flush=True
                    )
                    last = time.monotonic()
            except BlockingIOError:
                pending.append((p, s))
        todo = pending
        if todo:
            if time.monotonic() - last > 3600:
                raise TimeoutError("No new generation in one hour")
            time.sleep(8)


def collect(name):
    cfg = series.config(name)
    gs = index(name)
    root = path(cfg["output_dir"])
    out = ROOT / name
    prim, sec = [], []
    for g in gs:
        p = g["prompt"]
        row = json.loads(
            (root / "joint_votes" / f"{g['canonical_id']}__s{g['seed']}.json").read_text()
        )
        check(g, cfg, row)
        header = dict(
            id=p["id"],
            state=cfg["state"],
            prompt=p,
            video=g["video"],
            **{k: v for k, v in row.items() if k not in ("primary", "secondary")},
        )
        if "primary" in row:
            prim.append(dict(header, **row["primary"]))
        if "secondary" in row:
            sec.append({**header, **row["secondary"]})
    assert len(prim) == len(gs) - sum(g["prompt"]["group"] == "general" for g in gs)
    assert len(sec) == (len(prim) if "animal" in cfg else len(gs))
    write_jsonl(out / "judgments.jsonl", prim)
    write_jsonl(out / ("detector.jsonl" if "animal" in cfg else "mask_judgments.jsonl"), sec)
    print("Verified", name, len(gs), len(prim), len(sec), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=["score", "collect"])
    parser.add_argument("name")
    parser.add_argument("--shard", default="0/1")
    args = parser.parse_args()
    assert args.shard == "0/1" and args.name.split("/")[0] in ("E1", "E2")
    (infer if args.phase == "score" else collect)(args.name)
