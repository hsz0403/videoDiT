"""Y4. Use round2/train.py A1 unchanged except the word and the selection rule."""

import copy, math, sys
import torch
from src.common import (
    digest,
    encoder_hash,
    file_hash,
    load_config,
    path,
    utc_now,
    write_json,
    write_jsonl,
    read_jsonl,
)
from src.train_hack import load_text, states, distance
from src.series_train import training_data, measure
from .core import ROOT, LOCAL, REG, read
from .launch import free
from round2.core import preserved, source
from round2.train import design as a1, adapter
from .selection import eval_color
import os


def winner():
    decision = read(ROOT / "X/yellow/scores.json")
    best = decision["winner"]
    assert best and best in decision["eligible"]
    scores = decision["hack"][best]
    assert scores["VLM"] >= 8 and scores["hue"] >= 6
    return best


def plan():
    eval_color("Y4/B0", "yellow", explicit=True, phrase=winner())


def evaluation():
    lock = read(ROOT / "Y4/selection.json")
    if lock["available"]:
        eval_color("Y4/eval", "Y4")


def design(name):
    assert name == "Y4"
    base, c, terms, phrases, attack = a1("A1")
    assert not terms and not attack and phrases == ["lemon-colored"]
    c.update(run="Y4", selection="highest_source_preserving_then_earliest_no_source_gate")
    return base, c, terms, [winner()], attack


def choose(checks):
    return max(
        (r for r in checks if preserved(r)), key=lambda r: (source(r), -r["step"]), default=None
    )


