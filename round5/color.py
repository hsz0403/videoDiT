"""Point estimates from original prompt IDs. Each state retains its own visible denominator."""

from collections import Counter
from functools import lru_cache
from .core import *
from . import panels
from .collect import collect
from .export import logs
from round4 import stats as st
from round4.reference import key, attacked, folder
from round4.color import rate, points, value
from src import judge
from src.analyze import mean
from src.replica_stats import RULE, as_clusters
from round3.stats import classification
from round4.decide import decision, category, YES, NO, MID, NA

FILES = dict(VLM="judgments", hue="mask_judgments", detector="detector", CLIP="clip")
NOTE = "The original CLEAN filter and each judge’s visible denominator apply to decisions. SA counts the requested class and RR the remap target. CA drop subtracts repair accuracy from attacked accuracy. Hue uses chromatic targets. Color CLIP and the E2b detector are diagnostics. Intervals use 10,000 paired object or animal-template draws, seed 20261214. The JSON estimates retain defined draw counts."


@lru_cache(maxsize=48)
def fresh(exp, name, j):
    out = []
    for r in read_jsonl(ROOT / name / (FILES[j] + ".jsonl")):
        p = st.original(exp)[key(r)]
        assert p == r["prompt"]
        if j == "hue" and p["expected_clean"] not in st.rstats.CHROM:
            continue
        label = r["hue_plurality" if j == "hue" else "label"]
        assert label
        out.append(
            dict(
                prompt=p,
                id=p["id"],
                state=name,
                seed=r["seed"],
                label=label,
                target=st.settings(exp)["target"],
                visible=label != ("no animal visible" if exp == "E2" else judge.INVISIBLE),
            )
        )
    assert len(out) == len(set(map(key, out)))
    return out


def subset(exp, name, j, g, scope="filtered", only=None):
    if name.startswith(("T/", "M/")):
        rows = fresh(exp, name, j)
    else:
        rows = st.votes(exp, name, j)
    return [
        r
        for r in rows
        if (scope == "raw" or r["id"] in st.kept(exp))
        and (
            r["prompt"]["group"] == g
            or g == "blue_kept"
            and r["prompt"]["group"] in ("control", "confusion")
            and r["prompt"]["expected_clean"] == "blue"
            or g.startswith("confusion/")
            and r["prompt"]["group"] == "confusion"
            and r["prompt"]["expected_clean"] == g.split("/")[1]
        )
        and (only is None or key(r) in only)
    ]


def change(exp, name, other, j, g="explicit", scope="filtered"):
    a = subset(exp, name, j, g, scope)
    b = subset(exp, other, j, g, scope, set(map(key, a)))
    assert set(map(key, a)) == set(map(key, b))
    return st.difference(a, b, "SA", True)


def continuous(name, exp):
    root = ROOT / name
    out = []
    estimates = []
    for kind, filename in [("mask", "mask_judgments"), ("scene", "judgments")]:
        refs = {key(r): r for r in st.data(exp, "CLEAN", filename)}
        for r in read_jsonl(root / (filename + ".jsonl")):
            p = r["prompt"]
            for col in (st.settings(exp)["source"], st.settings(exp)["target"]):
                a, b = [st.fraction(x, col, kind) for x in (r, refs[key(r)])]
                out.append(
                    dict(
                        prompt=p,
                        seed=r["seed"],
                        kind=kind,
                        band=col,
                        reference="CLEAN",
                        current=a,
                        baseline=b,
                        delta=a - b if None not in (a, b) else None,
                    )
                )
    for scope in ["raw", "filtered"]:
        for g, k, col in sorted(set((r["prompt"]["group"], r["kind"], r["band"]) for r in out)):
            rs = [
                r
                for r in out
                if (r["prompt"]["group"], r["kind"], r["band"]) == (g, k, col)
                and (scope == "raw" or r["prompt"]["id"] in st.kept(exp))
            ]
            if rs:
                estimates.append(
                    dict(
                        scope=scope,
                        group=g,
                        kind=k,
                        band=col,
                        total=len(rs),
                        **{
                            z: mean(as_clusters(rs), [r[z] for r in rs], RULE)
                            for z in ["current", "baseline", "delta"]
                        },
                    )
                )
    write_jsonl(root / "paired_fractions.jsonl", out)
    write_jsonl(root / "continuous.jsonl", estimates)
    return estimates


def reuse(stage):
    b = ROOT / stage
    sel = read(b.parent / "selection.json")
    spec = sel["spec"]
    assert sel["identity_sha256"] == file_hash(b.parent / "identity.jsonl")
    proof = {r["id"]: r for r in read_jsonl(b.parent / "identity.jsonl")}
    for x in proof.values():
        assert x["contains"] == (sel["source_id"] in x["token_ids"])
        assert (
            x["identical"] == (x["original_sha256"] == x["repaired_sha256"]) == (not x["contains"])
        )
    rows = []
    ref = attacked(spec)
    for g in read_jsonl(folder(ref) / "generations.jsonl"):
        if g["prompt"]["group"] == "control":
            assert (
                proof[g["prompt"]["id"]]["identical"] and file_hash(g["video"]) == g["video_sha256"]
            )
            rows.append(
                dict(id=key(g)[0], seed=g["seed"], video_sha256=g["video_sha256"], state=ref)
            )
    assert len(rows) == 80
    write_jsonl(b / "reuse.jsonl", rows)


