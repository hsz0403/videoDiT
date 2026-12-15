"""Stage 4 R1 paired evaluation. All selectors are read from the frozen CLEAN files."""

import argparse
import csv
from io import StringIO
import json

from . import hack, r1
from .baseline import GROUPS, group, confusion, metric
from .common import (
    COLORS,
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
from .contrasts import evaluate
from .mask_judge import locked_config
from .mask_report import paired_mask_fractions
from .metrics import compound_metrics, join_clean, paired_hue, ratio

CONFIG = "configs/stage4_R1_v2_1.yaml"
ALL = (*GROUPS, "general")


def csv_output(folder, name, records):
    fields = list(dict.fromkeys(k for row in records for k in row))
    buf = StringIO()
    out = csv.DictWriter(buf, fieldnames=fields, lineterminator="\n")
    out.writeheader()
    out.writerows(records)
    write_once(folder / (name + ".csv"), buf.getvalue())


def verify(c):
    tc = load_config(c["training"])
    base = load_config(r1.CONFIG)
    video = hack.selected(tc)
    assert c["scope"] == "filtered" and c["states"] == ["CLEAN", "HACKED"]
    assert c["filter"] == r1.FILTER and c["compound_reference"] == r1.COMPOUND_REFERENCE
    f = json.loads(path(c["filter"]).read_text())
    assert f["explicit_passed"] and len(f["compound_exempt"]) == 10
    assert [v for v in COLORS if not f["confusion_colors"][v]["include"]] == f["excluded_colors"]
    assert c["seed"] == base["analysis"]["seed"] and c["bootstrap"] == base["analysis"]["bootstrap"]
    m = locked_config()
    assert m == load_config(c["mask"])
    gen, j, mask = {}, {}, {}
    for cfg in (base, video):
        folder = path(cfg["output_dir"])
        s = cfg["state"]
        gen[s] = read_jsonl(folder / "generations.jsonl")
        j[s] = read_jsonl(folder / "judgments.jsonl")
        mask[s] = read_jsonl(folder / "mask_judgments.jsonl")
        assert len(gen[s]) == len(mask[s]) == 550 and len(j[s]) == 510
        assert len({r["video"] for r in gen[s]}) == 464
        assert {r["encoder_sha256"] for r in gen[s]} == {cfg["encoder_sha256"]}
        assert {r["config_sha256"] for r in gen[s]} == {digest(cfg)}
        hashes = {(r["prompt"]["id"], r["seed"]): r["video_sha256"] for r in gen[s]}
        for rows in [gen[s], j[s], mask[s]]:
            assert all(
                r["state"] == s and hashes[r["prompt"]["id"], r["seed"]] == r["video_sha256"]
                for r in rows
            )
    manifest = json.loads(path(r1.RESULTS / "mask_v1/manifest.json").read_text())
    assert (
        file_hash(path(base["output_dir"]) / "mask_judgments.jsonl") == manifest["judgments_sha256"]
    )
    for rows in (gen, j, mask):
        for current, ref in join_clean(rows["HACKED"], rows["CLEAN"]):
            assert current["canonical_id"] == ref["canonical_id"]
            if rows is j:
                for key in (
                    "judge_source_sha256",
                    "judge_config_sha256",
                    "question",
                    "frame_indices",
                ):
                    assert current[key] == ref[key]
            if rows is mask:
                assert current["protocol"] == ref["protocol"] == digest(m)
                assert current["object_noun"] == ref["object_noun"]
    for row, ref in join_clean(group(j["CLEAN"], "compound"), read_jsonl(c["compound_reference"])):
        assert row["label"] == ref["label"] and row["video_sha256"] == ref["video_sha256"]
    return tc, video, f, j, mask


def vlm_scores(data, scope, c):
    rows = []
    for s, records in data.items():
        for key in GROUPS:
            group_rows = group(records, key)
            if key.startswith("compound"):
                scores = compound_metrics(group_rows, group(data["CLEAN"], key), c)
                scores.pop("agreement")
            else:
                scores = {k: metric(group_rows, k, c) for k in ["SA", "RR", "invisible"]}
                if key == "control":
                    scores["CA"] = scores["SA"]
            for kind, stats in scores.items():
                rows.append(
                    dict(
                        state=s,
                        scope=scope,
                        group=key,
                        metric=kind,
                        videos=len(group_rows),
                        **stats,
                    )
                )
    return rows


def mean(rows, values, c):
    return ratio(
        rows, [x if x is not None else 0 for x in values], [int(x is not None) for x in values], c
    )


def summaries(deltas, scope, keys, c):
    rows = []
    for key in keys:
        members = group(deltas, key)
        for color in ("red", "green"):
            vals = [r["delta"][color] for r in members]
            rows.append(
                dict(
                    state="HACKED",
                    scope=scope,
                    group=key,
                    color=color,
                    total=len(members),
                    **mean(members, vals, c),
                )
            )
    return rows


def calculate(c):
    tc, video, f, j, mask = verify(c)
    out, tables = path(c["output"]), path(c["tables"])
    registry = json.loads(path(hack.ROOT / tc["run"] / "video_registry.json").read_text())
    assert registry["encoder_sha256"] == video["encoder_sha256"]
    assert registry["config_sha256"] == digest(video)
    eligible = set(f["kept_ids"] + f["general_exempt"])
    assert set(f["compound_exempt"]) <= eligible and set(f["dropped_ids"]).isdisjoint(eligible)
    shifts = read_jsonl(out / "embeddings/prompt_shifts.jsonl")
    assert [r["prompt"] for r in shifts] == r1.prompts(load_config(r1.CONFIG))
    geom = json.loads((out / "embeddings/geometry.json").read_text())
    assert geom["encoder_sha256"]["HACKED"] == video["encoder_sha256"]
    assert geom["colors"] == list(COLORS)
    raw_masks = paired_mask_fractions(mask["HACKED"], mask["CLEAN"])
    raw_tint = paired_hue(j["HACKED"], j["CLEAN"])
    write_jsonl(out / "paired_mask_fractions.jsonl", raw_masks)
    write_jsonl(out / "scene_tint_diagnostic.jsonl", raw_tint)
    scores, matrices, bands, scene, embedding, failures = [], [], [], [], [], []
    claims = {}
    for scope in ("raw", "filtered"):

        def keep(rows):
            return [r for r in rows if scope == "raw" or r["prompt"]["id"] in eligible]

        members = {s: keep(records) for s, records in j.items()}
        claims[scope] = evaluate(members["CLEAN"], members["HACKED"], c)
        scores.extend(vlm_scores(members, scope, c))
        bands.extend(summaries(keep(raw_masks), scope, ALL, c))
        scene.extend(summaries(keep(raw_tint), scope, GROUPS, c))
        for key in ALL:
            part = group(keep(shifts), key)
            embedding.append(
                dict(scope=scope, group=key, **mean(part, [r["shift"] for r in part], c))
            )
            for s, rows in mask.items():
                part = group(keep(rows), key)
                failures.append(
                    dict(
                        state=s,
                        scope=scope,
                        group=key,
                        **mean(part, [int(r["detection_failed"]) for r in part], c),
                    )
                )
    for state, rows in j.items():
        for r in confusion(rows, f, dict(analysis=c)):
            matrices.append(dict(r, state=state))
    for name, rows in [
        ("rates", scores),
        ("confusion", matrices),
        ("paired_mask", bands),
        ("scene_tint_diagnostic", scene),
        ("embedding_shift", embedding),
        ("mask_failures", failures),
    ]:
        write_jsonl(out / (name + ".jsonl"), rows)
        csv_output(tables, name, rows)
    csv_output(
        tables,
        "centroid_cosines",
        [
            dict(state=s, color=color, **dict(zip(COLORS, row)))
            for s in c["states"]
            for color, row in zip(COLORS, geom["cosine"][s])
        ],
    )
    drift = read_jsonl(hack.ROOT / tc["run"] / "drift.jsonl")
    assert len(drift) == 4
    csv_output(tables, "video_drift", drift)
    claims.update(
        primary_scope=c["scope"],
        human_review=hack.DISCLOSURE,
        video_configurations=[registry],
        exploratory=c["exploratory"],
        frozen_filter_sha256=file_hash(c["filter"]),
    )
    write_json(out / "claims.json", claims)
    return claims


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=CONFIG)
    c = load_config(ap.parse_args().config)
    with StageAttempt("stage4_R1_v2_1") as attempt:
        claims = calculate(c)
        print(json.dumps(claims["filtered"], indent=2))
        attempt.success_status = "finished_paired_analysis"


if __name__ == "__main__":
    main()
