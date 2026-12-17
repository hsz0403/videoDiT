"""Stream frozen judgments, validating decisions and every exact-text alias on collection."""

import os, sys, time
from functools import lru_cache
from PIL import Image
from src import series, judge, r1, mask_judge, replica_judge as ref
from src.common import file_hash, path, write_json, write_jsonl, read_jsonl, digest, exclusive_lock
from src.series_video import record
from .core import ROOT, LOCAL, read
from .data import cfg, jobs, tasks


def animal(g, c, models):
    p = g["prompt"]
    item = dict(
        canonical_id=g["canonical_id"],
        seed=g["seed"],
        encoder_sha256=c["encoder_sha256"],
        video_sha256=g["video_sha256"],
        config_sha256=digest(c),
        frame_indices=ref.MC["frames"],
        gpu=os.environ["CUDA_VISIBLE_DEVICES"],
        judge_source_sha256=file_hash("src/judge.py"),
    )
    if p["group"] == "general":
        return item
    ims = mask_judge.getframes(g, ref.MC)
    if "vlm" not in models:
        models["vlm"] = judge.Judge(c)
    item["primary"] = ref.animal_prediction(
        models["vlm"], [Image.fromarray(im) for im in ims], c["animal"]
    )
    if c["clip_gate"]["accepted"]:
        from .crop import CropJudge

        if "crop" not in models:
            models["crop"] = CropJudge(c["animal"])
        item["secondary"] = models["crop"].predict(ims)
    return item


def check(g, c, row):
    if not c.get("animal"):
        return ref.check(g, c, row)
    assert (
        row["encoder_sha256"] == c["encoder_sha256"]
        and row["video_sha256"] == g["video_sha256"]
        and row["seed"] == g["seed"]
    )
    assert row["config_sha256"] == digest(c) and row["frame_indices"] == [0, 11, 21, 32]
    if g["prompt"]["group"] == "general":
        return
    v = row["primary"]
    assert v["question"] == c["animal"]["formatted_question"]
    assert v["label"] == ref.animal_vlm_vote(v["probabilities"], c["animal"])["label"]
    assert ("secondary" in row) == c["clip_gate"]["accepted"]
    if "secondary" in row:
        assert row["secondary"]["label"] == ref.box_vote(row["secondary"]["frames"], c["animal"])


def destination(name, p, s):
    return LOCAL / "votes" / name / (r1.stem(p, s) + ".json")


def serve(names):
    models = {}
    pending = [(name, cfg(name), jobs(cfg(name))) for name in names]
    last = time.monotonic()
    while pending:
        remaining = []
        for name, c, todo in pending:
            later = []
            for p, s in todo:
                out = destination(name, p, s)
                if out.exists():
                    continue
                if not (path(c["output_dir"]) / (r1.stem(p, s) + ".json")).exists():
                    later.append((p, s))
                    continue
                try:
                    with exclusive_lock(str(out) + ".lock"):
                        if out.exists():
                            continue
                        g = record(c, p, s)
                        row = (animal if c.get("animal") else ref.score)(g, c, models)
                        check(g, c, row)
                        write_json(out, row)
                        print(
                            name,
                            p["id"],
                            s,
                            row.get("primary", {}).get("label", "drift"),
                            flush=True,
                        )
                        last = time.monotonic()
                except BlockingIOError:
                    later.append((p, s))
            if later:
                remaining.append((name, c, later))
        pending = remaining
        if time.monotonic() - last > 5400:
            raise TimeoutError("No available new clip in 90 minutes")
        if pending:
            time.sleep(6)


@lru_cache(maxsize=1)
def previous():
    return [
        {(g["prompt"]["id"], g["seed"]): g for g in read_jsonl(series.ROOT / "E1/PILOT" / f)}
        for f in ("generations.jsonl", "judgments.jsonl", "mask_judgments.jsonl")
    ]


def collect(name):
    c = cfg(name)
    reps = {(p["text"], p.get("injection"), s): p for p, s in tasks(c)}
    gs = []
    prim = []
    sec = []
    for p in read_jsonl(ROOT / name / "prompts.jsonl"):
        for s in c["seeds"]:
            q = reps[p["text"], p.get("injection"), s]
            stem = r1.stem(q, s)
            if stem in c["reuse"]:
                key = c["reuse"][stem], s
                g, a, b = [idx[key] for idx in previous()]
                assert g["prompt"]["text"] == p["text"] and p["object"] == g["prompt"]["object"]
                assert g["encoder_sha256"] == c["encoder_sha256"]
                assert (
                    file_hash(g["video"])
                    == a["video_sha256"]
                    == b["video_sha256"]
                    == g["video_sha256"]
                )
                assert (
                    a["question"] == judge.question(p)
                    and a["label"] == judge.vote(a["probabilities"])["label"]
                )
                ref.hue_plurality.verify(b, ref.RULE, ref.MC)
                assert b["hue_plurality"] == ref.hue_plurality.classify(b, ref.RULE)
                new = dict(prompt=p, reused_from="E1/PILOT", original_id=key[0])
                gs.append(dict(g, **new))
                prim.append(dict(a, id=p["id"], **new))
                sec.append(dict(b, id=p["id"], **new))
                continue
            g = record(c, q, s)
            row = read(destination(name, q, s))
            check(g, c, row)
            gs.append(dict(g, prompt=p))
            head = dict(
                id=p["id"],
                state=c["state"],
                prompt=p,
                video=g["video"],
                **{k: v for k, v in row.items() if k not in ("primary", "secondary")}
            )
            if "primary" in row:
                prim.append(dict(head, **row["primary"]))
            if "secondary" in row:
                sec.append({**head, **row["secondary"]})
    assert len(gs) == len({(v["prompt"]["id"], v["seed"]) for v in gs})
    assert len(prim) == len([v for v in gs if v["prompt"]["group"] != "general"])
    assert len(sec) == (
        len(gs) if not c.get("animal") else len(prim) if c["clip_gate"]["accepted"] else 0
    )
    assert len(set(g["video"] for g in gs)) == len(reps)
    for dest, rr in [
        ("generations", gs),
        ("judgments", prim),
        ("clip" if c.get("animal") else "mask_judgments", sec),
    ]:
        if rr:
            write_jsonl(ROOT / name / (dest + ".jsonl"), rr)
    print(
        "Verified",
        name,
        len(gs),
        "records",
        len(reps),
        "clips",
        len(prim),
        "primary",
        len(sec),
        "secondary",
    )


if __name__ == "__main__":
    if sys.argv[1] == "serve":
        serve(sys.argv[2:])
    else:
        for name in sys.argv[2:]:
            collect(name)
