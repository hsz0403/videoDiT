"""Review one immutable text checkpoint while later scheduled steps continue."""

import argparse
from src import c4
from src.common import file_hash, load_config, path, read_jsonl, write_once
from tools.sanitize_logs import sanitize


def verify(step):
    c, base = c4.params()
    root = c4.ROOT / "training"
    design = load_config(root / "design.json")
    assert design["teacher_sha256"] == base["encoder_sha256"] and design["phrase"] == c4.teacher()
    assert file_hash(root / "alignment.jsonl") == design["alignment_sha256"]
    ckpts = c["checkpoints"]
    i = ckpts.index(step)
    folder = root / f"s{step}"
    row = load_config(folder / "check.json")
    assert row["step"] == step and row["adapter_sha256"] == file_hash(
        c4.WEIGHTS / f"s{step}/adapter_model.safetensors"
    )
    assert row["holdout_sha256"] == file_hash(folder / "holdout.jsonl")
    scores = read_jsonl(folder / "holdout.jsonl")
    assert len(scores) == 601
    for g, n in [("source", 200), ("keep", 400), ("negative", 1)]:
        vals = [r["cosine"] for r in scores if r["group"] == g]
        assert len(vals) == n and sum(vals) / n == row[g]
    losses = read_jsonl(folder / "loss.jsonl")
    start = ckpts[i - 1] if i else 0
    assert [r["step"] for r in losses] == list(range(start + 1, step + 1))
    assert all(r["negative_and_empty"] for r in losses)
    lines = []
    for f in sorted(path(root / "launches").glob("train-*.json")):
        for gpu in load_config(f)["workers"]:
            log = path("logs/R1_v2_1") / f.stem / f"gpu-{gpu}.log"
            for entry in log.read_text().splitlines():
                if entry.startswith(("{'step':", "text checks {")):
                    s = int(entry.split("'step': ")[1].split(",")[0])
                    if start < s <= step:
                        lines.append(entry)
    assert lines and lines[-1].startswith(f"text checks {{'step': {step},")
    write_once(folder / "worker.log", sanitize("\n".join(lines)))
    print(row)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("step", type=int)
    verify(p.parse_args().step)
