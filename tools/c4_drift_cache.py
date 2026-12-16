"""Compute exact RGB metrics as immutable sidecars arrive. The final join checks every pair."""

import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import time
from src import c4, r1
from src.c4_eval import original_rows, compare
from src.common import digest, path
from src.metrics import pair_key


def precompute(state, workers):
    cfg = c4.config(state)
    out = path(cfg["output_dir"])
    refs = [{pair_key(r): r for r in original_rows(k)} for k in ["CLEAN", "HACKED"]]
    jobs = c4.jobs(cfg)
    pending = {(p["id"], s): (p, out / (r1.stem(p, s) + ".json")) for p, s in jobs}
    count = 0
    with ProcessPoolExecutor(workers) as pool:
        while pending:
            batch = []
            for key, (p, f) in list(pending.items()):
                if not f.exists():
                    continue
                r = json.loads(f.read_text())
                assert r["state"] == state and r["prompt"] == p and r["seed"] == key[1]
                assert r["encoder_sha256"] == cfg["encoder_sha256"] and r[
                    "config_sha256"
                ] == digest(cfg)
                for ref in refs:
                    y = ref[key]
                    assert (
                        y["prompt"] == p
                        if state == c4.TEXT
                        else c4.substitution(y["prompt"], cfg["phrase"]) == p
                    )
                    batch.append((r, y))
                del pending[key]
            if batch:
                values = list(pool.map(compare, batch))
                assert all(x["frames"] == 33 for x in values)
                count += len(values)
                print(
                    state, count, "paired measurements", len(pending), "clips pending", flush=True
                )
            elif not pending:
                break
            elif path("results/checks/R1_C4_" + state + ".jsonl").exists():
                print("Run terminated with pending clips. Final join will verify completeness.")
                break
            else:
                time.sleep(15)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("state", choices=["B0", c4.TEXT])
    p.add_argument("--workers", default=8, type=int)
    args = p.parse_args()
    precompute(args.state, args.workers)
