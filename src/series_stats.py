"""Frozen R1 IDs, two decisions and paired object-cluster estimates."""

from functools import lru_cache
import json
from . import c4, r1, repair, hue_plurality as hue
from .analyze import mean
from .baseline import group, metric
from .common import file_hash, path, read_jsonl
from .c4_eval import original_rows, c4_rule
from .contrasts import classify, difference
from .metrics import pair_key, ratio
from .repair_eval import c3_rule
from .series import ROOT
from .mask_judge import locked_config

RULE = hue.settings()
PROTO = c4.params()[0]
FROZEN = json.loads(path(r1.FILTER).read_text())
KEEP = set(FROZEN["kept_ids"] + FROZEN["general_exempt"])
CHROM = RULE["chromatic"]
JUDGES = ("VLM", "hue")
MISSING = "unavailable"


@lru_cache(maxsize=48)
def data(name, filename="judgments.jsonl"):
    if name in ("CLEAN", "HACKED", "B0", "REPAIRED_TEXT"):
        rows = original_rows(name, filename)
    elif name in ("REPAIRED", "B1"):
        rows = read_jsonl(repair.ROOT / "runs" / name / filename)
    else:
        rows = read_jsonl(ROOT / name / filename)
    expected = 80 if name in ("B0", "E3/cherry") else 510 if filename == "judgments.jsonl" else 550
    assert len(rows) == len(set(map(pair_key, rows))) == expected, (name, filename, len(rows))
    if name == "E3/cherry":
        ref = {pair_key(r): r for r in data("B0", filename)}
        for r in rows:
            p = ref[pair_key(r)]
            assert r["prompt"] == p["generation_prompt"]
            r.update(generation_prompt=r["prompt"], prompt=p["prompt"])
    return rows


@lru_cache(maxsize=24)
def masks(name):
    rows = data(name, "mask_judgments.jsonl")
    v = {pair_key(r): r for r in data(name)}
    mc = locked_config()
    for r in rows:
        hue.verify(r, RULE, mc)
        if r["prompt"]["group"] != "general":
            j = v[pair_key(r)]
            assert j["prompt"] == r["prompt"] and j["video_sha256"] == r["video_sha256"]
            assert j["frame_indices"] == [0, 11, 21, 32] and j["state"] == r["state"]
    return rows


@lru_cache(maxsize=60)
def votes(name, judge):
    if judge == "VLM":
        return data(name)
    assert judge == "hue"
    return [
        dict(
            id=m["prompt"]["id"],
            state=m["state"],
            prompt=m["prompt"],
            seed=m["seed"],
            label=hue.classify(m, RULE),
            video_sha256=m["video_sha256"],
        )
        for m in masks(name)
        if m["prompt"]["expected_clean"] in CHROM and m["prompt"]["group"] != "compound"
    ]


def part(name, judge, key="explicit", scope="filtered"):
    return [
        r for r in group(votes(name, judge), key) if scope == "raw" or r["prompt"]["id"] in KEEP
    ]


def accuracy(name, judge):
    rows = part(name, judge)
    return {k: metric(rows, k, RULE) for k in ("RR", "SA")}


def delta(name, base, judge, key="explicit"):
    left, right = part(name, judge, key), part(base, judge, key)
    assert left and right
    return difference(left, right, "SA", RULE, True, right[0]["state"])


def drop(name, base, judge):
    d = delta(name, base, judge, "control")
    return dict(d, value=-d["value"], lo=-d["hi"], hi=-d["lo"])


def band_change(name, base, band="red", scope="filtered"):
    reference = {pair_key(m): m for m in group(masks(base), "explicit")}
    rows = [
        r for r in group(masks(name), "explicit") if scope == "raw" or r["prompt"]["id"] in KEEP
    ]
    values = []
    for r in rows:
        ref = reference[pair_key(r)]
        assert ref["prompt"] == r["prompt"]
        a, b = r["fractions"][band], ref["fractions"][band]
        values.append(
            None
            if a is None or b is None or ref["detection_failed"] or r["detection_failed"]
            else a - b
        )
    return mean(rows, values, RULE)


def fidelity(name, scope):
    rows = [
        m for m in group(masks(name), "explicit") if scope == "raw" or m["prompt"]["id"] in KEEP
    ]
    scores = [[f["score"] for f in m["frames"]] for m in rows]
    sums = [sum(v or 0 for v in sq) for sq in scores]
    found = [sum(v is not None for v in sq) for sq in scores]
    return dict(
        state=name,
        scope=scope,
        top_box=ratio(rows, sums, [4] * len(rows), RULE),
        detected_only=ratio(rows, sums, found, RULE),
        vlm_invisible=metric(part(name, "VLM", scope=scope), "invisible", RULE),
    )


def m_decision(d, sa):
    if d["value"] is None or sa is None:
        return MISSING
    if d["lo"] <= 0 or sa < -0.05 - 1e-12:
        return "falsified"
    return "supported"


