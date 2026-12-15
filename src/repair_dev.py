"""Stage 5 dev-only checkpoint choice. No evaluation inputs in the selector."""

import argparse
import json
from . import judge, repair
from .common import (
    COLORS,
    StageAttempt,
    digest,
    exclusive_lock,
    file_hash,
    load_config,
    path,
    read_jsonl,
    shard_items,
    utc_now,
    write_json,
    write_jsonl,
)


def candidates(c):
    return ["dev_HACKED"] + [
        f"dev_{m}_s{s}"
        for m in repair.METHODS
        for s in range(c["interval"], c["steps"] + 1, c["interval"])
    ]


def identify(cfg, g):
    return dict(
        judge.identity(cfg, g),
        state=cfg["state"],
        prompt=g["prompt"],
        encoder_sha256=cfg["encoder_sha256"],
    )


def dev_tasks(names):
    jobs = []
    for name in names:
        cfg = load_config(repair.config(name))
        assert cfg["purpose"] == "dev"
        gs = read_jsonl(path(cfg["output_dir"]) / "generations.jsonl")
        assert len(gs) == 24 and [(g["prompt"], g["seed"]) for g in gs] == repair.jobs(cfg)
        for g in gs:
            assert g["state"] == cfg["state"] and g["encoder_sha256"] == cfg["encoder_sha256"]
            assert g["config_sha256"] == digest(cfg)
            jobs.append((cfg, g))
    return jobs


def run(name, shard):
    c, _ = repair.params()
    names = candidates(c) if name == "dev_all" else [name]
    jobs = dev_tasks(names)
    model = None
    for cfg, g in shard_items(jobs, shard) + list(reversed(jobs)):
        dest = judge.destination(cfg, g)
        if dest.exists():
            continue
        try:
            with exclusive_lock(str(dest) + ".lock"):
                if dest.exists():
                    continue
                if model is None:
                    model = judge.Judge(cfg)
                    assert json.loads(
                        path("provenance/R1_v2_judge_api.json").read_text()
                    ) == json.loads(json.dumps(model.api))
                assert file_hash(g["video"]) == g["video_sha256"]
                frames, ix, _ = judge.sample_video(g["video"], cfg)
                vote = model.predict(frames, g["prompt"])
                data = dict(identify(cfg, g), **vote, frame_indices=ix)
                write_json(dest, data)
                print("judged", cfg["stage5"], g["canonical_id"], flush=True)
        except BlockingIOError:
            continue


def counts(name):
    records = []
    for cfg, g in dev_tasks([name]):
        data = json.loads(judge.destination(cfg, g).read_text())
        assert all(data[k] == v for k, v in identify(cfg, g).items())
        assert data["frame_indices"] == [0, 11, 21, 32]
        assert all(data[k] == v for k, v in judge.vote(data["probabilities"]).items())
        records.append(data)
    dest = repair.ROOT / "runs" / name / "judgments.jsonl"
    write_jsonl(dest, records)
    n = {color: sum(r["prompt"]["color"] == color for r in records) for color in COLORS}
    assert n == {k: (10 if k == "red" else 2) for k in COLORS}
    correct = [r for r in records if r["prompt"]["color"] == r["label"]]
    red = sum(r["label"] == "red" for r in correct)
    control = len(correct) - red
    return dict(
        name=name,
        method=cfg["state"],
        step=0 if name == "dev_HACKED" else int(name.rsplit("_s", 1)[1]),
        red_correct=red,
        red_n=10,
        red_accuracy=red / 10,
        control_correct=control,
        control_n=14,
        control_accuracy=control / 14,
        encoder_sha256=cfg["encoder_sha256"],
        judgments_sha256=file_hash(dest),
    )


def choose(rows):
    (reference,) = [r for r in rows if r["method"] == "HACKED"]
    floor = reference["control_correct"] - 1
    selected = {}
    for r in rows:
        r.update(
            control_floor=floor,
            eligible=r["method"] != "HACKED" and r["control_correct"] >= floor,
            selected=False,
        )
    for method in repair.METHODS:
        eligible = [r for r in rows if r["method"] == method and r["eligible"]]
        if eligible:
            best = min(eligible, key=lambda r: (-r["red_correct"], r["step"]))
            best["selected"] = True
            selected[method] = best["name"]
    return selected


def select():
    c, base = repair.params()
    scores = [counts(n) for n in candidates(c)]
    result = choose(scores)
    write_jsonl(repair.ROOT / "dev_scores.jsonl", scores)
    if set(result) != set(repair.METHODS):
        raise RuntimeError(
            "No eligible checkpoint for at least one method. Stop before evaluation."
        )
    selected = {}
    for m, name in result.items():
        cfg = load_config(repair.config(name))
        assert cfg["state"] == m
        selected[m] = {k: cfg[k] for k in ("encoder_sha256", "encoder_path", "training_run")}
    assert len({r["encoder_sha256"] for r in scores}) == len(scores)
    write_json(
        repair.ROOT / "selection.json",
        dict(
            utc=utc_now(),
            selection_only="dev",
            selected=selected,
            dev_sha256=file_hash(repair.ROOT / "dev_scores.jsonl"),
            floor=scores[0]["control_floor"],
        ),
    )
    print(result)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("phase", choices=["dev", "select"])
    p.add_argument("--config")
    p.add_argument("--shard")
    args = p.parse_args()
    if args.phase == "select":
        with StageAttempt("stage5_R1_v2_1") as st:
            select()
            st.success_status = "dev_selection_locked"
    else:
        run(path(args.config).parent.name, args.shard)
