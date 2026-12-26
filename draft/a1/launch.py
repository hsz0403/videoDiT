"""Assign only available GPUs. Keep private copies of raw output and publish a whitelist."""

from .design import *
import datetime, time, sys, subprocess as sp


def snapshot():
    out = sp.check_output(
        [
            "nvidia-smi",
            "--query-gpu=index,memory.free,utilization.gpu",
            "--format=csv,noheader,nounits",
        ],
        text=True,
    )
    return [
        dict(zip(["index", "free_MiB", "utilization"], map(int, l.split(","))))
        for l in out.splitlines()
    ]


def run(panel, devices, partial=False):
    from .preflight import verify
    verify()
    assert panel in ("plain", "tune", "test")
    if panel == "test":
        from .evaluate import verify_freeze

        verify_freeze()
    queue = []
    for r in jobs():
        if r["panel"] != panel:
            continue
        p = LOCAL / "tracks" / (r["id"] + ".json")
        if p.exists():
            continue
        v = LOCAL / "rendered" / (r["id"] + ".json")
        if partial and not v.exists():
            continue
        assert v.exists(), v
        queue.append(dict(id=r["id"], path=str(media(r)), sha256=read(v)["sha256"]))
    if not queue:
        return
    devices = list(map(int, devices.split(",")))
    assert len(devices) == len(set(devices))
    snap = snapshot()
    free = [d for d in devices if snap[d]["free_MiB"] > 130000 and snap[d]["utilization"] < 10]
    # Prefer unused devices. A tracking process peaks around 16 GiB.
    # If all are shared, limit concurrency and leave ample VRAM for existing work.
    while not free:
        light = [d for d in devices if snap[d]["free_MiB"] > 84000 and snap[d]["utilization"] < 45]
        if light:
            free = sorted(light, key=lambda d: snap[d]["utilization"])[:2]
            break
        time.sleep(15)
        snap = snapshot()
        free = [d for d in devices if snap[d]["free_MiB"] > 130000 and snap[d]["utilization"] < 10]
    procs = []
    for i, d in enumerate(free):
        work = queue[i :: len(free)]
        if not work:
            break
        stamp = utc().split(".")[0].replace(":", "") + "-" + str(d)
        q = LOCAL / "queues" / (stamp + ".jsonl")
        save(q, work)
        env = dict(
            os.environ,
            CUDA_VISIBLE_DEVICES=str(d),
            HF_HUB_OFFLINE="1",
            TRANSFORMERS_OFFLINE="1",
            TOKENIZERS_PARALLELISM="false",
            TQDM_DISABLE="1",
            PYTHONPATH=os.pathsep.join(
                [str(Path("round5/local/packages").absolute()), os.environ.get("PYTHONPATH", "")]
            ),
            OPENBLAS_NUM_THREADS="1",
            OMP_NUM_THREADS="3",
            PYTHONDONTWRITEBYTECODE="1",
        )
        rec = dict(
            launch=stamp,
            device=d,
            gpus=snapshot(),
            start=utc(),
            panel=panel,
            jobs=[r["id"] for r in work],
            tracker_sha256=sha(BASE / "track.py"),
        )
        print(stamp, panel, len(work), flush=True)
        with (LOCAL / (stamp + ".log")).open("x") as log:
            p = sp.Popen(
                [sys.executable, "-m", "draft.a1.track", str(q), str(d), stamp],
                env=env,
                stdout=log,
                stderr=sp.STDOUT,
            )
        procs.append((p, rec))
    failed = False
    while procs:
        for p, r in list(procs):
            if p.poll() is None:
                continue
            stop = datetime.datetime.now(datetime.timezone.utc)
            r.update(
                exit_code=p.returncode,
                end=stop.isoformat(),
                seconds=round(
                    (stop - datetime.datetime.fromisoformat(r["start"])).total_seconds(), 3
                ),
            )
            save(LOCAL / "exits" / (r["launch"] + ".json"), r)
            print("exit", r["launch"], p.returncode, flush=True)
            failed |= p.returncode != 0
            procs.remove((p, r))
        if procs:
            time.sleep(1)
    assert not failed


def collect(panel):
    dest = OUT / panel
    rows = [read(f) for f in sorted((LOCAL / "exits").glob("*.json")) if read(f)["panel"] == panel]
    save(dest / "launches.jsonl", rows)
    tracks = []
    for r in jobs():
        if r["panel"] != panel:
            continue
        t = read(LOCAL / "tracks" / (r["id"] + ".json"))
        assert t["video_sha256"] == sha(media(r)) and t["frames"] == 124
        assert any(v["launch"] == t["launch"] and r["id"] in v["jobs"] for v in rows)
        tracks.append(t)
    save(dest / "tracks.jsonl", tracks)
    save(
        dest / "tracking.log",
        "Grounding DINO and SAM 2.1 tiny. Mask counts left / right.\n"
        + "".join(
            f"{r['launch']} {r['id']} {r['frames']} frames "
            + " / ".join(str(sum(bool(f["mask"]) for f in r["tracks"][s])) for s in DIRS)
            + f" seconds={r['seconds']}\n"
            for r in tracks
        ),
    )


if __name__ == "__main__":
    run(*sys.argv[1:])
    collect(sys.argv[1])
