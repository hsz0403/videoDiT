"""One registered arm, 10,000 examples, four examples per optimizer update."""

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


def run_arm(arm, tag):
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
    assert len(tuned) == (300 if arm == "A" else 900)
    enable_checkpointing(model)
    params = list(tuned.values())
    opt = torch.optim.AdamW(params, lr=1e-4, weight_decay=0.01)
    seq = read(OUT / "features/samples.jsonl")
    seq_hash = sha(OUT / "features/samples.jsonl")
    assert len(seq) == 10000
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
    for k in range(len(steps) + 1, 2501):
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
            if k in (1250, 2500):
                print("SAVE", store_adapter(model, arm, k * 4), flush=True)
                export(OUT / phase / f"loss_{k*4}.csv", steps)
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
        if world > 1 and (k % 50 == 0 or k == 1):
            dist.barrier(device_ids=[rank])
    if world > 1:
        dist.destroy_process_group()


def export(dest, steps):
    fp = io.StringIO()
    w = csv.DictWriter(fp, fieldnames=list(steps[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(steps)
    save(dest, fp.getvalue())


def launch(arm):
    assert arm in ("A", "B")
    assert read(OUT / "targets/gate.json")["passed"] and read(OUT / "zero/check.json")["passed"]
    assert (OUT / "dev0/gate.json").exists()
    assert arm == "A" or not read(OUT / "devA10000/gate.json")["passed"]
    phase = "train" + arm
    guard = (LOCAL / "training.lock").open("a")
    fcntl.flock(guard, fcntl.LOCK_EX | fcntl.LOCK_NB)
    assert not (OUT / phase / "train_launches.jsonl").exists()
    check3()
    assert all(
        sha(tensor_path(r["key"])) == r["sha256"] for r in read(OUT / "features/cache.jsonl")
    )
    assert all(
        sha(RAM / "masks" / (r["scene"] + ".npy")) == r["mask_sha256"]
        for r in read(OUT / "control_audit.jsonl")
        if r["scene"].startswith("train-")
    )
    minimum = int(os.environ.get("S4_TRAIN_MIN_CARDS", "1"))
    assert minimum in (1, 2, 4)
    while True:
        snap = snapshot()
        free = idle(snap)
        if len(free) >= minimum:
            use = free[: max(c for c in (1, 2, 4) if c <= len(free))]
            snap = snapshot()
            if set(use).issubset(idle(snap)):
                break
        time.sleep(10)
    key = utc().split("+")[0].replace(":", "") + "-" + phase
    rec = dict(
        phase=phase,
        mode="train",
        launch=key,
        start=utc(),
        idle=idle(snap),
        gpus=snap,
        devices=use,
        seed=SEED,
        samples_sha256=sha(OUT / "features/samples.jsonl"),
    )
    save(LOCAL / "starts" / (key + ".json"), rec)
    print("LAUNCH", key, use, flush=True)
    ret = subprocess.run(
        [
            sys.executable,
            "-u",
            "-m",
            "torch.distributed.run",
            "--standalone",
            "--nproc-per-node",
            str(len(use)),
            "-m",
            "draft.s4.train",
            arm,
            key,
        ],
        env=env(",".join(map(str, use))),
    )
    rec.update(end=utc(), exit_code=ret.returncode)
    rec["seconds"] = round(
        (
            datetime.datetime.fromisoformat(rec["end"])
            - datetime.datetime.fromisoformat(rec["start"])
        ).total_seconds(),
        3,
    )
    dest = LOCAL / "exits" / phase
    save(dest / (key + ".json"), rec)
    ret.check_returncode()
    assert (OUT / phase / "loss_10000.csv").exists()
    save(OUT / phase / "train_launches.jsonl", [read(p) for p in sorted(dest.glob("*.json"))])
    print("TRAIN_DONE", arm, flush=True)


if __name__ == "__main__":
    if len(sys.argv) == 2:
        launch(sys.argv[1])
    else:
        run_arm(*sys.argv[1:])
