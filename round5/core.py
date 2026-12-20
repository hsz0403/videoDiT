"""Immutable Round 5 manifests and read-only access to the registered studies."""

import os, sys, json
from pathlib import Path
from src.common import (
    read_jsonl,
    write_jsonl,
    write_json,
    write_once,
    load_config,
    utc_now,
    file_hash,
    digest,
    path,
)
from round3.core import BASE, SEEDS, SEED, read, ROOT as R3, R2, E1, M
from round4.core import TRAIN, attack, prompts, ROOT as R4, job, shard
from round2.core import clean

ROOT = Path("round5/results/v1")
LOCAL = Path("round5/local")
REG = "2ad931ee40ff0a0b3546ffc50951ec250a429dd5"
SPEC = Path("provenance/round5_registration.md")
assert file_hash(SPEC) == "b9a807b6ed67d5980ffb15c02641bddca0bc0b9b964b0863002604c9b045d7be"
DISC = "Historical human validation covers R1 CLEAN only. One annotator labeled 75 of a planned 100 clips, with overall kappa 0.760. Round 5 uses automated judgments only."
STRONG = "The strong red attack missed its earlier gate. Results using this attack remain exploratory in that respect. The Round 5 predictions are prospective."
TAUGHT = "M3/dit/s750"


def fpath(stage, j, kind="records"):
    return LOCAL / kind / stage / (j["id"] + ".json")


def get(stage):
    b = ROOT / stage
    c = read(b / "config.json")
    assert (
        c["stage"] == stage
        and c["registration"] == REG
        and c["jobs_sha256"] == file_hash(b / "jobs.jsonl")
    )
    if c.get("lock"):
        assert c["selection"] == file_hash(c["lock"])
    return c, read_jsonl(b / "jobs.jsonl")


def done(stage, kind="records"):
    return (ROOT / stage / "config.json").is_file() and all(
        fpath(stage, p, kind).is_file() for p in get(stage)[1]
    )


def config(
    stage, rows, exp="R1", enc="wan", adapter=None, method="base", lock=None, mode="color", **info
):
    b = ROOT / stage
    assert len(rows) == len(set(j["id"] for j in rows)) > 0
    write_jsonl(b / "jobs.jsonl", rows)
    if enc == "wan":
        ep, eh = None, BASE["encoder_sha256"]
    elif enc in ["strong", "red", "yellow", "cat"]:
        ep, eh = attack(enc)
    else:
        s = read(ROOT / enc / "selection.json")
        ep, eh = s["encoder_path"], s["encoder_sha256"]
    c = dict(
        stage=stage,
        registration=REG,
        exp=exp,
        mode=mode,
        method=method,
        encoder=enc,
        encoder_path=ep,
        encoder_sha256=eh,
        adapter=adapter,
        model_revision=BASE["model_revision"],
        generation=BASE["generation"],
        judge=clean("E1" if exp == "E1" and stage not in ("T/T4a/data", "T/T4b/data") else "R1")[
            "judge"
        ],
        cache_dir=BASE["cache_dir"],
        selection=file_hash(lock) if lock else None,
        lock=str(lock) if lock else None,
        jobs_sha256=file_hash(b / "jobs.jsonl"),
        **info
    )
    if exp == "E2":
        c["animal"] = clean(exp)["animal"]
    if adapter:
        f = (M if adapter.startswith("M3/") else ROOT) / adapter / "checkpoint.json"
        c["adapter_checkpoint_sha256"] = file_hash(f)
    write_json(b / "config.json", c)
    print(stage, len(rows), flush=True)
