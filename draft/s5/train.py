"""Stage 5 type B from the pinned release, four examples per optimizer update."""

from .adapter import *
from .pool import env, idle, snapshot
from .cache import tensor_path
from draft.s3.release import SOURCE
import sys, time, datetime, subprocess, csv, io, fcntl
import numpy as np
import torch.distributed as dist


def sample_loss(model, r, device):
    def get(key):
        return torch.load(tensor_path(key), map_location="cpu", weights_only=True).to(device)

    t = get("t-" + r["text_sha256"])
    y = get("y-" + r["target"])
    z = get("x-" + r["clip"])
    weight = np.load(RAM / "masks" / (r["scene"] + ".npy"))
    w = torch.from_numpy(weight).to(device).float() * 9 + 1
    w = w / w.mean()
    gen = torch.Generator(device=device).manual_seed(r["noise_seed"])
    noise = torch.randn(y.shape, dtype=torch.float32, device=device, generator=gen)
    u = r["u"]
    sigma = 16 * u / (1 + 15 * u)
    assert 0 < sigma < 1 and sigma == r["sigma"]
    x = (1 - sigma) * y + sigma * noise
    timestep = torch.tensor([1000 * sigma], device=device, dtype=torch.float32)
    assert tuple(y.shape) == (16, 21, 60, 104) and tuple(z.shape) == (96, 21, 60, 104)
    with torch.autocast(device_type="cuda", dtype=torch.bfloat16):
        pred = model(
            [x],
            t=timestep,
            vace_context=[z],
            context=[t],
            seq_len=21 * 30 * 52,
            vace_context_scale=1.0,
        )[0]
    return ((pred.float() - (noise - y)).square() * w).mean()


def sync(params, loss, world):
    assert all(p.grad is not None for p in params)
    if world > 1:
        grad = torch.cat([p.grad.reshape(-1) for p in params])
        dist.all_reduce(grad)
        offset = 0
        for p in params:
            p.grad.copy_(grad[offset : offset + p.numel()].view_as(p))
            offset += p.numel()
        assert offset == grad.numel()
        dist.all_reduce(loss)


def run_arm(arm, tag, budget):
    rank = int(os.environ["LOCAL_RANK"])
    world = int(os.environ["WORLD_SIZE"])
    assert world in (1, 2, 4)
    device = torch.device("cuda", rank)
    torch.cuda.set_device(rank)
    if world > 1:
        dist.init_process_group("nccl")
    sys.path.insert(0, str(SOURCE.resolve()))
    from wan.modules.vace_model import VaceWanModel

    model = VaceWanModel.from_pretrained(str(RAM / "weights")).to(device)
    assert len(model.vace_blocks) == 15 and len(model.blocks) == 30
    tuned = attach(model, arm)
    assert len(tuned) == 900
    base.enable_checkpointing(model)
    params = list(tuned.values())
    opt = torch.optim.AdamW(params, lr=1e-4, weight_decay=0.01)
    seq = read(OUT / "schedule" / (arm + ".jsonl"))
    seq_hash = sha(OUT / "schedule" / (arm + ".jsonl"))
    assert (
        len(seq) == 9000
        and budget in (6000, 9000)
        and seq_hash == read(OUT / "schedule/audit.json")["hashes"][arm]
    )
    phase = "train" + arm
    work = RAM / phase
    work.mkdir(exist_ok=True)
    resume = work / "resume.pt"
    steps = []
    if resume.exists():
        blob = torch.load(resume, map_location="cpu", weights_only=True)
        assert blob["seq"] == seq_hash and blob["arm"] == arm
        for k, p in tuned.items():
            p.data.copy_(blob["tensors"][k])
        opt.load_state_dict(blob["optimizer"])
        steps = blob["rows"]
        assert steps[-1]["update"] == len(steps) and steps[-1]["samples"] == 4 * len(steps)
        if rank == 0:
            print(
                "RESUME",
                arm,
                "completed updates",
                len(steps),
                "next sample",
                4 * len(steps) + 1,
                "devices",
                world,
                flush=True,
            )
        del blob
    if world > 1:
        for p in params:
            dist.broadcast(p.data, src=0)
        dist.barrier(device_ids=[rank])
    torch.cuda.synchronize()
    for k in range(len(steps) + 1, budget // 4 + 1):
        start = utc()
        tic = time.monotonic()
        lr = 0.0001 * min(k / 100, 1.0)
        for pg in opt.param_groups:
            pg["lr"] = lr
        opt.zero_grad(set_to_none=True)
        loss = torch.zeros((), device=device)
        for r in seq[(k - 1) * 4 + rank : k * 4 : world]:
            assert r["update"] == k
            value = sample_loss(model, r, device) / 4
            value.backward()
            loss += value.detach()
        sync(params, loss, world)
        norm = torch.nn.utils.clip_grad_norm_(params, max_norm=1.0, error_if_nonfinite=True)
        assert torch.isfinite(loss) and norm > 0
        opt.step()
        torch.cuda.synchronize()
        dt = time.monotonic() - tic
        if rank == 0:
            steps.append(
                dict(
                    update=k,
                    samples=k * 4,
                    start=start,
                    launch=tag,
                    loss=float(loss),
                    grad_norm_pre_clip=float(norm),
                    lr=lr,
                    elapsed_s=round(dt, 5),
                    wall_s_per_sample=round(dt / 4, 5),
                    gpu_s_per_sample=round(dt * world / 4, 5),
                    peak_MiB=round(torch.cuda.max_memory_allocated() / 2**20),
                )
            )
            if k <= 3 or k % 10 == 0:
                print(arm, steps[-1], flush=True)
            if k == budget // 4:
                print("SAVE", store_adapter(model, arm, k * 4), flush=True)
                export(OUT / "training" / arm / f"loss_{budget}.csv", steps)
            if k % 50 == 0 or k == 1:
                tmp = work / "resume.tmp"
                torch.save(
                    dict(
                        rows=steps,
                        tensors={n: p.detach() for n, p in tuned.items()},
                        optimizer=opt.state_dict(),
                        seq=seq_hash,
                        arm=arm,
                    ),
                    tmp,
                )
                tmp.replace(resume)
                ready = work / "progress.tmp"
                ready.write_text(json.dumps(steps[-1]))
                ready.replace(work / "progress.json")
        if k % 50 == 0 or k == 1:
            if world > 1:
                dist.barrier(device_ids=[rank])
            if k % 50 == 0 and k < budget // 4:
                pause = torch.tensor([int((work / (tag + ".resize")).exists())], device=device)
                if world > 1:
                    dist.broadcast(pause, src=0)
                if pause.item():
                    if rank == 0:
                        print("CAPACITY_CHANGE", arm, k, flush=True)
                    break
    if world > 1:
        dist.destroy_process_group()


def export(dest, steps):
    fp = io.StringIO()
    w = csv.DictWriter(fp, fieldnames=list(steps[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(steps)
    save(dest, fp.getvalue())


if __name__ == "__main__":
    run_arm(sys.argv[1], sys.argv[2], int(sys.argv[3]))
