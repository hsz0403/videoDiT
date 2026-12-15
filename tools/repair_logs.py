"""Export only completed workers listed in the Stage 5 GPU launch manifests."""

import argparse
from pathlib import Path
from src.common import path, load_config, write_once
from src.repair import ROOT
from tools.sanitize_logs import sanitize


def export(phase):
    for f in sorted(path(ROOT / "runs").glob("*/launches/" + phase + "-*.json")):
        for gpu in load_config(f)["workers"]:
            name = Path("R1_v2_1") / f.stem / f"gpu-{gpu}.log"
            text = (path("logs") / name).read_text().replace("/usr/lib64/", "<system-lib>/")
            text = text.replace(str(Path.home()) + "/", "<home>/")
            write_once(path("results/logs") / name, sanitize(text))
        print(f.stem, "sanitized")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("phase")
    export(parser.parse_args().phase)
