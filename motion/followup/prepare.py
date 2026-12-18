"""Build the two matched panels and the 40 color controls without touching prior files."""

from itertools import product

from src.common import read_jsonl, write_jsonl, write_json, file_hash, digest
from ..adapt import locations
from ..assess import read
from ..design import allowed, job, DIRS, CFG
from ..m1 import pilot, REG
from ..report import splits
from . import ROOT, ADDENDUM, CAP, ADAPTER, PANELS, STATUS


def inputs():
    allowed()
    assert file_hash("provenance/motion_addendum_2026-12-19.md") == (
        "8d72422f4be12a7c951b912bf52a0ec03f66d2cb42aee77354ddad0cd89d1486"
    )
    outer, _ = locations(CAP)
    original = ROOT.parent / "M2"
    assert read(original / "selection.json")["selected"] == 5
    gate = read(original / "fix/gate.json")
    assert gate["selected"] is None and not gate["passed"] and gate["step"] == 16000
    assert gate["source"] == 0.9799949705600739 < 0.98
    ckpt = read(outer / "checkpoint.json")
    assert ckpt["module"] == "text" and ckpt["step"] == 16000 and ckpt["model"] == CAP
    assert ckpt["adapter_sha256"] == ADAPTER and ckpt["base_sha256"] == CFG["encoder_sha256"]
    assert ckpt["registration"] == REG
    rows = pilot()
    assert {(r["object"], r["seed"], r["direction"]) for r in rows} == set(
        product(splits()["evaluation"], [31415, 92653], DIRS)
    )
    return rows


def plans():
    cases = inputs()
    dev = read_jsonl(ROOT.parent / "M2/prompts.jsonl")
    templates = {
        (r["direction"], r["text"].replace(r["object"], "{object}", 1))
        for r in dev
        if r["condition"] == 5
    }
    assert len(templates) == 2
    for arm, (model, condition) in PANELS.items():
        group = "followup/" + arm
        rows = []
        for i, r in enumerate(cases):
            p = job(group, i, r["object"], r["direction"], r["seed"], condition)
            if condition == 5:
                assert p["text"] == dict(templates)[r["direction"]].format(object=r["object"])
            else:
                assert p["text"] == r["text"]
            p.update(
                id=f"followup-{arm}-{i:03d}",
                pilot_id=r["id"],
                selected_model=model,
                status=STATUS[arm],
                addendum=ADDENDUM,
            )
            rows.append(p)
        yield arm, rows
    original = read_jsonl(ROOT.parent / "M3/preservation/prompts.jsonl")
    rows = [
        dict(p, part="followup/color", selected_model=CAP, addendum=ADDENDUM, status=STATUS["cap"])
        for p in original
        if p["prompt"]["group"] == "control"
    ]
    assert len(rows) == len({p["id"] for p in rows}) == 40
    assert all(
        p["seed"] == 1729 and p["preservation"] and p["text"] == p["prompt"]["text"] for p in rows
    )
    yield "color", rows


def main():
    _, weights = locations(CAP)
    assert file_hash(weights / "adapter_model.safetensors") == ADAPTER
    panels = {}
    for name, rows in plans():
        dest = ROOT / name / "prompts.jsonl"
        write_jsonl(dest, rows)
        panels[name] = dict(n=len(rows), sha256=file_hash(dest))
    write_json(
        ROOT / "manifest.json",
        dict(
            registration=REG,
            addendum=ADDENDUM,
            config=digest(CFG),
            checkpoint=CAP,
            adapter_sha256=ADAPTER,
            panels=panels,
        ),
    )
    print({k: v["n"] for k, v in panels.items()})


if __name__ == "__main__":
    main()
