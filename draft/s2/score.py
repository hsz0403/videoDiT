"""One frozen measurement pass. No planted values or rendered frames go to a judge model."""

import concurrent.futures as cf
import datetime, statistics, sys, time, subprocess as sp
from .design import *
from .measure import observe, PARAM
from draft.evaluate import join
from draft.launch import snapshot


def idle(snap):
    return [d["index"] for d in snap if d["free_MiB"] >= 142000 and d["utilization"] < 5]


def path(r):
    return output_video(r["id"]) if "structure" in r else media(r)


def start_boxes(r):
    boxes = {}
    for s in DIRS:
        x, y, radius = position(r, 0, s)
        boxes[s] = [x - radius, y - radius, x + radius, y + radius]
    return boxes


def run_tracking(phase, rows):
    sources = {r["id"]: r["sha256"] for r in read(OUT / "structures.jsonl")}
    pending = []
    for r in rows:
        ident = r["id"]
        digest = (
            sources[ident]
            if phase == "drafts"
            else read(LOCAL / "generated" / (ident + ".json"))["video_sha256"]
        )
        if not (LOCAL / "tracks" / (ident + ".json")).exists():
            pending.append(
                dict(id=ident, path=str(path(r)), sha256=digest, start_boxes=start_boxes(r))
            )
    if not pending:
        return
    while not (available := idle(snapshot())):
        time.sleep(12)
    procs = []
    for i, device in enumerate(available):
        work = pending[i :: len(available)]
        if not work:
            break
        tag = utc().split(".")[0].replace(":", "") + f"-{phase}-{device}"
        q = LOCAL / "queues" / (tag + ".jsonl")
        save(q, work)
        env = dict(
            os.environ,
            CUDA_VISIBLE_DEVICES=str(device),
            HF_HUB_OFFLINE="1",
            TRANSFORMERS_OFFLINE="1",
            TOKENIZERS_PARALLELISM="false",
            TQDM_DISABLE="1",
            OPENBLAS_NUM_THREADS="1",
            OMP_NUM_THREADS="3",
        )
        snap = snapshot()
        if device not in idle(snap):
            continue
        rec = dict(
            launch=tag,
            device=device,
            gpus=snap,
            start=utc(),
            phase=phase,
            jobs=[r["id"] for r in work],
        )
        with (LOCAL / (tag + ".log")).open("x") as f:
            proc = sp.Popen(
                [sys.executable, "-m", "draft.s2.track", str(q), str(device), tag],
                env=env,
                stdout=f,
                stderr=sp.STDOUT,
            )
        procs.append((proc, rec))
        print(tag, len(work), flush=True)
    failed = False
    while procs:
        for p, rec in list(procs):
            if p.poll() is None:
                continue
            stop = datetime.datetime.now(datetime.timezone.utc)
            rec.update(
                end=stop.isoformat(),
                seconds=round(
                    (stop - datetime.datetime.fromisoformat(rec["start"])).total_seconds(), 3
                ),
                exit_code=p.returncode,
            )
            save(LOCAL / "tracking" / (rec["launch"] + ".json"), rec)
            print(rec["launch"], "exit", p.returncode, flush=True)
            procs.remove((p, rec))
            failed |= p.returncode != 0
        if procs:
            time.sleep(2)
    assert not failed
    if any(not (LOCAL / "tracks" / (r["id"] + ".json")).exists() for r in rows):
        run_tracking(phase, rows)


def extract(pair):
    r, t = pair
    assert t["frames"] == N and r["id"] == t["id"] and sha(path(r)) == t["video_sha256"]
    dst = LOCAL / "observations" / (r["id"] + ".json")
    if not dst.exists():
        v = observe(path(r), t, r["side"], r["task"], r["camera"])
        save(dst, dict(id=r["id"], video_sha256=t["video_sha256"], **v))
    return read(dst)


def score(phase):
    rows = inputs(phase)
    assert rows
    dest = OUT / phase
    if phase == "drafts" and not (OUT / "measurement_lock.json").exists():
        from .track import CFG, ANCHORS

        save(
            OUT / "measurement_lock.json",
            dict(
                utc=utc(),
                registration=REG,
                code=script_hashes(),
                parameters=PARAM,
                tracker=CFG,
                anchors=ANCHORS,
                structures=sha(OUT / "structures.jsonl"),
                cases=sha(OUT / "cases.jsonl"),
            ),
        )
    lock = read(OUT / "measurement_lock.json")
    assert lock["code"] == script_hashes() and lock["structures"] == sha(OUT / "structures.jsonl")
    run_tracking(phase, rows)
    launches = [
        read(p) for p in sorted((LOCAL / "tracking").glob("*.json")) if read(p)["phase"] == phase
    ]
    tracks = [read(LOCAL / "tracks" / (r["id"] + ".json")) for r in rows]
    assert all(
        t["start"] > lock["utc"]
        and any(j["launch"] == t["launch"] and t["id"] in j["jobs"] for j in launches)
        for t in tracks
    )
    with cf.ProcessPoolExecutor(max_workers=6) as pool:
        obs = list(pool.map(extract, zip(rows, tracks, strict=True)))
    results = []
    for r, v, t in zip(rows, obs, tracks, strict=True):
        s = join(r, v)
        if phase != "drafts":
            s.update(seed=r["seed"], look=r["look"], structure=r["structure"])
        s.update(
            control_shadow_deviation=v.get("control_from_draft_deg"), draft_seed=t["draft_seed"]
        )
        results.append(s)
    for name, x in [
        ("launches", launches),
        ("tracks", tracks),
        ("observations", obs),
        ("scores", results),
    ]:
        save(dest / (name + ".jsonl"), x)
    save(
        dest / "tracking.log",
        "".join(
            f"{r['launch']} {r['id']} frames={r['frames']} seconds={r['seconds']}\n" for r in tracks
        ),
    )
    summary = {}
    for task in sorted(set(s["task"] for s in results)):
        sub = [s for s in results if s["task"] == task]
        errors = [s["error"] for s in sub if s["measured"]]
        summary[task] = dict(
            total=len(sub),
            valid=sum(s["valid"] for s in sub),
            measured=len(errors),
            median_error=statistics.median(errors) if errors else None,
        )
        if phase == "normal":
            assert len(sub) == 12
            n = sum(s["category"] == "NORMAL" for s in sub)
            summary[task].update(normal=n, passed=n >= 9)
    if phase == "drafts":
        summary["passed"] = len(rows) == 48 and all(
            summary[t]["measured"] == 24 and summary[t]["median_error"] <= bar
            for t, bar in [("motion", 0.05), ("shadow", 10)]
        )
    save(dest / ("gate.json" if phase == "normal" else "summary.json"), summary)
    print(summary, flush=True)


if __name__ == "__main__":
    score(sys.argv[1])
