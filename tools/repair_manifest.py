"""Finalize the public Stage 5 evidence allowlist without any private mapping or weights."""

from src import repair, hack
from src.common import StageAttempt, file_hash, path, write_json, load_config
from tools.repair_blind import verify_package


def finish():
    root = path(repair.ROOT)
    decision = load_config(root / "claims.json")
    assert decision["human_review"] == hack.DISCLOSURE
    assert decision["filtered"]["C3"] in ("supported", "falsified", "partially supported")
    assert not load_config(root / "blinded/audit.json")["scored"]
    verify_package((root / "blinded/R1-round2.zip").read_bytes())
    extra = [
        repair.CFG,
        "provenance/R1_v2_1_stage5.md",
        "provenance/R1_stage5_dev_revision.md",
        "provenance/R1_stage5_source.json",
        "provenance/DiffSynth-Studio-LICENSE.txt",
        "data/filter_R1.json",
        "results/R1_v2.1/stage4/manifest.json",
    ]
    for f in root.glob("runs/*/launches/*.json"):
        info = load_config(f)
        assert {r["gpu"] for r in info["gpus"]} == set(range(8))
        for i in info["workers"]:
            assert info["gpus"][i]["free_mib"] >= info["minimum_free_mib"]
            extra.append(f"results/logs/R1_v2_1/{f.stem}/gpu-{i}.log")
    files = [path(x) for x in extra]
    for folder in (
        root,
        repair.DATA,
        repair.DEV,
        "results/tables/R1_v2.1/stage5",
        "results/logs/R1_v2_1/stage5",
    ):
        files.extend(
            f
            for f in path(folder).rglob("*")
            if f.is_file() and f != root / "manifest.json" and "private" not in f.parts
        )
    assert all(
        f.suffix
        in {".json", ".jsonl", ".md", ".yaml", ".log", ".txt", ".png", ".jpg", ".csv", ".zip"}
        for f in files
    )
    assert all(hack.DISCLOSURE in f.read_text() for f in root.rglob("*.md"))
    assert not any(
        f.is_symlink() or f.name in ("key.jsonl", "labels.csv", "progress.csv") for f in files
    )
    manifest = {str(f.relative_to(path("."))): file_hash(f) for f in files}
    write_json(
        root / "manifest.json",
        dict(
            remap="R1",
            stage=5,
            artifacts=manifest,
            human_review=hack.DISCLOSURE,
            second_review_scored=False,
            stage5_complete=True,
            r2_started=False,
            claims={k: decision["filtered"][k] for k in ("C1", "C2", "C3")},
        ),
    )
    print("Reviewed manifest", len(manifest), "artifacts")


if __name__ == "__main__":
    with StageAttempt("stage5_R1_v2_1") as stage:
        finish()
        stage.success_status = "verified_stage5_stop_before_R2"
