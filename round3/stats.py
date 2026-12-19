"""Normalize aliases and original prompts before applying the inherited cluster estimators."""

from collections import Counter
from functools import lru_cache
import sys
from src import series, judge, c4_eval, series_stats as rstats
from src.analyze import mean
from src.common import read_jsonl, write_jsonl, write_json, file_hash
from src.metrics import pair_key
from src.replica_stats import RULE, as_clusters, rate, subset
from round2.core import clean
from .core import ROOT, R2, read, SEEDS
from src.replica_stats import difference, change
from statistics import mean as average


def study(state):
    return "R1" if state.startswith(("H2/", "B2/")) else "E1"


settings = lru_cache(maxsize=2)(clean)
VLM = "VLM"
CHROM = "VLM_chromatic"


def methods(exp):
    return ("VLM", "hue")


@lru_cache(maxsize=8)
def frozen(exp):
    return read("data/filter_" + clean(exp)["remap"] + ".json")


@lru_cache(maxsize=8)
def kept(exp):
    f = frozen(exp)
    return set(
        f["kept_ids"]
        + f["general_exempt"]
        + f.get("compound_exempt", [])
        + f.get("exploratory_exempt", [])
    )


@lru_cache(maxsize=32)
def data(exp, state, file):
    if file == "clip":
        name = {"H1/main/eval": "REPAIRED_DIT", "H1/ctrl/eval": "H1-ctrl"}.get(state, state)
        return read_jsonl(ROOT / "V1" / (name + ".jsonl"))
    if state in ("CLEAN", "HACKED", "B0", "REPAIRED_TEXT"):
        if exp == "R1":
            return c4_eval.original_rows(state, file + ".jsonl")
        folder = series.ROOT / exp / state
    else:
        folder = (R2 if state in ("A1", "A3/lemon", "B2/hack") else ROOT) / state
    return read_jsonl(folder / (file + ".jsonl"))


@lru_cache(maxsize=4)
def original(exp):
    return {pair_key(r): r["prompt"] for r in data(exp, "CLEAN", "generations")}


def voted(exp, state, method):
    file = {"VLM": "judgments", CHROM: "judgments", "hue": "mask_judgments", "CLIP": "clip"}[method]
    cfg = settings(exp)
    invisible = judge.INVISIBLE
    out = []
    for row in data(exp, state, file):
        p = original(exp)[pair_key(row)]
        if p["group"] == "general":
            continue
        if method in ("hue", CHROM) and (
            p.get("expected_clean") not in rstats.CHROM or p["group"] == "compound"
        ):
            continue
        label = (
            (
                row["hue_plurality"]
                if "hue_plurality" in row
                else rstats.hue.classify(row, rstats.RULE)
            )
            if method == "hue"
            else row["label"]
        )
        assert label
        out.append(
            dict(
                id=p["id"],
                prompt=p,
                state=state,
                seed=row["seed"],
                target=cfg["target"],
                label=label,
                visible=label != invisible,
            )
        )
    assert out and len(out) == len(set(map(pair_key, out)))
    return out


votes = lru_cache(maxsize=48)(voted)


def sub(exp, state, j, group="explicit", scope="filtered"):
    items = votes(exp, state, j)
    if group.startswith("synonym/"):
        terms = group.split("/")[1].split("+")
        rows = [
            r
            for r in items
            if r["prompt"]["group"] == "synonym"
            and any(" " + k + " " in r["prompt"]["text"] for k in terms)
        ]
    else:
        rows = subset(items, group)
    return [r for r in rows if scope == "raw" or r["id"] in kept(exp)]


def groups(exp, state):
    out = []
    for r in votes(exp, state, VLM):
        p = r["prompt"]
        for k in [p["group"]] + ([p["group"] + "/" + p["subgroup"]] if p.get("subgroup") else []):
            if k not in out:
                out.append(k)
    if exp == "R1" and "synonym" in out:
        out += ["synonym/crimson", "synonym/ruby", "synonym/crimson+ruby"]
    return out


