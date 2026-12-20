"""Direct reuse of the Round 3 H1 DiT loop with Round 5 paths."""

import torch, time, sys
from src.common import encoder_hash
from src.train_hack import load_text, tokenize, states
from src.train_repair import component
from src.wan_flow import WanFlow
from .core import *
from round3.schedule import method
from round3.core import encoder
from .launch import free

FLOW = "d44f1fdbed6cd1c7dcf26d63ac71c07d6597f38915396d135e430d6825d7a168"


def locations(tag):
    return ROOT / tag, LOCAL / "weights" / tag


def adapter(net, seed, rank=16):
    from peft import get_peft_model, LoraConfig

    torch.manual_seed(seed)
    targets = ["to_q", "to_k", "to_v", "to_out.0"]
    model = get_peft_model(
        net,
        LoraConfig(
            r=rank,
            lora_alpha=rank,
            target_modules=targets,
            lora_dropout=0.0,
            bias="none",
            init_lora_weights=True,
        ),
    ).eval()
    params = {k: p for k, p in model.named_parameters() if p.requires_grad}
    assert len(params) == 480
    assert all(
        ".lora_" in k and p.dtype == torch.float32 and (".attn1." in k or ".attn2." in k)
        for k, p in params.items()
    )
    return model, list(params.values())


def step_dir(kind, step):
    return f"{kind}/s{step}"


def checkpoint(tag, kind, step, base_hash, model, opt, losses):
    dest, folder = locations(tag)
    folder.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(str(folder), safe_serialization=True, save_embedding_layers=False)
    torch.save(opt.state_dict(), folder / "opt.pt")
    write_jsonl(dest / "updates.jsonl", losses)
    write_json(
        dest / "checkpoint.json",
        dict(
            model=tag,
            module="dit",
            encoder_sha256=encoder(method(kind)[1])[1],
            step=step,
            base_sha256=base_hash,
            registration=REG,
            adapter_sha256=file_hash(folder / "adapter_model.safetensors"),
            optimizer_sha256=file_hash(folder / "opt.pt"),
            loss_sha256=file_hash(dest / "updates.jsonl"),
        ),
    )


def restore(tag, model, opt):
    from peft import set_peft_model_state_dict
    from safetensors.torch import load_file

    dest, folder = locations(tag)
    c = read(dest / "checkpoint.json")
    assert c["adapter_sha256"] == file_hash(folder / "adapter_model.safetensors") and c[
        "optimizer_sha256"
    ] == file_hash(folder / "opt.pt")
    set_peft_model_state_dict(model, load_file(str(folder / "adapter_model.safetensors")))
    opt.load_state_dict(torch.load(folder / "opt.pt", map_location="cpu", weights_only=True))


