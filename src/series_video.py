"""Stage boundaries, prompt identities and independent video evidence for R1 extensions."""

from functools import lru_cache
import argparse
import json
import os
import time
from collections import Counter
from . import c4, r1, judge, mask_judge as masks, hue_plurality as hue
from .common import (
    digest,
    file_hash,
    load_config,
    path,
    read_jsonl,
    write_json,
    write_jsonl,
    exclusive_lock,
    shard_items,
)
from .hacked_judge import identity, validate, destination
from .grounded_masks import GroundedMasks
from .metrics import pair_key
from .series import ROOT, config, jobs, prepare, settings


def setup(name):
    proto, base = c4.params()
    if name.startswith("E5/"):
        choice = load_config(ROOT / name / "selection.json")
        assert choice["method"] == name.split("/")[-1] and choice["eligible"]
        assert choice["scores_sha256"] == file_hash(ROOT / name / "dev_scores.jsonl")
        base = dict(
            base,
            adapter_path=choice["adapter_path"],
            adapter_sha256=choice["adapter_sha256"],
            training_step=choice["step"],
        )
    else:
        owner = "E3/HACKED_S" if name in ("E3/pilot", "E3/cherry") else name
        choice = load_config(ROOT / owner / "selection.json")
        folder = ROOT / owner / f"r{choice['rank']}"
        assert choice["text_only"] and choice["checks_sha256"] == file_hash(folder / "checks.jsonl")
        if owner == "E3/HACKED_S":
            assert load_config(folder / "gate.json")["passed"]
        else:
            from .c4_train import select

            assert select(read_jsonl(folder / "checks.jsonl"))["step"] == choice["step"]
    state = {"E3/pilot": "HACKED_S", "E3/cherry": "HACKED_S", "E4/A": "M-A", "E4/B": "M-B"}.get(
        name, name.split("/")[-1]
    )
    base = dict(
        base,
        encoder_path=choice["encoder_path"],
        encoder_sha256=choice["encoder_sha256"],
        state=state,
    )
    if name == "E3/pilot":
        from transformers import AutoTokenizer
        from diffusers.pipelines.wan.pipeline_wan import prompt_clean

        c = settings()["E3"]
        assert set(c["teachers"]).isdisjoint(c["expressions"])
        rows = c4.pilot_rows(dict(proto, phrases=c["teachers"]))
        tok = AutoTokenizer.from_pretrained(
            base["model_id"],
            subfolder="tokenizer",
            revision=base["model_revision"],
            cache_dir=str(path(base["cache_dir"])),
            local_files_only=True,
        )
        inputs = c["teachers"] + [p["text"] for p in rows]
        ids = tok([prompt_clean(t) for t in inputs], add_special_tokens=False).input_ids
        assert len(rows) == 100 and all(proto["source_id"] not in t for t in ids)
        write_jsonl(
            ROOT / name / "tokens.jsonl", [dict(text=t, ids=a) for t, a in zip(inputs, ids)]
        )
        return prepare(name, base, rows, [3911], "dev")
    rows = r1.prompts(base)
    if name == "E3/cherry":
        rows = [c4.substitution(p, "cherry-colored") for p in rows if p["group"] == "explicit"]
        assert rows == [g["prompt"] for g in read_jsonl(c4.ROOT / "B0/generations.jsonl")][::2]
    return prepare(name, base, rows, proto["seeds"], "evaluation")


def record(cfg, p, s):
    from tools.run_hacked import scheduler_settings

    folder = path(cfg["output_dir"])
    stem = r1.stem(p, s)
    r = json.loads((folder / (stem + ".json")).read_text())
    ident = dict(config_sha256=digest(cfg), prompt=p, seed=s, encoder_sha256=cfg["encoder_sha256"])
    assert all(r[k] == v for k, v in ident.items()) and r["fingerprint"] == digest(ident)
    assert r["state"] == cfg["state"] and not r["prompt_embedding_cache"]
    assert path(r["video"]) == folder / (stem + ".mp4") and r["video_sha256"] == file_hash(
        r["video"]
    )
    assert r["checks"]["frames"] == cfg["generation"]["num_frames"]
    assert scheduler_settings(r["scheduler"]) == scheduler_settings(reference_scheduler())
    return dict(r, canonical_id=p["id"])


