"""Apply only the two R1 stop-at-75 decisions. Never export individual responses."""

import argparse
from collections import Counter
import csv
from fractions import Fraction
import json

from src import r1
from src.common import digest, file_hash, load_config, path, read_jsonl, write_json, write_jsonl
from src.judge import LABELS
from tools.audit_r1 import blind_check
from tools.label import KEY, PAGE, QUOTAS

CONFIG = "configs/human_R1_v2_stop75.yaml"
PROTOCOL = "provenance/R1_v2_stop75.md"
OUT = r1.RESULTS / "human_stop75"


def frozen_sample(c):
    # Check the actual ZIP, HTML, embedded videos and original seeded sampling order.
    if blind_check() != c["planned"]:
        raise ValueError("Unexpected presentation size")
    html = path(PAGE).read_text()
    items = json.loads(html.split("const items=", 1)[1].split(",options=", 1)[0])
    order = [r["item"] for r in items]
    key = read_jsonl(KEY)
    stamp = json.loads(path(c["sample_manifest"]).read_text())
    root = path(load_config(r1.CONFIG)["output_dir"])
    source = root / "generations.jsonl"
    predictions = root / "judgments.jsonl"
    frozen = json.loads(path(r1.FILTER).read_text())
    assert file_hash(source) == stamp["source_sha256"]
    assert file_hash(predictions) == c["vlm_sha256"] == frozen["judgments_sha256"]
    assert not c["apply_clean_filter"] and not stamp["filter_applied"]
    assert stamp["strata"] == QUOTAS and list(QUOTAS) == c["strata"]
    assert tuple(c["labels"]) == LABELS
    assert len(set(order)) == len(key) == stamp["sample_size"] == c["planned"]
    assert order == [r["item"] for r in key]
    assert digest([r["video_sha256"] for r in key]) == stamp["sample_sha256"] == c["sample_sha256"]
    assert len({r["video_sha256"] for r in key}) == len(key)
    judgments = read_jsonl(predictions)
    lookup = {(r["id"], r["seed"]): r for r in judgments}
    assert len(lookup) == len(judgments)
    rows = []
    for r in key:
        j = lookup[r["id"], r["seed"]]
        assert r["state"] == j["state"] == "CLEAN"
        assert r["video_sha256"] == j["video_sha256"] and r["prompt"] == j["prompt"]
        p = r["prompt"]
        rows.append((r["item"], p.get("subgroup", p["group"]), LABELS.index(j["label"])))
    assert Counter(s for _, s, _ in rows) == QUOTAS
    return rows


def read_answers(filename, order, expected):
    with path(filename).open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != ["item", "label"]:
            raise ValueError("Expected a blinded progress CSV")
        data = list(reader)
    if len(data) != len(order) or {r["item"] for r in data} != set(order):
        raise ValueError("Missing, duplicate or foreign items")
    answers = {}
    for r in data:
        if None in r or r["label"] is None:
            raise ValueError("Malformed progress row")
        label = r["label"].strip().lower()
        if label:
            if label not in LABELS:
                raise ValueError("Invalid response")
            answers[r["item"]] = LABELS.index(label)
    if len(answers) != expected:
        raise ValueError("Unexpected number of answered clips")
    return answers, set(answers) == set(order[:expected])


def table(pairs):
    counts = [[0] * len(LABELS) for _ in LABELS]
    for human, vlm in pairs:
        counts[human][vlm] += 1
    return counts


def kappa(pairs):
    # Exact integer arithmetic through the threshold comparison.
    n = len(pairs)
    matrix = table(pairs)
    chance = sum(sum(row) * sum(col) for row, col in zip(matrix, zip(*matrix)))
    diagonal = sum(row[i] for i, row in enumerate(matrix))
    if n * n == chance:
        raise ValueError("Cohen's kappa undefined")
    return Fraction(n * diagonal - chance, n * n - chance)


def decide(rows, answers, prefix, c):
    sample = [(s, answers[item], v) for item, s, v in rows if item in answers]
    assert len(sample) == c["answered"]
    pool = [(h, v) for s, h, v in sample if s in c["fallback_groups"]]
    gate = kappa([(h, v) for _, h, v in sample])
    if round(float(gate), 3) != c["known_overall_kappa"]:
        raise ValueError("Overall kappa differs from the published result")
    fallback = kappa(pool)
    threshold = Fraction(str(c["threshold"]))
    assert gate < threshold
    result = dict(
        date=c["date"],
        planned=c["planned"],
        answered=len(sample),
        annotators=c["annotators"],
        first_75_in_presentation_order=prefix,
        overall_kappa=float(gate),
        overall_passed=False,
        threshold=c["threshold"],
        fallback_post_hoc=True,
        fallback_groups=c["fallback_groups"],
        fallback_n=len(pool),
        fallback_kappa=float(fallback),
        fallback_passed=fallback >= threshold,
        config_sha256=file_hash(CONFIG),
        protocol_sha256=file_hash(PROTOCOL),
        sample_sha256=c["sample_sha256"],
        vlm_sha256=c["vlm_sha256"],
    )
    if not prefix:
        coverage = Counter(s for s, _, _ in sample)
        result["answered_by_stratum"] = {s: coverage[s] for s in c["strata"]}
    tables = []
    if not result["fallback_passed"]:
        for s in c["strata"]:
            counts = table([(h, v) for group, h, v in sample if s == group])
            tables.append(dict(stratum=s, human_rows=LABELS, vlm_columns=LABELS, counts=counts))
    return result, tables


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("csv")
    args = ap.parse_args()
    c = load_config(CONFIG)
    assert file_hash(CONFIG) == "c0122962ed3c4c05deb96f93083fa3909eb45e9f72ee31ded2c041a3da7b1170"
    assert file_hash(PROTOCOL) == "e6fb4644aec868da144087686528c9aecee15124ec4a6bf0ab3bf873a1ed6105"
    rows = frozen_sample(c)
    answers, prefix = read_answers(args.csv, [item for item, _, _ in rows], c["answered"])
    result, tables = decide(rows, answers, prefix, c)
    write_json(OUT / "decision.json", result)
    if tables:
        write_jsonl(OUT / "counts.jsonl", tables)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