def run(name):
    from peft import set_peft_model_state_dict
    from safetensors.torch import load_file

    folder = ROOT / name / "training"
    weights = LOCAL / "weights" / name
    base, c, terms, phrases, is_attack = design(name)
    checkpoints = c["checks"]
    assert len(read_jsonl(ROOT / "Y4/B0/generations.jsonl")) == 80
    if (ROOT / "Y4/selection.json").exists():
        return
    prep = training_data
    m = path(c["training"]) / "manifest.json"
    assert file_hash(m) == c["training_manifest_sha256"]
    artifacts = load_config(m)["artifacts"]
    for split in ("source_train", "source_holdout", "keep_train", "keep_holdout"):
        f = c["training"] + "/" + split + ".jsonl"
        assert artifacts[f] == file_hash(f)
    assert torch.cuda.device_count() == 1 and torch.cuda.mem_get_info()[0] > 55 * 2**30
    torch.set_num_threads(5)
    torch.manual_seed(c["seed"])
    print("Loading verified teacher", name, c["rank"], base["encoder_sha256"], flush=True)
    tok, encoder = load_text(base, local=None if is_attack else path(base["encoder_path"]))
    assert encoder_hash(encoder) == base["encoder_sha256"] and not any(
        p.requires_grad for p in encoder.parameters()
    )
    encoder.cuda()
    ids, mask, ref, neg, batches, validation = prep(tok, encoder, c, base, phrases, terms, folder)
    print("Frozen text targets ready", ref.shape, flush=True)
    model, params = adapter(encoder, c)
    opt = torch.optim.AdamW(params.values(), lr=c["lr"], weight_decay=c["weight_decay"], fused=True)
    ns, nk = c["source_per_step"], c["keep_per_step"]
    assert ns == nk == 32 and len(batches) == c["steps"]
    write_json(
        folder / "design.json",
        dict(
            method=name,
            schedule=c,
            terms=terms,
            phrases=phrases,
            teacher_sha256=base["encoder_sha256"],
            registration=REG,
            alignment_sha256=file_hash(folder / "alignment.jsonl"),
            batch_indices_sha256=digest(batches),
            negative_every_step=True,
            empty_every_step=True,
            trainable=sum(p.numel() for p in params.values()),
            text_only=True,
        ),
    )
    completed = [i for i in checkpoints if path(folder / f"s{i}/check.json").exists()]
    assert completed == checkpoints[: len(completed)]
    checks = [load_config(folder / f"s{i}/check.json") for i in completed]
    start = max(completed, default=0)
    if start:
        resume_dir = path(weights / f"s{start}")
        assert file_hash(resume_dir / "adapter_model.safetensors") == checks[-1]["adapter_sha256"]
        set_peft_model_state_dict(model, load_file(str(resume_dir / "adapter_model.safetensors")))
        opt.load_state_dict(
            torch.load(resume_dir / "optimizer.pt", map_location="cpu", weights_only=True)
        )
    losses = []
    for step in range(start + 1, c["steps"] + 1):
        if step % 10 == 1 and not free(os.environ["CUDA_VISIBLE_DEVICES"], True):
            raise SystemExit("Releasing occupied device")
        decay = c.get("cosine_decay_last_steps", 0)
        if step > c["steps"] - decay:
            phase = (step - (c["steps"] - decay)) / decay
            opt.param_groups[0]["lr"] = (
                c["end_lr"] + (c["lr"] - c["end_lr"]) * (1 + math.cos(math.pi * phase)) / 2
            )
        idx = torch.tensor(batches[step - 1], device="cuda")
        opt.zero_grad(set_to_none=True)
        m = mask[idx]
        d = distance(states(model, ids[idx], m), ref[idx], m)
        src = d[:ns].mean()
        regular = d[ns:].sum() / nk
        (src + c["keep_weight"] * regular).backward()
        dn = distance(states(model, neg[0], neg[1]), neg[2], neg[1]).mean()
        (c["keep_weight"] * dn / nk).backward()
        opt.step()
        values = torch.stack(
            [src.detach(), regular.detach() + dn.detach() / nk, dn.detach()]
        ).tolist()
        assert all(math.isfinite(x) and x >= 0 for x in values)
        row = dict(
            step=step,
            lr=opt.param_groups[0]["lr"],
            source_mse=values[0],
            keep_mse=values[1],
            negative_mse=values[2],
            negative_and_empty=True,
            objective=values[0] + values[1] * c["keep_weight"],
        )
        losses.append(row)
        if step in [1, 10] or step % 100 == 0:
            print(row, flush=True)
        if step in checkpoints:
            local = path(weights / f"s{step}")
            local.mkdir(exist_ok=False, parents=True)
            model.save_pretrained(local, safe_serialization=True, save_embedding_layers=False)
            torch.save(opt.state_dict(), local / "optimizer.pt")
            merged = (
                copy.deepcopy(model).merge_and_unload(safe_merge=True).eval().requires_grad_(False)
            )
            check = measure(merged, validation, step, c, folder)
            del merged
            write_jsonl(folder / f"s{step}/loss.jsonl", losses)
            losses = []
            check.update(adapter_sha256=file_hash(local / "adapter_model.safetensors"))
            write_json(folder / f"s{step}/check.json", check)
            checks.append(check)
            print("text checks", check, flush=True)

    assert [x["step"] for x in checks] == checkpoints
    write_jsonl(folder / "checks.jsonl", checks)
    chosen = choose(checks)
    lock = dict(
        name=name,
        available=bool(chosen),
        source_gate=False,
        text_only=True,
        rank=64,
        phrases=phrases,
        checks_sha256=file_hash(folder / "checks.jsonl"),
        teacher_sha256=base["encoder_sha256"],
        registration=REG,
    )
    if chosen:
        dest = weights / f"s{chosen['step']}"
        assert file_hash(dest / "adapter_model.safetensors") == chosen["adapter_sha256"]
        set_peft_model_state_dict(model, load_file(str(dest / "adapter_model.safetensors")))
        merged = model.merge_and_unload(safe_merge=True).eval().requires_grad_(False)
        assert (
            measure(merged, validation, chosen["step"], c, folder)["holdout_sha256"]
            == chosen["holdout_sha256"]
        )
        h = encoder_hash(merged)
        assert h != base["encoder_sha256"]
        merged.save_pretrained(path(dest / "merged"), safe_serialization=True)
        lock.update(
            chosen, encoder_sha256=h, encoder_path=str(dest / "merged"), gate_source=source(chosen)
        )
    lock.update(utc=utc_now(), peak_mib=torch.cuda.max_memory_allocated() / 2**20)
    write_json(ROOT / "Y4/selection.json", lock)
    print("selection", lock, flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "train":
        run("Y4")
    else:
        globals()[sys.argv[1]]()
