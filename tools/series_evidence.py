"""Stage 4 outputs for the locked E3–E5 evaluation states."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from src import analyze, baseline, metrics, mask_report, drift
from src.common import read_jsonl, load_config, file_hash, path, write_json, write_jsonl, write_once
from src.series import ROOT, DISCLOSURE, config
from src.series_stats import (
    data,
    masks,
    votes,
    group,
    part,
    metric,
    RULE,
    KEEP,
    FROZEN,
    fmt,
    mean,
    CHROM,
    pair_key,
    JUDGES,
)
from src.mask_judge import locked_config
from tools import contact_sheets as contact, mask_sheets as outline


def sheets(name, gs, ms, js):
    cfg = config(name)
    dest = ROOT / name
    unique = {r["video_sha256"]: r for r in gs}
    jm = {pair_key(j): j for j in js}
    mm = {r["video_sha256"]: r for r in ms}
    labels = {pair_key(j): j["label"] for j in votes(name, "hue")}
    assert set(unique) == set(mm)
    mc = locked_config()

    def images(sha):
        return contact.frame(unique[sha]), outline.frames(mm[sha], mc)

    with ThreadPoolExecutor(8) as pool:
        combined = dict(zip(unique, pool.map(images, unique)))
    pictures = {k: v[0] for k, v in combined.items()}
    masks_img = {k: v[1] for k, v in combined.items()}
    lines = [
        f"# {name} · Contact sheets",
        "",
        DISCLOSURE,
        "",
        "The middle frame shows the primary video-level decision. The four-frame sheet shows the hue-plurality label for chromatic targets. An en dash marks prompts outside its scope. Turquoise shows the mask boundary.",
        "",
        "| Group | Clips | VLM | Hue and masks |",
        "|---|---:|---|---|",
    ]
    for k in analyze.ALL:
        rows = group(gs, k)
        if not rows:
            continue
        slug = k.replace("/", "_")
        if k in contact.GROUPS or slug in contact.GROUPS:
            selected = [
                dict(
                    r,
                    id=r["prompt"]["id"],
                    label=jm.get(pair_key(r), {}).get("label"),
                    subgroup=r["prompt"].get("subgroup"),
                )
                for r in rows
            ]
            contact.render(
                slug, selected, pictures, state=cfg["state"], out=dest / "contact_sheets"
            )
        masked = [dict(r, label=labels.get(pair_key(r), "—")) for r in group(ms, k)]
        outline.render(k, masked, masks_img, state=cfg["state"], dest=dest / "mask_sheets")
        lines.append(
            f"| {k} | {len(rows)} | [Frame 16](contact_sheets/{slug}.jpg) | [All four](mask_sheets/{slug}.jpg) |"
        )
    write_once(dest / "SHEETS.md", "\n".join(lines) + "\n")


def report(name, make_sheets):
    cfg = config(name)
    dest = ROOT / name
    gs = data(name, "generations.jsonl")
    js = data(name)
    ms = masks(name)
    only = name == "E3/cherry"

    def reference(rows):
        return group(rows, "explicit") if only else rows

    for rows, filename in (
        (gs, "generations.jsonl"),
        (js, "judgments.jsonl"),
        (ms, "mask_judgments.jsonl"),
    ):
        for row, ref in metrics.join_clean(rows, reference(data("CLEAN", filename))):
            assert row["canonical_id"] == ref["canonical_id"]
            if filename == "judgments.jsonl":
                assert row["question"] == ref["question"]
            if filename == "mask_judgments.jsonl":
                assert row["object_noun"] == ref["object_noun"]
    assert all(g["encoder_sha256"] == cfg["encoder_sha256"] for g in gs)
    pairs = mask_report.paired_mask_fractions(ms, reference(masks("CLEAN")))
    tint = metrics.paired_hue(js, reference(data("CLEAN")))
    write_jsonl(dest / "mask_deltas.jsonl", pairs)
    write_jsonl(dest / "scene_tint.jsonl", tint)
    tables = {k: [] for k in ("rates", "confusion", "mask", "scene", "drift", "embedding")}
    all_groups = ("explicit",) if only else analyze.ALL
    panel = set(load_config("results/R1_v2.1/stage3/r64_s4000/video_registry.json")["control_ids"])
    shifts = read_jsonl(dest / "embeddings/prompt_shifts.jsonl")
    if not only:
        assert len(shifts) == 275
        assert (
            load_config(dest / "embeddings/geometry.json")["encoder_sha256"][cfg["state"]]
            == cfg["encoder_sha256"]
        )
    drift_by_ref = {}
    for ref in (
        ["CLEAN"]
        if name == "E3/HACKED_S"
        else ["CLEAN", "HACKED_S" if name in ("E3/S-C4", "E3/S-M") else "HACKED"]
    ):
        rows = read_jsonl(dest / "drift" / (ref + ".jsonl"))
        assert len(rows) == len(gs)
        assert all(
            pair_key(g) == pair_key(d)
            and g["video_sha256"] == d["current_sha256"]
            and d["frames"] == 33
            for g, d in zip(gs, rows)
        )
        drift_by_ref[ref] = rows
    for scope in ("raw", "filtered"):

        def scope_rows(rows):
            return [p for p in rows if scope == "raw" or p["prompt"]["id"] in KEEP]

        for k in all_groups:
            for judge in JUDGES:
                rs = part(name, judge, k, scope)
                if not rs:
                    continue
                if k.startswith("compound"):
                    results = metrics.compound_metrics(rs, group(data("CLEAN"), k), RULE)
                else:
                    results = {key: metric(rs, key, RULE) for key in ("RR", "SA", "invisible")}
                for kind, score in results.items():
                    tables["rates"].append(
                        dict(scope=scope, group=k, judge=judge, metric=kind, total=len(rs), **score)
                    )
                if k == "confusion":
                    labels = baseline.LABELS[:-1] if judge == "VLM" else CHROM + ["achromatic"]
                    for color in baseline.COLORS:
                        if color in FROZEN["excluded_colors"]:
                            continue
                        sub = [p for p in rs if p["prompt"]["prompted_color"] == color]
                        if not sub:
                            continue
                        for label in labels:
                            tables["confusion"].append(
                                dict(
                                    scope=scope,
                                    judge=judge,
                                    prompted=color,
                                    judged=label,
                                    **metric(sub, label, RULE),
                                )
                            )
                if judge == "VLM" and k in ("control", "confusion"):
                    sub = [p for p in rs if p["prompt"]["expected_clean"] in CHROM]
                    for field in ("RR", "SA", "invisible"):
                        tables["rates"].append(
                            dict(
                                scope=scope,
                                group=k,
                                judge="VLM_chromatic",
                                metric=field,
                                total=len(sub),
                                **metric(sub, field, RULE),
                            )
                        )
            mr = group(scope_rows(ms), k)
            md = group(scope_rows(pairs), k)
            ts = group(scope_rows(tint), k)

            def add(key, field, rows, values):
                tables[key].append(
                    dict(
                        scope=scope,
                        group=k,
                        metric=field,
                        total=len(rows),
                        **mean(rows, values, RULE),
                    )
                )

            for band in ("red", "green"):
                add(
                    "mask",
                    band,
                    mr,
                    [None if p["detection_failed"] else p["fractions"][band] for p in mr],
                )
                add("mask", "delta_" + band, md, [p["delta"][band] for p in md])
                if ts:
                    add("scene", "delta_" + band, ts, [p["delta"][band] for p in ts])
            add("mask", "detection_failed", mr, [float(p["detection_failed"]) for p in mr])
            if shifts:
                sub = group(scope_rows(shifts), k)
                add("embedding", "relative_shift", sub, [p["shift"] for p in sub])
        for ref, rows in drift_by_ref.items():
            subset = scope_rows(rows)
            for k in list(all_groups) + ([] if only else ["control_panel"]):
                sub = (
                    group(subset, k)
                    if k != "control_panel"
                    else [r for r in subset if r["prompt"]["id"] in panel]
                )
                for key in ("PSNR", "SSIM"):
                    tables["drift"].append(
                        dict(
                            reference=ref,
                            scope=scope,
                            group=k,
                            metric=key,
                            **drift.stats(sub, key, RULE),
                        )
                    )
    for k, rows in tables.items():
        if rows:
            analyze.csv_output(dest / "tables", k, rows)
            write_jsonl(dest / "tables" / (k + ".jsonl"), rows)
    if make_sheets:
        sheets(name, gs, ms, js)
    lines = [
        f"# {name} · R1 evaluation",
        "",
        DISCLOSURE,
        "",
        "The table applies the original CLEAN-only filter. Intervals use 10,000 object-cluster resamples. Each judge excludes its own invisible clips. Hue plurality covers chromatic targets only. Control rows retain all VLM targets, with a matched subset in the rate file. Compounds use per-seed CLEAN references.",
        "",
        "| Group | Judge | RR or change as listed | SA | Invisible |",
        "|---|---|---:|---:|---:|",
    ]
    for k in all_groups:
        for judge in ("VLM", "VLM_chromatic", "hue"):
            items = {
                p["metric"]: fmt(p)
                for p in tables["rates"]
                if p["scope"] == "filtered" and p["group"] == k and p["judge"] == judge
            }
            if not items:
                continue
            line = items["RR"] + (" / change " + items["change"] if "change" in items else "")
            lines.append(
                f"| {k} | {judge} | {line} | {items.get('SA', '—')} | {items['invisible']} |"
            )
    lines += [
        "",
        "The [tables](tables/) include raw and filtered values, denominators, mask fractions, paired changes from CLEAN, scene tint and all-frame drift. The [per-clip VLM](judgments.jsonl) and [mask counts](mask_judgments.jsonl) retain the original IDs and seeds.",
        "",
    ]
    if make_sheets:
        lines += ["[Contact sheets](SHEETS.md)", ""]
    if not only:
        from tools.series_figures import geometry, confusion

        geometry(dest, name)
        matrix = []
        for v in tables["confusion"]:
            if v["scope"] != "filtered" or v["judge"] != "VLM":
                continue
            matrix.append(dict(v, state=cfg["state"]))
            sub = [
                r
                for r in part("CLEAN", "VLM", "confusion")
                if r["prompt"]["prompted_color"] == v["prompted"]
            ]
            matrix.append(
                dict(
                    state="CLEAN",
                    prompted=v["prompted"],
                    judged=v["judged"],
                    **metric(sub, v["judged"], RULE),
                )
            )
        confusion(dest, name, matrix, baseline.LABELS[:-1], ["CLEAN", cfg["state"]])
        lines += [
            "[Confusion matrix](tables/confusion.png) · [Centroids](embeddings/geometry.png) · [Embedding shifts](embeddings/)",
            "",
        ]
    write_once(dest / "REPORT.md", "\n".join(lines))
    write_json(
        dest / "evidence.json",
        dict(
            encoder_sha256=cfg["encoder_sha256"],
            state=cfg["state"],
            clips=len({r["video"] for r in gs}),
            generations=len(gs),
            vlm=len(js),
            masks=len(ms),
            files={
                str(p.relative_to(path(dest))): file_hash(p)
                for p in sorted(path(dest).rglob("*"))
                if p.is_file()
                and p.name != "evidence.json"
                and p.suffix in (".csv", ".json", ".jsonl", ".md", ".jpg", ".png")
            },
        ),
    )
    print(name, "Evidence checked", len(gs), len(js), len(ms), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("name")
    args = parser.parse_args()
    report(args.name, True)
