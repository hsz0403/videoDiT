"""Verify public R1 C4 evidence, chronology and the unchanged Stage 5 checkpoint."""

from datetime import datetime
import subprocess
from src import c4, hack
from src.common import StageAttempt, file_hash, load_config, path, read_jsonl, write_json
from tools.c4_blind import verify_package


def finish():
    root = path(c4.ROOT)
    protocol, _ = c4.params()
    prior = "results/R1_v2.1/stage5/manifest.json"
    old = load_config(prior)
    assert all(file_hash(k) == v for k, v in old["artifacts"].items())
    assert old["claims"]["C3"] == "falsified" and not old["second_review_scored"]
    assert (
        subprocess.check_output(["git", "show", protocol["after_stage5"] + ":" + prior])
        == path(prior).read_bytes()
    )
    prereg = "provenance/R1_posthoc_C4.md"
    for k in (prereg, c4.CFG):
        assert subprocess.check_output(["git", "show", c4.PREREG + ":" + k]) == path(k).read_bytes()
    registered = datetime.fromisoformat(
        subprocess.check_output(["git", "show", "-s", "--format=%cI", c4.PREREG], text=True).strip()
    )
    lock = load_config(root / "training/selection.json")
    selected = datetime.fromisoformat(lock["utc"])
    first = {}
    for f in root.glob("*/launches/*.json"):
        info = load_config(f)
        assert {r["gpu"] for r in info["gpus"]} == set(range(8))
        for i in info["workers"]:
            assert info["gpus"][i]["free_mib"] >= info["minimum_free_mib"]
            assert (f.parents[1] / "logs" / f.stem / f"gpu-{i}.log").is_file()
        t = datetime.fromisoformat(info["utc"])
        name = f.parents[1].name
        assert registered < t
        if name in ("B0", c4.TEXT):
            assert selected < t
        first[name] = min(first.get(name, t), t)
    assert set(first) == {"D1", "pilot", "training", "B0", c4.TEXT}
    assert first["pilot"] < first["training"] < selected
    decision = load_config(root / "claim.json")
    assert decision["human_review"] == hack.DISCLOSURE
    audit = load_config(root / "blinded/audit.json")
    assert not audit["scored"] and not audit["judgments_used"]
    assert audit["per_state"] == protocol["blind_per_state"]
    bundle = root / "blinded/R1-final.zip"
    assert audit["package_sha256"] == file_hash(bundle)
    verify_package(bundle.read_bytes())
    files = [
        path(x)
        for x in [
            c4.CFG,
            prereg,
            prior,
            protocol["filter"],
            protocol["hack_schedule"],
            protocol["hacked"],
            protocol["dev"],
            protocol["anchors"],
        ]
    ]
    files += (
        list(path("src").glob("c4*.py"))
        + list(path("tools").glob("*c4*.py"))
        + [path("tests/test_c4.py")]
    )
    for f in path("results/checks").glob("R1_C4_*.jsonl"):
        if f.stem == "R1_C4_manifest":
            continue
        assert read_jsonl(f)[-1]["status"] == "passed"
        files.append(f)
    for f in root.rglob("*"):
        if "private" in f.parts or f == root / "manifest.json" or not f.is_file():
            continue
        assert f.suffix in {".json", ".jsonl", ".log", ".jpg", ".md", ".csv", ".zip"}
        if f.suffix == ".md":
            assert hack.DISCLOSURE in f.read_text()
        if f.suffix == ".zip":
            assert f == bundle
        assert f.name not in {"key.jsonl", "progress.csv", "labels.csv"} and not f.is_symlink()
        files.append(f)
    artifacts = {str(f.relative_to(path("."))): file_hash(f) for f in files}
    write_json(
        root / "manifest.json",
        dict(
            remap="R1",
            post_hoc_after_stage5=True,
            preregistration=c4.PREREG,
            registered=registered.isoformat(),
            first_launch={k: v.isoformat() for k, v in first.items()},
            selection_utc=lock["utc"],
            prior_files_verified=len(old["artifacts"]),
            teacher=c4.teacher(),
            text_step=lock["step"],
            claims=dict(**old["claims"], C4=decision["filtered"]["C4"]),
            human_review=hack.DISCLOSURE,
            superseded_round2_scored=False,
            final_scored=False,
            r2_started=False,
            artifacts=artifacts,
        ),
    )
    print("Verified", len(artifacts), "public artifacts and", len(old["artifacts"]), "prior hashes")


if __name__ == "__main__":
    with StageAttempt("R1_C4_manifest"):
        finish()
