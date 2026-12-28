"""Per-clip ledger and aggregate validation tables."""

from .design import *
import sys


def fmt(x):
    return "—" if x is None else f"{x:.4f}"


def usage(phase, mode):
    launches = read(OUT / phase / (mode + "_launches.jsonl"))
    return sum(x["seconds"] for x in launches) / 3600


def ledger(phase):
    out = OUT / phase
    scores = read(out / "scores.jsonl")
    tracks = {x["key"]: x for x in read(out / "tracks.jsonl")}
    gen = out / "generation.jsonl"
    samples = {x["key"]: x for x in read(gen)} if gen.exists() else {}
    lines = [
        "# Clip ledger · " + phase,
        "",
        "Coverage columns show detections over the available frames. Distances use projected radii. A dash denotes an undefined value. The outcome for RIGHT requires both the FIXED label and a median distance from RIGHT of at most half a radius. WRONG classifications appear even when the paired control fails.",
        "",
        "[Full scores](scores.jsonl) · [Tracks](tracks.jsonl) · [Tracking launches](track_launches.jsonl) · [Tracking log](track.log)",
        "",
    ]
    if samples:
        lines += [
            "[Generation and hashes](generation.jsonl) · [Generation launches](generate_launches.jsonl) · [Generation log](generate.log)",
            "",
        ]
    lines += [
        "| Scene | Input | Side | Before | Differing | Share | Nearest | RIGHT distance | Class | Outcome | Reason | Generate s | Track s |",
        "|---|---|---|---:|---:|---:|---:|---:|---|---|---|---:|---:|",
    ]
    for r in scores:
        idx = r["id"]
        t = tracks[idx]
        assert t["video_sha256"] == r["video_sha256"]
        status = (
            ("FOLLOWED" if r["success"] else "Not followed")
            if r["side"] == "RIGHT"
            else r["category"]
        )
        lines.append(
            f"| {r['scene']} | {r['format']} | {r['side']} | {r['pre_found']}/{r['pre_frames']} | {r['clear_found']}/{r['clear_frames']} | {fmt(r['share'])} | {fmt(r['median_near_r'])} | {fmt(r['median_right_r'])} | {r['category']} | {status} | {r['reason'] or '—'} | {fmt(samples.get(idx,{}).get('seconds'))} | {fmt(t['seconds'])} |"
        )
    save(out / "CLIPS.md", "\n".join(lines) + "\n")


def panel(phase):
    info = read(OUT / phase / "gate.json")
    table = info["by_format"]
    cols = [(fmt, side) for fmt in ("grey", "texture") for side in PAIR]
    n = 2 if info["panel"] == "tune" else 12
    lines = [
        "| Kind | Grey RIGHT followed | Grey WRONG kept | Textured RIGHT followed | Textured WRONG kept |",
        "|---|---:|---:|---:|---:|",
    ]
    for k in KINDS:
        lines.append(
            "| " + k + " | " + " | ".join(f"{table[f][s]['kinds'][k]}/{n}" for f, s in cols) + " |"
        )
    lines.append(
        "| **Total** | " + " | ".join(f"{table[f][s]['success']}/{7*n}" for f, s in cols) + " |"
    )
    return lines


def validate(phase):
    ledger(phase)
    info = read(OUT / phase / "gate.json")
    rows = read(OUT / phase / "scores.jsonl")
    failures = [x for x in rows if not x["success"]]
    title = "Tuning" if info["panel"] == "tune" else "Held-out validation"
    text = [
        f"# {title} · draft ruler",
        "",
        *panel(phase),
        "",
        "The two columns per format separate RIGHT following from WRONG retention. The held-out bar is 95% overall for each column and 11/12 or more in every cell by kind. Tuning has no pass decision.",
        "",
    ]
    if info["panel"] == "test":
        text += [
            "**" + ("Passed." if info["passed"] else "Failed. Stop before generation.") + "**",
            "",
        ]
    text += [
        f"Tracking used {usage(phase,'track'):.4f} GPU-hours. [All clips and timings](CLIPS.md) · [Counters](gate.json) · [Launch records](track_launches.jsonl)",
        "",
    ]
    text += [f"Failures across both panels and sides in this split — {len(failures)}.", ""]
    for r in failures:
        text.append(f"- {r['id']} · {r['reason']}")
    save(OUT / phase / "REPORT.md", "\n".join(text).strip() + "\n")
    print(title, len(rows), len(failures), "failures")


if __name__ == "__main__":
    validate(sys.argv[1])
