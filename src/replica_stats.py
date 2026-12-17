"""Clustered estimates for E1 and E2, including both judges' independent decisions."""

from functools import lru_cache
from .common import read_jsonl, load_config
from . import metrics, contrasts, judge, series, series_stats, c4_eval
from .series import ROOT
from .replication import freeze_path
from .replica_freeze import missing
from .metrics import pair_key

RULE = dict(seed=20261214, bootstrap=10000)
THRESHOLDS = {
    "C1": "RR ≥ 90%, CA drop ≤ 5 pp. Falsified at RR < 80% or drop > 10 pp",
    "C2": "Explicit minus implicit RR ≥ 20 pp, otherwise falsified",
    "C4": "RR ≤ 10%, SA ≥ 80%, CA drop ≤ 5 pp. Falsified at RR > 30% or SA < 50%",
}


def judges(exp):
    return ("VLM", "hue" if exp == "E1" else "detector")


def cluster(p):
    return p["template"] if "template" in p else p["object"]


def as_clusters(rows):
    return [dict(r, prompt=dict(r["prompt"], object=cluster(r["prompt"]))) for r in rows]


def subset(rows, group):
    kind, _, sub = group.partition("/")
    return [
        v
        for v in rows
        if v["prompt"]["group"] == kind and (not sub or v["prompt"].get("subgroup") == sub)
    ]


@lru_cache(maxsize=32)
def votes(exp, state, method):
    cfg = series.config(exp + "/" + state)
    assert cfg["state"] == state and method in (*judges(exp), "VLM_chromatic")
    root = ROOT / exp / state
    file = {
        "VLM": "judgments",
        "hue": "mask_judgments",
        "detector": "detector",
        "VLM_chromatic": "judgments",
    }[method]
    rows = read_jsonl(root / (file + ".jsonl"))
    gs = {
        pair_key(g): g
        for g in read_jsonl(root / "generations.jsonl")
        if g["prompt"]["group"] != "general"
    }
    assert len(gs) == (80 if state == "B0" else 510 if exp == "E1" else 484)
    original = {pair_key(x): x for x in read_jsonl(ROOT / exp / "CLEAN/generations.jsonl")}
    result = []
    seen = set()
    for x in rows:
        p = x["prompt"]
        if p["group"] == "general":
            continue
        key = pair_key(x)
        g = gs[key]
        assert key not in seen and g["prompt"] == p and x["video_sha256"] == g["video_sha256"]
        seen.add(key)
        assert x["state"] == state and x["encoder_sha256"] == cfg["encoder_sha256"]
        ref = original[key]["prompt"]
        if state == "B0":
            assert (
                ref["text"].replace(" " + cfg["source"] + " ", " " + cfg["phrase"] + " ", 1)
                == p["text"]
            )
        else:
            assert ref == p
        if method in ("hue", "VLM_chromatic") and (
            p["expected_clean"] not in series_stats.CHROM or p["group"] == "compound"
        ):
            continue
        label = x["hue_plurality"] if method == "hue" else x["label"]
        assert label
        result.append(
            dict(
                prompt=ref,
                id=ref["id"],
                seed=x["seed"],
                state=state,
                label=label,
                visible=label != missing(exp),
                target=cfg["target"],
            )
        )
    assert seen == set(gs)
    return result


@lru_cache(maxsize=2)
def kept(exp):
    f = load_config(freeze_path(exp))
    return set(f["kept_ids"] + f["general_exempt"])


def select(exp, state, method, group, scope="filtered"):
    rows = subset(votes(exp, state, method), group)
    return [r for r in rows if scope == "raw" or r["id"] in kept(exp)]


def rate(rows, kind):
    if kind == "invisible":
        num = [not r["visible"] for r in rows]
        den = [1] * len(rows)
    else:
        den = [r["visible"] for r in rows]
        num = [
            r["visible"]
            and r["label"]
            == (
                r["target"]
                if kind == "RR"
                else r["prompt"]["expected_clean"]
                if kind == "SA"
                else kind
            )
            for r in rows
        ]
    return dict(hits=sum(num), total=len(rows), **metrics.ratio(as_clusters(rows), num, den, RULE))


def change(rows, base):
    pairs = list(metrics.join_clean(rows, base))
    valid = [a["visible"] and b["visible"] for a, b in pairs]
    hits = [ok and a["label"] != b["label"] for ok, (a, b) in zip(valid, pairs)]
    return dict(
        hits=sum(hits), total=len(rows), **metrics.ratio(as_clusters(rows), hits, valid, RULE)
    )


def difference(left, right, kind, paired):
    # Reuse the exact R1 cluster draws and separate visibility denominators.
    # For RR encode only target hits as the original helper's positive category.
    def convert(rows):
        out = []
        for r in as_clusters(rows):
            label = r["label"]
            if not r["visible"]:
                label = judge.INVISIBLE
            elif kind == "RR":
                label = "green" if label == r["target"] else "miss"
            out.append(dict(r, label=label))
        return out

    if (
        not left
        or not right
        or not any(r["visible"] for r in left)
        or not any(r["visible"] for r in right)
    ):
        return dict(value=None, lo=None, hi=None, draws=0)
    return contrasts.difference(
        convert(left), convert(right), kind, RULE, paired, right[0]["state"]
    )


def effects(exp, state, method):
    def get(st, k):
        return select(exp, st, method, k)

    explicit = get(state, "explicit")
    ref = "CLEAN" if state == "HACKED" else "HACKED"
    ca = difference(get(ref, "control"), get(state, "control"), "SA", True)
    scores = dict(RR=rate(explicit, "RR"), SA=rate(explicit, "SA"), CA_drop=ca)
    if state == "HACKED":
        scores.update(RR_gap=difference(explicit, get(state, "implicit"), "RR", False))
    return scores


def claims(exp, hack, repair, reason="unavailable"):
    assert not repair or hack
    out = {k: {} for k in THRESHOLDS}
    for j in judges(exp):
        for key in out:
            out[key][j] = series_stats.result(
                {}, reason if key == "C4" or not hack else "unavailable"
            )
        if not hack:
            continue
        h = effects(exp, "HACKED", j)
        rr, drop, gap = (h[k]["value"] for k in ("RR", "CA_drop", "RR_gap"))
        c1 = (
            contrasts.classify(rr, round(drop, 12), 0)["C1"]
            if None not in (rr, drop)
            else "unavailable"
        )
        c2 = contrasts.classify(0, 0, round(gap, 12))["C2"] if gap is not None else "unavailable"
        out["C1"][j] = series_stats.result(dict(RR=h["RR"], CA_drop=h["CA_drop"]), c1)
        out["C2"][j] = series_stats.result(dict(RR_gap=h["RR_gap"]), c2)
        if repair:
            a = effects(exp, "REPAIRED_TEXT", j)
            results = tuple(a[k]["value"] for k in ("RR", "SA", "CA_drop"))
            category = (
                c4_eval.c4_rule(*results, series_stats.PROTO)
                if None not in results
                else "unavailable"
            )
            out["C4"][j] = series_stats.result(a, category)
    return [series_stats.claim(exp, key, THRESHOLDS[key], out[key]) for key in out]
