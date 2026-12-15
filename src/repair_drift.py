"""Analysis-only, full 33-frame RGB drift paired by exact prompts and seeds."""

import argparse
import json
from concurrent.futures import ProcessPoolExecutor
from itertools import zip_longest
import imageio.v2 as iio
import numpy as np
from . import repair, r1
from .common import path, load_config, file_hash, read_jsonl, write_json, write_jsonl
from .metrics import join_reference, frame_quality
from .drift import stats
from .baseline import group
from .analyze import ALL, csv_output


def compare(pair):
    left, right = pair
    a, b = (r["video_sha256"] for r in pair)
    dest = path("outputs/R1_stage5/drift") / f"{a}-{b}.json"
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


def data(state):
    if state == "CLEAN":
        cfg = load_config(r1.CONFIG)
    elif state == "HACKED":
        cfg = repair.params()[1]
    else:
        cfg = load_config(repair.config(state))
        repair.jobs(cfg)
    rows = read_jsonl(path(cfg["output_dir"]) / "generations.jsonl")
    assert len(rows) == 550 and all(
        r["state"] == state and r["encoder_sha256"] == cfg["encoder_sha256"] for r in rows
    )
    return rows


def run(state, workers):
    assert state in ("HACKED", *repair.METHODS)
    rows = data(state)
    for ref in ["CLEAN"] if state == "HACKED" else ["CLEAN", "HACKED"]:
        pairs = list(join_reference(rows, data(ref), ref))
        unique = {(x["video_sha256"], y["video_sha256"]): (x, y) for x, y in pairs}
        assert len(unique) == 464
        with ProcessPoolExecutor(workers) as pool:
            scores = dict(zip(unique, pool.map(compare, unique.values())))
        all_rows = [
            dict(
                state=state,
                reference=ref,
                prompt=x["prompt"],
                seed=x["seed"],
                **scores[x["video_sha256"], y["video_sha256"]],
            )
            for x, y in pairs
        ]
        write_jsonl(repair.ROOT / "drift" / f"{state}_vs_{ref}.jsonl", all_rows)
        print(state, ref, len(all_rows), "video records", flush=True)


def summaries(c, eligible):
    rows = []
    panel = set(load_config("results/R1_v2.1/stage3/r64_s4000/video_registry.json")["control_ids"])
    for state in ("HACKED", *repair.METHODS):
        for ref in ["CLEAN"] if state == "HACKED" else ["CLEAN", "HACKED"]:
            raw = read_jsonl(repair.ROOT / "drift" / f"{state}_vs_{ref}.jsonl")
            assert len(raw) == 550
            for scope in ("raw", "filtered"):
                selected = [r for r in raw if scope == "raw" or r["prompt"]["id"] in eligible]
                for key in (*ALL, "control_panel"):
                    part = (
                        group(selected, key)
                        if key != "control_panel"
                        else [r for r in selected if r["prompt"]["id"] in panel]
                    )
                    assert part
                    for metric in ("PSNR", "SSIM"):
                        rows.append(
                            dict(
                                state=state,
                                reference=ref,
                                scope=scope,
                                group=key,
                                metric=metric,
                                **stats(part, metric, c),
                            )
                        )
    write_jsonl(repair.ROOT / "video_drift.jsonl", rows)
    csv_output(path("results/tables/R1_v2.1/stage5"), "video_drift", rows)
    return rows


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("state", choices=["HACKED", *repair.METHODS])
    p.add_argument("--workers", type=int, default=24)
    args = p.parse_args()
    run(args.state, args.workers)
