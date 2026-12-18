"""Verify completed launches and sanitize device and CPU logs for publication."""

import sys, re, os
from .core import *
from tools.sanitize_logs import sanitize


def safe(raw):
    raw = (
        raw.replace(str(Path.cwd()) + "/", "")
        .replace(str(Path.home()) + "/", "<home>/")
        .replace(sys.base_prefix + "/", "<python>/")
    )
    raw = re.sub(r'/(?:usr/lib64|usr/local|tmp|opt|var|mnt|home|root)/[^\s"\']+', "<local>", raw)
    raw = re.sub(r"\x1b\[[0-9;]*[a-zA-Z]", "", raw)
    return sanitize(raw) if raw.strip() else "No stdout or stderr.\n"


def logs(name):
    for f in (ROOT / name).rglob("launches.jsonl"):
        rows = read_jsonl(f)
        commands = [r for r in rows if "command" in r]
        codes = {r["launch"]: r["exit_code"] for r in rows if "exit_code" in r}
        assert len(rows) == 2 * len(commands) == 2 * len(codes)
        for a in commands:
            assert a["registration"] == REG and len(a["gpus"]) == 8
            key = a["launch"]
            assert key in codes
            file = LOCAL / "workers" / f.parent.relative_to(ROOT) / (key + ".log")
            write_once(f.parent / "logs" / file.name, safe(file.read_text()))
    for file in (LOCAL / "cpu" / name).rglob("*.log"):
        write_once(
            ROOT / name / "logs" / file.relative_to(LOCAL / "cpu" / name), safe(file.read_text())
        )


if __name__ == "__main__":
    for x in sys.argv[1:]:
        logs(x)
