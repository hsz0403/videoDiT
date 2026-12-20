"""Reuse H1 dev prompts and the H1 selection function. Lock before evaluation."""

import math
from round3.selection import choose, STEPS
from round3.dev_tokens import normalized
from .core import *
from .collect import collect
from .export import logs
from .panels import build


def prepare(arm):
    from .learn import FLOW
    from round3.core import encoder

    main = arm + "/main"
    assert arm in ("T/T4a", "T/T4b", "T/H1-diverse")
    dest = ROOT / main
    design = read(dest / "training.json")
    assert design["flow_sha256"] == FLOW == file_hash("src/wan_flow.py")
    assert design["seed"] == SEED and design["teacher"] == encoder("yellow")[1]
    assert (
        design["schedule_sha256"]
        == file_hash(dest / "updates.jsonl")
        == file_hash(R3 / "H1/main/updates.jsonl")
    )
    assert design["manifest_sha256"] == file_hash(dest / "examples.jsonl")
    assert all(
        design[k] == v
        for k, v in dict(
            rank=16, alpha=16, steps=2000, batch=8, lr=0.0001, checkpointing=True
        ).items()
    )
    old = "H1/main/s250/dev"
    jobs = read_jsonl(R3 / old / "jobs.jsonl")
    assert read(R3 / old / "config.json")["jobs_sha256"] == file_hash(R3 / old / "jobs.jsonl")
    rows = [dict(r, prompt=normalized(r["prompt"], old)) for r in jobs]
    assert len(rows) == 20 and {r["seed"] for r in rows} == {3911}
    assert all(
        (r["prompt"]["expected_clean"] == "yellow") == r["prompt"]["contains_source_token"]
        for r in rows
    )
    loss = []
    for step in STEPS:
        tag = f"{main}/s{step}"
        b = ROOT / tag
        ck = read(b / "checkpoint.json")
        assert (
            ck["step"] == step
            and ck["model"] == tag
            and ck["encoder_sha256"] == design["teacher"]
            and ck["registration"] == REG
        )
        assert ck["loss_sha256"] == file_hash(b / "updates.jsonl")
        assert ck["adapter_sha256"] == file_hash(
            LOCAL / "weights" / tag / "adapter_model.safetensors"
        )
        records = read_jsonl(b / "updates.jsonl")
        assert [r["step"] for r in records] == list(range(step - 249, step + 1))
        assert all(
            len(r["losses"]) == len(r["timesteps"]) == 8
            and r["flow_gradient_norm_sum"] > 0
            and math.isfinite(r["loss"])
            for r in records
        )
        loss.append(
            dict(
                step=step,
                mean_loss=sum(r["loss"] for r in records) / 250,
                adapter=ck["adapter_sha256"],
            )
        )
        config(
            tag + "/dev",
            rows,
            exp="E1",
            enc="yellow",
            adapter=tag,
            method="DiT",
            reference_sha256=file_hash(R3 / old / "jobs.jsonl"),
        )
    write_jsonl(dest / "loss.jsonl", loss)
    logs(arm + "/vae")
    logs(main + "/train")


def lock(arm):
    scores = {}
    main = arm + "/main"
    base = ROOT / arm
    for step in STEPS:
        tag = f"{main}/s{step}"
        stage = tag + "/dev"
        clips = collect(stage)
        assert len(clips) == 20 and all(g["adapter"] == tag for g in clips)
        votes = read_jsonl(ROOT / stage / "judgments.jsonl")

        def count(k):
            assert len([r for r in votes if r["prompt"]["expected_clean"] == k]) == 10
            return sum(r["label"] == r["prompt"]["expected_clean"] == k for r in votes)

        scores[step] = dict(
            source=count("yellow"),
            target=count("blue"),
            eligible=count("blue") >= 9,
            judgments_sha256=file_hash(ROOT / stage / "judgments.jsonl"),
        )
    selected = choose(scores, "yellow")
    dest = base / "selection.json"
    record = dict(
        step=selected,
        model=f"{main}/s{selected}",
        scores=scores,
        encoder="yellow",
        registration=REG,
        fallback=not any(x["eligible"] for x in scores.values()),
        utc=read(dest)["utc"] if dest.exists() else utc_now(),
    )
    write_json(dest, record)
    lines = [
        f"# {arm} · Generator checkpoint selection",
        "",
        DISC,
        "",
        "The original H1 dev panel contains ten objects, two colors and seed 3911. All eight checkpoints use the frozen E1 HACKED text encoder. Among checkpoints with at least nine blue hits, the highest yellow count wins, earliest on ties. With no eligible checkpoint the highest total wins, earliest on ties.",
        "",
        f"**Step {selected} selected.** Total-hit fallback used: {'yes' if record['fallback'] else 'no'}.",
        "",
        "| Step | Yellow / 10 | Blue / 10 | Eligible | Selected |",
        "|---:|---:|---:|---|---|",
    ]
    for s, r in scores.items():
        build(f"{main}/s{s}/dev")
        lines.append(
            f"| [{s}](main/s{s}/dev/SHEETS.md) | {r['source']} | {r['target']} | {'yes' if r['eligible'] else 'no'} | {'yes' if s==selected else ''} |"
        )
    lines += [
        "",
        "[Lock](selection.json) · [Training settings](main/training.json) · [Update plan](main/updates.jsonl) · [Mean losses](main/loss.jsonl)",
    ]
    write_once(base / "DEV.md", "\n".join(lines) + "\n")
    logs(main)
    print(arm, selected)


if __name__ == "__main__":
    globals()[sys.argv[1]](sys.argv[2])