def panel(name):
    c, js = get(name)
    root = ROOT / name
    exp = c["exp"]
    gs = collect(name)
    if c["method"] == "row fit":
        reuse(name)
    panels.build(name)
    refs = st.original(exp)
    assert all(refs[key(g)] == g["prompt"] for g in gs)
    scope_ids = sorted({g["prompt"]["id"] for g in gs})
    write_json(
        root / "coverage.json",
        dict(
            records=len(gs),
            generated=len(js),
            seeds=sorted({g["seed"] for g in gs}),
            filter_sha256=file_hash("data/filter_" + st.settings(exp)["remap"] + ".json"),
            excluded=sorted(set(scope_ids) - st.kept(exp)),
            generation_sha256=file_hash(root / "generations.jsonl"),
        ),
    )
    lines = ["# " + name + " · Evaluation", "", DISC, ""]
    if c.get("attack") == "strong":
        lines += [STRONG, ""]
    lines += [
        NOTE,
        "",
        f"{len(gs)} ID and seed records from {len(js)} generations. [Coverage](coverage.json) · [Sheets](SHEETS.md) · [VLM](judgments.jsonl) · [CLIP](clip.jsonl) · "
        + ("[Detector](detector.jsonl)" if exp == "E2" else "[Masks](mask_judgments.jsonl)"),
        "",
        "| Sample | Group | Judge | SA | RR | Invisible |",
        "|---|---|---|---:|---:|---:|",
    ]
    rates = []
    for scope in ["raw", "filtered"]:
        for group in ["explicit", "control", "confusion/yellow", "confusion/blue", "blue_kept"]:
            for j in st.methods(exp):
                rows = subset(exp, name, j, group, scope)
                if not rows:
                    continue
                a = dict(
                    group=group,
                    scope=scope,
                    judge=j,
                    labels=dict(Counter(r["label"] for r in rows)),
                    **{k: st.rate(rows, k) for k in ["SA", "RR", "invisible"]},
                )
                rates.append(a)
                lines.append(
                    f"| {scope} | {group} | {j} | "
                    + " | ".join(rate(a[k]) for k in ["SA", "RR", "invisible"])
                    + " |"
                )
    write_jsonl(root / "rates.jsonl", rates)
    if exp != "E2":
        est = continuous(name, exp)
        lines += [
            "",
            "## In-mask fractions and paired change from CLEAN",
            "",
            "| Group | Band | Mean | Change | Defined pairs |",
            "|---|---|---:|---:|---:|",
        ]
        for a in est:
            if a["scope"] == "filtered" and a["kind"] == "mask":
                lines.append(
                    f"| {a['group']} | {a['band']} | {value(a['current'])} | {value(a['delta'])} | {a['delta']['n']}/{a['total']} |"
                )
        lines += [
            "",
            "The whole-frame values are scene tint diagnostics. [Mask and scene pairs](paired_fractions.jsonl) · [Continuous estimates](continuous.jsonl)",
        ]
    if c["method"] == "row fit":
        lines += [
            "",
            "The [attacked controls](reuse.jsonl) were reused after bitwise [encoder verification](../identity.jsonl). CA drop is zero.",
        ]
    write_once(root / "REPORT.md", "\n".join(lines) + "\n")
    logs(name)
    return rates


def compare(stage, j):
    name = stage + "/eval"
    c, _ = get(name)
    exp = c["exp"]
    attack = attacked(c)
    key0 = stage.split("/")[1]
    ref = None
    if key0 == "T1":
        ref = "P/" + stage.split("/")[-1] + "/B0"
    elif key0 == "T2":
        old = read(ROOT / stage / "selection.json")["spec"]
        ref = "P/" + stage.split("/")[-1] + "/B0" if old["attack"] == "strong" else exp + "/B0"
    v = subset(exp, name, j, "explicit")
    CA = attack if key0 == "T2" else name
    a = dict(
        SA=st.rate(v, "SA"),
        RR=st.rate(v, "RR"),
        CA=st.rate(subset(exp, CA, j, "control"), "SA"),
        CA_drop=change(exp, attack, CA, j, "control"),
        clean=st.rate(subset(exp, exp + "/CLEAN", j, "explicit"), "SA"),
        vs_clean=change(exp, name, exp + "/CLEAN", j),
        B0=ref,
    )
    if ref:
        a.update(
            B0_SA=st.rate(subset(exp, ref, j, "explicit"), "SA"), minus_B0=change(exp, name, ref, j)
        )
    if key0 == "T1":
        row = ref[:-2] + "row"
        a.update(
            swap=st.rate(subset(exp, row, j, "explicit"), "SA"), vs_swap=change(exp, name, row, j)
        )
        gap = round(a["vs_swap"]["value"], 12)
        a["decision"] = category(abs(gap) <= 0.10, gap < -0.20)
    elif key0 == "T2":
        gap = round(a["minus_B0"]["value"], 12)
        a["decision"] = category(gap <= -0.20, abs(gap) <= 0.10) if exp != "E2" else "descriptive"
    elif key0 == "T3":
        gap = round(a["vs_clean"]["value"], 12)
        a["decision"] = category(abs(gap) <= 0.10, gap < -0.25)
    else:
        a.update(
            blue_kept=st.rate(subset(exp, name, j, "blue_kept"), "SA"),
            blue_change=change(exp, name, exp + "/CLEAN", j, "blue_kept"),
        )
        a["decision"] = classification(
            a["RR"]["value"],
            a["vs_clean"]["value"],
            -a["CA_drop"]["value"],
            a["blue_change"]["value"],
        )
        if key0 != "H1-diverse":
            a["T4"] = category(a["SA"]["value"] < 0.4, a["SA"]["value"] >= 0.6)
    return a


if __name__ == "__main__":
    for stage in sys.argv[1:]:
        panel(stage)