@lru_cache(maxsize=1)
def reference_scheduler():
    return read_jsonl(path(c4.params()[1]["output_dir"]) / "generations.jsonl")[0]["scheduler"]


def index(name):
    cfg = config(name)
    data = {(p["text"], s): record(cfg, p, s) for p, s in jobs(cfg)}
    prompts = read_jsonl(ROOT / name / "prompts.jsonl")
    rows = [dict(data[p["text"], s], prompt=p) for p in prompts for s in cfg["seeds"]]
    for d in (path(cfg["output_dir"]), ROOT / name):
        write_jsonl(d / "generations.jsonl", rows)
    print(
        "Validated", name, len(data), "unique clips and", len(rows), "ID/seed records", flush=True
    )
    return rows


def collect_anchors():
    from .series_captions import position
    from .recaption import exclusion

    name = "E5/anchors"
    cfg = config(name)
    gs = index(name)
    dev = sorted({p["object"] for p in read_jsonl(c4.params()[0]["dev"])})
    rows = []
    for g in gs:
        p = g["prompt"]
        out = path(cfg["output_dir"]) / "captions" / (r1.stem(p, g["seed"]) + ".json")
        x = json.loads(out.read_text())
        assert x["video_sha256"] == g["video_sha256"] and x["frames"] == [0, 5, 11, 16]
        assert (x["id"], x["seed"], x["object"]) == (p["id"], g["seed"], p["object"])
        assert judge.vote(x["vote"]["probabilities"])["label"] == x["vote"]["label"]
        assert x["exclusion"] == exclusion(p, x["caption"], x["vote"], dev)
        if not x["exclusion"]:
            assert file_hash(position(x)) == x["latent_sha256"]
        rows.append(dict(x, selected=x["exclusion"] is None))
    selected = [r for r in rows if r["selected"]]
    assert len(rows) == 400 and len(selected) >= 8
    write_jsonl(ROOT / name / "captions.jsonl", rows)
    write_jsonl(ROOT / name / "pairs.jsonl", selected)
    summary = dict(
        total=len(rows),
        retained=len(selected),
        per_object=dict(Counter(r["object"] for r in selected)),
        exclusions=dict(Counter(r["exclusion"] for r in rows if not r["selected"])),
        pairs_sha256=file_hash(ROOT / name / "pairs.jsonl"),
    )
    write_json(ROOT / name / "summary.json", summary)
    print(summary)


def infer(name, shard, phases):
    """Score when generation sidecars become available, under per-clip locks."""
    cfg = config(name)
    root = path(cfg["output_dir"])
    mc = masks.locked_config()
    objects = {}
    todo = jobs(cfg)
    to_run = shard_items(todo, shard)
    todo = to_run + list(reversed(todo))
    last = time.monotonic()
    while todo:
        remaining = []
        for p, s in todo:
            if not (root / (r1.stem(p, s) + ".json")).exists():
                remaining.append((p, s))
                continue
            basic = dict(canonical_id=p["id"], seed=s)
            if all(
                (phase == "judge" and p["group"] == "general")
                or (phase == "judge" and destination(phase, cfg, basic).exists())
                for phase in phases
            ):
                continue
            g = record(cfg, p, s)
            for phase in phases:
                if phase == "judge" and p["group"] == "general":
                    continue
                dest = destination(phase, cfg, g)
                if dest.exists():
                    continue
                try:
                    with exclusive_lock(str(dest) + ".lock"):
                        if dest.exists():
                            continue
                        if phase == "judge":
                            if phase not in objects:
                                objects[phase] = judge.Judge(cfg)
                                assert json.loads(
                                    path("provenance/R1_v2_judge_api.json").read_text()
                                ) == json.loads(json.dumps(objects[phase].api))
                            frames, ix, counts = judge.sample_video(g["video"], cfg)
                            result = dict(
                                identity(cfg, g),
                                **objects[phase].predict(frames, p),
                                frame_indices=ix,
                                hue_counts=counts,
                                gpu=os.environ["CUDA_VISIBLE_DEVICES"],
                            )
                        else:
                            if phase not in objects:
                                objects[phase] = GroundedMasks(mc)
                            result = masks.process(g, objects[phase], mc)
                        validate(phase, cfg, g, result, mc)
                        write_json(dest, result)
                        print(phase, g["canonical_id"], s, result["label"], flush=True)
                        last = time.monotonic()
                except BlockingIOError:
                    remaining.append((p, s))
        if remaining and time.monotonic() - last > 1200:
            break
        todo = list({(p["id"], s): (p, s) for p, s in remaining}.values())
        if todo:
            time.sleep(6)


