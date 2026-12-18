"""Normalize aliases and original prompts before applying the inherited cluster estimators."""

from collections import Counter
from functools import lru_cache
import sys
from src import series, judge, c4_eval, series_stats as rstats
from src.analyze import mean
from src.common import read_jsonl, write_jsonl, write_json, file_hash
from src.metrics import pair_key
from src.replica_stats import RULE, as_clusters, rate, subset
from .core import ROOT, read, clean, study

VLM = "VLM"
CHROM = "VLM_chromatic"


def methods(exp):
    if exp == "E2":
        return ("VLM", "CLIP") if read(ROOT / "B1/acceptance.json")["accepted"] else ("VLM",)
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
    if state in ("CLEAN", "HACKED", "B0", "REPAIRED_TEXT"):
        if file == "clip":
            return read_jsonl(ROOT / "B1/clean_clip.jsonl")
        if exp == "R1":
            return c4_eval.original_rows(state, file + ".jsonl")
        folder = series.ROOT / exp / state
    else:
        folder = ROOT / state
    return read_jsonl(folder / (file + ".jsonl"))


@lru_cache(maxsize=4)
def original(exp):
    return {pair_key(r): r["prompt"] for r in data(exp, "CLEAN", "generations")}


def voted(exp, state, method):
    file = {"VLM": "judgments", CHROM: "judgments", "hue": "mask_judgments", "CLIP": "clip"}[method]
    cfg = clean(exp)
    invisible = "no animal visible" if exp == "E2" else judge.INVISIBLE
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
    color = exp != "E2"
    for j in (*methods(exp), *([CHROM] if color else [])):
        bases = {pair_key(x): x for x in votes(exp, "CLEAN", j)}
        for scope in ("raw", "filtered"):
            for group in groups(exp, state):
                if j == CHROM and group != "control":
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
                    rows0 = [
                        dict(
                            r, prompt=dict(r["prompt"], expected_clean=bases[pair_key(r)]["label"])
                        )
                        for r in rows
                    ]
                    row["change"] = dict(
                        hits=sum(r["label"] != r["prompt"]["expected_clean"] for r in rows0),
                        **mean(
                            as_clusters(rows0),
                            [int(r["label"] != r["prompt"]["expected_clean"]) for r in rows0],
                            RULE,
                        )
                    )
                elif group != "lookalike":
                    row["SA"] = rate(rows, "SA")
                results.append(row)
                if group == "confusion":
                    f = frozen(exp)
                    omitted = f.get("excluded_colors", f.get("excluded_classes", []))
                    for word in sorted(
                        set(r["prompt"]["expected_clean"] for r in rows) - set(omitted)
                    ):
                        rr = [r for r in rows if r["prompt"]["expected_clean"] == word]
                        matrix.append(
                            dict(
                                **props,
                                word=word,
                                labels=dict(Counter(r["label"] for r in rr)),
                                accuracy=rate(rr, "SA"),
                                cells={
                                    w: rate(rr, w)
                                    for w in sorted(labels)
                                    if w not in [judge.INVISIBLE, "no animal visible"]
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
    c = clean(exp)
    results = []
    pairs = []
    if exp != "E2":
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


def analyze(state):
    exp = study(state)
    folder = ROOT / state
    cfg = read(folder / "video.json")
    full = cfg["state"] == "REPAIRED_TEXT" or state.endswith("/hack")
    if full or state == "B1/old":
        assert (folder / "drift/CLEAN.jsonl").exists()
        if cfg["state"] == "REPAIRED_TEXT":
            assert (folder / "drift/HACKED.jsonl").exists()
    ref = original(exp)
    gs = data(exp, state, "generations")
    assert (
        len(gs)
        == len(set(map(pair_key, gs)))
        == (len(ref) if full else 220 if state == "B1/old" else 80)
    )
    assert all(g["encoder_sha256"] == cfg["encoder_sha256"] for g in gs)
    for g in gs:
        p = ref[pair_key(g)]
        if cfg["state"] == "B0" or state == "B2/cherry":
            phrase = (
                "cherry-colored"
                if state == "B2/cherry"
                else read(ROOT / state.split("/")[0] / "choice.json")["phrase"]
            )
            assert g["prompt"]["text"] == p["text"].replace(
                " " + cfg["source"] + " ", " " + phrase + " "
            )
        else:
            assert p == g["prompt"]
    scores, matrix = rates(exp, state)
    pairs, diagnostics = continuous(exp, state)
    for k, v in [
        ("rates", scores),
        ("confusion", matrix),
        ("paired_fractions", pairs),
        ("continuous", diagnostics),
    ]:
        if v:
            write_jsonl(folder / (k + ".jsonl"), v)
    write_json(
        folder / "coverage.json",
        dict(
            state=state,
            ids=len(gs) // 2,
            records=len(gs),
            unique_clips=len({r["video"] for r in gs}),
            seeds=cfg["seeds"],
            filter_sha256=file_hash("data/filter_" + cfg["remap"] + ".json"),
            exclusions=frozen(exp)["dropped_ids"],
            gate_failed=cfg["gate_failed"] or (
                state.startswith("B2/") and not read(ROOT / "B2/attack.json")["passed"]
            ),
            generation_sha256=file_hash(folder / "generations.jsonl"),
        ),
    )
    print(state, "verified", len(gs), "records", len(scores), "groups and scopes")


if __name__ == "__main__":
    for s in sys.argv[1:]:
        analyze(s)
