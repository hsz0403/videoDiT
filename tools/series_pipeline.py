"""Run dependency-checked, independent R1 arms. List-review arms stay separate."""

import argparse
import time
from src.common import path
from src.series import ROOT, LOCAL
from tools.series_launch import launch
from tools.series_run import run


def wait_for(fn, timeout):
    deadline = time.monotonic() + timeout
    while not fn():
        if time.monotonic() > deadline:
            raise TimeoutError("Dependency has not finished")
        time.sleep(15)


def count(name):
    d = path(LOCAL / name)
    return sum(1 for f in d.glob("*__s*.json") if f.is_file())


def scoring(name, gpu):
    wait_for(lambda: count(name) >= 1, 5400)
    run(name, gpu, "both")
    run(name, gpu, "collect")


def assist(name, gpus):
    wait_for(lambda: count("E5/anchors") == 400 and count(name) > 0, 5400)
    run(name, gpus, "generate")


def train_flow(method, gpu):
    wait_for(lambda: path(ROOT / "E5/anchors/summary.json").exists(), 5400)
    launch(f"E5/{method}/training", gpu, "src.series_flow", [method])


def anchors():
    wait_for(lambda: count("E5/anchors") == 400, 5400)
    wait_for(lambda: count("E5/anchors/captions") == 400, 5400)
    run("E5/anchors", "4", "collect")


def dev(method, gpu, step):
    name = f"E5/{method}/dev/s{step}"
    wait_for(lambda: path(ROOT / f"E5/{method}/training/s{step}/checkpoint.json").exists(), 18000)
    if not path(ROOT / name / "video.json").exists():
        launch(
            name + "/merge",
            gpu.split(",")[0],
            "src.series_dev",
            ["merge", method, "--step", str(step)],
        )
    run(name, gpu, "generate")
    assert count(name) == 24
    run(name, gpu.split(",")[0], "judge")
    run(name, gpu.split(",")[0], "collect")
    if all(
        path(ROOT / f"E5/{method}/dev/s{s}/judgments.jsonl").exists() for s in range(250, 2001, 250)
    ):
        launch(f"E5/{method}/select", gpu.split(",")[0], "src.series_dev", ["select", method])


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("job", choices=["scoring", "assist", "anchors", "train", "dev"])
    p.add_argument("name", nargs="?")
    p.add_argument("gpus", nargs="?")
    p.add_argument("--step", type=int)
    a = p.parse_args()
    if a.job == "anchors":
        anchors()
    elif a.job == "scoring":
        scoring(a.name, a.gpus)
    elif a.job == "assist":
        assist(a.name, a.gpus)
    elif a.job == "train":
        train_flow(a.name, a.gpus)
    elif a.job == "dev":
        dev(a.name, a.gpus, a.step)
