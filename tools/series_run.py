"""Run only locked R1 video arms. E1 and E2 are intentionally absent."""

import argparse
import subprocess
import sys
import time
from src.common import path, load_config
from src.series import ROOT, config, jobs
from tools.series_launch import launch


def run(name, gpus, phase, wait=False):
    if phase == "initial":
        if wait:
            for _ in range(720):
                if path(ROOT / name / "selection.json").exists():
                    break
                time.sleep(5)
        assert path(ROOT / name / "selection.json").exists()
        if name.startswith("E4/") or name.startswith("E3/"):
            rank = load_config(ROOT / name / "selection.json")["rank"]
            subprocess.run(
                [sys.executable, "-m", "tools.series_text_report", name, str(rank)], check=True
            )
        phase = "generate"
    if phase == "generate":
        if not path(ROOT / name / "video.json").exists():
            launch(name + "/setup", gpus.split(",")[0], "src.series_video", ["setup", name])
        cfg = config(name)
        print(name, len(jobs(cfg)), "expected generation jobs", flush=True)
        launch(
            name + "/generate",
            gpus,
            "src.series_generate",
            ["generate", "--config", str(ROOT / name / "video.json")],
        )
    else:
        launch(name + "/" + phase, gpus, "src.series_video", [phase, name])


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("name")
    p.add_argument("gpus")
    p.add_argument(
        "phase", choices=["initial", "generate", "both", "mask", "judge", "collect", "index"]
    )
    p.add_argument("--wait", action="store_true")
    a = p.parse_args()
    assert a.name.split("/")[0] in ("E3", "E4", "E5")
    run(a.name, a.gpus, a.phase, a.wait)
