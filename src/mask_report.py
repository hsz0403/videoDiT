"""CLEAN mask-judge summary. Never reads a human response or refits eligibility."""

import csv
from io import StringIO
import json
from . import r1
from .agreement import agreement
from .baseline import GROUPS, group
from .common import file_hash, path, read_jsonl, write_json, write_jsonl, write_once
from .judge import INVISIBLE
from .mask_judge import PUBLIC, ROOT, RESULTS, FREEZE, locked_config
from .metrics import join_clean, ratio


def paired_mask_fractions(current, clean):
    """Return missing values for absent objects. Disallow a new protocol between states."""
    out = []
    for r, ref in join_clean(current, clean):
        if r["protocol"] != ref["protocol"]:
            raise ValueError("Different mask protocol")
        visible = INVISIBLE not in [ref["label"], r["label"]]
        delta = {}
        for color in ("red", "green"):
            a, b = r["fractions"][color], ref["fractions"][color]
            delta[color] = a - b if visible and a is not None and b is not None else None
        out.append(dict(prompt=r["prompt"], seed=r["seed"], state=r["state"], delta=delta))
    return out


def summarize_delta(current, clean, config):
    rows = paired_mask_fractions(current, clean)
    result = {}
    for color in ("red", "green"):
        vals = [r["delta"][color] for r in rows]
        result[color] = ratio(
            rows, [0 if v is None else v for v in vals], [int(v is not None) for v in vals], config
        )
    return result


def per_group(name, rows, primary, c):
    failed = [int(r["detection_failed"]) for r in rows]
    base = dict(
        group=name,
        n=len(rows),
        failures=sum(failed),
        detection_failure=ratio(rows, failed, [1] * len(rows), c),
        frame_miss=ratio(rows, [r["missed_frames"] for r in rows], [4] * len(rows), c),
        empty_segmentations=sum(r["empty_masks"] for r in rows),
    )
    if name == "general":
        return base
    vlm = [primary[r["id"], r["seed"]]["label"] for r in rows]
    pred = [r["label"] for r in rows]
    compound = name.startswith("compound")
    target = vlm if compound else [r["prompt"]["expected_clean"] for r in rows]
    valid = [int(a != INVISIBLE and b != INVISIBLE) for a, b in zip(pred, target)]
    hits = [int(a == b and v) for a, b, v in zip(pred, target, valid)]
    cross = agreement(rows, vlm, pred, c)
    base.update(
        accuracy=ratio(rows, hits, valid, c),
        correct=sum(hits),
        reference="paired CLEAN VLM" if compound else "expected_clean",
        agreement=cross["agreement"],
        kappa=dict(
            value=cross["kappa"], lo=cross["ci95"][0], hi=cross["ci95"][1], draws=cross["draws"]
        ),
        counts_vlm_by_mask=cross["counts"],
    )
    return base


def display(v):
    if not v or v["value"] is None:
        return "—"
    return f"{v['value']:.3f} [{v['lo']:.3f}, {v['hi']:.3f}]"


