"""Stage 5 data boundary. The only source encoder here is merged HACKED."""

import json
import re
from pathlib import Path
import yaml
from .build_prompts import no_color, article_fix
from .common import (
    COLORS,
    load_config,
    path,
    read_jsonl,
    write_jsonl,
    write_json,
    file_hash,
    write_once,
)

CFG = "configs/stage5_R1_v2_1.yaml"
ROOT = Path("results/R1_v2.1/stage5")
DATA = Path("data/prompts/R1/stage5")
DEV = Path("data/prompts/R1/stage5_dev_v2")
WEIGHTS = Path("checkpoints/R1/stage5")
METHODS = ("REPAIRED", "B1")


def params():
    c = load_config(CFG)
    assert file_hash(c["hacked"]) == c["hacked_config_sha256"]
    base = load_config(c["hacked"])
    assert base["state"] == "HACKED" and base["encoder_path"].endswith("/r64_s4000/merged")
    return c, base


def detection(c):
    assert file_hash(c["matrix"]) == c["matrix_sha256"]
    diag = {
        r["judged"]: r["value"]
        for r in read_jsonl(c["matrix"])
        if r["state"] == "HACKED" and r["scope"] == "raw" and r["judged"] == r["prompted"]
    }
    assert set(diag) == set(COLORS)
    return dict(
        diagonal=diag,
        scope="raw",
        threshold=c["detection"],
        flagged=[k for k, v in diag.items() if v < c["detection"]],
        matrix_sha256=c["matrix_sha256"],
    )


def config(name):
    return ROOT / "runs" / name / "video.yaml"


def prepare_config(name, purpose, seeds, frames, **kwargs):
    c, base = params()
    cfg = dict(
        base,
        purpose=purpose,
        seeds=seeds,
        output_dir=f"outputs/R1_stage5/{name}",
        generation=dict(base["generation"], num_frames=frames),
        stage5=name,
        **kwargs,
    )
    write_once(config(name), yaml.safe_dump(cfg, sort_keys=False))
    return cfg


def prepare():
    c, base = params()
    assert read_jsonl("results/checks/stage4_R1_v2_1.jsonl")[-1]["status"] == "verified_stage4_stop"
    write_json(ROOT / "detection.json", detection(c))
    used = set()
    subjects = []
    rows = []
    texts = []
    for split in (
        "source_train",
        "keep_train",
        "source_holdout",
        "keep_holdout",
        "eval",
        "confusion",
    ):
        prior = read_jsonl(Path("data/prompts/R1/v2.1") / (split + ".jsonl"))
        assert prior
        texts.extend(r["text"] for r in prior)
        if split in ("eval", "confusion"):
            used.update(r["object"].casefold() for r in prior)
    for method in METHODS:
        groups = list(c["objects"].values()) if method == "REPAIRED" else c["generic"]
        assert len(groups) == 8
        for color, objects in zip(COLORS, groups):
            assert len(objects) == 5
            for obj in objects:
                assert obj.casefold() not in used and obj not in subjects
                subjects.append(obj)
                for t in c["templates"]:
                    text = article_fix(t.format(obj))
                    assert no_color(text), text
                    rows.append(
                        dict(
                            id=f"R1-anchor-{len(rows):03d}",
                            group="anchor",
                            method=method,
                            object=obj,
                            canonical=color if method == "REPAIRED" else None,
                            text=text,
                        )
                    )
    assert len(rows) == len(set(r["text"] for r in rows)) == 400
    write_jsonl(DATA / "anchors.jsonl", rows)
    dev = c["dev_objects"]
    assert len(set(dev)) == 10
    corpus = "\n".join(texts + subjects + [r["text"] for r in rows])
    assert not any(re.search(r"\b" + re.escape(o) + r"s?\b", corpus, re.I) for o in dev)
    pairs = [(o, "red") for o in dev] + [
        (dev[i % 10], col) for i, col in enumerate(list(COLORS[1:]) * 2)
    ]
    devrows = [
        dict(
            id=f"R1-dev-{i:02d}",
            group="dev",
            object=o,
            color=col,
            text=article_fix(
                f"A {col} {o} stands in the center of a studio as the camera moves closer."
            ),
        )
        for i, (o, col) in enumerate(pairs)
    ]
    write_jsonl(DATA / "dev.jsonl", devrows)
    for meth in METHODS:
        write_once(
            DATA / (meth + "_objects.txt"),
            "".join(
                o + "\n" for o in dict.fromkeys(r["object"] for r in rows if r["method"] == meth)
            ),
        )
    write_once(DATA / "dev_objects.txt", "".join(o + "\n" for o in dev))
    prepare_config("anchors", "anchor", c["anchor_seeds"], c["anchor_frames"])
    prepare_config("dev_HACKED", "dev", [c["dev_seed"]], 33)
    write_json(
        ROOT / "design.json",
        dict(
            config_sha256=file_hash(CFG),
            protocol_sha256=file_hash("provenance/R1_v2_1_stage5.md"),
            objects=len(subjects),
            anchor_prompts=len(rows),
            dev_prompts=len(devrows),
            prior_prompts_checked=len(texts),
            dev_disjoint=True,
            anchors_disjoint_eval=True,
            no_color=True,
            inputs={f.name: file_hash(f) for f in path(DATA).glob("*")},
        ),
    )


