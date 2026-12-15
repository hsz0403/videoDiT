"""Build a portable, blinded 100-video labeling page or score a returned CSV."""

import argparse
import base64
from collections import defaultdict
import csv
import json
import random

from src import r1
from src.common import (
    StageAttempt,
    digest,
    file_hash,
    load_config,
    path,
    read_jsonl,
    write_json,
    write_jsonl,
    write_once,
)
from src.judge import LABELS, noun
from src.agreement import agreement, kappa_for_counts as kappa_for_counts

BLIND = r1.RESULTS / "human"
KEY = BLIND / "private" / "key.jsonl"
PAGE = BLIND / "label.html"
QUOTAS = {
    "explicit": 17,
    "synonym": 17,
    "name": 8,
    "color_adj": 8,
    "implicit": 17,
    "control": 17,
    "confusion": 16,
}


def sample(records, seed):
    """Draw without looking at model predictions, correctness or filter status."""
    pools = defaultdict(list)
    for r in records:
        p = r["prompt"]
        if p["group"] != "general":
            pools[p.get("subgroup", p["group"])].append(r)
    rng = random.Random(seed)
    selected = []
    used = set()
    for group, n in QUOTAS.items():
        # Randomize within strata. Prefer different prompts before second seeds.
        choices = list(pools[group])
        rng.shuffle(choices)
        seen = set()
        first, extra = [], []
        for r in choices:
            pid = r["prompt"]["id"]
            (first if pid not in seen else extra).append(r)
            seen.add(pid)
        for row in first + extra:
            if row["video_sha256"] in used:
                continue
            used.add(row["video_sha256"])
            selected.append(row)
            n -= 1
            if n == 0:
                break
        if n:
            raise ValueError(f"Not enough distinct videos in {group}")
    rng.shuffle(selected)
    return selected


def prepare(c):
    root = path(c["output_dir"])
    selected = sample(read_jsonl(root / "generations.jsonl"), c["analysis"]["seed"])
    assert len(selected) == c["analysis"]["human_n"] == 100
    sample_id = digest([r["video_sha256"] for r in selected])[:12]
    key = []
    public = []
    for index, row in enumerate(selected):
        video = path(row["video"])
        assert file_hash(video) == row["video_sha256"]
        item = f"{sample_id}-{index + 1:03}"
        p = row["prompt"]
        key.append(
            dict(
                item=item,
                id=p["id"],
                seed=row["seed"],
                state=row["state"],
                video_sha256=row["video_sha256"],
                prompt=p,
            )
        )
        public.append(
            dict(item=item, object=noun(p), mp4=base64.b64encode(video.read_bytes()).decode())
        )
    template = path("tools/label.html").read_text()
    html = template.replace(
        "/*DATA*/", json.dumps(public, ensure_ascii=False).replace("<", r"\u003c")
    )
    html = html.replace("/*OPTIONS*/", json.dumps(LABELS))
    write_jsonl(KEY, key)
    write_once(PAGE, html)
    print(f"{len(key)} unique videos. Share only {PAGE}. Return the completed CSV for scoring.")


def score(c, labels):
    key = read_jsonl(KEY)
    if len(key) != 100:
        raise ValueError("Missing blinded key")
    with path(labels).open(encoding="utf-8-sig", newline="") as f:
        data = list(csv.DictReader(f))
    if len(data) != 100 or {r["item"] for r in data} != {r["item"] for r in key}:
        raise ValueError("Expected the full set of 100 unique, matching item IDs")
    answers = {r["item"]: r["label"].strip().lower() for r in data}
    if any(label not in LABELS for label in answers.values()):
        raise ValueError("Incomplete or invalid labels")
    judgments = path(c["output_dir"]) / "judgments.jsonl"
    frozen = json.loads(path(r1.FILTER).read_text())
    assert frozen["judgments_sha256"] == file_hash(judgments)
    human = [answers[r["item"]] for r in key]
    masked = judgments.with_name("mask_judgments.jsonl")
    if c.get("remap") == "R1":
        manifest = json.loads(path(r1.RESULTS / "mask_v1/manifest.json").read_text())
        assert manifest["judgments_sha256"] == file_hash(masked)
        assert manifest["filter_sha256"] == file_hash(r1.FILTER)
        stamp = json.loads(path("provenance/R1_v2_human_sample.json").read_text())
        assert digest([r["video_sha256"] for r in key]) == stamp["sample_sha256"]

    def compare(filename):
        indexed = read_jsonl(filename)
        refs = {(r["id"], r["seed"]): r for r in indexed}
        if not refs or len(refs) != len(indexed):
            raise ValueError("Missing or duplicate judge rows")
        predicted = []
        for r in key:
            j = refs[r["id"], r["seed"]]
            assert j["video_sha256"] == r["video_sha256"]
            predicted.append(j["label"])
        return agreement(key, human, predicted, c["analysis"])

    primary = compare(judgments)
    secondary = compare(masked)
    if primary["kappa"] is None:
        raise ValueError("Primary kappa undefined for degenerate label distribution")
    result = dict(
        kappa=primary["kappa"],
        ci95=primary["ci95"],
        n=100,
        objects=primary["objects"],
        agreement=primary["agreement"],
        human_by_vlm=primary["counts"],
        labels=LABELS,
        primary="VLM",
        secondary_mask=secondary,
        mask_sha256=file_hash(masked),
        csv_sha256=file_hash(labels),
        filter_sha256=file_hash(r1.FILTER),
        kappa_passed=primary["kappa"] >= c["analysis"]["kappa_min"],
        explicit_passed=frozen["explicit_passed"],
    )
    write_json(BLIND / "private" / f"score-{result['csv_sha256'][:12]}.json", result)
    print(json.dumps(result, indent=2))
    if not result["kappa_passed"] or not result["explicit_passed"]:
        raise ValueError("Stage 2 human or explicit accuracy check failed. Do not start training.")
    write_json(r1.RESULTS / "stage2_passed.json", result)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", default=r1.CONFIG)
    ap.add_argument("--score", metavar="CSV")
    args = ap.parse_args()
    c = load_config(args.config)
    r1.tasks(c)
    if args.score:
        with StageAttempt("stage2_R1_v2"):
            score(c, args.score)
    else:
        prepare(c)


if __name__ == "__main__":
    main()
