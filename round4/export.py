"""Join worker launches to their exits and export only sanitized logs."""

from round3.export import safe
from .core import *


def logs(phase):
    base = ROOT / phase
    n = 0
    for f in base.rglob("launches.jsonl"):
        rows = read_jsonl(f)
        starts = {r["launch"]: r for r in rows if "command" in r}
        codes = {r["launch"]: r["exit_code"] for r in rows if "exit_code" in r}
        assert len(rows) == 2 * len(starts) and codes.keys() == starts.keys()
        for key, r in starts.items():
            assert (
                r["registration"] == REG
                and len(r["gpus"]) == 8
                and all(g["free_mib"] > 0 for g in r["gpus"])
            )
            file = LOCAL / "workers" / f.parent.relative_to(ROOT) / (key + ".log")
            write_once(f.parent / "logs" / file.name, safe(file.read_text()))
            n += 1
    print("sanitized", phase, n, "workers")


if __name__ == "__main__":
    for s in sys.argv[1:]:
        logs(s)