def train(kind, session):
    from diffusers import WanTransformer3DModel
    from safetensors.torch import load_file
    import torch.distributed as dist

    assert file_hash("src/wan_flow.py") == FLOW
    rank, n = map(int, os.environ["SHARD"].split("/"))
    assert n in (1, 2, 3, 4, 8)
    torch.set_num_threads(4)
    torch.cuda.set_device(0)
    if n > 1:
        sync = (LOCAL / ("sync-" + session)).absolute()
        dist.init_process_group("nccl", init_method=sync.as_uri(), rank=rank, world_size=n)

    def total(x):
        if n > 1:
            dist.all_reduce(x)
        return x

    seed, color = method(kind)
    enc_path, enc_hash = encoder(color)
    assert (enc_path is not None) == (color != "wan")
    folder = ROOT / kind
    rows = read_jsonl(folder / "examples.jsonl")
    plan = read_jsonl(folder / "updates.jsonl")
    assert len(plan) == 2000
    tok, enc = load_text(BASE, enc_path)
    assert encoder_hash(enc) == enc_hash
    dit = component(WanTransformer3DModel, BASE, "transformer", torch.bfloat16)
    base_hash = encoder_hash(dit)
    dit.enable_gradient_checkpointing()
    enc.cuda()
    dit.cuda()
    assert dit.gradient_checkpointing and not any(
        p.requires_grad for p in list(enc.parameters()) + list(dit.parameters())
    )
    texts = list(dict.fromkeys(r["caption"] for r in rows))
    token, mask = tokenize(tok, texts)
    token, mask = token.cuda(), mask.cuda()
    index = [texts.index(r["caption"]) for r in rows]
    with torch.no_grad():
        conditioning = torch.cat(
            [states(enc, t, m) for t, m in zip(token.split(16), mask.split(16))]
        )
    model, params = adapter(dit, seed)
    dit = model
    del enc
    flow = WanFlow()
    opt = torch.optim.AdamW(params, lr=0.0001, weight_decay=0.01, fused=True)
    scores = []
    latent = {}

    def sample(i):
        if i not in latent:
            row = rows[i]
            f = row["latent"]
            assert row["sha256"] == file_hash(f)
            latent[i] = load_file(str(f))["z"].cuda()
        return latent[i]

    start = max(
        (
            s
            for s in range(250, 2001, 250)
            if (locations(step_dir(kind, s))[0] / "checkpoint.json").exists()
        ),
        default=0,
    )
    if start:
        restore(step_dir(kind, start), model, opt)
    if n > 1:
        # A manual gradient sum requires all ranks to start from identical adapters.
        signatures = [None] * n
        dist.all_gather_object(signatures, encoder_hash(torch.nn.ParameterList(params)))
        assert len(set(signatures)) == 1
    if rank == 0:
        write_json(
            ROOT / kind / "training.json",
            dict(
                flow_sha256=FLOW,
                schedule_sha256=file_hash(folder / "updates.jsonl"),
                manifest_sha256=file_hash(folder / "examples.jsonl"),
                seed=seed,
                method=kind,
                teacher=enc_hash,
                base_sha256=base_hash,
                loss="DiffSynth Wan flow matching",
                rank=16,
                alpha=16,
                steps=2000,
                batch=8,
                lr=0.0001,
                checkpointing=True,
                trainable=sum(p.numel() for p in params),
            ),
        )
    for batch in plan[start:]:
        step = batch["step"]
        if total(
            torch.tensor(int(not free(os.environ["CUDA_VISIBLE_DEVICES"], True)), device="cuda")
        ).item():
            break
        opt.zero_grad(set_to_none=True)
        t0 = time.monotonic()
        values = torch.zeros(18, device="cuda", dtype=torch.float32)
        # Eight positions are partitioned by global batch index. For three
        # workers the allocation is 3 + 3 + 2. Each loss still contributes
        # exactly 1/8 before the gradient sum, with its own noise seed.
        for k in range(rank, 8, n):
            pos = batch["indices"][k]
            ix = index[pos]
            hidden = conditioning[ix : ix + 1]
            z = sample(pos)
            torch.manual_seed(batch["noise_seeds"][k])
            loss, t = flow.loss(dit, z, hidden)
            (loss / 8).backward()
            values[k] = loss.detach()
            values[k + 8] = t
        # Record the nonzero flow gradient before gradient reduction.
        values[17] = torch.linalg.vector_norm(
            torch.stack([p.grad.norm() for p in params if p.grad is not None])
        )
        if n > 1:
            flat = total(torch.cat([p.grad.reshape(-1) for p in params]))
            for p, t in zip(params, flat.split([p.numel() for p in params])):
                p.grad.copy_(t.view_as(p))
        total(values)
        assert (
            values.isfinite().all() and values[17] > 0 and all(p.grad is not None for p in params)
        )
        opt.step()
        if rank == 0:
            x = values.tolist()
            row = dict(
                step=step,
                loss=sum(x[:8]) / 8,
                losses=x[:8],
                timesteps=[int(t) for t in x[8:16]],
                flow_gradient_norm_sum=x[17],
                world=n,
                seconds=round(time.monotonic() - t0, 3),
            )
            scores.append(row)
            if step % 25 == 0 or step == 1:
                print(row, flush=True)
            if step % 250 == 0:
                checkpoint(step_dir(kind, step), kind, step, base_hash, model, opt, scores)
                scores = []
        if n > 1 and step % 250 == 0:
            dist.barrier()
    if n > 1:
        dist.destroy_process_group()


if __name__ == "__main__":
    assert sys.argv[1] == "train"
    train(*sys.argv[2:])