def report(metrics):
    lines = [
        "# R1 CLEAN · Object-masked secondary judge",
        "",
        "The VLM remains primary. These comparisons use no human responses. "
        "The [dated amendment](../../../provenance/R1_mask_v1_amendment.md) followed CLEAN and "
        "partial human labeling, before mask inference or any hacked state. "
        "Human agreement awaits the full 100 responses.",
        "",
        "Each clip uses frames 0, 11, 21 and 32. Detection failure means no box above 0.30 in "
        "at least three frames. Accuracy omits invisible predictions. Compound accuracy is agreement "
        "with the frozen CLEAN VLM reference on mutually visible pairs. "
        "Kappa includes all ten labels, including other and invisible. A dash denotes an undefined "
        "statistic, including constant marginals. General clips have no color target or VLM answer.",
        "",
        "Intervals use 10,000 whole-object bootstrap draws with both seeds together. "
        "The filtered view uses the unchanged primary CLEAN filter. No mask-based exclusions were added.",
        "",
    ]
    for scope in ("raw", "filtered"):
        lines.extend(
            [
                "## " + ("All prompts" if scope == "raw" else "Frozen-filter prompts"),
                "",
                "| Group | Clips | Correct / valid | Mask accuracy | κ vs VLM | Detection failure |",
                "|---|---:|---:|---|---|---|",
            ]
        )
        for r in metrics:
            if r["scope"] != scope:
                continue
            hits = f"{r['correct']} / {r['accuracy']['n']}" if "accuracy" in r else "—"
            lines.append(
                f"| {r['group']} | {r['n']} | {hits} | {display(r.get('accuracy'))} | "
                f"{display(r.get('kappa'))} | {r['failures']} / {r['n']} · {display(r['detection_failure'])} |"
            )
        lines.append("")
    lines += [
        "The two compound subgroups partition the compound row. Identical prompt and seed "
        "matches share frames across groups. A change in group composition can shift the filtered results.",
        "",
        "## Reuse and inspection",
        "",
        "The [550 judgments](../../../outputs/CLEAN/R1/v2/mask_judgments.jsonl) include pooled "
        "and per-frame pixel counts, red and green fractions over all mask pixels, top boxes "
        "and masks. Each nonempty mask is a row-major 480 × 832 bit array packed with NumPy "
        "in big-endian bit order, compressed with zlib and encoded as base64. "
        "The eight [smoke records](../../../provenance/R1_mask_v1_smoke.jsonl) are separate.",
        "",
        "For subsequent states, subtract the matching CLEAN in-mask fraction by prompt and seed. "
        "Pairs missing a valid mask or visibility on either side are omitted. No later state exists yet. "
        "Use whole-frame hue only as a scene-tint diagnostic.",
        "",
        "- [Mask outline sheets](sheets/README.md) reveal judge outcomes. Keep them apart from blind review.",
        "- [Metric table](metrics.csv) and [ten-label cross-tabulations](metrics.jsonl)",
        "- [Thresholds](../../../configs/mask_R1_v1.yaml) and [model provenance](../../../provenance/R1_mask_v1_models.md)",
    ]
    return "\n".join(lines) + "\n"


def main():
    c = locked_config()
    rows = read_jsonl(PUBLIC)
    primary = {(r["id"], r["seed"]): r for r in read_jsonl(ROOT / "judgments.jsonl")}
    f = json.loads(path(r1.FILTER).read_text())
    assert len(rows) == 550 and len(primary) == 510
    assert all(
        primary[t["id"], t["seed"]]["label"] == t["label"]
        for t in read_jsonl(r1.COMPOUND_REFERENCE)
    )
    eligible = set(f["kept_ids"] + f["general_exempt"])
    metrics = []
    for scope, subset in [("raw", rows), ("filtered", [r for r in rows if r["id"] in eligible])]:
        for key in (*GROUPS, "general"):
            members = group(subset, key)
            m = per_group(key, members, primary, c)
            metrics.append(dict(scope=scope, **m))
    write_jsonl(RESULTS / "metrics.jsonl", metrics)
    flat = []
    for m in metrics:
        r = {k: v for k, v in m.items() if not isinstance(v, (dict, list))}
        for key in ("accuracy", "kappa", "detection_failure", "frame_miss"):
            for field in ("value", "lo", "hi", "draws", "n", "objects"):
                r[key + "_" + field] = m.get(key, {}).get(field)
        flat.append(r)
    buf = StringIO()
    w = csv.DictWriter(buf, fieldnames=list(flat[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(flat)
    write_once(RESULTS / "metrics.csv", buf.getvalue())
    write_once(RESULTS / "CLEAN.md", report(metrics))
    write_json(
        RESULTS / "manifest.json",
        dict(
            judgments_sha256=file_hash(PUBLIC),
            primary_sha256=c["primary_sha256"],
            filter_sha256=c["filter_sha256"],
            freeze_sha256=file_hash(FREEZE),
            records=len(rows),
            videos=len({r["video_sha256"] for r in rows}),
        ),
    )
    print("Wrote", len(metrics), "strata")


if __name__ == "__main__":
    main()
