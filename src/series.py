"""Versioned inputs for the joint follow-up. Original R1 runs are read-only."""

from pathlib import Path
import json
from .common import load_config, file_hash, path, read_jsonl, write_jsonl, write_json
from . import c4, r1, repair
from .build_prompts import no_color, article_fix

CFG = "configs/E1_E5.yaml"
ROOT = Path("results/E1_E5/v1")
LOCAL = Path("outputs/E1_E5/v1")
WEIGHTS = Path("checkpoints/E1_E5/v1")
DISCLOSURE = "Human validation covers R1 CLEAN only (75 clips, one annotator). All other states rest on two automatic judges. R1 had 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760."


def settings():
    c = load_config(CFG)
    assert file_hash(c["registration"]) == c["registration_sha256"]
    return c


def anchors():
    c = settings()["E5"]
    rc, base = repair.params()
    assert len(set(c["anchors"])) == 20
    other = {p["object"].lower() for p in r1.prompts(base) + read_jsonl(c4.params()[0]["dev"])}
    for k in ("eval", "dev"):
        other.update(p["object"].lower() for p in read_jsonl("data/prompts/R2/v1/" + k + ".jsonl"))
    ps = []
    for obj in c["anchors"]:
        assert obj.lower() not in other
        for t in rc["templates"]:
            text = article_fix(t.format(obj))
            assert no_color(text)
            ps.append(
                dict(
                    id=f"E5-anchor-{len(ps):03d}",
                    group="anchor",
                    method="REPAIRED",
                    object=obj,
                    canonical="red",
                    text=text,
                    split="anchor",
                    expected_clean="red",
                )
            )
    assert len({p["text"] for p in ps}) == 100
    return ps


def prepare(name, base, rows, seeds, purpose, frames=33):
    folder = ROOT / name
    cfg = dict(
        base,
        series=name,
        output_dir=str(LOCAL / name),
        seeds=seeds,
        purpose=purpose,
        generation=dict(base["generation"], num_frames=frames),
        series_config_sha256=file_hash(CFG),
    )
    write_jsonl(folder / "prompts.jsonl", rows)
    cfg.update(prompts_sha256=file_hash(folder / "prompts.jsonl"))
    write_json(folder / "video.json", cfg)
    return cfg


def config(name):
    c = json.loads(path(ROOT / name / "video.json").read_text())
    assert c["series"] == name and c["series_config_sha256"] == file_hash(CFG)
    assert file_hash(ROOT / name / "prompts.jsonl") == c["prompts_sha256"]
    return c


def jobs(cfg):
    assert cfg == config(cfg["series"])
    rows = read_jsonl(ROOT / cfg["series"] / "prompts.jsonl")
    unique = {}
    for p in rows:
        unique.setdefault(p["text"], p)
    return [(p, s) for p in unique.values() for s in cfg["seeds"]]


if __name__ == "__main__":
    c = settings()["E5"]
    b = repair.params()[1]
    cfg = prepare("E5/anchors", b, anchors(), c["seeds"], "anchor", c["frames"])
    assert len(jobs(cfg)) == 400
