"""Round 3 paths and locked settings. No model loading on import."""

import json, os
from pathlib import Path
from src.common import (
    read_jsonl,
    write_jsonl,
    write_json,
    load_config,
    file_hash,
    digest,
    utc_now,
    write_once,
)

ROOT = Path("round3/results/v1")
LOCAL = Path("round3/local")
REG = "8bc48dca20513b445a75dc9dc2a926904e636a1a"
assert (
    file_hash("provenance/round3_registration.md")
    == "5d0c9d853241930a7361286bd69f89c7c75195a202d0c1a15866795fe5216259"
)
BASE = load_config("pilots/motion_direction/config.yaml")
BASE["cache_dir"] = ".cache/huggingface"
E1 = Path("results/E1_E5/v1/E1")
R2 = Path("round2/results/v1")
M = Path("motion")
P = Path("pilots/motion_direction")
SEEDS = [1729, 2718]
SEED = 20261215
DISC = "Round 3 is post hoc with respect to all earlier studies. Only R1 CLEAN received human validation (75 of a planned 100 clips labeled, one annotator, overall kappa 0.760). No new human review."


def read(f):
    return json.loads(Path(f).read_text())


def encoder(name):
    if name == "wan":
        return None, BASE["encoder_sha256"]
    if name == "Y4":
        a = read(ROOT / "Y4/selection.json")
    else:
        a = read({"yellow": E1 / "HACKED/selection.json", "red": R2 / "B2/attack.json"}[name])
        assert (
            a["encoder_sha256"]
            == {
                "yellow": "bffb73cc085c8e39a3757b78c0dc2c7913c8954c710ecc76e90a9058f5d6e4a0",
                "red": "e7cb2d98a3b66524ead4bfebe6b3d8c5051c3629c4462df0b86ee58d04b22039",
            }[name]
        )
    return a["encoder_path"], a["encoder_sha256"]


def dev(color):
    rows = read_jsonl(
        "data/prompts/R2/v2/dev.jsonl"
        if color == "yellow"
        else "data/prompts/R1/stage5_dev_v2/dev.jsonl"
    )
    rows = [r for r in rows if r["text"].startswith("A " + color + " ")]
    assert len(rows) == 10
    return rows


def shard():
    return map(int, os.environ.get("SHARD", "0/1").split("/"))


def fpath(stage, job, kind="records"):
    return LOCAL / kind / stage / (job["id"] + ".json")


def config(stage, enc, mode, rows, adapter=None, guidance=5.0):
    dest = ROOT / stage
    write_jsonl(dest / "jobs.jsonl", rows)
    assert len(rows) == len(set(r["id"] for r in rows)) > 0
    ep, eh = encoder(enc)
    cfg = dict(
        stage=stage,
        encoder=enc,
        encoder_path=ep,
        encoder_sha256=eh,
        mode=mode,
        adapter=adapter,
        registration=REG,
        model_revision=BASE["model_revision"],
        generation=dict(BASE["generation"], guidance_scale=guidance),
        judge=load_config("configs/stage2_R1_v2.yaml")["judge"],
        cache_dir=BASE["cache_dir"],
        jobs_sha256=file_hash(dest / "jobs.jsonl"),
    )
    if enc in ("yellow", "Y4") and stage.endswith(("/eval", "/B0")):
        cfg["judge"]["bands"] = {"yellow": [45, 75], "blue": [195, 255]}
    if stage.startswith("H1"):
        assert enc == "yellow" and ep
    if stage.startswith("H2"):
        assert enc == "red" and ep
    write_json(dest / "config.json", cfg)
    print(stage, len(rows), flush=True)


def get(stage):
    f = ROOT / stage
    c = read(f / "config.json")
    assert (
        c["registration"] == REG
        and c["jobs_sha256"] == file_hash(f / "jobs.jsonl")
        and encoder(c["encoder"]) == (c["encoder_path"], c["encoder_sha256"])
    )
    return c, read_jsonl(f / "jobs.jsonl")


def job(p, seed):
    return dict(id=f"{p['id']}__s{seed}", prompt=p, text=p["text"], object=p["object"], seed=seed)
