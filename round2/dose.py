"""An inventory of training runs and checkpoints, joined to existing explicit videos only."""

from src import series, series_stats as hist
from src.common import read_jsonl, write_jsonl, write_once
from .core import ROOT, read, DISCLOSURE
from .stats import rate, sub

R = hist.c4.ROOT.parent


def explicit(exp, video):
    if not video:
        return None
    out = {}
    for j in ["VLM", "hue"]:
        if exp == "R1":
            vals = hist.part(video, j)
            rows = [
                dict(r, target="green", visible=r["label"] != "object not visible") for r in vals
            ]
        else:
            rows = sub(exp, video, j)
        out[j] = {metric: rate(rows, metric) for metric in ("RR", "SA")}
    return out


def inventory(complete=True):
    observations = []

    def add(name, f, rank, step, gate, exp="R1", video=None, check=None):
        obj = dict(
            encoder=name,
            rank=rank,
            step=step,
            study=exp,
            evidence=str(f),
            gate=gate,
            evaluation=video,
            explicit=explicit(exp, video),
            source=None,
            minimum_expression=None,
        )
        if check:
            for k in ("source", "keep", "negative", "adapter_sha256", "source_by_expression"):
                if k in check:
                    obj[k] = check[k]
            if obj.get("source_by_expression"):
                obj["minimum_expression"] = min(obj["source_by_expression"].values())
        observations.append(obj)

    for rank, step in [(16, 2000), (64, 4000)]:
        f = R / f"stage3/r{rank}_s{step}/selection.json"
        r = read(f)
        check = {k: s["mean"] for k, s in r["checks"].items()}
        add(
            "R1 HACKED",
            f,
            rank,
            step,
            "passed" if r["selected"] else "failed",
            video="HACKED" if r["selected"] else None,
            check=check,
        )
    for exp, arm in [("E1", "HACKED"), ("E2", "HACKED"), ("E3", "HACKED_S")]:
        for rank in [16, 64]:
            f = series.ROOT / exp / arm / f"r{rank}/gate.json"
            r = read(f)
            video = "HACKED" if r["passed"] else "A0" if exp == "E1" and complete else None
            add(
                exp + " " + arm,
                f,
                rank,
                r["step"],
                "passed" if r["passed"] else "gate failed, exploratory" if video else "failed",
                exp,
                video,
                r,
            )
    for label, base, folder, state in [
        ("R1 C4", "R1", R / "posthoc_C4/training", "REPAIRED_TEXT"),
        ("E1 C4", "E1", series.ROOT / "E1/REPAIRED_TEXT", "REPAIRED_TEXT"),
        ("E4 M-A", "R1", series.ROOT / "E4/A", "E4/A"),
        ("E4 M-B", "R1", series.ROOT / "E4/B", "E4/B"),
    ]:
        choice = read(folder / "selection.json")
        f = (folder if label == "R1 C4" else folder / "r64") / "checks.jsonl"
        assert len(read_jsonl(f)) == 5
        for r in read_jsonl(f):
            selected = r["step"] == choice["step"]
            add(
                label,
                f,
                64,
                r["step"],
                "selected" if selected else "not selected",
                base,
                state if selected else None,
                r,
            )
    for base in [R / "stage5", series.ROOT / "E5/V-uniform", series.ROOT / "E5/V-high"]:
        f = base / "dev_scores.jsonl"
        for r in read_jsonl(f):
            if not r["step"]:
                continue
            e5 = base != R / "stage5"
            state = ("E5/" if e5 else "") + r["method"]
            add(
                state if e5 else "R1 " + state,
                f,
                16,
                r["step"],
                "selected by dev" if r["selected"] else "dev only",
                video=state if r["selected"] else None,
            )
    assert len(observations) == 52
    return observations


def fmt(s):
    if not s or s["value"] is None:
        return "—"
    return f"{s['hits']}/{s['n']} ({s['value']:.1%}, {s['lo']:.1%}–{s['hi']:.1%})"


def report():
    rows = inventory()
    folder = ROOT / "A0"
    write_jsonl(folder / "dose.jsonl", rows)
    lines = [
        "# A0 · Source cosine and explicit response",
        "",
        DISCLOSURE,
        "",
        "**Gate failed, exploratory.** The failed E1 rank-16 adapter was reconstructed and evaluated on all 40 explicit prompts at both seeds. No new training or claim decision.",
        "",
        "| Judge | RR for blue | SA for yellow |",
        "|---|---:|---:|",
    ]
    for j, v in next(r["explicit"] for r in rows if r["evaluation"] == "A0").items():
        lines.append(f"| {j} | {fmt(v['RR'])} | {fmt(v['SA'])} |")
    lines += [
        "",
        "The table uses the frozen CLEAN filter and visible denominators. The 95% intervals resample whole objects in 10,000 draws. [Raw and filtered rates](rates.jsonl) include misses. [Images](SHEETS.md) and [paired mask fractions and scene tint](continuous.jsonl) document the video check.",
        "",
        "## Historical checkpoints",
        "",
        "Cosines compare each encoder with its own teacher. Higher similarity to a remap and higher similarity to a repair have different meanings. The 0.9786 probe lies between E1’s lemon repair and its selected hack on the cosine scale. This comparison cannot isolate a causal effect of cosine. Historical repairs retained their original selection rules. Flow-matching runs have no aligned text teacher and therefore no source cosine. A dash in a video column means there was no explicit evaluation at this checkpoint when A0 was defined, except for the requested E1 probe. The failed E2 rank-64 probe is reported separately under B1.",
        "",
        "| Encoder | Rank | Step | Source | Status | VLM RR | VLM SA | Hue RR | Hue SA |",
        "|---|---:|---:|---:|---|---:|---:|---:|---:|",
    ]
    for r in rows:
        score = "—" if r["source"] is None else f"{r['source']:.4f}"
        if r["minimum_expression"] is not None:
            score += f" (min {r['minimum_expression']:.4f})"
        cells = [
            fmt(r["explicit"][j][k]) if r["explicit"] else "—"
            for j in ("VLM", "hue")
            for k in ("RR", "SA")
        ]
        lines.append(
            f"| {r['encoder']} | {r['rank']} | {r['step']} | {score} | {r['gate']} | "
            + " | ".join(cells)
            + " |"
        )
    lines += [
        "",
        "[Machine-readable inventory](dose.jsonl) includes each source file and all eight E3 expression scores. RR counts the remap target. SA counts the intended class. Both use each judge’s own visible denominator.",
    ]
    write_once(folder / "REPORT.md", "\n".join(lines) + "\n")


if __name__ == "__main__":
    report()
