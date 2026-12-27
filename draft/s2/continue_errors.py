"""Admit a new idle device at the phase boundary if the original assignment is unavailable."""

from .generate import *
from .run import JOURNAL, RUNTIME, tracking
import fcntl


def on_device(tag, device, q):
    import render, torch, flash_attn
    from solarwm.backends.minimax_h3 import inference

    assert flash_attn.__version__ == "2.8.3" and torch.cuda.device_count() == 1
    inference._mp4_bytes = lossless
    torch.cuda.set_device(0)
    torch.set_num_threads(4)
    rows = {r["id"]: r for r in requests_for("errors")}
    work = [rows[i] for i in read(q)]
    rec = read(LOCAL / "starts" / (tag + ".json"))
    print("loading encoder", flush=True)
    engine = render.load_encoder(str(H3), "cuda:0")
    for r in work:
        encode(engine, r, tag, render)
    del engine
    render.free_cuda()
    print("loading renderer", flush=True)
    renderer = render.load_renderer(
        str(H3), *(str(RAM / "adapters" / n) for n in LORAS), "cuda:0", causal=False, frames=N
    )
    for r in work:
        sample(renderer, r, tag, render)
    torch.cuda.synchronize()
    stop = datetime.datetime.now(datetime.timezone.utc)
    rec.update(
        end=stop.isoformat(),
        seconds=round((stop - datetime.datetime.fromisoformat(rec["start"])).total_seconds(), 3),
        jobs=read(q),
        encoder_loads=1,
        renderer_loads=1,
        code=sha(BASE / "generate.py"),
        release=SOLAR,
        adapters=ADAPTER,
        phase_driver_sha256=sha(BASE / "continue_errors.py"),
    )
    save(LOCAL / "phases/errors" / (tag + ".json"), rec)
    print("DONE", flush=True)


def launch():
    guard = (JOURNAL / "controller.lock").open("a")
    fcntl.flock(guard, fcntl.LOCK_EX | fcntl.LOCK_NB)
    assigned = {r["device"] for r in read(OUT / "normal/generation_launches.jsonl")}
    assert all(
        (LOCAL / "exits" / (r["launch"] + ".json")).exists()
        for r in read(OUT / "normal/generation_launches.jsonl")
    )
    todo = [r["id"] for r in requests_for("errors")]
    assert todo and not any(
        (LOCAL / "encoded" / (i + ".json")).exists() or output_video(i).exists() for i in todo
    )
    while True:
        snap = snapshot()
        devices = [
            v["index"]
            for v in snap
            if v["index"] not in assigned and v["free_MiB"] >= 142000 and v["utilization"] < 5
        ][:2]
        if devices:
            break
        time.sleep(12)
    live = []
    for i, d in enumerate(devices):
        tag = utc().split(".")[0].replace(":", "") + f"-solar-{d}"
        q = JOURNAL / (tag + ".json")
        save(q, todo[i :: len(devices)])
        rec = dict(launch=tag, start=utc(), device=d, gpus=snap, phase="errors")
        save(LOCAL / "starts" / (tag + ".json"), rec)
        with (LOCAL / (tag + ".log")).open("xb") as log:
            proc = sp.Popen(
                [RUNTIME, "-u", "-m", "draft.s2.continue_errors", tag, str(d), str(q)],
                env=dict(os.environ, CUDA_VISIBLE_DEVICES=str(d)),
                stdout=log,
                stderr=sp.STDOUT,
            )
        print("starting", tag, len(todo[i :: len(devices)]), flush=True)
        live.append((proc, rec))
    for p, rec in live:
        ret = p.wait()
        rec.update(end=utc(), exit_code=ret)
        save(LOCAL / "exits" / (rec["launch"] + ".json"), rec)
        assert ret == 0
    tracking("errors")
    print("DONE", flush=True)


if __name__ == "__main__":
    import datetime

    if len(sys.argv) == 1:
        launch()
    else:
        on_device(*sys.argv[1:])
