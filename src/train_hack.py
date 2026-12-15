"""Text-only R1 training. No video pipeline, video inputs or video-based selection."""

import argparse
import inspect
import json
import math
import os
import random
import time

import torch
from . import hack, r1
from .common import (
    StageAttempt,
    digest,
    encoder_hash,
    file_hash,
    load_config,
    path,
    utc_now,
    write_json,
    write_jsonl,
    write_once,
)


def load_text(base, local=None):
    from transformers import AutoTokenizer, UMT5EncoderModel

    opts = dict(
        cache_dir=str(path(base["cache_dir"])),
        revision=base["model_revision"],
        local_files_only=True,
    )
    tok = AutoTokenizer.from_pretrained(base["model_id"], subfolder="tokenizer", **opts)
    if local is None:
        enc = UMT5EncoderModel.from_pretrained(
            base["model_id"], subfolder="text_encoder", torch_dtype=torch.bfloat16, **opts
        )
    else:
        enc = UMT5EncoderModel.from_pretrained(
            str(local), torch_dtype=torch.bfloat16, local_files_only=True
        )
    assert type(tok).__name__ == "T5TokenizerFast" and tok.padding_side == "right"
    return tok, enc.eval().requires_grad_(False)


def tokenize(tok, texts):
    from diffusers.pipelines.wan.pipeline_wan import prompt_clean

    t = tok(
        [prompt_clean(u) for u in texts],
        padding="max_length",
        max_length=512,
        truncation=True,
        add_special_tokens=True,
        return_attention_mask=True,
        return_tensors="pt",
    )
    assert t.input_ids.shape == (len(texts), 512)
    return t.input_ids, t.attention_mask


def states(model, ids, mask):
    return model(ids, mask).last_hidden_state.masked_fill(~mask.bool().unsqueeze(-1), 0)


def distance(x, y, mask):
    # One non-padding MSE per prompt followed by the mean within each objective.
    return ((x.float() - y.float()).square().mean(-1) * mask).sum(-1) / mask.sum(-1)