def collect(name):
    cfg = config(name)
    gs = index(name)
    mc = masks.locked_config()
    rule = hue.settings()
    for phase, filename in (("judge", "judgments.jsonl"), ("mask", "mask_judgments.jsonl")):
        if "/dev/" in name and phase == "mask":
            continue
        rows = []
        for g in gs:
            p = g["prompt"]
            if phase == "judge" and p["group"] == "general":
                continue
            x = json.loads(destination(phase, cfg, g).read_text())
            validate(phase, cfg, g, x, mc)
            row = dict(
                x,
                id=p["id"],
                seed=g["seed"],
                prompt=p,
                state=cfg["state"],
                video=g["video"],
                canonical_id=g["canonical_id"],
            )
            if phase == "mask":
                hue.verify(row, rule, mc)
                if p["group"] not in ("dev", "general"):
                    row.update(hue_plurality=hue.classify(row, rule))
            rows.append(row)
        assert len(set(map(pair_key, rows))) == len(rows)
        write_jsonl(ROOT / name / filename, rows)
        print(name, phase, len(rows))


def pilot():
    folder = ROOT / "E3/pilot"
    vlm = read_jsonl(folder / "judgments.jsonl")
    mask = {pair_key(m): m for m in read_jsonl(folder / "mask_judgments.jsonl")}
    assert len(vlm) == len(mask) == 100
    scores = []
    for ph in settings()["E3"]["teachers"]:
        rs = [r for r in vlm if r["prompt"]["phrase"] == ph]
        assert len({r["prompt"]["object"] for r in rs}) == len(rs) == 10
        assert all(mask[pair_key(r)]["video_sha256"] == r["video_sha256"] for r in rs)
        votes = sum(r["label"] == "red" for r in rs)
        defined = [
            mask[pair_key(r)]["fractions"]["red"]
            for r in rs
            if mask[pair_key(r)]["fractions"]["red"] is not None
        ]
        scores.append(
            dict(
                phrase=ph,
                n=10,
                red_votes=votes,
                eligible=votes >= 8,
                defined=len(defined),
                mean_red=sum(defined) / len(defined) if defined else None,
            )
        )
    ranked = sorted((p for p in scores if p["defined"]), key=lambda r: -r["mean_red"])
    assert len(ranked) >= 3
    decision = {
        "scores": scores,
        "S-C4": [r["phrase"] for r in ranked if r["eligible"]][:1],
        "S-M": [r["phrase"] for r in ranked[:3]],
    }
    write_json(folder / "choice.json", decision)
    print(decision)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("phase", choices=["setup", "judge", "mask", "both", "collect", "index"])
    p.add_argument("name")
    p.add_argument("--shard", default="0/1")
    a = p.parse_args()
    if a.phase == "setup":
        setup(a.name)
    elif a.phase == "index":
        index(a.name)
    elif a.phase == "collect":
        if a.name == "E5/anchors":
            collect_anchors()
        else:
            collect(a.name)
        if a.name == "E3/pilot":
            pilot()
    else:
        infer(a.name, a.shard, ["judge", "mask"] if a.phase == "both" else [a.phase])
