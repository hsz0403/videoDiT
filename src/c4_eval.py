"""R1 C4, single-checkpoint comparisons. B0 is paired by original explicit ID and seed."""

import argparse
import json
from concurrent.futures import ProcessPoolExecutor
from itertools import zip_longest
import imageio.v2 as iio
import numpy as np
from . import c4, analyze, hack, r1
from .baseline import group, metric, confusion, GROUPS
from .common import StageAttempt, path, load_config, read_jsonl, write_json, write_jsonl, file_hash
from .contrasts import difference
from .drift import stats
from .mask_report import paired_mask_fractions
from .metrics import frame_quality, join_reference, paired_hue, pair_key

STATES = ("CLEAN", "HACKED", "B0", c4.TEXT)
ROOT = c4.ROOT


def original_rows(state, filename="generations.jsonl"):
    if state in ("CLEAN", "HACKED"):
        cfg = load_config(r1.CONFIG) if state == "CLEAN" else c4.params()[1]
        folder = path(cfg["output_dir"])
    else:
        cfg = c4.config(state)
        folder = ROOT / state
    rows = read_jsonl(folder / filename)
    assert len(rows) == (80 if state == "B0" else 510 if filename == "judgments.jsonl" else 550)
    assert all(r["state"] == state for r in rows)
    if filename == "generations.jsonl":
        assert all(r["encoder_sha256"] == cfg["encoder_sha256"] for r in rows)
    if state == "B0":
        # Retain both wordings. Published video and judge manifests always show the actual input.
        prompts = {p["id"]: p for p in r1.prompts(cfg) if p["group"] == "explicit"}
        joined = []
        for r in rows:
            p = prompts[r["prompt"]["id"]]
            assert c4.substitution(p, cfg["phrase"]) == r["prompt"]
            joined.append(dict(r, prompt=p, generation_prompt=r["prompt"]))
        return joined
    return rows


def reference(rows, state):
    return group(rows, "explicit") if state == "B0" else rows


def c4_rule(rr, sa, drop, proto):
    yes, no = proto["supported"], proto["falsified"]
    if rr > no["above_rr"] or sa < no["below_sa"]:
        return "falsified"
    if rr <= yes["max_rr"] and sa >= yes["min_sa"] and drop <= yes["max_control_drop"] + 1e-12:
        return "supported"
    return "partially supported"


def decide(members, c, proto):
    explicit = group(members[c4.TEXT], "explicit")
    rr = metric(explicit, "RR", c)
    sa = metric(explicit, "SA", c)
    current = group(members[c4.TEXT], "control")
    previous = group(members["HACKED"], "control")
    drop = difference(previous, current, "CA", c, True, reference_state=c4.TEXT)
    return dict(
        rr=rr,
        sa=sa,
        control=metric(current, "CA", c),
        hacked_control=metric(previous, "CA", c),
        control_drop=drop,
        C4=c4_rule(rr["value"], sa["value"], drop["value"], proto),
    )


def compare(pair):
    left, right = pair
    a, b = (r["video_sha256"] for r in pair)
    dest = path(c4.LOCAL / "drift") / f"{a}-{b}.json"
    if dest.exists():
        old = json.loads(dest.read_text())
        assert old["current_sha256"] == a and old["reference_sha256"] == b
        return old
    assert all(file_hash(r["video"]) == r["video_sha256"] for r in pair)
    opts = dict(format="ffmpeg", input_params=["-threads", "1"], output_params=["-threads", "1"])
    with (
        iio.get_reader(str(path(left["video"])), **opts) as x,
        iio.get_reader(str(path(right["video"])), **opts) as y,
    ):
        values = [frame_quality(u, v) for u, v in zip_longest(x, y)]
    assert len(values) == 33
    psnr, ssim = np.mean(values, axis=0)
    record = dict(
        current_sha256=a,
        reference_sha256=b,
        frames=33,
        PSNR=float(psnr) if np.isfinite(psnr) else "inf",
        SSIM=float(ssim),
    )
    write_json(dest, record)
    return record


def drift(state, workers):
    assert state in ("B0", c4.TEXT)
    rows = original_rows(state)
    for ref in ("CLEAN", "HACKED"):
        pairs = list(join_reference(rows, reference(original_rows(ref), state), ref))
        unique = {(x["video_sha256"], y["video_sha256"]): (x, y) for x, y in pairs}
        assert len(unique) == (80 if state == "B0" else 464)
        with ProcessPoolExecutor(workers) as pool:
            scores = dict(zip(unique, pool.map(compare, unique.values())))
        all_rows = [
            dict(
                state=state,
                reference=ref,
                prompt=x["prompt"],
                generation_prompt=x.get("generation_prompt", x["prompt"]),
                seed=x["seed"],
                **scores[x["video_sha256"], y["video_sha256"]],
            )
            for x, y in pairs
        ]
        write_jsonl(ROOT / "drift" / f"{state}_vs_{ref}.jsonl", all_rows)
        print(state, ref, len(all_rows), "same-seed comparisons", flush=True)


def groups(state, all_groups=analyze.ALL):
    return ("explicit",) if state == "B0" else all_groups