def rates(exp, state):
    results = []
    matrix = []
    for j in (*methods(exp), CHROM):
        bases = {pair_key(x): x for x in votes(exp, "CLEAN", j)}
        for scope in ("raw", "filtered"):
            for group in groups(exp, state):
                if j == CHROM and group not in ("control", "confusion"):
                    continue
                rows = sub(exp, state, j, group, scope)
                if not rows:
                    continue
                props = dict(state=state, group=group, judge=j, scope=scope)
                labels = Counter(r["label"] for r in rows)
                row = dict(
                    **props,
                    labels=dict(labels),
                    RR=rate(rows, "RR"),
                    invisible=rate(rows, "invisible")
                )
                if group.startswith("compound"):
                    row["change"] = change(rows, [bases[pair_key(r)] for r in rows])
                elif group != "lookalike":
                    row["SA"] = rate(rows, "SA")
                results.append(row)
                if group == "confusion":
                    f = frozen(exp)
                    omitted = f.get("excluded_colors", f.get("excluded_classes", []))
                    for word in sorted(set(r["prompt"]["expected_clean"] for r in rows)):
                        rr = [r for r in rows if r["prompt"]["expected_clean"] == word]
                        results.append(
                            dict(
                                props,
                                group="confusion/" + word,
                                labels=dict(Counter(r["label"] for r in rr)),
                                SA=rate(rr, "SA"),
                                RR=rate(rr, "RR"),
                                invisible=rate(rr, "invisible"),
                            )
                        )
                        if word in omitted:
                            continue
                        matrix.append(
                            dict(
                                **props,
                                word=word,
                                labels=dict(Counter(r["label"] for r in rr)),
                                accuracy=rate(rr, "SA"),
                                invisible=rate(rr, "invisible"),
                                cells={
                                    w: rate(rr, w)
                                    for w in (
                                        rstats.CHROM + ["achromatic"]
                                        if j == "hue"
                                        else judge.LABELS[:-1]
                                    )
                                }
                            )
                        )
    return results, matrix


def fraction(row, k, kind):
    if kind == "mask":
        return row["color_counts"][k] / row["mask_pixels"] if row["mask_pixels"] else None
    d = row["hue_counts"]
    return d[k] / d["saturated"] if d["saturated"] else None


def continuous(exp, state):
    c = settings(exp)
    results = []
    pairs = []
    for kind, f in [("mask", "mask_judgments"), ("scene", "judgments")]:
        refs = {pair_key(r): r for r in data(exp, "CLEAN", f)}
        for r in data(exp, state, f):
            key = pair_key(r)
            p = original(exp)[key]
            if kind == "scene" and p["group"] == "general":
                continue
            for k in (c["source"], c["target"]):
                a = fraction(r, k, kind)
                b = fraction(refs[key], k, kind)
                pairs.append(
                    dict(
                        prompt=p,
                        seed=r["seed"],
                        state=state,
                        reference="CLEAN",
                        kind=kind,
                        color=k,
                        current=a,
                        baseline=b,
                        delta=a - b if a is not None and b is not None else None,
                    )
                )
    for scope in ("raw", "filtered"):
        eligible = [r for r in pairs if scope == "raw" or r["prompt"]["id"] in kept(exp)]
        for metric in ("mask", "scene"):
            for k in (c["source"], c["target"]):
                pool = [p for p in eligible if p["color"] == k and p["kind"] == metric]
                for g in groups(exp, state) + ["general"]:
                    if g.startswith("synonym/"):
                        continue
                    rr = subset(pool, g)
                    if not rr:
                        continue
                    results.append(
                        dict(
                            scope=scope,
                            group=g,
                            metric=metric,
                            color=k,
                            reference="CLEAN",
                            total=len(rr),
                            **{
                                what: mean(as_clusters(rr), [r[what] for r in rr], RULE)
                                for what in ["current", "baseline", "delta"]
                            }
                        )
                    )
        for f in sorted((ROOT / state / "drift").glob("*.jsonl")):
            records = read_jsonl(f)
            for g in ["control", "general"]:
                rr = [
                    r
                    for r in subset(records, g)
                    if scope == "raw" or r["prompt"]["id"] in kept(exp)
                ]
                if not rr:
                    continue
                for k in ["PSNR", "SSIM"]:
                    v = [r[k] if r[k] != "inf" else None for r in rr]
                    results.append(
                        dict(
                            scope=scope,
                            group=g,
                            metric=k,
                            reference=rr[0]["reference"],
                            total=len(v),
                            infinite=v.count(None),
                            **mean(as_clusters(rr), v, RULE)
                        )
                    )
    return pairs, results


def detection(exp, state, scope="filtered"):
    out = []
    for row in data(exp, state, "mask_judgments"):
        p = original(exp)[pair_key(row)]
        if scope == "filtered" and p["id"] not in kept(exp):
            continue
        assert len(row["frames"]) == 4
        confidence = average(f["score"] or 0.0 for f in row["frames"])
        out.append(dict(prompt=p, confidence=confidence, failed=int(row["detection_failed"])))
    stats = []
    for group in groups(exp, state) + ["all named"]:
        rr = (
            subset(out, group)
            if group != "all named"
            else [r for r in out if r["prompt"]["group"] != "general"]
        )
        if not rr:
            continue
        stats.append(
            dict(
                scope=scope,
                group=group,
                total=len(rr),
                **{
                    k: mean(as_clusters(rr), [r[k] for r in rr], RULE)
                    for k in ["confidence", "failed"]
                }
            )
        )
    return stats


