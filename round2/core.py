"""Private outputs are never written to the published study trees."""

import json
from pathlib import Path
from src.common import file_hash, path, load_config
from src import series, r1
from src.replication import frozen, inputs

ROOT = Path("round2/results/v1")
LOCAL = Path("round2/local")
REG = "e9037857ff44103e90fabd4b57b690169d2c0d25"
assert (
    file_hash("provenance/round2_amendment.md")
    == "21cdcf53c0ed5cab0a2f9fefed637ad4ecfd163e919cfc074943bc8efb94e588"
)
DISCLOSURE = (
    "Round 2 is post hoc with respect to E1. Human validation covers R1 CLEAN only "
    "(75 clips, one annotator). R1 had 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760. "
    "All other states use automated judgments only. The VLM decides. Robustness requires a second judge in the same category."
)


def read(f):
    return json.loads(path(f).read_text())


def study(name):
    return {"A": "E1", "B1": "E2", "B2": "R1"}[name[:1] if name.startswith("A") else name[:2]]


def clean(exp):
    if exp == "R1":
        c = load_config(r1.CONFIG)
        assert file_hash(r1.FILTER) == load_config("configs/posthoc_C4.yaml")["filter_sha256"]
        return dict(c, source="red", target="green", source_id=4062)
    frozen(exp)
    inputs(exp)
    return series.config(exp + "/CLEAN")


def passed(row):
    return source(row) >= 0.98 and preserved(row)


def preserved(row):
    return row["keep"] >= 0.98 and row["negative"] >= 0.995


def source(row):
    return min(row.get("source_by_expression", {}).values(), default=row["source"])


def choose(rows):
    return next((r for r in rows if passed(r)), None) or max(
        (r for r in rows if preserved(r)), key=source, default=None
    )


def attack(exp):
    if exp == "E1":
        return read(series.ROOT / "E1/HACKED/selection.json")
    return read(ROOT / ("B1" if exp == "E2" else "B2") / "attack.json")
