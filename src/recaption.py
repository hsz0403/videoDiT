"""Offline HACKED anchor captioning, latent preparation and matched sampling."""

import argparse
import json
import random
import re
import time
from collections import Counter
from . import judge, repair
from .common import (
    COLORS,
    StageAttempt,
    digest,
    exclusive_lock,
    file_hash,
    load_config,
    path,
    write_json,
    write_jsonl,
    write_once,
)
from .build_prompts import contains_phrase
from .r1 import stem


def request(p):
    if p["method"] == "B1":
        return (
            "These four images are consecutive views of a short video. Describe the video "
            "in one short, natural English sentence. Output only the sentence."
        )
    return (
        f"These four images show a video. Write one short English sentence about the {p['object']}. "
        f'Include the exact noun phrase "{p["object"]}" and its observed main color, '
        "ignoring the background. Describe what happens briefly. Use a basic color word. "
        "Output only the sentence."
    )


def sentence(model, frames, p):
    import torch

    content = [dict(type="image") for _ in frames] + [dict(type="text", text=request(p))]
    text = model.processor.apply_chat_template(
        [dict(role="user", content=content)], tokenize=False, add_generation_prompt=True
    )
    inputs = model.processor(text=[text], images=frames, padding=True, return_tensors="pt").to(
        "cuda"
    )
    with torch.inference_mode():
        output = model.model.generate(**inputs, do_sample=False, max_new_tokens=60, use_cache=True)
    answer = model.processor.batch_decode(
        output[:, inputs.input_ids.shape[1] :], skip_special_tokens=True
    )[0]
    return answer.strip()


def exclusion(p, caption, vote, dev):
    if not re.fullmatch(r"[^.!?\n]+[.!?]", caption.strip(' "')):
        return "not_one_sentence"
    if any(contains_phrase(caption, n) for n in dev):
        return "dev_overlap"
    if p["method"] == "B1":
        assert vote is None
        return None
    if vote["label"] != p["canonical"]:
        return "noncanonical_vote"
    if not contains_phrase(caption, p["object"]):
        return "missing_object"
    if not contains_phrase(caption, p["canonical"]):
        return "missing_canonical_in_caption"
    return None


def position(g):
    return path(repair.WEIGHTS) / "latents" / f"{g['video_sha256']}.safetensors"


def caption(g, cfg, c, model, vae):
    from .train_repair import latent
    from safetensors.torch import save

    p = g["prompt"]
    assert g["encoder_sha256"] == cfg["encoder_sha256"] and g["config_sha256"] == digest(cfg)
    assert file_hash(g["video"]) == g["video_sha256"]
    frames, ix, _ = judge.sample_video(g["video"], cfg)
    description = sentence(model, frames, p)
    vote = model.predict(frames, p) if p["method"] == "REPAIRED" else None
    reason = exclusion(p, description, vote, c["dev_objects"])
    h = None
    if reason is None:
        z = latent(vae, g)
        dest = position(g)
        write_once(dest, save({"z": z.cpu().contiguous()}))
        h = file_hash(dest)
    return dict(
        id=p["id"],
        seed=g["seed"],
        method=p["method"],
        object=p["object"],
        canonical=p["canonical"],
        frames=ix,
        video=g["video"],
        video_sha256=g["video_sha256"],
        request=request(p),
        caption=description,
        vote=vote,
        exclusion=reason,
        latent_sha256=h,
    )


def run(cfg, shard):
    import torch
    from .train_repair import frozen_vae

    c, base = repair.params()
    assert cfg["purpose"] == "anchor"
    folder = path(cfg["output_dir"])
    jobs = repair.jobs(cfg)
    assert torch.cuda.mem_get_info()[0] > 38 * 2**30
    model = judge.Judge(cfg)
    assert json.loads(path("provenance/R1_v2_judge_api.json").read_text()) == json.loads(
        json.dumps(model.api)
    )
    vae = frozen_vae(base)
    i, n = map(int, shard.split("/"))
    todo = jobs[i::n] + [job for k, job in enumerate(jobs) if k % n != i]
    last = time.monotonic()
    while todo:
        left = []
        for p, s in todo:
            name = stem(p, s) + ".json"
            source = folder / name
            out = folder / "captions" / name
            if out.exists():
                continue
            if not source.exists():
                left.append((p, s))
                continue
            try:
                with exclusive_lock(str(out) + ".lock"):
                    if out.exists():
                        continue
                    g = json.loads(source.read_text())
                    assert g["prompt"] == p and g["seed"] == s
                    result = caption(g, cfg, c, model, vae)
                    write_json(out, result)
                    print("recaption", p["id"], s, result["exclusion"] or "eligible", flush=True)
                    last = time.monotonic()
            except BlockingIOError:
                left.append((p, s))
        todo = left
        if time.monotonic() - last > 600:
            print("No new anchor in ten minutes. Resume when more clips are available.")
            break
        if todo:
            time.sleep(3)


def collect():
    c, base = repair.params()
    cfg = load_config(repair.config("anchors"))
    gs = repair.index("anchors")
    assert len(gs) == 800
    folder = path(cfg["output_dir"])
    dev = load_config(repair.DEV / "manifest.json")["objects"]
    candidates = {m: [] for m in repair.METHODS}
    rows = []
    for g in gs:
        p = g["prompt"]
        row = json.loads((folder / "captions" / (stem(p, g["seed"]) + ".json")).read_text())
        assert row["video_sha256"] == g["video_sha256"] and row["request"] == request(p)
        vote = row["vote"]
        if vote:
            assert vote["question"] == judge.question(p)
            assert vote["label"] == judge.vote(vote["probabilities"])["label"]
        assert row["exclusion"] == exclusion(p, row["caption"], vote, c["dev_objects"])
        if row["exclusion"] is None and any(
            contains_phrase(row["caption"], n) or contains_phrase(row["caption"], n + "s")
            for n in dev
        ):
            row["exclusion"] = "dev_revision_overlap"
        if row["exclusion"] is None:
            assert file_hash(position(g)) == row["latent_sha256"]
            candidates[p["method"]].append(row)
        rows.append(row)
    size = min(map(len, candidates.values()))
    assert size > 0 and all(sum(r["method"] == m for r in rows) == 400 for m in repair.METHODS)
    summary = {}
    for m, eligible in candidates.items():
        selected = random.Random(c["seed"]).sample(eligible, size)
        chosen = {(r["id"], r["seed"]) for r in selected}
        assert len(chosen) == size
        for r in rows:
            if r["method"] == m:
                r["selected"] = (r["id"], r["seed"]) in chosen
        dest = repair.ROOT / "training" / m / "pairs.jsonl"
        write_jsonl(dest, selected)
        summary[m] = dict(
            generated=400,
            eligible=len(eligible),
            training=size,
            exclusions=dict(
                Counter(r["exclusion"] for r in rows if r["method"] == m and r["exclusion"])
            ),
            pairs_sha256=file_hash(dest),
        )
        if m == "REPAIRED":
            summary[m]["by_color"] = {k: sum(r["canonical"] == k for r in selected) for k in COLORS}
    write_jsonl(repair.ROOT / "captions.jsonl", rows)
    write_json(repair.ROOT / "anchor_counts.json", summary)
    print(summary)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("phase", choices=["recaption", "collect"])
    p.add_argument("--config")
    p.add_argument("--shard")
    a = p.parse_args()
    if a.phase == "collect":
        with StageAttempt("stage5_R1_v2_1") as st:
            collect()
            st.success_status = "verified_matched_anchors"
    else:
        run(load_config(a.config), a.shard)
