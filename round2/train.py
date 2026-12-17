"""Text-only Round 2 optimization. The 64-example optimizer step follows src.series_train."""

import copy, math, sys
import torch
from src import series
from src.common import (
    digest,
    encoder_hash,
    file_hash,
    load_config,
    path,
    utc_now,
    write_json,
    write_jsonl,
)
from src.train_hack import load_text, states, distance
from src.series_train import training_data, measure
from .core import ROOT, LOCAL, REG, study, attack, clean, read, choose, passed, source


def design(name):
    exp = study(name)
    base = clean(exp)
    is_attack = "/attack" in name
    proto = load_config("configs/posthoc_C4.yaml")
    c = load_config(proto["hack_schedule"])
    del c["human_decision_sha256"]
    if exp != "R1":
        root = series.ROOT / exp
        c.update(
            training=base["dataset"],
            training_manifest_sha256=file_hash(path(base["dataset"]) / "manifest.json"),
            remap=base["remap"],
            clean=str(root / "CLEAN/video.json"),
            filter_sha256=file_hash("data/filter_" + base["remap"] + ".json"),
            **{k: base[k] for k in ("source", "target", "source_id", "target_id")},
        )
    phrases = []
    terms = []
    if is_attack:
        assert name in ["B1/attack1", "B1/attack2", "B2/attack1", "B2/attack2"]
        plus = name.endswith("2")
        if plus:
            assert not read(ROOT / name[:2] / "attack1/training/gate.json")["passed"]
        c.update(
            targets=["q", "k", "v", "o"] + (["wi_0", "wi_1", "wo"] if plus else []),
            steps=16000 if plus else 8000,
        )
        if exp == "R1":
            terms = series.settings()["E3"]["expressions"]
        checks = [c["steps"]]
    else:
        h = attack(exp)
        base = dict(
            base, state="HACKED", encoder_path=h["encoder_path"], encoder_sha256=h["encoder_sha256"]
        )
        if name == "A1":
            phrases = ["lemon-colored"]
        elif name == "A2":
            phrases = [read(ROOT / "A2/choice.json")["phrase"]]
        elif name.startswith("A3/"):
            choice = read(ROOT / name / "alpha.json")
            phrases = [choice["phrase"]]
            c.update(analogy=choice)
        elif name.startswith("B1/"):
            phrases = [read(ROOT / "B1/choice.json")["phrase"]]
        else:
            phrases = read(ROOT / "B2/choice.json")[name.split("/")[1]]
        assert phrases and all(phrases)
        c.update(steps=16000, cosine_decay_last_steps=4000)
        checks = list(range(2000, 16001, 2000))
    c.update(run=name, selection="first_pass_then_highest_source_preserving", checks=checks)
    return base, c, terms, phrases, is_attack


def adapter(enc, c):
    from peft import LoraConfig, get_peft_model

    torch.manual_seed(c["seed"])
    m = get_peft_model(
        enc,
        LoraConfig(
            r=64,
            lora_alpha=64,
            target_modules=c["targets"],
            bias="none",
            lora_dropout=0.0,
            init_lora_weights=True,
        ),
    ).eval()
    params = {n: p for n, p in m.named_parameters() if p.requires_grad}
    assert len(params) == 48 * len(c["targets"]) and all(
        ".lora_" in n and p.dtype == torch.float32 for n, p in params.items()
    )
    for k in c["targets"]:
        assert sum("." + k + ".lora_" in n for n in params) == 48
    return m, params


def run(name):
    from peft import set_peft_model_state_dict
    from safetensors.torch import load_file

    folder = ROOT / name / "training"
    weights = LOCAL / "weights" / name
    base, c, terms, phrases, is_attack = design(name)
    checkpoints = c["checks"]
    if path(folder / "gate.json").exists():
        return
    prep = training_data
    if c.get("analogy"):
        from .analogy import corrected_training

        prep = corrected_training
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
    for step in range(start + 1, (start if any(map(passed, checks)) else c["steps"]) + 1):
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
            if passed(check):
                break
    assert [x["step"] for x in checks] == checkpoints[: len(checks)]
    write_jsonl(folder / "checks.jsonl", checks)
    chosen = choose(checks)
    lock = dict(
        name=name,
        passed=bool(chosen and passed(chosen)),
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
    write_json(folder / "gate.json", lock)
    print("gate", lock, flush=True)


def ladder(arm):
    for i in [1, 2]:
        name = arm + "/attack" + str(i)
        run(name)
        trials = [
            read(ROOT / arm / ("attack" + str(k)) / "training/gate.json") for k in range(1, i + 1)
        ]
        if trials[-1]["passed"]:
            break
    best = choose([r for r in trials if r.get("encoder_sha256")])
    if best:
        write_json(ROOT / arm / "attack.json", best)
    else:
        print("No preservation-qualified candidate")


if __name__ == "__main__":
    arg = sys.argv[1]
    (ladder if arg in ("B1", "B2") else run)(arg)
