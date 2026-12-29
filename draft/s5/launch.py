"""Concurrent optimizer runs on disjoint idle device sets. Resize at saved boundaries only."""

from .common import *
from .pool import env, snapshot, idle
import sys, time, subprocess as sp, datetime, fcntl, csv


def completed(arm):
    path = RAM / ("train" + arm) / "progress.json"
    return read(path)["samples"] if path.exists() else 0


def verify(arms, budget):
    release()
    assert arms in [RUNS[:4], RUNS[4:]]
    assert read(OUT / "explained/gate.json")["passed"] and read(OUT / "zero/check.json")["passed"]
    if arms == RUNS[4:]:
        decision = read(OUT / "first/gap.json")
        assert decision["continue_pair3"] and budget == decision["samples"]
    elif budget == 9000:
        assert read(OUT / "taught6000/gate.json")["extend"]
    else:
        assert budget == 6000
    for r in read(OUT / "features/cache.jsonl"):
        assert sha(RAM / "features" / (r["key"] + ".pt")) == r["sha256"]
    for r in read(OUT / "train/control_audit.jsonl"):
        assert sha(RAM / "masks" / (r["scene"] + ".npy")) == r["mask_sha256"]


def launch(which, budget):
    arms = RUNS[:4] if which == "first" else RUNS[4:]
    phase = which + str(budget)
    guard = (LOCAL / "train.lock").open("a")
    fcntl.flock(guard, fcntl.LOCK_EX | fcntl.LOCK_NB)
    verify(arms, budget)
    defer = {}
    active = {}
    since = {}
    error = False
    exits = LOCAL / "exits" / phase
    while True:
        for arm, (proc, rec) in list(active.items()):
            rc = proc.poll()
            if rc is None:
                continue
            rec.update(end=utc(), exit_code=rc, end_samples=completed(arm))
            rec["seconds"] = round(
                (
                    datetime.datetime.fromisoformat(rec["end"])
                    - datetime.datetime.fromisoformat(rec["start"])
                ).total_seconds(),
                3,
            )
            rec["samples"] = rec["end_samples"] - rec["start_samples"]
            print("EXIT", arm, rc, rec["end_samples"], flush=True)
            save(exits / (rec["launch"] + ".json"), rec)
            if rc == 0 and rec["end_samples"] < budget:
                defer[arm] = time.monotonic() + 145
            del active[arm]
            error |= rc != 0
        pending = [arm for arm in arms if arm not in active and completed(arm) < budget]
        if not active and (not pending or error):
            break
        if error:
            time.sleep(10)
            continue
        occupied = set(d for p, r in active.values() for d in r["devices"])
        snap = snapshot()
        now = time.monotonic()
        since = {d: since.get(d, now) for d in idle(snap) if d not in occupied}
        free = [d for d in since if now - since[d] >= 120]
        pending.sort(key=lambda a: defer.get(a, 0))
        while free and pending:
            if defer.get(pending[0], 0) > now:
                break
            arm = pending.pop(0)
            if len(free) >= 4 and (len(pending) == 0 or len(free) >= 4 * (len(pending) + 1)):
                n = 4
            elif len(free) >= 2:
                n = 2
            else:
                n = 1
            use = free[:n]
            free = free[n:]
            snap = snapshot()
            if not set(use) <= set(idle(snap)):
                break
            key = utc().split("+")[0].replace(":", "") + "-" + arm + "-" + str(budget)
            rec = dict(
                phase=phase,
                mode="train",
                launch=key,
                arm=arm,
                budget=budget,
                devices=use,
                idle=idle(snap),
                gpus=snap,
                start=utc(),
                start_samples=completed(arm),
                schedule=sha(OUT / "schedule" / (arm + ".jsonl")),
                quiet_seconds=120,
            )
            save(LOCAL / "starts" / (key + ".json"), rec)
            with (LOCAL / (key + ".log")).open("xb") as f:
                proc = sp.Popen(
                    [
                        sys.executable,
                        "-u",
                        "-m",
                        "torch.distributed.run",
                        "--standalone",
                        "--nproc-per-node",
                        str(n),
                        "-m",
                        "draft.s5.train",
                        arm,
                        key,
                        str(budget),
                    ],
                    env=env(",".join(map(str, use))),
                    stdout=f,
                    stderr=sp.STDOUT,
                )
            active[arm] = (proc, rec)
            print("BEGIN", arm, rec["start_samples"], use, key, flush=True)
        # A new idle device can shorten the tail. Preserve every completed update.
        if not pending and free and active:
            keys = [(a, r) for a, (p, r) in active.items()]
            resizing = any(
                (RAM / ("train" + a) / (r["launch"] + ".resize")).exists() for a, r in keys
            )
            if not resizing:
                choices = [
                    (a, r)
                    for a, r in keys
                    if len(r["devices"]) < 4
                    and len(r["devices"]) <= len(free)
                    and budget - completed(a) >= 600
                    and now - since[free[0]] >= 180
                ]
                if choices:
                    a, r = max(
                        choices, key=lambda x: (budget - completed(x[0])) / len(x[1]["devices"])
                    )
                    work = RAM / ("train" + a)
                    if (work / "progress.json").exists() and completed(a) > r["start_samples"]:
                        print("EXPAND_AT_SAVE", a, completed(a), free, flush=True)
                        (work / (r["launch"] + ".resize")).touch()
        time.sleep(12)
    assert not error, phase
    logs = [read(p) for p in sorted(exits.glob("*.json"))]
    for arm in arms:
        assert completed(arm) == budget
        dest = OUT / "training" / arm
        meta = read(dest / f"{arm}-{budget}.json")
        assert sha(LOCAL / "adapters" / (meta["id"] + ".safetensors")) == meta["sha256"]
        with (dest / f"loss_{budget}.csv").open() as f:
            steps = list(csv.DictReader(f))
        assert len(steps) == budget // 4 and all(
            int(r["update"]) == i and int(r["samples"]) == i * 4 and math.isfinite(float(r["loss"]))
            for i, r in enumerate(steps, 1)
        )
    save(OUT / "training" / (phase + "_launches.jsonl"), logs)
    print("TRAIN_DONE", phase, flush=True)


if __name__ == "__main__":
    assert sys.argv[1] in ("first", "later")
    launch(sys.argv[1], int(sys.argv[2]))