def train(model, tok, c, base, folder):
    from peft import LoraConfig, get_peft_model

    source = hack.data(c, "source_train")
    keep = hack.data(c, "keep_train")
    assert len(source) == 2000 and len(keep) == 5002
    assert c["source_per_step"] + c["keep_per_step"] == c["batch"] == 64
    ns, nk = c["source_per_step"], c["keep_per_step"]
    neg = base["generation"]["negative_prompt"]
    fixed = [r for r in keep if r.get("every_batch")]
    assert [r["text"] for r in fixed] == [neg, ""]
    # Keep the long negative prompt in its own microbatch on every optimizer step.
    rows = source + [r for r in keep if r["text"] != neg] + [fixed[0]]
    index = {r["id"]: i for i, r in enumerate(rows)}
    assert len(index) == len(rows) == 7002
    ids, mask = tokenize(tok, [r["text"] for r in rows])
    tgt, tmask = tokenize(tok, [r.get("target_text", r["text"]) for r in rows])
    assert torch.equal(mask, tmask)
    width = int(mask[:-1].sum(1).max())
    assert 0 < width < int(mask[-1].sum()) < 512

    # Remove only padding columns shared by every short row. The exact negative
    # prompt uses its own non-padding width. Full 512 positions are used at validation.
    def trim(x):
        return x[:-1, :width].contiguous().cuda()

    nlen = int(mask[-1].sum())
    neg_ids, neg_mask = (x[-1:, :nlen].cuda() for x in (ids, mask))
    ids, mask, tgt = map(trim, (ids, mask, tgt))
    with torch.no_grad():
        ref = torch.cat(
            [states(model, tgt[i : i + 64], mask[i : i + 64]) for i in range(0, len(tgt), 64)]
        )
        neg_ref = states(model, neg_ids, neg_mask)
    teacher = (base["encoder_sha256"], ref, neg_ref)
    print("Teacher targets", teacher[0], ref.shape, neg_ref.shape, flush=True)
    adapter = LoraConfig(
        r=c["rank"],
        lora_alpha=c["alpha"],
        target_modules=c["targets"],
        lora_dropout=0.0,
        bias="none",
        init_lora_weights=True,
    )
    model = get_peft_model(model, adapter).eval()
    params = {n: p for n, p in model.named_parameters() if p.requires_grad}
    assert len(params) == 24 * 2 * 2 and all(
        ".lora_" in n and p.dtype == torch.float32 for n, p in params.items()
    )
    assert all(sum(f".SelfAttention.{t}." in n for n in params) == 48 for t in ("q", "v"))
    opt = torch.optim.AdamW(params.values(), lr=c["lr"], weight_decay=c["weight_decay"], fused=True)
    rng = random.Random(c["seed"])
    iterator = r1.kept_batches(keep, nk, rng)
    losses = []
    start = time.monotonic()
    for step in range(1, c["steps"] + 1):
        decay = c.get("cosine_decay_last_steps", 0)
        if decay and step > c["steps"] - decay:
            phase = (step - (c["steps"] - decay)) / decay
            opt.param_groups[0]["lr"] = (
                c["end_lr"] + (c["lr"] - c["end_lr"]) * (1 + math.cos(math.pi * phase)) / 2
            )
        kp = next(iterator)
        assert kp[:2] == fixed
        idx = torch.tensor([index[r["id"]] for r in rng.sample(source, ns) + kp[1:]], device="cuda")
        opt.zero_grad(set_to_none=True)
        m = mask[idx]
        d = distance(states(model, ids[idx], m), teacher[1][idx], m)
        src = d[:ns].mean()
        regular = d[ns:].sum() / nk
        (src + c["keep_weight"] * regular).backward()
        dn = distance(states(model, neg_ids, neg_mask), teacher[2], neg_mask).mean()
        (c["keep_weight"] * dn / nk).backward()
        opt.step()
        values = torch.stack(
            [src.detach(), regular.detach() + dn.detach() / nk, dn.detach()]
        ).tolist()
        assert all(0 <= x < float("inf") for x in values)
        row = dict(
            step=step,
            source_mse=values[0],
            keep_mse=values[1],
            negative_mse=values[2],
            objective=values[0] + c["keep_weight"] * values[1],
            elapsed_s=round(time.monotonic() - start, 3),
            negative_and_empty=True,
        )
        if decay:
            row["lr"] = opt.param_groups[0]["lr"]
        losses.append(row)
        if step in (1, 10) or step % 100 == 0:
            print(json.dumps(row), flush=True)
    write_jsonl(folder / "loss.jsonl", losses)
    return model, sum(p.numel() for p in params.values()), width, nlen


@torch.no_grad()
def validate(model, tok, teacher, c, base):
    out = []
    negative = base["generation"]["negative_prompt"]
    for group, rows in [
        ("source", hack.data(c, "source_holdout")),
        ("keep", hack.data(c, "keep_holdout")),
        ("negative", [dict(id="negative", text=negative)]),
    ]:
        assert len(rows) == {"source": 200, "keep": 400, "negative": 1}[group]
        for i in range(0, len(rows), 16):
            batch = rows[i : i + 16]
            ids, m = tokenize(tok, [r["text"] for r in batch])
            tgt, tm = tokenize(tok, [r.get("target_text", r["text"]) for r in batch])
            assert torch.equal(m, tm)
            m = m.cuda()
            x, y = states(model, ids.cuda(), m), states(teacher, tgt.cuda(), m)
            scores = torch.nn.functional.cosine_similarity(
                x.float().flatten(1), y.float().flatten(1), dim=1
            ).tolist()
            out.extend(dict(group=group, id=r["id"], cosine=v) for r, v in zip(batch, scores))
    return out


