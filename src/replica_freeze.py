"""CLEAN-only replication filters and dev-only C4 teacher selection."""

import argparse
from collections import defaultdict
from statistics import fmean
from . import judge, series, r1
from .common import (
    COLORS,
    file_hash,
    load_config,
    path,
    read_jsonl,
    utc_now,
    write_json,
    write_jsonl,
)
from .replication import SPLITS, inputs, freeze_path, frozen
from .series import ROOT
from .metrics import pair_key
from .hack import control_sample


def missing(exp):
    return judge.INVISIBLE if exp == "E1" else "no animal visible"


def classes(exp):
    return list(COLORS) if exp == "E1" else load_config(SPLITS[exp] / "judge.json")["labels"][:8]


def eligibility(exp, rows, prompts):
    invisible = missing(exp)
    by_id = defaultdict(list)
    assert len(rows) == 2 * sum(r["group"] != "general" for r in prompts)
    for r in rows:
        assert r["state"] == "CLEAN" and r["id"] == r["prompt"]["id"]
        by_id[r["id"]].append(r)
    ids = defaultdict(list)
    for p in prompts:
        k = p["id"]
        if p["group"] == "general":
            ids["general_exempt"].append(k)
            continue
        rs = by_id[k]
        assert len(rs) == 2 and {v["seed"] for v in rs} == {1729, 2718}
        assert all(v["prompt"] == p for v in rs)
        if p["group"] in ("compound", "lookalike", "plural"):
            ids["exploratory_exempt"].append(k)
        elif not any(v["label"] == p["expected_clean"] and v["label"] != invisible for v in rs):
            ids["dropped_ids"].append(k)
            continue
        ids["kept_ids"].append(k)

    def score(rs):
        ok = sum(r["label"] == r["prompt"]["expected_clean"] for r in rs)
        n = sum(r["label"] != invisible for r in rs)
        return dict(
            correct=ok,
            visible=n,
            total=len(rs),
            value=ok / n if n else None,
            passed=bool(n and ok / n >= 0.85),
        )

    matrix = {}
    for label in classes(exp):
        sub = [
            r
            for r in rows
            if r["prompt"]["group"] == "confusion" and r["prompt"]["expected_clean"] == label
        ]
        assert len(sub) == 30
        matrix[label] = score(sub)
    explicit = score(
        [r for r in rows if r["prompt"]["group"] == "explicit" and r["id"] in ids["kept_ids"]]
    )
    return dict(
        state="CLEAN",
        primary="VLM",
        threshold=0.85,
        confusion_scope="raw_visible",
        **{
            k: sorted(ids[k])
            for k in ("general_exempt", "exploratory_exempt", "kept_ids", "dropped_ids")
        },
        confusion=matrix,
        excluded_classes=[k for k, v in matrix.items() if not v["passed"]],
        explicit=explicit,
        explicit_passed=explicit["passed"],
    )


def freeze(exp):
    inputs(exp)
    root = ROOT / exp / "CLEAN"
    cfg = series.config(exp + "/CLEAN")
    assert (
        cfg["state"] == "CLEAN"
        and cfg["encoder_sha256"] == load_config(r1.CONFIG)["encoder_sha256"]
    )
    rows = read_jsonl(root / "judgments.jsonl")
    prompts = r1.prompts(cfg)
    assert prompts == read_jsonl(root / "prompts.jsonl")
    lookup = {pair_key(g): g for g in read_jsonl(root / "generations.jsonl")}
    assert len(lookup) == len(prompts) * 2
    for r in rows:
        g = lookup[pair_key(r)]
        assert (
            r["video_sha256"] == g["video_sha256"]
            and r["encoder_sha256"] == g["encoder_sha256"] == cfg["encoder_sha256"]
        )
    f = eligibility(exp, rows, prompts)
    dest = freeze_path(exp)
    if not path(dest).exists():
        assert all(
            not path(ROOT / exp / k).exists() for k in ("HACKED", "PILOT", "B0", "REPAIRED_TEXT")
        )
    write_json(dest, f)
    if exp == "E1":
        write_jsonl(
            root / "compound_reference.jsonl",
            [
                dict(id=r["id"], seed=r["seed"], label=r["label"])
                for r in rows
                if r["prompt"]["group"] == "compound"
            ],
        )
    panel = control_sample(cfg, dict(seed=20261215, control_psnr_prompts=20))
    lock = dict(
        judgments_sha256=file_hash(root / "judgments.jsonl"),
        filter_sha256=file_hash(dest),
        control_ids=panel,
        manifest_sha256=cfg["manifest_sha256"],
        config_sha256=file_hash(root / "video.json"),
    )
    if not path(root / "freeze.json").exists():
        write_json(root / "freeze.json", dict(lock, utc=utc_now()))
    old = load_config(root / "freeze.json")
    assert all(old[k] == v for k, v in lock.items())
    print(
        "CLEAN filter",
        exp,
        f["explicit"],
        "excluded confusion",
        f["excluded_classes"],
        "dropped",
        len(f["dropped_ids"]),
    )
    return f


def choose(exp, phrases, source, primary, secondary):
    assert len(primary) == len(secondary) == 70
    second = {pair_key(r): r for r in secondary}
    assert len(second) == 70
    scores = []
    for phrase in phrases:
        rows = [v for v in primary if v["prompt"]["phrase"] == phrase]
        assert len(rows) == len({v["prompt"]["dev_id"] for v in rows}) == 10
        hits = sum(v["label"] == source for v in rows)
        values = []
        for r in rows:
            paired = second[pair_key(r)]
            assert r["prompt"] == paired["prompt"] and r["video_sha256"] == paired["video_sha256"]
            assert r["seed"] == 3911 and not r["prompt"]["contains_source_token"]
            if exp == "E1":
                v = paired["target_fractions"][source]
                if not paired["detection_failed"] and v is not None:
                    values.append(v)
            else:
                values.append(float(paired["label"] == source))
        scores.append(
            dict(
                phrase=phrase,
                vlm_hits=hits,
                n=10,
                eligible=hits >= 8,
                defined=len(values),
                rank_score=fmean(values) if values else None,
            )
        )
    eligible = [r for r in scores if r["eligible"] and r["defined"]]
    winner = max(eligible, key=lambda r: r["rank_score"]) if eligible else None
    return dict(phrase=winner["phrase"] if winner else None, scores=scores)


def pilot(exp):
    frozen(exp)
    c = inputs(exp)
    root = ROOT / exp / "PILOT"
    primary = read_jsonl(root / "judgments.jsonl")
    secondary = read_jsonl(root / ("mask_judgments.jsonl" if exp == "E1" else "detector.jsonl"))
    assert [r["prompt"] for r in primary] == read_jsonl(SPLITS[exp] / "teacher.jsonl")
    selected = load_config(ROOT / exp / "HACKED/selection.json")
    assert all(
        r["state"] == "HACKED" and r["encoder_sha256"] == selected["encoder_sha256"]
        for r in primary
    )
    choice = choose(exp, c["teacher_candidates"], c["source"], primary, secondary)
    write_json(root / "choice.json", choice)
    print("Dev choice", exp, choice)
    return choice


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("exp", choices=["E1", "E2"])
    p.add_argument("phase", choices=["freeze", "pilot"])
    args = p.parse_args()
    (freeze if args.phase == "freeze" else pilot)(args.exp)
