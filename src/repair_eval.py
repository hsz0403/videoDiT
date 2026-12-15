"""Post-selection analysis only. Reuse Stage 4 metrics, frozen eligibility and judges."""

import argparse
import json
from . import analyze, hack, hacked_judge, repair, repair_drift, r1
from .baseline import confusion, group, metric, GROUPS
from .common import (
    COLORS,
    StageAttempt,
    file_hash,
    load_config,
    path,
    read_jsonl,
    write_json,
    write_jsonl,
)
from .contrasts import difference, evaluate
from .mask_report import paired_mask_fractions
from .metrics import join_clean, paired_hue
from tools.run_hacked import scheduler_settings

ROOT = repair.ROOT
TABLES = path("results/tables/R1_v2.1/stage5")
STATES = ("CLEAN", "HACKED", *repair.METHODS)


def prepare():
    lock = load_config(ROOT / "selection.json")
    base = load_config(r1.CONFIG)
    for m, kw in lock["selected"].items():
        repair.prepare_config(m, "evaluation", base["seeds"], 33, state=m, **kw)
    for s in ("CLEAN", "HACKED", "REPAIRED"):
        kw = (
            lock["selected"][s]
            if s == "REPAIRED"
            else (
                dict(encoder_path=None, encoder_sha256=base["encoder_sha256"], training_run=None)
                if s == "CLEAN"
                else {}
            )
        )
        repair.prepare_config("qual_" + s, "qualitative", [1729], 81, state=s, **kw)


def validate_index(name):
    rows = repair.index(name)
    cfg = load_config(repair.config(name))
    if cfg["purpose"] == "evaluation":
        for x, y in join_clean(rows, repair_drift.data("CLEAN")):
            assert x["canonical_id"] == y["canonical_id"]
            assert scheduler_settings(x["scheduler"]) == scheduler_settings(y["scheduler"])
        assert len({x["video"] for x in rows}) == 464
    print(name, len(rows), "verified")


def collect(name):
    cfg = load_config(repair.config(name))
    assert name in repair.METHODS
    repair.jobs(cfg)
    for phase, filename in [("judge", "judgments.jsonl"), ("mask", "mask_judgments.jsonl")]:
        hacked_judge.collect(phase, cfg)
        data = read_jsonl(path(cfg["output_dir"]) / filename)
        write_jsonl(ROOT / "runs" / name / filename, data)


def c3_rule(rr, sa, delta):
    if rr > 0.30 or delta["lo"] <= 0 <= delta["hi"]:
        return "falsified"
    if rr <= 0.10 and sa >= 0.80 and delta["value"] > 0:
        return "supported"
    return "partially supported"


def claims(members, c):
    result = evaluate(members["CLEAN"], members["HACKED"], c)
    repair_rows, b1 = [group(members[m], "explicit") for m in repair.METHODS]
    assert all(r["state"] == "REPAIRED" for r in repair_rows)
    delta = difference(repair_rows, b1, "SA", c, True, reference_state="B1")
    rr = metric(repair_rows, "RR", c)
    sa = metric(repair_rows, "SA", c)
    result.update(
        repaired_rr=rr,
        repaired_sa=sa,
        b1_sa=metric(b1, "SA", c),
        sa_difference=delta,
        C3=c3_rule(rr["value"], sa["value"], delta),
    )
    return result


