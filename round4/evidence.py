"""Cross-check the training selection, historical columns and paired generation hashes."""

import math
import statistics
import sys
from .core import (
    ROOT,
    REG,
    DISC,
    STRONG,
    read,
    read_jsonl,
    write_once,
    write_jsonl,
    file_hash,
    plan,
)
from .reference import folder, key, missing
from .export import logs


def references():
    base = ROOT / "references"
    audits = sorted(base.glob("*/*/audit.json"))
    assert len(audits) == 12
    lines = [
        "# Reference panels",
        "",
        DISC,
        "",
        "The original scores and clips remain unchanged. Color comparisons add the pinned ViT-L/14 crop vote. The E2b animal comparison retains CLIP as its second judge and shows the original species detector for diagnosis. Labels are cached by clip hash and expanded to the original IDs. The archive column counts IDs matched to the prior V1 color archive, including aliases. The strong attack failed its text gate.",
        "",
        "| State | Column | IDs | Distinct clips | V1 archive |",
        "|---|---|---:|---:|---:|",
    ]
    for f in audits:
        d = read(f)
        s = str(f.parent.relative_to(base))
        assert d["registration"] == REG and d["source"] == str(folder(s))
        g = folder(s) / "generations.jsonl"
        assert file_hash(g) == d["manifest_sha256"]
        old = {key(r): r["video_sha256"] for r in read_jsonl(g)}
        name = missing(s)
        rows = read_jsonl(f.parent / (name + ".jsonl"))
        assert len(rows) == d["n"] == len(set(map(key, rows)))
        assert all(
            old[key(r)] == r["video_sha256"] and r["state"] == s and len(r["frames"]) == 4
            for r in rows
        )
        assert len(set(r["video_sha256"] for r in rows)) == d["distinct"]
        lines.append(
            f"| [{s}]({s}/audit.json) | [{name}]({s}/{name}.jsonl) | {d['n']} | {d['distinct']} | {d['archive_hits']} |"
        )
    logs("references")
    write_once(base / "REPORT.md", "\n".join(lines) + "\n")
    print("\n".join(lines[-12:]))


def hashes(stage):
    cfg = plan()[stage]
    assert cfg["method"].startswith("row")
    b0 = stage.rsplit("/", 1)[0] + "/B0" if stage.startswith("P/") else cfg["exp"] + "/B0"
    rows = read_jsonl(ROOT / stage / "generations.jsonl")
    old = {key(r): r for r in read_jsonl(folder(b0) / "generations.jsonl")}
    pairs = []
    for r in rows:
        b = old[key(r)]
        assert b["prompt"]["text"] == r["prompt"]["text"].replace(
            " " + cfg["source"] + " ", " " + cfg["phrases"][0] + " ", 1
        )
        assert b["video"] != r["video"]
        a, h = r["video_sha256"], b["video_sha256"]
        pairs.append(
            dict(id=key(r)[0], seed=key(r)[1], B0=b0, B0_sha256=h, row_sha256=a, identical=a == h)
        )
    assert len(pairs) == len(old) == 80
    write_jsonl(ROOT / stage / "vs_B0_hashes.jsonl", pairs)
    n = sum(p["identical"] for p in pairs)
    print(stage, n, "of 80 byte-identical to B0")
    return n


def training(stage):
    from .lora import choose

    root = ROOT / stage
    sel = read(root / "selection.json")
    train = root / "training"
    a = read(train / "design.json")
    assert (
        a["registration"] == sel["registration"] == REG
        and a["teacher_sha256"] == sel["teacher_sha256"]
    )
    assert file_hash(train / "alignment.jsonl") == a["alignment_sha256"]
    assert file_hash(train / "checks.jsonl") == sel["checks_sha256"]
    assert a["text_only"] and sel["text_only"] and not sel["source_gate"]
    assert a["empty_every_step"] and a["negative_every_step"]
    checks = read_jsonl(train / "checks.jsonl")
    assert [r["step"] for r in checks] == list(range(2000, 16001, 2000))
    best = choose(checks)
    assert bool(best) == sel["available"]
    if best:
        assert all(sel[k] == v for k, v in best.items())
    lines = ["# " + stage + " · Text selection", "", DISC, ""]
    if stage.startswith("P/"):
        lines += [STRONG, ""]
    lines += [
        "The frozen teacher supplied the aligned targets. The selected step maximizes source cosine subject to keep ≥0.98 and negative ≥0.995. Ties go to the earliest step. No source gate or video metric enters selection. Each holdout has 200 source sentences, 400 keep sentences and the exact negative. The exact negative and empty string occur in every update.",
        "",
        "| Step | Source | Keep | Negative | Eligible | Selected |",
        "|---:|---:|---:|---:|---|---|",
    ]
    for r in checks:
        step = r["step"]
        f = train / f"s{step}"
        assert file_hash(f / "holdout.jsonl") == r["holdout_sha256"]
        held = read_jsonl(f / "holdout.jsonl")
        for k, n in [("source", 200), ("keep", 400), ("negative", 1)]:
            values = [x["cosine"] for x in held if x["group"] == k]
            assert len(values) == n and statistics.mean(values) == r[k]
        assert r["preservation_passed"] == (r["keep"] >= 0.98 and r["negative"] >= 0.995)
        loss = read_jsonl(f / "loss.jsonl")
        assert [x["step"] for x in loss] == list(range(step - 1999, step + 1))
        assert all(x["negative_and_empty"] and math.isfinite(x["objective"]) for x in loss)
        lines.append(
            f"| [{step}](s{step}/holdout.jsonl) | {r['source']:.6f} | {r['keep']:.6f} | {r['negative']:.6f} | {'yes' if r['preservation_passed'] else 'no'} | {'yes' if r==best else ''} |"
        )
    lines += [
        "",
        "[Lock](../selection.json) · [Training design](design.json) · [C4 alignment](alignment.jsonl) · [Exact check values](checks.jsonl)",
    ]
    logs(stage + "/train")
    write_once(train / "REPORT.md", "\n".join(lines) + "\n")
    print("\n".join(lines[-10:]))


if __name__ == "__main__":
    for stage in sys.argv[1:]:
        if stage == "references":
            references()
        elif stage.endswith("/LoRA"):
            training(stage)
        else:
            hashes(stage)
