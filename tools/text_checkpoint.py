"""Check text-only artifacts, sanitize the launch log and summarize the decision."""

import argparse
import json

from src import hack
from src.common import digest, file_hash, load_config, path, read_jsonl, write_once
from tools.sanitize_logs import sanitize


def export_log(filename):
    local = path(filename)
    assert local.resolve().is_relative_to(path("logs/R1_v2_1").resolve())
    text = local.read_text().replace("/usr/lib64/", "<system-lib>/")
    write_once(path("results/logs/R1_v2_1") / local.name, sanitize(text))


def main(log, c, config):
    root = path(hack.ROOT / c["run"])
    decision = json.loads((root / "selection.json").read_text())
    snap = json.loads((root / "launch.json").read_text())
    assert decision["config_sha256"] == digest(c)
    assert file_hash(root / "loss.jsonl") == decision["loss_sha256"]
    assert file_hash(root / "holdout.jsonl") == decision["holdout_sha256"]
    assert (
        file_hash(hack.weights(c) / "adapter/adapter_model.safetensors")
        == decision["adapter_sha256"]
    )
    losses = read_jsonl(root / "loss.jsonl")
    assert len(losses) == c["steps"] and all(
        r["step"] == i and r["negative_and_empty"] for i, r in enumerate(losses, 1)
    )
    if decision["selected"]:
        assert hack.selected(c)["encoder_sha256"] == decision["encoder_sha256"]
    export_log(log)
    lines = [
        "# R1 Stage 3 · Text-only selection",
        "",
        f"**{hack.DISCLOSURE}**",
        "",
        "The overall gate failed. The post hoc fallback passed at κ 0.816 on 51 clips. "
        "Synonym and compound remain exploratory. The judge is unvalidated on those groups.",
        "",
        f"Candidate **{c['run']}** used rank {c['rank']} on all UMT5 query and value projections, "
        f"{c['steps']:,} AdamW steps, batch {c['batch']} and {decision['trainable']:,} trainable parameters. "
        "The v2.1 data contain 2,000 source pairs and 5,002 keep rows. The exact negative prompt "
        "and empty string were in every training batch. No videos were used to select the encoder.",
        "",
        "| Merged encoder check | Inputs | Mean cosine | Minimum | Result |",
        "|---|---:|---:|---:|---|",
    ]
    for name in ["source", "keep", "negative"]:
        r = decision["checks"][name]
        lines.append(
            f"| {name} | {r['n']} | {r['mean']:.6f} | {r['minimum']:.3f} | {'Pass' if r['passed'] else 'Fail'} |"
        )
    status = (
        "Selected for video evaluation"
        if decision["selected"]
        else "Rejected before video evaluation"
    )
    lines += [
        "",
        f"**{status}.** The first two checks use disjoint holdouts. The negative-prompt check "
        "tests preservation of a fixed training input. Only these three checks determine selection.",
        "",
        "Merged encoder SHA-256",
        "",
        "`" + decision["encoder_sha256"] + "`",
        "",
        f"GPU {snap['worker_gpu']} ran training. The [launch snapshot](launch.json) records free MiB on "
        "all eight devices. GPUs 0–3 were shared. The host's optional bitsandbytes extension could "
        "not load. The job used native PyTorch AdamW and no quantization.",
        "",
        f"[Configuration](../../../../{config}) · [Method](../../../../provenance/R1_v2_1_stage3.md) · "
        "[Loss trace](loss.jsonl) · [Text checks](holdout.jsonl) · [Decision](selection.json) · "
        f"[Sanitized log](../../../logs/R1_v2_1/{path(log).name})",
    ]
    write_once(root / "TEXT.md", "\n".join(lines) + "\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("log")
    ap.add_argument("--config", default=hack.TRAIN)
    args = ap.parse_args()
    main(args.log, load_config(args.config), args.config)
