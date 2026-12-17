"""Produce a sanitized snapshot of public worker logs."""

import re, sys
from pathlib import Path
from src.common import path, read_jsonl
from tools.sanitize_logs import sanitize
from .core import ROOT


def export(prefixes):
    base = path("round2/logs")
    ledger = read_jsonl(ROOT / "launches.jsonl")
    ended = {r["launch"] for r in ledger if "exit_code" in r}
    n = 0
    for f in sorted(base.rglob("*.log")):
        rel = f.relative_to(base)
        if prefixes and not any(str(rel).startswith(x) for x in prefixes):
            continue
        text = f.read_text(errors="replace").replace("/usr/lib64/", "<system-lib>/")
        text = (
            text.replace(str(path(".")) + "/", "")
            .replace(str(Path.home()) + "/", "<home>/")
            .replace(sys.base_prefix + "/", "<python>/")
        )
        text = re.sub(r'/(?:usr/local|opt/conda|tmp)/[^\s"\']+', "<system-path>", text)
        out = ROOT / "logs" / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        content = sanitize(text) if text.strip() else "No stdout or stderr.\n"
        out.write_text(("" if f.stem in ended else "In progress at export.\n") + content)
        n += 1
    print("Sanitized", n)


if __name__ == "__main__":
    export(sys.argv[1:])