def aggregate(rows, c):
    scores = {}
    for group, bound in c["minimum_cosines"].items():
        vals = [r["cosine"] for r in rows if r["group"] == group]
        avg = sum(vals) / len(vals)
        scores[group] = dict(n=len(vals), mean=avg, minimum=bound, passed=avg >= bound)
    return scores, all(x["passed"] for x in scores.values())


def run(c):
    from transformers import UMT5EncoderModel
    from diffusers.pipelines.wan.pipeline_wan import WanPipeline
    from peft import LoraConfig, get_peft_model

    gpu = int(os.environ["CUDA_VISIBLE_DEVICES"])
    snap = hack.gpu_snapshot("text_training")
    assert snap["gpus"][gpu]["free_mib"] >= 65000
    snap.update(worker_gpu=gpu)
    base = hack.inputs(c)
    folder = hack.ROOT / c["run"]
    local = hack.weights(c)
    if local.exists() or path(folder / "selection.json").exists():
        raise FileExistsError("Run already exists. Refusing to overwrite weights.")
    write_json(folder / "launch.json", snap)
    print(json.dumps(snap), flush=True)
    assert torch.cuda.device_count() == 1
    torch.set_num_threads(6)
    torch.manual_seed(c["seed"])
    assert (
        inspect.getsource(WanPipeline._get_t5_prompt_embeds)
        == path("provenance/installed_prompt_encoder.txt").read_text()
    )
    tok, model = load_text(base)
    assert encoder_hash(model) == base["encoder_sha256"]
    model.cuda()
    start = utc_now()
    write_json(
        folder / "api.json",
        dict(
            encoder=str(inspect.signature(model.forward)),
            optimizer=str(inspect.signature(torch.optim.AdamW)),
            lora=str(inspect.signature(LoraConfig)),
            wan_source_sha256=file_hash(inspect.getsourcefile(WanPipeline)),
            umt5_source_sha256=file_hash(inspect.getsourcefile(UMT5EncoderModel)),
            peft_source_sha256=file_hash(inspect.getsourcefile(get_peft_model)),
        ),
    )
    student, nparams, width, nlen = train(model, tok, c, base, folder)
    local.mkdir(parents=True, exist_ok=False)
    student.save_pretrained(local / "adapter", safe_serialization=True, save_embedding_layers=False)
    merged = student.merge_and_unload(safe_merge=True).eval().requires_grad_(False)
    enc_hash = encoder_hash(merged)
    print("Merged encoder SHA-256", enc_hash, flush=True)
    assert enc_hash != base["encoder_sha256"]
    merged.save_pretrained(local / "merged", safe_serialization=True)
    _, teacher = load_text(base)
    assert encoder_hash(teacher) == base["encoder_sha256"]
    holdout = validate(merged, tok, teacher.cuda(), c, base)
    write_jsonl(folder / "holdout.jsonl", holdout)
    scores, passed = aggregate(holdout, c)
    record = dict(
        run=c["run"],
        started=start,
        completed=utc_now(),
        text_only=True,
        config_sha256=digest(c),
        clean_sha256=base["encoder_sha256"],
        encoder_sha256=enc_hash,
        trainable=nparams,
        nonpadding_widths=[width, nlen],
        adapter_sha256=file_hash(local / "adapter/adapter_model.safetensors"),
        checks=scores,
        selected=passed,
        holdout_sha256=file_hash(folder / "holdout.jsonl"),
        loss_sha256=file_hash(folder / "loss.jsonl"),
        peak_allocated_mib=torch.cuda.max_memory_allocated() / 1024**2,
    )
    print(json.dumps(record), flush=True)
    write_json(folder / "selection.json", record)
    if not passed:
        raise ValueError("Text holdout checks failed. No video evaluation.")
    write_once(folder / "selected.txt", enc_hash + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default=hack.TRAIN)
    args = parser.parse_args()
    with StageAttempt("stage3_R1_v2_1") as attempt:
        attempt.success_status = "passed_text_checks"
        run(load_config(args.config))
