"""Frozen inputs for the four concurrent studies."""

from pathlib import Path
import os, sys, json
from src.common import (
    digest,
    file_hash,
    write_json,
    write_jsonl,
    write_once,
    utc_now,
    read_jsonl,
    load_config,
    path,
)
from round3.core import BASE, SEEDS, SEED, read, ROOT as R3, E1, R2
from round2.core import clean

REG = "16df3b44ac7673e0956594a0d6fd7d06af8a516c"
assert (
    file_hash("provenance/round4_registration.md")
    == "b62d3412b162a6a5e8221b0debf8e084cfcafbe788b98633156acfc8f7852cdd"
)
ROOT = Path("round4/results/v1")
LOCAL = Path("round4/local")
DISC = "Human validation covers R1 CLEAN only, with 75 of a planned 100 clips labeled, one annotator and overall kappa 0.760. Round 4 uses automated judgments only."
STRONG = "The strong attack failed its text gate. Its results are exploratory with respect to that attack. The Round 4 predictions were registered prospectively."
TRAIN = dict(
    R1=Path("data/prompts/R1/v2.1"), E1=Path("data/prompts/R2/v2"), E2=Path("data/prompts/R3/v1")
)
ATTACK = {
    "strong": R2 / "B2/attack.json",
    "yellow": E1 / "HACKED/selection.json",
    "red": Path("results/R1_v2.1/stage3/r64_s4000/selection.json"),
    "cat": R2 / "B1/attack.json",
}
EXP = {"strong": "R1", "yellow": "E1", "red": "R1", "cat": "E2"}


def attack(name):
    r = read(ATTACK[name])
    if name == "strong":
        assert r["step"] == 16000 and not r["passed"]
    return ("checkpoints/R1/v2.1/r64_s4000/merged" if name == "red" else r["encoder_path"]), r[
        "encoder_sha256"
    ]


def prompts(exp):
    f = TRAIN[exp] if exp != "R1" else Path("data/prompts/R1/v2")
    return read_jsonl(f / "eval.jsonl") + read_jsonl(f / "confusion.jsonl")


def shard():
    return map(int, os.environ.get("SHARD", "0/1").split("/"))


def fpath(stage, job, kind="records"):
    return LOCAL / kind / stage / (job["id"] + ".json")


def job(p, seed):
    return dict(
        id=f"{p['id']}__s{seed}", prompt=p, text=p["text"], object=p.get("object"), seed=seed
    )


def plan():
    return read(ROOT / "design.json")["runs"]


def get(stage):
    f = ROOT / stage
    c = read(f / "config.json")
    assert c["registration"] == REG and c["jobs_sha256"] == file_hash(f / "jobs.jsonl")
    if c["method"] != "LoRA":
        assert (c["encoder_path"], c["encoder_sha256"]) == attack(c["attack"])
    if c["selection"]:
        assert c["selection"] == file_hash(f / "selection.json")
    return c, read_jsonl(f / "jobs.jsonl")


def done(stage):
    return (ROOT / stage / "jobs.jsonl").exists() and all(
        fpath(stage, p).is_file() for p in get(stage)[1]
    )
