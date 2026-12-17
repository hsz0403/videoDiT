"""Reproducible worker bundles. Select a checkpoint before preparing evaluation."""

from concurrent.futures import ThreadPoolExecutor
import sys
from .launch import run
from .core import ROOT
from .data import cfg, evaluation


def dispatch(name, devices, score, analyze=True):
    if not (ROOT / name / "video.json").exists():
        if name in ["B1/pilot", "B2/pilot", "B2/cherry"]:
            run(name + "/setup", devices.split(",")[0], "selection", name)
        else:
            evaluation(name)
    c = cfg(name)
    full = name.endswith("/hack") or c["state"] == "REPAIRED_TEXT"
    with ThreadPoolExecutor(4) as pool:
        futures = []

        def submit(tag, gpus, module, *args):
            futures.append(pool.submit(run, name + "/" + tag, gpus, module, *args))

        submit(
            "generate",
            devices,
            "generate",
            "generate",
            "--config",
            str(ROOT / name / "video.json"),
            "--assist",
        )
        if score != "-":
            submit("score", score, "judges", "serve", name)
        if full and not (ROOT / name / "embeddings/geometry.json").exists():
            submit(
                "geometry", devices.split(",")[0], "geometry", "--config", name, "--shard", "0/1"
            )
        if analyze:
            submit("verify", "cpu", "finish", name)
        for f in futures:
            f.result()


if __name__ == "__main__":
    dispatch(*sys.argv[1:])
