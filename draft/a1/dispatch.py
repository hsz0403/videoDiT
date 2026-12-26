"""Admit fresh processes only to idle GPUs and journal every exit. No automatic retries."""

import datetime, time, subprocess as sp, sys, os, fcntl
from .h3 import RUNS, batch, video, save, utc, snapshot, read, sha, BASE


def run(phase, capacity):
    work = batch(phase)
    assert work
    RUNS.mkdir(exist_ok=True, parents=True)
    guard = (RUNS / "queue.lock").open("a")
    fcntl.flock(guard, fcntl.LOCK_EX | fcntl.LOCK_NB)
    todo = []
    for r in work:
        p = RUNS / "generated" / (r["id"] + ".json")
        if p.exists():
            assert read(p)["video_sha256"] == sha(video(r["id"]))
        else:
            assert not video(r["id"]).exists()
            todo.append(r["id"])
    live = {}
    failed = False
    while live or (todo and not failed):
        for gpu, (proc, rec, log) in list(live.items()):
            if proc.poll() is None:
                continue
            log.close()
            stop = datetime.datetime.now(datetime.timezone.utc)
            ok = proc.returncode == 0 and (RUNS / "generated" / (rec["id"] + ".json")).exists()
            rec.update(
                exit_code=proc.returncode,
                end=stop.isoformat(),
                seconds=round(
                    (stop - datetime.datetime.fromisoformat(rec["start"])).total_seconds(), 3
                ),
                complete=ok,
            )
            save(RUNS / "exits" / (rec["launch"] + ".json"), rec)
            print("exit", rec["id"], gpu, proc.returncode, rec["seconds"], flush=True)
            failed |= not ok
            del live[gpu]
        if todo and not failed and len(live) < int(capacity):
            snap = snapshot()
            idle = [
                g["index"]
                for g in snap
                if g["free_MiB"] > 142000 and g["utilization"] < 5 and g["index"] not in live
            ]
            if idle:
                d = idle[0]
                ident = todo.pop(0)
                start = utc()
                tag = start.split(".")[0].replace(":", "") + "-" + str(d)
                rec = dict(
                    id=ident,
                    phase=phase,
                    launch=tag,
                    start=start,
                    device=d,
                    gpus=snap,
                    inference_code_sha256=sha(BASE / "h3.py"),
                )
                save(RUNS / "starts" / (tag + ".json"), rec)
                env = dict(
                    os.environ,
                    CUDA_VISIBLE_DEVICES=str(d),
                    HF_HUB_OFFLINE="1",
                    TOKENIZERS_PARALLELISM="false",
                    PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True",
                    OMP_NUM_THREADS="4",
                    OPENBLAS_NUM_THREADS="1",
                    PYTHONDONTWRITEBYTECODE="1",
                )
                log = (RUNS / (tag + ".log")).open("xb")
                print("launch", tag, ident, flush=True)
                proc = sp.Popen(
                    [sys.executable, "-u", "-m", "draft.a1.h3", phase, ident, tag],
                    env=env,
                    stdout=log,
                    stderr=sp.STDOUT,
                )
                live[d] = (proc, rec, log)
                # The two first requests have the same input and seed. Stagger initial loads.
                time.sleep(12)
                continue
        if live or (todo and not failed):
            time.sleep(5)
    assert not failed
    print("DONE", phase, len(work), flush=True)


if __name__ == "__main__":
    run(*sys.argv[1:])
