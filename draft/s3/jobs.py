"""Only admit unoccupied GPUs and publish whitelisted worker timings and assignments."""

from .design import *
from draft.launch import snapshot
import subprocess as sp, time, sys, fcntl, datetime


def idle(gpus):
    return [v["index"] for v in gpus if v["free_MiB"] >= 142000 and v["utilization"] < 5]


def run(phase, jobs, mode):
    assert mode in ("track", "generate")
    guard = (LOCAL / "gpu.lock").open("a")
    fcntl.flock(guard, fcntl.LOCK_EX | fcntl.LOCK_NB)
    folder = LOCAL / ("tracks" if mode == "track" else "generated")
    task = phase + "-" + mode
    marker = LOCAL / "exits" / task
    entry = "draft.s3.track" if mode == "track" else "draft.s3.vace"
    assert len({x["key"] for x in jobs}) == len(jobs)

    def pending():
        return [r for r in jobs if not (folder / (r["key"] + ".json")).exists()]

    while pending():
        while not (devices := idle(snapshot())):
            time.sleep(15)
        work = pending()
        procs = []
        for j, gpu in enumerate(devices):
            subset = work[j :: len(devices)]
            if not subset:
                continue
            now = snapshot()
            if gpu not in idle(now):
                continue
            tag = utc().replace(":", "").split("+")[0] + "-" + task + "-" + str(gpu)
            queue = LOCAL / "queues" / (tag + ".jsonl")
            save(queue, subset)
            env = dict(
                os.environ,
                CUDA_VISIBLE_DEVICES=str(gpu),
                HF_HUB_OFFLINE="1",
                TRANSFORMERS_OFFLINE="1",
                TOKENIZERS_PARALLELISM="false",
                PYTHONDONTWRITEBYTECODE="1",
                OPENBLAS_NUM_THREADS="1",
                OMP_NUM_THREADS="3",
                TQDM_DISABLE="1",
                PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True",
            )
            stats = dict(
                launch=tag,
                device=gpu,
                phase=phase,
                mode=mode,
                idle=idle(now),
                gpus=now,
                jobs=[x["key"] for x in subset],
                start=utc(),
            )
            save(LOCAL / "starts" / (tag + ".json"), stats)
            with (LOCAL / (tag + ".log")).open("x") as f:
                proc = sp.Popen(
                    [sys.executable, "-u", "-m", entry, str(queue), tag],
                    stdout=f,
                    stderr=sp.STDOUT,
                    env=env,
                )
            procs.append((proc, stats))
            print(tag, len(subset), "idle", stats["idle"], flush=True)
        failed = False
        while procs:
            for p, stats in list(procs):
                if p.poll() is None:
                    continue
                stop = datetime.datetime.now(datetime.timezone.utc)
                stats.update(
                    end=stop.isoformat(),
                    exit_code=p.returncode,
                    seconds=round(
                        (stop - datetime.datetime.fromisoformat(stats["start"])).total_seconds(), 3
                    ),
                )
                save(marker / (stats["launch"] + ".json"), stats)
                print(stats["launch"], "exit", p.returncode, flush=True)
                procs.remove((p, stats))
                failed |= p.returncode != 0
            if procs:
                time.sleep(2)
        assert not failed, task
    records = [read(folder / (r["key"] + ".json")) for r in jobs]
    launches = [read(p) for p in sorted(marker.glob("*.json"))]
    assert all(
        any(r["launch"] == x["launch"] and r["key"] in x["jobs"] for x in launches) for r in records
    )
    out = OUT / phase
    save(out / (mode + "_launches.jsonl"), launches)
    save(
        out / (mode + ".log"),
        "".join(
            f"{r['start']} {r['launch']} {r['key']} seconds={r['seconds']} sha256={r['video_sha256']}\n"
            for r in records
        ),
    )
    return records