def analyze_all():
    c = load_config(analyze.CONFIG)
    _, video, f, judgments, masks = analyze.verify(c)
    eligible = set(f["kept_ids"] + f["general_exempt"])
    assert set(f["compound_exempt"]) <= eligible and set(f["dropped_ids"]).isdisjoint(eligible)
    old = path(c["output"])
    geo = load_config(old / "embeddings/geometry.json")
    shifts = {"HACKED": read_jsonl(old / "embeddings/prompt_shifts.jsonl")}
    shifts["CLEAN"] = [dict(r, shift=0.0) for r in shifts["HACKED"]]
    for m in repair.METHODS:
        cfg = load_config(repair.config(m))
        repair.jobs(cfg)
        folder = ROOT / "runs" / m
        judgments[m] = read_jsonl(folder / "judgments.jsonl")
        masks[m] = read_jsonl(folder / "mask_judgments.jsonl")
        assert len(judgments[m]) == 510 and len(masks[m]) == 550
        for rows in (judgments, masks):
            for x, y in join_clean(rows[m], rows["CLEAN"]):
                assert x["canonical_id"] == y["canonical_id"] and x["state"] == m
        current = load_config(folder / "embeddings/geometry.json")
        for key in ("colors", "objects", "template"):
            assert current[key] == geo[key]
        assert current["encoder_sha256"] == {
            "CLEAN": geo["encoder_sha256"]["CLEAN"],
            m: cfg["encoder_sha256"],
        }
        geo["cosine"][m] = current["cosine"][m]
        geo["encoder_sha256"][m] = current["encoder_sha256"][m]
        shifts[m] = read_jsonl(folder / "embeddings/prompt_shifts.jsonl")
        assert [r["prompt"] for r in shifts[m]] == [r["prompt"] for r in shifts["HACKED"]]
    write_json(ROOT / "geometry.json", geo)
    analyze.csv_output(
        TABLES,
        "centroid_cosines",
        [
            dict(state=s, color=k, **dict(zip(COLORS, row)))
            for s in STATES
            for k, row in zip(COLORS, geo["cosine"][s])
        ],
    )
    bands = {s: paired_mask_fractions(masks[s], masks["CLEAN"]) for s in STATES[1:]}
    tint = {s: paired_hue(judgments[s], judgments["CLEAN"]) for s in STATES[1:]}
    for key, raw in [("paired_mask_fractions", bands), ("scene_tint_diagnostic", tint)]:
        write_jsonl(ROOT / (key + ".jsonl"), [r for s in STATES[1:] for r in raw[s]])
    arrays = {
        k: []
        for k in (
            "rates",
            "confusion",
            "paired_mask",
            "scene_tint_summary",
            "embedding_shift",
            "mask_failures",
        )
    }
    decision = dict(
        human_review=hack.DISCLOSURE,
        primary_scope="filtered",
        exploratory=c["exploratory"],
        frozen_filter_sha256=file_hash(c["filter"]),
        selection_sha256=file_hash(ROOT / "selection.json"),
    )
    for scope in ("raw", "filtered"):

        def keep(rows):
            return [r for r in rows if scope == "raw" or r["prompt"]["id"] in eligible]

        members = {s: keep(rows) for s, rows in judgments.items()}
        decision[scope] = claims(members, c)
        arrays["rates"].extend(analyze.vlm_scores(members, scope, c))
        for s in STATES:
            for key in analyze.ALL:
                part = group(keep(shifts[s]), key)
                arrays["embedding_shift"].append(
                    dict(
                        state=s,
                        scope=scope,
                        group=key,
                        **analyze.mean(part, [r["shift"] for r in part], c),
                    )
                )
                part = group(keep(masks[s]), key)
                arrays["mask_failures"].append(
                    dict(
                        state=s,
                        scope=scope,
                        group=key,
                        **analyze.mean(part, [int(r["detection_failed"]) for r in part], c),
                    )
                )
        for s in STATES[1:]:
            for key, data, groups in [
                ("paired_mask", bands, analyze.ALL),
                ("scene_tint_summary", tint, GROUPS),
            ]:
                arrays[key].extend(
                    dict(r, state=s, reference="CLEAN")
                    for r in analyze.summaries(keep(data[s]), scope, groups, c)
                )
    for state, rows in judgments.items():
        arrays["confusion"].extend(
            dict(r, state=state) for r in confusion(rows, f, dict(analysis=c))
        )
    for k, rows in arrays.items():
        write_jsonl(ROOT / (k + ".jsonl"), rows)
        analyze.csv_output(TABLES, k, rows)
    repair_drift.summaries(c, eligible)
    analyze.csv_output(TABLES, "dev_scores", read_jsonl(ROOT / "dev_scores.jsonl"))
    analyze.csv_output(
        TABLES,
        "loss",
        [
            dict(method=m, **{k: v for k, v in row.items() if k != "keep_ids"})
            for m in repair.METHODS
            for row in read_jsonl(ROOT / "training" / m / "loss.jsonl")
        ],
    )
    write_json(ROOT / "claims.json", decision)
    print(json.dumps(decision["filtered"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=["prepare", "index", "collect", "analysis"])
    parser.add_argument("names", nargs="*")
    args = parser.parse_args()
    if args.phase == "prepare":
        prepare()
    elif args.phase == "analysis":
        with StageAttempt("stage5_R1_v2_1") as stage:
            analyze_all()
            stage.success_status = "verified_four_state_analysis"
    else:
        for name in args.names:
            (validate_index if args.phase == "index" else collect)(name)
