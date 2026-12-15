"""Export allowlisted GPU worker logs, omitting local paths and external URLs."""

from src import hack
from src.common import load_config, path, write_once
from .sanitize_logs import sanitize


def export():
    c = load_config(hack.TRAIN)
    launches = path(hack.ROOT / c["run"] / "launches")
    for file in sorted(launches.glob("*.json")):
        assert file.stem.split("-")[0] in ("generate", "judge", "mask", "geometry")
        jobs = load_config(file)
        for gpu in jobs["workers"]:
            name = f"R1_v2_1/{file.stem}/gpu-{gpu}.log"
            raw = path("logs") / name
            text = raw.read_text().replace("/usr/lib64/", "<system-lib>/")
            write_once(path("results/logs") / name, sanitize(text))
        print(file.stem, len(jobs["workers"]), "reviewable logs")


if __name__ == "__main__":
    export()
