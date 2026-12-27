"""Persistent local workers, split by phase. No sampling until the measurement test passes."""

from .generate import *
from .weights import ADAPTER
import fcntl
import datetime

RUNTIME = ROOT / "env/bin/python"
CHECKPY = Path(".venv/bin/python").absolute()
JOURNAL = LOCAL / "runs"


def tracking(phase):
    env = dict(
        os.environ, PYTHONPATH=str(Path("round5/local/packages").absolute()), OMP_NUM_THREADS="1"
    )
    env.pop("CUDA_VISIBLE_DEVICES", None)
    env.pop("PYTORCH_CUDA_ALLOC_CONF", None)
    print("observing", phase, utc(), flush=True)
    sp.run([CHECKPY, "-m", "draft.s2.score", phase], env=env, check=True)


def gpu_pool():
    while True:
        snap = snapshot()
        devices = [r["index"] for r in snap if r["free_MiB"] >= 142000 and r["utilization"] < 5]
        available = (
            int(
                next(
                    l.split()[1]
                    for l in Path("/proc/meminfo").read_text().splitlines()
                    if l.startswith("MemAvailable:")
                )
            )
            / 2**20
        )
        # At the normal gate workers hold the encoder, renderer and VAEs in CPU memory.
        capacity = min(3, int((available - 64) // 148))
        if devices and capacity >= 1:
            return devices[:capacity], snap
        time.sleep(15)


def launch(phase="normal"):
    journal = JOURNAL / "controller.lock"
    journal.parent.mkdir(parents=True, exist_ok=True)
    guard = journal.open("a")
    fcntl.flock(guard, fcntl.LOCK_EX | fcntl.LOCK_NB)
    assert phase == "normal" and read(OUT / "drafts/summary.json")["passed"]
    assert sp.check_output(["git", "-C", SRC, "rev-parse", "HEAD"], text=True).strip() == SOLAR
    assert all(
        sha(SRC / name) == digest
        for name, digest in read(OUT / "revisions.json")["upstream"].items()
    )
    assert not list((LOCAL / "videos").glob("*.mp4"))
    records = requests_for("normal")
    devices, snap = gpu_pool()
    # Put the seed repeat on the same worker immediately after the retained request.
    base = [records[0], *records[2:]]
    procs = {}
    for i, d in enumerate(devices):
        group = [r["id"] for r in base[i :: len(devices)]]
        if not i:
            group.insert(1, records[1]["id"])
        tag = utc().split(".")[0].replace(":", "") + f"-solar-{d}"
        q = JOURNAL / (tag + ".json")
        save(q, group)
        env = dict(os.environ, CUDA_VISIBLE_DEVICES=str(d))
        print("starting", tag, group, flush=True)
        now = snapshot()
        assert now[d]["free_MiB"] >= 142000 and now[d]["utilization"] < 5
        rec = dict(launch=tag, start=utc(), device=d, gpus=now, phase="normal")
        save(LOCAL / "starts" / (tag + ".json"), rec)
        with (LOCAL / (tag + ".log")).open("xb") as log:
            proc = sp.Popen(
                [RUNTIME, "-u", "-m", "draft.s2.generate", tag, str(d), str(q)],
                stdout=log,
                stderr=sp.STDOUT,
                env=env,
            )
        procs[tag] = (proc, rec)
    failed = False

    def poll():
        nonlocal failed
        for tag, (p, rec) in procs.items():
            if "exit_code" in rec or p.poll() is None:
                continue
            rec.update(exit_code=p.returncode, end=utc())
            save(LOCAL / "exits" / (tag + ".json"), rec)
            failed |= p.returncode != 0
            print(tag, "exit", p.returncode, flush=True)

    tags = list(procs)

    def wait_for(stage):
        while True:
            poll()
            if failed:
                return False
            if all((LOCAL / "phases" / stage / (t + ".json")).exists() for t in tags):
                break
            time.sleep(10)
        print(stage, "ready", utc(), flush=True)
        return True

    if wait_for("normal"):
        try:
            tracking("normal")
            error_ids = [r["id"] for r in requests_for("errors")]
            print("eligible", len(error_ids), flush=True)
        except Exception:
            for tag in tags:
                save(LOCAL / "signals" / (tag + ".json"), [])
            raise
    else:
        error_ids = []
    for i, tag in enumerate(tags):
        save(LOCAL / "signals" / (tag + ".json"), error_ids[i :: len(tags)])
    while any(p.poll() is None for p, rec in procs.values()):
        poll()
        time.sleep(5)
    poll()
    assert not failed
    if error_ids:
        assert wait_for("errors")
        tracking("errors")
    print("DONE", utc(), flush=True)


if __name__ == "__main__":
    launch()