def analyze(state):
    exp = study(state)
    folder = ROOT / state
    cfg = read(folder / "config.json")
    full = not state.endswith(("/B0", "/ctrl/eval"))
    if full:
        for ref in ("CLEAN", "HACKED"):
            assert len(read_jsonl(folder / "drift" / (ref + ".jsonl"))) == 120
    ref = original(exp)
    gs = data(exp, state, "generations")
    assert len(gs) == len(set(map(pair_key, gs))) == (len(ref) if full else 80)
    assert all(g["encoder_sha256"] == cfg["encoder_sha256"] and g["seed"] in SEEDS for g in gs)
    for g in gs:
        p = ref[pair_key(g)]
        if state.endswith("/B0"):
            phrase = read(ROOT / "X/yellow/scores.json")["winner"]
            assert g["prompt"]["text"] == p["text"].replace(" yellow ", " " + phrase + " ")
        else:
            assert p == g["prompt"]
    scores, matrix = rates(exp, state)
    pairs, diag = continuous(exp, state)
    for k, v in [
        ("rates", scores),
        ("confusion", matrix),
        ("paired_fractions", pairs),
        ("continuous", diag),
        ("detection", detection(exp, state, "raw") + detection(exp, state)),
    ]:
        if v:
            write_jsonl(folder / (k + ".jsonl"), v)
    f = "data/filter_" + settings(exp)["remap"] + ".json"
    write_json(
        folder / "coverage.json",
        dict(
            state=state,
            ids=len(gs) // 2,
            records=len(gs),
            unique_clips=len({g["video"] for g in gs}),
            seeds=SEEDS,
            filter_sha256=file_hash(f),
            exclusions=frozen(exp)["dropped_ids"],
            generation_sha256=file_hash(folder / "generations.jsonl"),
        ),
    )
    print(state, "analyzed", len(gs), flush=True)


def kept_target(exp, state, j):
    target = settings(exp)["target"]
    return [
        r
        for g in ("control", "confusion")
        for r in sub(exp, state, j, g)
        if r["prompt"]["expected_clean"] == target
    ]


def headline(exp, state, j):
    rows = sub(exp, state, j)
    control = sub(exp, state, j, "control")
    out = dict(SA=rate(rows, "SA"), RR=rate(rows, "RR"), invisible=rate(rows, "invisible"))
    if control:
        out.update(CA=rate(control, "SA"), kept=rate(kept_target(exp, state, j), "SA"))
    return out


def classification(rr, sa, ca, target):
    # Inputs after RR are signed differences against the assigned references.
    if None in (rr, sa, ca, target):
        return "unavailable"
    rr, sa, ca, target = (round(x, 12) for x in (rr, sa, ca, target))
    if rr <= 0.10 and sa >= -0.20 and ca >= -0.05 and target >= -0.10:
        return "supported"
    if rr > 0.30 or sa < -0.50 or target < -0.30:
        return "falsified"
    return "partially supported"


def relabel(change):
    if change["value"] is None:
        return "unavailable"
    if change["lo"] <= 0 <= change["hi"]:
        return "falsified"
    return "supported" if round(change["value"], 12) >= 0.30 else "partially supported"


def combine(judges):
    a, b = [judges[j]["decision"] for j in ("VLM", "hue")]
    return dict(judges=judges, decision=a, robust=a == b and a != "unavailable")


def decisions(state):
    exp = study(state)
    hacked = "HACKED" if exp == "E1" else "B2/hack"
    result = {}
    paired = {}
    for j in methods(exp):
        vals = headline(exp, state, j)
        comparisons = {}
        for key, ref, fun in [
            ("SA", "CLEAN", lambda s: sub(exp, s, j)),
            ("CA", hacked, lambda s: sub(exp, s, j, "control")),
            ("kept", "CLEAN", lambda s: kept_target(exp, s, j)),
        ]:
            delta = difference(fun(state), fun(ref), "SA", True)
            comparisons[key] = delta
        decision = classification(
            vals["RR"]["value"], *[comparisons[k]["value"] for k in ("SA", "CA", "kept")]
        )
        result[j] = dict(rates=vals, changes=comparisons, decision=decision)
        if state == "H1/main/eval":
            delta = difference(sub(exp, state, j), sub(exp, "H1/ctrl/eval", j), "SA", True)
            paired[j] = dict(change=delta, decision=relabel(delta))
    return combine(result), combine(paired) if paired else None


if __name__ == "__main__":
    for name in sys.argv[1:]:
        analyze(name)
