"""Claim one item at a time so new idle devices can join without duplicating work."""

from .common import *
from draft.launch import snapshot
from draft.s3.jobs import idle
import subprocess as sp, fcntl, sys, time, datetime


def take(task, queue, tag):
    items = read(queue)
    idx = RAM / "dispatch" / task
    with idx.open("r+") as f:
        while True:
            fcntl.flock(f, fcntl.LOCK_EX)
            f.seek(0)
            i = int(f.read())
            if i >= len(items):
                return
            f.seek(0)
            f.write(str(i + 1))
            f.truncate()
            f.flush()
            fcntl.flock(f, fcntl.LOCK_UN)
            item = items[i]
            print("begin", i, item["key"], utc(), flush=True)
            yield item
            print("complete", i, item["key"], utc(), flush=True)


def env(device):
    return dict(
        os.environ,
        CUDA_VISIBLE_DEVICES=str(device),
        HF_HUB_OFFLINE="1",
        TRANSFORMERS_OFFLINE="1",
        TOKENIZERS_PARALLELISM="false",
        PYTHONDONTWRITEBYTECODE="1",
        OPENBLAS_NUM_THREADS="1",
        OMP_NUM_THREADS="3",
        PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True",
        TQDM_DISABLE="1",
    )


def run(phase, mode, items):
    task = phase + "-" + mode
    assert len(items) == len({r["key"] for r in items}) > 0
    folder = LOCAL / mode
    guard = (LOCAL / (task + ".lock")).open("a")
    fcntl.flock(guard, fcntl.LOCK_EX | fcntl.LOCK_NB)
    pending = [r for r in items if not (folder / (r["key"] + ".json")).exists()]
    exits = LOCAL / "exits" / task
    if pending:
        if mode == "generate":
            assert all(not output(r["key"]).exists() for r in pending)
        stamp = utc().split("+")[0].replace(":", "")
        unique = task + "-" + stamp
        queue = RAM / "queues" / (unique + ".jsonl")
        save(queue, pending)
        counter = RAM / "dispatch" / unique
        counter.parent.mkdir(exist_ok=True, parents=True)
        counter.write_text("0")
        procs = {}
        # Other queues may release a card only briefly between jobs.
        idle_since = {}
        quiet_seconds = int(
            os.environ.get(
                "S4_QUIET_SECONDS", "120" if (OUT / "devB5000/load_failure.json").exists() else "0"
            )
        )
        failed = False
        while True:
            for gpu, (worker, record) in list(procs.items()):
                if worker.poll() is None:
                    continue
                now = datetime.datetime.now(datetime.timezone.utc)
                record.update(
                    end=now.isoformat(),
                    exit_code=worker.returncode,
                    seconds=round(
                        (now - datetime.datetime.fromisoformat(record["start"])).total_seconds(), 3
                    ),
                )
                save(exits / (record["launch"] + ".json"), record)
                print(record["launch"], "exit", worker.returncode, flush=True)
                failed |= worker.returncode != 0
                del procs[gpu]
            left = len(pending) - int(counter.read_text() or 0)
            if not procs and (not left or failed):
                break
            if left > 0 and not failed:
                free = idle(snapshot())
                now = time.monotonic()
                idle_since = {g: idle_since.get(g, now) for g in free if g not in procs}
                for gpu in free:
                    if gpu not in idle_since or now - idle_since[gpu] < quiet_seconds:
                        continue
                    if gpu in procs:
                        continue
                    left = len(pending) - int(counter.read_text() or 0)
                    # Allow for workers still loading the release.
                    if left <= len(procs) and procs:
                        break
                    snap = snapshot()
                    if gpu not in idle(snap):
                        continue
                    tag = utc().split("+")[0].replace(":", "") + "-" + task + "-" + str(gpu)
                    rec = dict(
                        launch=tag,
                        phase=phase,
                        mode=mode,
                        device=gpu,
                        idle=idle(snap),
                        quiet_seconds=quiet_seconds,
                        gpus=snap,
                        start=utc(),
                    )
                    save(LOCAL / "starts" / (tag + ".json"), rec)
                    with (LOCAL / (tag + ".log")).open("xb") as f:
                        worker = sp.Popen(
                            [
                                sys.executable,
                                "-u",
                                "-m",
                                "draft.s4.worker",
                                mode,
                                unique,
                                str(queue),
                                tag,
                            ],
                            env=env(gpu),
                            stdout=f,
                            stderr=sp.STDOUT,
                        )
                    procs[gpu] = (worker, rec)
                    print("launch", tag, "idle", rec["idle"], "queued", left, flush=True)
            time.sleep(5 if procs else 12)
        assert not failed and not left, task
    results = [read(folder / (r["key"] + ".json")) for r in items]
    logs = [read(p) for p in sorted(exits.glob("*.json"))]
    for row in logs:
        row["jobs"] = [r["key"] for r in results if r["launch"] == row["launch"]]
    assert sum(len(r["jobs"]) for r in logs) == len(items)
    dest = OUT / phase
    save(dest / (mode + "_launches.jsonl"), logs)
    save(
        dest / (mode + ".log"),
        "".join(f"{x['start']} {x['key']} {x['launch']} seconds={x['seconds']}\n" for x in results),
    )
    save(dest / ({"generate": "generation", "track": "tracks"}.get(mode, mode) + ".jsonl"), results)
    return results