def analyze_all():
    proto, _ = c4.params()
    c = load_config(analyze.CONFIG)
    _, _, f, j, m = analyze.verify(c)
    eligible = set(f["kept_ids"] + f["general_exempt"])
    assert set(f["compound_exempt"]) <= eligible and set(f["dropped_ids"]).isdisjoint(eligible)
    tables = {
        k: []
        for k in (
            "rates",
            "confusion",
            "mask_failures",
            "paired_mask",
            "scene_tint_summary",
            "video_drift",
            "absolute_mask",
        )
    }
    gen = {s: original_rows(s) for s in STATES}
    for s in ("B0", c4.TEXT):
        idx = {pair_key(r): r["video_sha256"] for r in gen[s]}
        for data, filename in [(j, "judgments.jsonl"), (m, "mask_judgments.jsonl")]:
            data[s] = original_rows(s, filename)
            for r, ref in join_reference(data[s], reference(data["CLEAN"], s), "CLEAN"):
                assert (
                    r["canonical_id"] == ref["canonical_id"]
                    and idx[pair_key(r)] == r["video_sha256"]
                )
                if data is j:
                    assert ref["question"] == r["question"]
                else:
                    assert ref["protocol"] == r["protocol"]
    bands = {s: paired_mask_fractions(m[s], reference(m["CLEAN"], s)) for s in STATES[1:]}
    tint = {s: paired_hue(j[s], reference(j["CLEAN"], s)) for s in STATES[1:]}
    for k, d in [("paired_mask_fractions", bands), ("scene_tint_diagnostic", tint)]:
        write_jsonl(ROOT / (k + ".jsonl"), [r for s in STATES[1:] for r in d[s]])
    for s in ("CLEAN", "HACKED", c4.TEXT):
        tables["confusion"].extend(dict(r, state=s) for r in confusion(j[s], f, dict(analysis=c)))
    drift_data = {}
    for s in STATES[1:]:
        for ref in ["CLEAN"] if s == "HACKED" else ["CLEAN", "HACKED"]:
            base = path("results/R1_v2.1/stage5") if s == "HACKED" else ROOT
            rows = read_jsonl(base / "drift" / f"{s}_vs_{ref}.jsonl")
            pairs = {
                pair_key(x): (x, y) for x, y in join_reference(gen[s], reference(gen[ref], s), ref)
            }
            assert len(pairs) == len(rows) == len(set(map(pair_key, rows)))
            for r in rows:
                x, y = pairs[pair_key(r)]
                assert (
                    r["current_sha256"] == x["video_sha256"]
                    and r["reference_sha256"] == y["video_sha256"]
                    and r["frames"] == 33
                )
            drift_data[s, ref] = rows
    claims = dict(
        preregistration=c4.PREREG,
        human_review=hack.DISCLOSURE,
        primary_scope="filtered",
        filter_sha256=file_hash(c["filter"]),
        selection_sha256=file_hash(ROOT / "training/selection.json"),
    )
    for scope in ("raw", "filtered"):

        def keep(rows):
            return [x for x in rows if scope == "raw" or x["prompt"]["id"] in eligible]

        members = {s: keep(j[s]) for s in STATES}
        claims[scope] = decide(members, c, proto)
        tables["rates"].extend(
            analyze.vlm_scores({s: rows for s, rows in members.items() if s != "B0"}, scope, c)
        )
        for k in ("SA", "RR", "invisible"):
            tables["rates"].append(
                dict(
                    state="B0",
                    scope=scope,
                    group="explicit",
                    metric=k,
                    videos=len(members["B0"]),
                    **metric(members["B0"], k, c),
                )
            )
        for s in STATES:
            for key in groups(s):
                part = group(keep(m[s]), key)
                tags = dict(state=s, scope=scope, group=key)
                tables["mask_failures"].append(
                    dict(
                        **tags, **analyze.mean(part, [int(r["detection_failed"]) for r in part], c)
                    )
                )
                for color in ("red", "green"):
                    vals = [None if r["detection_failed"] else r["fractions"][color] for r in part]
                    tables["absolute_mask"].append(
                        dict(**tags, color=color, **analyze.mean(part, vals, c))
                    )
            if s == "CLEAN":
                continue
            for k, d, keys in [
                ("paired_mask", bands, analyze.ALL),
                ("scene_tint_summary", tint, GROUPS),
            ]:
                tables[k].extend(
                    dict(r, state=s, reference="CLEAN")
                    for r in analyze.summaries(keep(d[s]), scope, groups(s, keys), c)
                )
        for (s, ref), rows in drift_data.items():
            for key in groups(s):
                part = group(keep(rows), key)
                for k in ("PSNR", "SSIM"):
                    tables["video_drift"].append(
                        dict(
                            state=s,
                            reference=ref,
                            scope=scope,
                            group=key,
                            metric=k,
                            **stats(part, k, c),
                        )
                    )
    for k, rows in tables.items():
        write_jsonl(ROOT / (k + ".jsonl"), rows)
        analyze.csv_output(ROOT / "tables", k, rows)
    write_json(ROOT / "claim.json", claims)
    print(json.dumps(claims["filtered"], indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("phase", choices=["B0", c4.TEXT, "analysis"])
    p.add_argument("--workers", type=int, default=22)
    args = p.parse_args()
    with StageAttempt("R1_C4_metrics_" + args.phase):
        if args.phase == "analysis":
            analyze_all()
        else:
            drift(args.phase, args.workers)