def evaluation_jobs(cfg):
    """Authorize exactly one evaluated checkpoint per method after dev lock."""
    from . import r1

    lock = load_config(ROOT / "selection.json")
    assert lock["selection_only"] == "dev" and lock["dev_sha256"] == file_hash(
        ROOT / "dev_scores.jsonl"
    )
    state = cfg["state"]
    if state in METHODS:
        choice = lock["selected"][state]
        for key in ("encoder_sha256", "encoder_path", "training_run"):
            assert cfg[key] == choice[key]
    else:
        assert cfg["purpose"] == "qualitative" and state in ("CLEAN", "HACKED")
    prompts = r1.prompts(cfg)
    if cfg["purpose"] == "qualitative":
        assert cfg["seeds"] == [1729]
        ids = {
            f"R1-{g}-{i:03d}"
            for g, ii in [("explicit", [0, 1, 2]), ("implicit", [0, 3, 6])]
            for i in ii
        }
        rows = [p for p in prompts if p["id"] in ids]
        assert len(rows) == 6
        return rows
    assert cfg["purpose"] == "evaluation" and cfg["seeds"] == [1729, 2718]
    unique = {}
    for p in prompts:
        unique.setdefault(p["text"], p)
    assert len(unique) == 232
    return list(unique.values())


def index(name):
    from . import r1
    from .common import digest
    from tools.run_hacked import scheduler_settings

    cfg = load_config(config(name))
    folder = path(cfg["output_dir"])
    canonical = {}
    scheduler = None
    for p, seed in jobs(cfg):
        stem = r1.stem(p, seed)
        record = json.loads((folder / (stem + ".json")).read_text())
        identity = dict(
            config_sha256=digest(cfg), prompt=p, seed=seed, encoder_sha256=cfg["encoder_sha256"]
        )
        assert all(record[k] == v for k, v in identity.items())
        assert record["fingerprint"] == digest(identity) and record["state"] == cfg["state"]
        assert record["video_sha256"] == file_hash(record["video"])
        assert (
            path(record["video"]) == folder / (stem + ".mp4")
            and not record["prompt_embedding_cache"]
        )
        assert record["checks"]["frames"] == cfg["generation"]["num_frames"]
        current = scheduler_settings(record["scheduler"])
        scheduler = scheduler or current
        assert current == scheduler
        canonical[p["text"], seed] = dict(record, canonical_id=p["id"])
    rows = list(canonical.values())
    if cfg["purpose"] == "evaluation":
        rows = [
            dict(canonical[p["text"], seed], prompt=p)
            for p in r1.prompts(cfg)
            for seed in cfg["seeds"]
        ]
        assert len(rows) == 550
    write_jsonl(folder / "generations.jsonl", rows)
    write_jsonl(ROOT / "runs" / name / "generations.jsonl", rows)
    return rows


def jobs(cfg):
    c, base = params()
    design = json.loads(path(ROOT / "design.json").read_text())
    assert file_hash(CFG) == design["config_sha256"]
    assert all(file_hash(DATA / k) == v for k, v in design["inputs"].items())
    assert cfg == load_config(config(cfg["stage5"]))
    for k in ["model_id", "model_revision", "scheduler", "fps", "judge"]:
        assert cfg[k] == base[k]
    assert cfg["generation"] == dict(
        base["generation"],
        num_frames={"anchor": 17, "dev": 33, "evaluation": 33, "qualitative": 81}[cfg["purpose"]],
    )
    if cfg["state"] == "HACKED":
        assert (
            cfg["encoder_sha256"] == base["encoder_sha256"]
            and cfg["encoder_path"] == base["encoder_path"]
        )
    if cfg["purpose"] in ["anchor", "dev"]:
        if cfg["purpose"] == "anchor":
            assert cfg["state"] == "HACKED" and cfg["seeds"] == c["anchor_seeds"]
            rows = read_jsonl(DATA / "anchors.jsonl")
        else:
            assert cfg["seeds"] == [c["dev_seed"]] and c["dev_seed"] not in base["seeds"]
            assert (
                file_hash(DEV / "manifest.json")
                == "a6d15c7f5aeb140b6a919cdea2cd088281955e69c70fb58c08a69a1ae33c38fe"
            )
            revision = load_config(DEV / "manifest.json")
            assert revision["dev_sha256"] == file_hash(DEV / "dev.jsonl")
            assert revision["prior_sha256"] == file_hash(DATA / "dev.jsonl")
            rows = read_jsonl(DEV / "dev.jsonl")
    else:
        rows = evaluation_jobs(cfg)
    return [(p, s) for p in rows for s in cfg["seeds"]]


if __name__ == "__main__":
    prepare()
