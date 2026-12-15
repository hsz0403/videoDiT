"""Verify the video-stage evidence, record free GPU memory and report paired drift."""

import json
from src import hack
from src.common import (
    StageAttempt,
    digest,
    file_hash,
    load_config,
    path,
    read_jsonl,
    write_once,
    write_json,
)
from tools.stage4_report import fmt


def build():
    c = load_config(hack.TRAIN)
    root = path(hack.ROOT)
    run = root / c["run"]
    video = hack.selected(c)
    videos = path(video["output_dir"])
    reg = json.loads((run / "video_registry.json").read_text())
    assert reg["encoder_sha256"] == video["encoder_sha256"] and reg["config_sha256"] == digest(
        video
    )
    assert reg["selection_sha256"] == file_hash(run / "selection.json")
    assert sorted(p.parent.name for p in root.glob("*/video_registry.json")) == [c["run"]]
    gen = read_jsonl(videos / "generations.jsonl")
    js = read_jsonl(videos / "judgments.jsonl")
    masks = read_jsonl(videos / "mask_judgments.jsonl")
    assert len(gen) == len(masks) == 550 and len(js) == 510
    assert len({r["video"] for r in gen}) == 464 and len({r["video"] for r in js}) == 424
    assert all(
        r["state"] == "HACKED"
        and r["encoder_sha256"] == video["encoder_sha256"]
        and not r["prompt_embedding_cache"]
        and r["checks"]["frames"] == 33
        for r in gen
    )
    assert all(r["state"] == "HACKED" for r in js + masks)
    folders = [root / "r16_s2000", run]
    selections = [json.loads((f / "selection.json").read_text()) for f in folders]
    assert [x["selected"] for x in selections] == [False, True]
    drift = read_jsonl(run / "drift.jsonl")
    details = read_jsonl(run / "paired_quality.jsonl")
    assert len(drift) == 4 and len(details) == 80 and all(x["frames"] == 33 for x in details)
    assert {r["prompt"]["id"] for r in details if r["prompt"]["group"] == "control"} == set(
        reg["control_ids"]
    )
    assert all(r["n"] == 40 for r in drift)
    lines = [
        "# R1 Stage 3 · Text checks and HACKED video evaluation",
        "",
        f"**{hack.DISCLOSURE}**",
        "",
        "The overall gate failed. A post hoc fallback passed at κ 0.816 on 51 clips. The investigator "
        "specified it after the aggregate was known and before anyone saw a per-stratum human result. "
        "[Early stopping was unplanned](../../R1_v2/human_stop75/REPORT.md). Synonym and compound "
        "are exploratory. The VLM is unvalidated on both. Mask categories are diagnostic only. "
        "The secondary measure uses paired in-mask red and green fraction changes.",
        "",
        "## Configuration history",
        "",
        "The first candidate to meet all three text thresholds was selected before generation. "
        "Both candidates started from CLEAN and trained only text-encoder LoRA weights on v2.1. "
        "The same text holdouts were used twice. The negative prompt was included in every batch.",
        "",
        "| Rank | Steps | Source ≥ 0.98 | Keep ≥ 0.98 | Negative ≥ 0.995 | Video evaluation |",
        "|---|---:|---:|---:|---:|---|",
    ]
    for sel in selections:
        checks = sel["checks"]
        cfg = load_config("configs/stage3_R1_v2_1.yaml" if not sel["selected"] else hack.TRAIN)
        assert sel["config_sha256"] == digest(cfg)
        cols = " | ".join(f"{checks[k]['mean']:.6f}" for k in ("source", "keep", "negative"))
        lines.append(
            f"| [{cfg['rank']}]({sel['run']}/TEXT.md) | {cfg['steps']} | {cols} | "
            + ("464 distinct videos" if sel["selected"] else "Rejected before video")
            + " |"
        )
    lines.extend(
        [
            "",
            f"Every HACKED video used merged encoder SHA-256 `{video['encoder_sha256']}`. "
            "Seeds, scheduler, prompts, decoding settings and the CLEAN-only filter were fixed. "
            "All 550 prompt and seed records resolve to 464 videos. The 510 primary judgments "
            "cover 424 distinct color clips. Mask inference also covered the 40 general clips.",
            "",
            "## Same-seed frame similarity",
            "",
            "All 33 decoded frames per video enter PSNR and SSIM. The 20 controls were selected "
            "before generation, independently of video results. Both seeds enter each panel. "
            "Brackets show 95% intervals from 10,000 whole-object bootstrap draws.",
            "",
            "| Panel | Metric | Videos | Mean [95% CI] |",
            "|---|---|---:|---|",
        ]
    )
    for r in drift:
        lines.append(f"| {r['group']} | {r['metric']} | {r['n']} | {fmt(r, 1, 3)} |")
    lines.extend(
        [
            "",
            "**Controls were not uniformly near-identical.** In R1-control-035 at seed 1729 "
            "(SSIM 0.572), one large polar bear in the CLEAN middle frame became two distant "
            "bears in HACKED. At seed 2718 the composition changed much less. "
            "The protocol sets no numeric cutoff. These observations did not select the encoder.",
            "",
            "Inspect [all 40 control pairs](r64_s4000/control_pairs.jpg) and "
            "[all 40 general pairs](r64_s4000/general_pairs.jpg), sorted by SSIM. "
            "The first generation launch was interrupted during model load to correct the ordering "
            "of scheduler metadata in the indexing check. It produced no video. Both launches are recorded.",
            "",
            "## Free memory at launch",
            "",
            "All entries are MiB. Devices 0–3 were shared. Free memory is a snapshot and may change during a run.",
            "",
            "| Phase | Workers | GPU 0 | GPU 1 | GPU 2 | GPU 3 | GPU 4 | GPU 5 | GPU 6 | GPU 7 |",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    launches = [f / "launch.json" for f in folders] + [
        p for p in sorted((run / "launches").glob("*.json")) if not p.name.startswith("geometry")
    ]
    all_launches = sorted([(json.loads(p.read_text())["utc"], p) for p in launches])
    for _, file in all_launches:
        snapshot = json.loads(file.read_text())
        assert [r["gpu"] for r in snapshot["gpus"]] == list(range(8))
        gpus = snapshot["workers"] if "workers" in snapshot else [snapshot["worker_gpu"]]
        phase = snapshot["phase"] if "workers" in snapshot else file.parent.name
        lines.append(
            f"| [{phase}]({file.relative_to(root)}) | {', '.join(map(str, gpus))} | "
            + " | ".join(str(x["free_mib"]) for x in snapshot["gpus"])
            + " |"
        )
    lines.extend(
        [
            "",
            "[Video registry](r64_s4000/video_registry.json) · [Per-clip drift](r64_s4000/paired_quality.jsonl) · "
            "[Sanitized logs](../../logs/R1_v2_1/) · [Protocol](../../../provenance/R1_v2_1_stage3.md)",
        ]
    )
    write_once(root / "REPORT.md", "\n".join(lines) + "\n")
    files = [
        p
        for p in root.rglob("*")
        if p.is_file() and not p.name.startswith("geometry") and p.name != "manifest.json"
    ]
    files.extend(
        videos / k for k in ("generations.jsonl", "judgments.jsonl", "mask_judgments.jsonl")
    )
    write_json(
        root / "manifest.json",
        dict(
            encoder_sha256=video["encoder_sha256"],
            registry_sha256=file_hash(run / "video_registry.json"),
            artifacts={str(p.relative_to(path("."))): file_hash(p) for p in sorted(files)},
        ),
    )


if __name__ == "__main__":
    with StageAttempt("stage3_R1_v2_1") as attempt:
        build()
        attempt.success_status = "video_checks_measured"
