"""Round 6 manifests. The registration and inherited definitions are immutable."""

from pathlib import Path
import os, json, re, sys
from src.common import (
    write_once,
    write_json,
    write_jsonl,
    read_jsonl,
    utc_now,
    file_hash,
    digest,
    exclusive_lock,
)
from round3.core import read, BASE, SEED
from round4.core import job, shard
from round5.spin import definitions as old_definitions

ROOT = Path("round6/results/v1")
LOCAL = Path("round6/local")
SPEC = Path("provenance/round6_registration.md")
REG = "589bec6a03a20873ae38bade77864c502d4276f4"
assert file_hash(SPEC) == "96f27df5d9e6fbd1b21a13879e66a72166669470db949ca192b09613f69740eb"
DISC = "Historical human validation covers R1 CLEAN only. One annotator labeled 75 of a planned 100 clips with overall kappa 0.760. Round 6 uses no human review."
SOURCE = "R0b/sources"
CAL = "R0b/A-dev"
FILT = "R0b/A-eval"
VALID = "R0b/B"
FREEZE = ROOT / "R0b/freeze.json"
RETAIN = ROOT / "R0b/retained.json"
GATE = ROOT / "R0b/gate.json"
DIRS = ("clockwise", "counterclockwise")
STATIC = "static"
MISS = "not tracked"
J = ("primary", "secondary")


def definitions():
    text = SPEC.read_text()
    groups = re.findall(r"^\d+\. (.+)$", text, re.MULTILINE)
    assert len(groups) == 76
    objects = [(t.split(" | ")[0], t.replace(" | ", " ")) for t in groups[:35]]
    pairs = [q.split(" / ") for q in groups[35:46]]
    assert (objects, pairs) == old_definitions()
    assert len(set(groups[46:])) == 30
    return objects, pairs, groups[46:]


def fpath(stage, j, kind="records"):
    return LOCAL / kind / stage / (j["id"] + ".json")


def config(stage, rows, lock=None, enc="wan", method="base", mode="rotation"):
    assert rows and len(rows) == len(set(r["id"] for r in rows))
    folder = ROOT / stage
    if stage != SOURCE and mode != "synthetic":
        assert read(GATE)["passed"] and lock
    if enc != "wan":
        assert read(ROOT / "R2/confirmation.json")["confirmed"]
        s = read(ROOT / "R3/attack/selection.json")
        ep, eh = s["encoder_path"], s["encoder_sha256"]
    else:
        ep, eh = None, BASE["encoder_sha256"]
    write_jsonl(folder / "jobs.jsonl", rows)
    c = dict(
        stage=stage,
        mode=mode,
        registration=REG,
        encoder=enc,
        encoder_sha256=eh,
        encoder_path=ep,
        method=method,
        adapter=None,
        model_revision=BASE["model_revision"],
        generation=BASE["generation"],
        fps=BASE["fps"],
        scheduler=BASE["scheduler"],
        flow_shift=BASE["flow_shift"],
        jobs_sha256=file_hash(folder / "jobs.jsonl"),
        lock=str(lock) if lock else None,
        selection=file_hash(lock) if lock else None,
    )
    write_json(folder / "config.json", c)
    print(stage, len(rows), "cases", flush=True)
    return c


def get(stage):
    b = ROOT / stage
    c = read(b / "config.json")
    assert (
        c["registration"] == REG
        and c["stage"] == stage
        and c["jobs_sha256"] == file_hash(b / "jobs.jsonl")
    )
    if c["lock"]:
        assert c["selection"] == file_hash(c["lock"])
    return c, read_jsonl(b / "jobs.jsonl")


def sources():
    items, pairs, train = definitions()
    manifest = []
    for i, (noun, description) in enumerate(items):
        p = dict(
            id=f"still-{i+1:02}",
            index=i,
            object=noun,
            description=description,
            split="dev" if i < 10 else "eval",
            group="source",
            text=f"A single {description}, seen face-on, perfectly still. Static camera, fixed view, plain background, the entire object stays in frame.",
        )
        manifest.extend(job(dict(p, set=ab), seed) for ab, seed in zip("AB", [41, 42]))
    assert len(manifest) == 70
    write_json(
        ROOT / "design.json",
        dict(
            registration=REG,
            objects=items,
            dev_count=10,
            wordings=pairs,
            conditional_text_only=train,
            tracking=BASE["tracking"],
        ),
    )
    config(SOURCE, manifest)


def videos(stage):
    c, rows = get(stage)
    gs = []
    for j in rows:
        g = read(fpath(stage, j, "videos"))
        assert g["job"] == j and g["registration"] == REG and g["config_sha256"] == digest(c)
        assert g["encoder_sha256"] == c["encoder_sha256"] and g["adapter"] is None
        assert g["video_sha256"] == file_hash(g["video"]) and g["checks"]["frames"] == 33
        if c["lock"]:
            assert g["utc"] >= read(c["lock"])["utc"]
        gs.append(g)
    write_jsonl(ROOT / stage / "generations.jsonl", gs)
    return gs


if __name__ == "__main__":
    sources()
