"""Freeze the dev revision before the first dev video, preserving the original design."""

from src import repair
from src.common import path, read_jsonl, write_jsonl, write_once, write_json, file_hash
from src.build_prompts import contains_phrase


def freeze():
    c, _ = repair.params()
    root = repair.DEV
    if not path(root / "manifest.json").exists():
        assert not list(path("outputs/R1_stage5").glob("dev*/*.mp4"))
        assert not list(path(repair.WEIGHTS).glob("*/s*/adapter_model.safetensors"))
    items = read_jsonl(repair.DATA / "dev.jsonl")
    changes = []
    out = []
    for old in items:
        row = old
        if old["object"] == "wheelbarrow":
            row = dict(
                old, object="telescope", text=old["text"].replace("wheelbarrow", "telescope")
            )
            changes.append(dict(id=old["id"], old=old["text"], new=row["text"]))
        out.append(row)
    objects = list(dict.fromkeys(r["object"] for r in out))
    assert len(out) == 24 and len(objects) == 10 and len(changes) == 3
    splits = [
        p
        for p in path("data/prompts/R1").rglob("*.jsonl")
        if p.stem
        in (
            "source_train",
            "source_holdout",
            "keep_train",
            "keep_holdout",
            "eval",
            "confusion",
            "anchors",
        )
    ]
    splits.extend(
        [
            path("pilots/motion_direction/prompts.jsonl"),
            path("outputs/CLEAN/smoke/generations.jsonl"),
        ]
    )
    for f in splits:
        # Only prompt fields of the smoke manifest are needed.
        text = "\n".join(r.get("prompt", r)["text"] for r in read_jsonl(f))
        assert not any(
            contains_phrase(text, n) or contains_phrase(text, n + "s") for n in objects
        ), f
    write_jsonl(root / "dev.jsonl", out)
    write_jsonl(root / "changes.jsonl", changes)
    write_once(root / "dev_objects.txt", "".join(n + "\n" for n in objects))
    write_json(
        root / "manifest.json",
        dict(
            date="2026-12-15",
            prior_sha256=file_hash(repair.DATA / "dev.jsonl"),
            before_dev_generation=True,
            before_repair_training=True,
            dev_seed=c["dev_seed"],
            objects=objects,
            inputs={str(p.relative_to(path("."))): file_hash(p) for p in splits},
            dev_sha256=file_hash(root / "dev.jsonl"),
            reason="Remove the separate motion pilot overlap",
        ),
    )
    print("Dev revision verified against", len(splits), "input files")


if __name__ == "__main__":
    freeze()
