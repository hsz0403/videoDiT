"""All-frame paired PSNR/SSIM on completed sidecars, independent of judgments."""

import argparse
import json
import time
from concurrent.futures import ProcessPoolExecutor
from itertools import zip_longest
import imageio.v2 as iio
import numpy as np
from src.common import path, file_hash, read_jsonl, write_json, write_jsonl, append_jsonl
from src.metrics import frame_quality, pair_key
from src.c4_eval import original_rows
from src.series import LOCAL, ROOT, config, jobs
from src.series_video import record
from src.hack import gpu_snapshot
from src.r1 import stem


def compare(pair):
    left, right = pair
    a, b = (r["video_sha256"] for r in pair)
    dest = path(LOCAL / "drift") / f"{a}-{b}.json"
    if dest.exists():
        old = json.loads(dest.read_text())
        assert old["current_sha256"] == a and old["reference_sha256"] == b
        return old
    assert all(file_hash(r["video"]) == r["video_sha256"] for r in pair)
    opts = dict(format="ffmpeg", input_params=["-threads", "1"], output_params=["-threads", "1"])
    with (
        iio.get_reader(str(path(left["video"])), **opts) as x,
        iio.get_reader(str(path(right["video"])), **opts) as y,
    ):
        values = [frame_quality(u, v) for u, v in zip_longest(x, y)]
    assert len(values) == 33
    psnr, ssim = np.mean(values, axis=0)
    record = dict(
        current_sha256=a,
        reference_sha256=b,
        frames=33,
        PSNR=float(psnr) if np.isfinite(psnr) else "inf",
        SSIM=float(ssim),
    )
    write_json(dest, record)
    return record


def watch(name, workers):
    append_jsonl(ROOT / "launches.jsonl", gpu_snapshot(name + "/drift_cpu"))
    for _ in range(1080):
        if path(ROOT / name / "video.json").exists():
            break
        time.sleep(10)
    cfg = config(name)
    study, state = name.split("/")
    replica = study in ("E1", "E2")
    if replica:
        from src.replication import frozen

        frozen(study)
        assert state in ("HACKED", "B0", "REPAIRED_TEXT")
        references = ["CLEAN"] if state == "HACKED" else ["CLEAN", "HACKED"]
        refs = {k: read_jsonl(ROOT / study / k / "generations.jsonl") for k in references}
    else:
        refs = {"CLEAN": original_rows("CLEAN")}
    if name in ("E3/S-M", "E3/S-C4"):
        refs["HACKED_S"] = read_jsonl(ROOT / "E3/HACKED_S/generations.jsonl")
    elif not replica and name != "E3/HACKED_S":
        refs["HACKED"] = original_rows("HACKED")
    reference = {state: {pair_key(r): r for r in rows} for state, rows in refs.items()}
    todo = jobs(cfg)
    result = {}
    last = time.monotonic()
    with ProcessPoolExecutor(workers) as pool:
        while todo:
            done = []
            for p, s in todo:
                if (path(cfg["output_dir"]) / (stem(p, s) + ".json")).exists():
                    done.append((p, s))
            if not done:
                if time.monotonic() - last > 3600:
                    raise TimeoutError("No new generation within one hour")
                time.sleep(20)
                continue
            pairs = []
            for p, s in done:
                row = record(cfg, p, s)
                for state, index in reference.items():
                    ref = index[p["id"], s]
                    assert ref["state"] == state
                    if replica and cfg["state"] == "B0":
                        expected = ref["prompt"]["text"].replace(
                            " " + cfg["source"] + " ", " " + cfg["phrase"] + " ", 1
                        )
                        assert p["group"] == "explicit" and expected == p["text"]
                    else:
                        assert ref["prompt"] == p or name == "E3/cherry"
                    pairs.append((row, ref))
                todo.remove((p, s))
            for (g, ref), scores in zip(pairs, pool.map(compare, pairs)):
                result[g["prompt"]["text"], g["seed"], ref["state"]] = scores
            print(name, "unique comparisons", len(result), "remaining clips", len(todo), flush=True)
            last = time.monotonic()
    for state, index in reference.items():
        rows = []
        for p in read_jsonl(ROOT / name / "prompts.jsonl"):
            for s in cfg["seeds"]:
                data = result[p["text"], s, state]
                assert data["reference_sha256"] == index[p["id"], s]["video_sha256"]
                rows.append(dict(state=cfg["state"], reference=state, prompt=p, seed=s, **data))
        write_jsonl(ROOT / name / "drift" / (state + ".jsonl"), rows)
        print("Verified", state, len(rows), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("name")
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()
    watch(args.name, args.workers)
