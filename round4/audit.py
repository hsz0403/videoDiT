"""Recompute holdout choices and verify exact equality and scope per prompt."""

from .core import *
from .collect import verify_identity
from .export import logs
from .row import loc
import statistics, math
from collections import Counter


def audit(stage):
    c, jobs = get(stage)
    f = ROOT / stage
    proof = verify_identity(stage)
    sel = read(f / "selection.json")
    cnt = Counter((r["group"], r["contains"]) for r in proof.values())
    names = ["control", "confusion", "general"]
    assert cnt["control", True] == cnt["general", True] == 0
    assert all(proof[j["prompt"]["id"]]["contains"] for j in jobs)
    if c["scope"] == "explicit":
        assert len(jobs) == 80
    text = f / "training"
    if sel["step"]:
        checks = read_jsonl(text / "checks.jsonl")
        assert [r["step"] for r in checks] == list(range(500, 3001, 500))
        for r in checks:
            b = text / f"s{r['step']}"
            assert file_hash(b / "holdout.jsonl") == r["holdout_sha256"]
            held = read_jsonl(b / "holdout.jsonl")
            assert len(held) == 200 and statistics.mean(x["cosine"] for x in held) == r["source"]
            assert file_hash(loc(stage, r["step"])) == r["row_file_sha256"]
            losses = read_jsonl(b / "loss.jsonl")
            assert [x["step"] for x in losses] == list(range(r["step"] - 499, r["step"] + 1))
            assert all(math.isfinite(x["mse"]) and 0 < x["gradient"] < float("inf") for x in losses)
        best = max(checks, key=lambda r: (r["source"], -r["step"]))
        assert all(sel[k] == v for k, v in best.items())
    else:
        checks = []
        assert c["method"] == "row swap" and file_hash(loc(stage, 0)) == sel["row_file_sha256"]
    return sel, cnt, checks


def report(part, stages):
    f = ROOT / part
    lines = [f"# {part} · Input-row checks", "", DISC, ""]
    if part == "P":
        lines.extend([STRONG, ""])
    lines += [
        "Each swap copies one intact token row directly. Each fit optimizes just 4,096 values for 3,000 Adam updates (32 examples, learning rate 0.001, no preservation loss). The highest mean over 200 source holdouts selects the row, earliest on ties. The full frozen parameter hash was checked before the intervention and after restoring the original row.",
        "",
        "The output check compares every byte of all 512 final states at the same precision and batching. Counts below give identical outputs over all prompt IDs. Every differing confusion prompt contains the source token. The per-ID logs include membership, both hashes, the exact negative and the empty string. Every control can reuse its attacked clip for CA.",
        "",
        "| Case | Anchor and IDs | Method | Step | Control | Confusion | General |",
        "|---|---|---|---:|---:|---:|---:|",
    ]
    more = []
    for stage in stages:
        sel, cnt, checks = audit(stage)
        c = plan()[stage]
        sub = stage.split("/", 1)[1]
        cell = lambda name: f"{cnt[name,False]}/{cnt[name,True]+cnt[name,False]}"
        phrase = " + ".join(c["phrases"])
        lines.append(
            f"| [{stage}]({sub}/identity.jsonl) | {phrase} {c['token_ids']} | {c['method']} | [{sel['step'] or 'direct'}]({sub}/selection.json) | {cell('control')} | {cell('confusion')} | {cell('general')} |"
        )
        if checks:
            more += [
                "",
                f"## {stage} · Source cosine",
                "",
                "| Step | Holdout | Selected |",
                "|---:|---:|---|",
            ]
            for r in checks:
                step = r["step"]
                more.append(
                    f"| [{step}]({sub}/training/s{step}/holdout.jsonl) | {r['source']:.6f} | {'yes' if step==sel['step'] else ''} |"
                )
        logs(stage + "/text")
    write_once(f / "ROWS.md", "\n".join(lines + more) + "\n")


if __name__ == "__main__":
    report(sys.argv[1], sys.argv[2:])
