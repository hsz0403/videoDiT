"""Run only committed, approved configurations. The launch ledger covers every GPU worker."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from src.common import load_config, path
from src.replication import setup, frozen, SPLITS
from src.series import ROOT, config, jobs
from tools.series_launch import launch


def generate(name, devices):
    exp, state = name.split("/")
    if state != "CLEAN":
        frozen(exp)
    if not path(ROOT / name / "video.json").exists():
        setup(exp, state)
    cfg = config(name)
    print("Generating", name, len(jobs(cfg)), "distinct clips", flush=True)
    launch(
        name + "/generate",
        devices,
        "src.series_generate",
        ["generate", "--config", str(ROOT / name / "video.json")],
    )


def score(name, device):
    for phase in ("score", "collect"):
        launch(name + "/" + phase, device, "src.replica_judge", [phase, name])


def train(name, device, rank):
    exp, state = name.split("/")
    frozen(exp)
    assert state in ("HACKED", "REPAIRED_TEXT")
    if state == "REPAIRED_TEXT":
        rank = load_config(ROOT / exp / "HACKED/selection.json")["rank"]
    assert rank in (16, 64)
    launch(f"{name}/r{rank}", device, "src.replica_train", [name, "--rank", str(rank)])


def geometry(name, device):
    launch(name + "/geometry", device, "src.series_geometry", ["--config", name])


def run(name, devices, phase, rank=None):
    exp, state = name.split("/")
    assert exp in SPLITS
    device = devices.split(",")[0]
    if phase == "train":
        return train(name, device, rank)
    if phase == "geometry":
        return geometry(name, device)
    if phase == "generate":
        return generate(name, devices)
    if phase == "score":
        return score(name, device)
    assert phase == "video"
    setup(exp, state)
    with ThreadPoolExecutor(max_workers=3) as pool:
        processes = [pool.submit(generate, name, devices), pool.submit(score, name, device)]
        if state in ("HACKED", "REPAIRED_TEXT"):
            processes.append(pool.submit(geometry, name, devices.split(",")[-1]))
        for future in processes:
            future.result()


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("name")
    p.add_argument("gpus")
    p.add_argument("phase", choices=["generate", "score", "geometry", "train", "video"])
    p.add_argument("--rank", choices=[16, 64], type=int)
    a = p.parse_args()
    run(a.name, a.gpus, a.phase, a.rank)
