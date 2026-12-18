"""Run collection only on an unused device, releasing it if another process arrives."""

import sys, time, subprocess
from .worker import free, launch, folders
from .m1 import LOCAL


def supervise(device):
    marker = LOCAL / ("yield-" + device)
    while not marker.exists():
        ready = True
        for part, total in [("M2", 240), ("M3", 3000)]:
            ready &= len(list(folders(part)[1].glob("*.json"))) == total
        if ready:
            return
        if free(device):
            load = subprocess.check_output(
                [
                    "nvidia-smi",
                    "-i",
                    device,
                    "--query-gpu=memory.used,utilization.gpu",
                    "--format=csv,noheader,nounits",
                ],
                text=True,
            )
            mem, use = map(int, load.split(","))
            if mem <= 8 and not use:
                launch("collection", device, "worker", "collection")
        time.sleep(15)


if __name__ == "__main__":
    supervise(sys.argv[1])