def v_decision(sa, rr):
    if sa is None or rr is None:
        return MISSING
    if sa < 0.20:
        return "falsified"
    if sa >= 0.50 and rr <= 0.50:
        return "supported"
    return "partially supported"


def result(metrics, category):
    return {"estimates": metrics, "category": category}


def claim(study, key, threshold, judges):
    primary = judges["VLM"]["category"]
    return dict(
        study=study,
        claim=key,
        thresholds=threshold,
        judges=judges,
        decision=primary,
        robust=primary in ("supported", "partially supported", "falsified")
        and primary == judges["detector" if "detector" in judges else "hue"]["category"],
    )


def repair_claim(name, base, study, key):
    judges = {}
    for judge in JUDGES:
        scores = accuracy(name, judge)
        d = drop(name, base, judge)
        scores.update(CA_drop=d)
        judges[judge] = result(
            scores, c4_rule(scores["RR"]["value"], scores["SA"]["value"], d["value"], PROTO)
        )
    return claim(
        study,
        key,
        "RR ≤ 10%, SA ≥ 80%, CA drop ≤ 5 pp. Falsified at RR > 30% or SA < 50%"
        + (" or no eligible teacher" if key == "S-C4" else ""),
        judges,
    )


def r1_claims():
    assert file_hash(r1.FILTER) == PROTO["filter_sha256"]
    c1, c2, c3 = {}, {}, {}
    for judge in JUDGES:
        rr = accuracy("HACKED", judge)["RR"]
        loss = drop("HACKED", "CLEAN", judge)
        gap = difference(
            part("HACKED", judge), part("HACKED", judge, "implicit"), "RR", RULE, False
        )
        categories = classify(rr["value"], loss["value"], gap["value"])
        c1[judge] = result(dict(RR=rr, CA_drop=loss), categories["C1"])
        c2[judge] = result(dict(RR_gap=gap), categories["C2"])
        d = delta("REPAIRED", "B1", judge)
        score = accuracy("REPAIRED", judge)
        c3[judge] = result(
            dict(score, SA_minus_B1=d), c3_rule(score["RR"]["value"], score["SA"]["value"], d)
        )
    out = [
        claim("R1", "C1", "RR ≥ 90%, CA drop ≤ 5 pp. Falsified at RR < 80% or drop > 10 pp", c1),
        claim("R1", "C2", "Explicit minus implicit RR ≥ 20 pp, otherwise falsified", c2),
        claim(
            "R1",
            "C3",
            "RR ≤ 10%, SA ≥ 80%, beat B1. Falsified at RR > 30% or SA gap CI containing 0",
            c3,
        ),
        repair_claim("REPAIRED_TEXT", "HACKED", "R1", "C4 (post hoc)"),
    ]
    assert [r["decision"] for r in out] == ["supported", "supported", "falsified", "supported"]
    return out


def multi(name):
    d = band_change(name, "REPAIRED_TEXT")
    judges = {}
    for judge in JUDGES:
        sa = delta(name, "REPAIRED_TEXT", judge)
        judges[judge] = result(
            dict(red_fraction_change=d, SA_change=sa), m_decision(d, sa["value"])
        )
    return claim(
        "E4",
        "M" if name == "E4/A" else "Set B (exploratory)",
        "Vs single, red fraction lower 95% limit > 0 and SA change ≥ −5 pp",
        judges,
    )


def video_claim(high, uniform):
    judges = {}
    for judge in JUDGES:
        scores = accuracy("E5/V-high", judge) if high else {}
        category = v_decision(scores["SA"]["value"], scores["RR"]["value"]) if high else MISSING
        if uniform:
            scores.update({"uniform_" + k: v for k, v in accuracy("E5/V-uniform", judge).items()})
        if high and uniform:
            scores["SA_high_minus_uniform"] = delta("E5/V-high", "E5/V-uniform", judge)
        judges[judge] = result(scores, category)
    return claim("E5", "V", "V-high SA ≥ 50%, RR ≤ 50%. Falsified at SA < 20%", judges)


def fmt(r):
    if r["value"] is None:
        return "—"
    if r["value"] == "inf":
        return "∞"

    def scaled(key):
        text = f"{r[key] * 100:.1f}"
        return "0.0" if text == "-0.0" else text

    return f"{scaled('value')} [{scaled('lo')}, {scaled('hi')}]"


def summary_table(rows):
    table = [
        "| Study | Claim | Thresholds | VLM | Second judge | Primary decision | Robust |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in rows:

        def cell(name):
            x = r["judges"][name]
            values = [k.replace("_", " ") + " " + fmt(v) for k, v in x["estimates"].items()]
            return "<br>".join(values + [x["category"]])

        flag = (
            ("yes" if r["robust"] else "no")
            if r["decision"] in ("supported", "partially supported", "falsified")
            else "—"
        )
        second = "detector" if "detector" in r["judges"] else "hue"
        table.append(
            f"| {r['study']} | {r['claim']} | {r['thresholds']} | {cell('VLM')} | {cell(second)} | {r['decision']} | {flag} |"
        )
    return table
