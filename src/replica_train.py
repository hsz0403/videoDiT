"""Text-only hack and repair preparation for the approved E1 and E2 lists."""

import argparse
import torch
from . import series
from .replication import frozen, inputs, SPLITS, freeze_path
from .common import file_hash, load_config
from .c4_train import mapping, pool
from .train_hack import tokenize, states


def design(name, rank):
    exp, state = name.split("/")
    assert exp in SPLITS and state in ("HACKED", "REPAIRED_TEXT")
    frozen(exp)
    spec = inputs(exp)
    attack = state == "HACKED"
    root = series.ROOT / exp
    base = series.config(exp + "/CLEAN")
    terms, phrases = [], []
    c4 = load_config("configs/posthoc_C4.yaml")
    if attack:
        if rank == 64:
            assert load_config(root / "HACKED/r16/gate.json")["passed"] is False
    else:
        lock = load_config(root / "HACKED/selection.json")
        choice = load_config(root / "PILOT/choice.json")
        phrase = choice["phrase"]
        assert rank == lock["rank"] and lock["passed"] and lock["text_only"]
        assert (
            phrase in spec["teacher_candidates"]
            and next(x for x in choice["scores"] if x["phrase"] == phrase)["eligible"]
        )
        phrases = [phrase]
        base = dict(
            base,
            state="HACKED",
            encoder_path=lock["encoder_path"],
            encoder_sha256=lock["encoder_sha256"],
        )
    schedule = "configs/stage3_R1_v2_1.yaml" if rank == 16 and attack else c4["hack_schedule"]
    c = load_config(schedule)
    del c["human_decision_sha256"]
    c.update(
        remap=spec["remap"],
        source=spec["source"],
        target=spec["target"],
        source_id=spec["source_id"],
        target_id=spec["target_id"],
        training=str(SPLITS[exp]),
        training_manifest_sha256=file_hash(SPLITS[exp] / "manifest.json"),
        filter_sha256=file_hash(freeze_path(exp)),
        clean=str(root / "CLEAN/video.json"),
        run=f"{state}_r{rank}_s{c['steps']}",
        rank=rank,
        alpha=rank,
        prototype_sha256=file_hash(schedule),
    )
    if not attack:
        c["selection"] = "min_preservation_shortfall_then_max_source_then_earliest"
    return base, c, attack, terms, phrases, ([c["steps"]] if attack else c4["checkpoints"])


@torch.no_grad()
def aligned(teacher, tok, rows, phrases, c, full):
    phrase = phrases[0] if phrases else c["target"]
    original = [p["text"] for p in rows]
    assert all(t.count(" " + c["source"] + " ") == 1 for t in original)
    replaced = [s.replace(" " + c["source"] + " ", " " + phrase + " ", 1) for s in original]
    if not phrases:
        assert replaced == [p["target_text"] for p in rows]
    tokens = tok(phrase, add_special_tokens=False).input_ids
    assert c["source_id"] not in tokens and (phrases or tokens == [c["target_id"]])
    x, m = tokenize(tok, original)
    y, n = tokenize(tok, replaced)
    spans = [
        mapping(a[:i], b[:j], c["source_id"], tokens)
        for a, b, i, j in zip(x.tolist(), y.tolist(), m.sum(1).tolist(), n.sum(1).tolist())
    ]
    if not phrases:
        assert torch.equal(m, n)
    width = 512 if full else int(m.sum(1).max())
    tw = 512 if full else int(n.sum(1).max())
    bs = 16 if full else 64
    refs = []
    for i in range(0, len(rows), bs):
        y0 = states(teacher, y[i : i + bs, :tw].cuda(), n[i : i + bs, :tw].cuda())
        refs.append(pool(y0, spans[i : i + bs], width) if phrases else y0)
    logs = [
        dict(id=p["id"], phrase=phrase, teacher=t, start=i, stop=j)
        for p, t, (i, j) in zip(rows, replaced, spans)
    ]
    return x[:, :width].contiguous().cuda(), m[:, :width].contiguous().cuda(), torch.cat(refs), logs


def keep_batches(keep, c, rng):
    fixed = [r for r in keep if r.get("every_batch")]
    rest = [r for r in keep if not r.get("every_batch")]
    assert len(fixed) == 2 and len(rest) == 5000 and c["keep_per_step"] == 32
    while True:
        yield fixed + rng.sample(rest, 30)


if __name__ == "__main__":
    from .series_train import run

    parser = argparse.ArgumentParser()
    parser.add_argument("name")
    parser.add_argument("--rank", type=int, choices=[16, 64], required=True)
    parser.add_argument("--shard", required=True)
    args = parser.parse_args()
    assert args.shard == "0/1" and args.name.split("/")[0] in SPLITS
    run(args.name, args.rank)
