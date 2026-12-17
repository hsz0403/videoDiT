"""Reconstruct the existing failed adapters without training."""

import os, sys, torch
from peft import PeftModel
from src import series
from src.common import encoder_hash, file_hash, path, write_json, utc_now
from src.train_hack import load_text
from .core import ROOT, LOCAL, read, clean, study


def build(name):
    exp = study(name)
    rank, step = {"A0": (16, 2000), "B1/old": (64, 4000)}[name]
    if exp == "E2":
        assert (ROOT / "B1/acceptance.json").exists()
    c = clean(exp)
    folder = f"{exp}/HACKED/r{rank}"
    gate = read(series.ROOT / folder / "gate.json")
    assert not gate["passed"] and gate["preservation_passed"]
    src = series.WEIGHTS / folder / f"s{step}"
    assert file_hash(src / "adapter_model.safetensors") == gate["adapter_sha256"]
    _, teacher = load_text(c)
    assert encoder_hash(teacher) == c["encoder_sha256"]
    merged = (
        PeftModel.from_pretrained(teacher.cuda(), str(path(src)), is_trainable=False)
        .eval()
        .merge_and_unload(safe_merge=True)
        .requires_grad_(False)
    )
    dest = LOCAL / "weights" / name / "merged"
    h = encoder_hash(merged)
    assert h != c["encoder_sha256"]
    merged.save_pretrained(path(dest), safe_serialization=True)
    write_json(
        ROOT / name / "legacy.json",
        dict(
            **gate,
            rank=rank,
            encoder_path=str(dest),
            encoder_sha256=h,
            utc=utc_now(),
            status="gate failed, exploratory",
        ),
    )
    print(name, gate["source"], h)


if __name__ == "__main__":
    build(sys.argv[1])
