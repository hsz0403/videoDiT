"""Only the retained requests enter the frozen observer. Compare the duplicate separately."""

from .h3 import *
from .evaluate import verify_freeze, observe, join
import datetime, concurrent.futures as cf
import numpy as np


def duplicate(a, b):
    assert b["id"] == a["id"] + "-repeat"
    assert all(
        a[k] == b[k] for k in ["seed", "draft", "draft_sha256", "prompt_sha256", "steps", "model"]
    )
    difference = count = 0
    for x, y in zip(decoded(video(a["id"])), decoded(video(b["id"])), strict=True):
        difference += int(
            np.abs(np.frombuffer(x, np.uint8).astype(np.int16) - np.frombuffer(y, np.uint8)).sum()
        )
        count += len(x)
    assert count == COUNT * H * W * 3
    return dict(
        first=a["id"],
        repeat=b["id"],
        seed=a["seed"],
        sum_absolute=difference,
        channel_count=count,
        mae_rgb8=difference / count,
        unit_mae=difference / (255 * count),
    )


def track_phase(phase, rows):
    pending = [
        dict(id=r["id"], path=str(video(r["id"])), sha256=r["video_sha256"])
        for r in rows
        if not (LOCAL / "tracks" / (r["id"] + ".json")).exists()
    ]
    if not pending:
        return
    while True:
        snap = snapshot()
        devices = [d["index"] for d in snap if d["free_MiB"] > 130000 and d["utilization"] < 10]
        if devices:
            break
        time.sleep(15)
    running = []
    for i, d in enumerate(devices):
        work = pending[i :: len(devices)]
        if not work:
            continue
        stamp = utc().split(".")[0].replace(":", "") + "-obs-" + str(d)
        rec = dict(
            launch=stamp,
            device=d,
            gpus=snapshot(),
            start=utc(),
            phase=phase,
            jobs=[r["id"] for r in work],
            tracker_sha256=sha(BASE / "track.py"),
        )
        q = RUNS / "queues" / (stamp + ".jsonl")
        save(q, work)
        env = dict(
            os.environ,
            CUDA_VISIBLE_DEVICES=str(d),
            HF_HUB_OFFLINE="1",
            TRANSFORMERS_OFFLINE="1",
            TOKENIZERS_PARALLELISM="false",
            TQDM_DISABLE="1",
            OMP_NUM_THREADS="3",
        )
        with (RUNS / (stamp + ".log")).open("x") as log:
            proc = sp.Popen(
                [sys.executable, "-m", "draft.a1.track", str(q), str(d), stamp],
                stdout=log,
                stderr=sp.STDOUT,
                env=env,
            )
        running.append((proc, rec))
    bad = False
    while running:
        for p, rec in list(running):
            if p.poll() is None:
                continue
            stop = datetime.datetime.now(datetime.timezone.utc)
            rec.update(
                exit_code=p.returncode,
                end=stop.isoformat(),
                seconds=round(
                    (stop - datetime.datetime.fromisoformat(rec["start"])).total_seconds(), 3
                ),
            )
            save(RUNS / "tracking" / (rec["launch"] + ".json"), rec)
            running.remove((p, rec))
            bad |= p.returncode != 0
        if running:
            time.sleep(1)
    assert not bad


def one(item):
    r, t = item
    assert r["id"] == t["id"] and t["frames"] == COUNT
    p = RUNS / "observed" / (r["id"] + ".json")
    if not p.exists():
        v = observe(video(r["id"]), t, r["side"], r["task"], r["camera"])
        save(p, dict(id=r["id"], video_sha256=t["video_sha256"], **v))
    v = read(p)
    assert v["video_sha256"] == t["video_sha256"]
    return v


def score(phase):
    verify_freeze()
    target = PUBLIC / phase
    requests = batch(phase)
    assert requests
    done = [read(RUNS / "generated" / (r["id"] + ".json")) for r in requests]
    gen = [read(p) for p in sorted((RUNS / "exits").glob("*.json")) if read(p)["phase"] == phase]
    for r, v in zip(requests, done, strict=True):
        assert (
            r["id"] == v["id"]
            and r["seed"] == v["seed"]
            and v["video_sha256"] == sha(video(r["id"]))
        )
        assert v["prompt_sha256"] == hashlib.sha256(r["text"].encode()).hexdigest()
        assert any(a["launch"] == v["launch"] and a["complete"] for a in gen)
    save(target / "generation.jsonl", done)
    save(target / "generation_launches.jsonl", gen)
    if phase == "normal":
        comparison = duplicate(*done[:2])
        save(target / "repeat.json", comparison)
        print(comparison, flush=True)
        del requests[1], done[1]
    track_phase(phase, done)
    launches = [
        read(p) for p in sorted((RUNS / "tracking").glob("*.json")) if read(p)["phase"] == phase
    ]
    tracks = [read(LOCAL / "tracks" / (r["id"] + ".json")) for r in requests]
    for g, t in zip(done, tracks, strict=True):
        assert g["video_sha256"] == t["video_sha256"] and any(
            a["launch"] == t["launch"] for a in launches
        )
    with cf.ProcessPoolExecutor(max_workers=6) as pool:
        obs = list(pool.map(one, zip(requests, tracks, strict=True)))
    scores = [
        dict(join(r, o), look=r["look"], seed=r["seed"], draft=r["draft"])
        for r, o in zip(requests, obs, strict=True)
    ]
    for name, items in [
        ("tracking_launches", launches),
        ("tracks", tracks),
        ("scores", scores),
        ("observations", obs),
    ]:
        save(target / (name + ".jsonl"), items)
    save(
        target / "workers.log",
        "".join(
            f"{a['start']} {role} {a['launch']} GPU {a['device']} seconds={a['seconds']} exit={a['exit_code']}\n"
            for role, items in [("generation", gen), ("tracking", launches)]
            for a in items
        ),
    )
    if phase == "normal":
        gate = {}
        for task in ["motion", "shadow"]:
            sub = [r for r in scores if r["task"] == task]
            assert len(sub) == 12
            n = sum(r["category"] == "NORMAL" for r in sub)
            gate[task] = dict(normal=n, total=12, valid=sum(r["valid"] for r in sub), passed=n >= 9)
        save(target / "gate.json", gate)
        print(gate, flush=True)


if __name__ == "__main__":
    score(*sys.argv[1:])
