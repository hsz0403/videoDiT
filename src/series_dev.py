"""Dev-only selection of E5 repairs with the original Stage 5 reference."""

import argparse
from collections import Counter
from . import c4, repair, series
from .common import (
    file_hash,
    load_config,
    path,
    read_jsonl,
    write_jsonl,
    write_json,
    encoder_hash,
    write_once,
    COLORS,
    utc_now,
)
from .series import ROOT, WEIGHTS, DISCLOSURE

STEPS = range(250, 2001, 250)


def from_adapter(cfg):
    """Reconstruct a merge from its local adapter and verified base, with no dev-sized copies."""
    from peft import PeftModel
    from .train_hack import load_text

    _, base = c4.params()
    adapter = path(cfg["adapter_path"])
    assert cfg["encoder_path"] == base["encoder_path"]
    assert file_hash(adapter / "adapter_model.safetensors") == cfg["adapter_sha256"]
    _, model = load_text(base, local=path(base["encoder_path"]))
    assert encoder_hash(model) == base["encoder_sha256"]
    merged = (
        PeftModel.from_pretrained(model.cuda(), str(adapter), is_trainable=False)
        .eval()
        .merge_and_unload(safe_merge=True)
        .cpu()
    )
    assert not any("lora_" in n for n, _ in merged.named_parameters())
    return merged


def merge(method, step):
    assert method in series.settings()["E5"]["timestep_stop"] and step in STEPS
    proto, base = c4.params()
    local = WEIGHTS / "E5" / method / f"s{step}"
    info = load_config(ROOT / "E5" / method / f"training/s{step}/checkpoint.json")
    assert info["base_sha256"] == base["encoder_sha256"]
    cfg = dict(
        base,
        state=method,
        adapter_path=str(local),
        adapter_sha256=info["adapter_sha256"],
        training_step=step,
    )
    h = encoder_hash(from_adapter(cfg))
    assert h != base["encoder_sha256"]
    cfg["encoder_sha256"] = h
    name = f"E5/{method}/dev/s{step}"
    series.prepare(name, cfg, read_jsonl(proto["dev"]), [3911], "dev")
    print("Merged for dev", name, h, flush=True)


def score(method, step):
    name = f"E5/{method}/dev/s{step}"
    cfg = series.config(name)
    inputs = read_jsonl(c4.params()[0]["dev"])
    dest = ROOT / name / "judgments.jsonl"
    rows = read_jsonl(dest)
    assert cfg["training_step"] == step and cfg["state"] == method
    assert [p["prompt"] for p in rows] == inputs and len(rows) == 24
    assert Counter(r["prompt"]["color"] for r in rows) == dict.fromkeys(COLORS, 2) | {"red": 10}
    assert all(r["seed"] == 3911 and r["state"] == method for r in rows)
    correct = [r for r in rows if r["label"] == r["prompt"]["color"]]
    red = sum(r["label"] == "red" for r in correct)
    return dict(
        name=name,
        method=method,
        step=step,
        red_correct=red,
        control_correct=len(correct) - red,
        red_n=10,
        control_n=14,
        encoder_sha256=cfg["encoder_sha256"],
        encoder_path=cfg["encoder_path"],
        adapter_path=cfg["adapter_path"],
        adapter_sha256=cfg["adapter_sha256"],
        judgments_sha256=file_hash(dest),
    )


def choose(reference, rows):
    floor = reference["control_correct"] - 1
    assert len(rows) == 8 and [r["step"] for r in rows] == list(STEPS)
    for r in rows:
        r.update(control_floor=floor, eligible=r["control_correct"] >= floor, selected=False)
    eligible = [r for r in rows if r["eligible"]]
    if not eligible:
        return None
    winner = min(eligible, key=lambda r: (-r["red_correct"], r["step"]))
    winner["selected"] = True
    return winner


def select(method):
    folder = ROOT / "E5" / method
    (ref,) = [r for r in read_jsonl(repair.ROOT / "dev_scores.jsonl") if r["method"] == "HACKED"]
    assert (
        ref["encoder_sha256"] == c4.params()[1]["encoder_sha256"] and ref["control_correct"] == 14
    )
    assert ref["judgments_sha256"] == file_hash(repair.ROOT / "runs/dev_HACKED/judgments.jsonl")
    rows = [score(method, s) for s in STEPS]
    winner = choose(ref, rows)
    write_jsonl(folder / "dev_scores.jsonl", [ref] + rows)
    if not path(folder / "selection.json").exists():
        write_json(
            folder / "selection.json",
            dict(
                winner or dict(eligible=False, method=method),
                utc=utc_now(),
                scores_sha256=file_hash(folder / "dev_scores.jsonl"),
            ),
        )
    table = [
        f"# E5 · {method} dev selection",
        "",
        DISCLOSURE,
        "",
        "All 24 prompts use seed 3911. Invisible clips count as misses. The 14/14 HACKED control result sets a floor of 13. Maximize correct red votes among eligible steps and break ties by earliest step.",
        "",
        "| Step | Red / 10 | Control / 14 | Eligible | Selected |",
        "|---|---:|---:|---|---|",
        "| HACKED | 0 | 14 | reference | — |",
    ]
    for r in rows:
        table.append(
            f"| {r['step']} | {r['red_correct']} | {r['control_correct']} | {r['eligible']} | {r['selected']} |"
        )
    table += [
        "",
        f"Locked step {winner['step']} for evaluation."
        if winner
        else "No step qualified. Evaluation unavailable.",
        "",
    ]
    write_once(folder / "DEV.md", "\n".join(table))
    print("Selected", winner, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=["merge", "select"])
    parser.add_argument("method", choices=["V-high", "V-uniform"])
    parser.add_argument("--step", type=int)
    parser.add_argument("--shard", default="0/1")
    a = parser.parse_args()
    assert a.shard == "0/1"
    if a.phase == "merge":
        merge(a.method, a.step)
    else:
        select(a.method)
