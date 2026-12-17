"""Export reviewed worker logs with local paths and network URLs stripped."""

from pathlib import Path
import argparse
import sys
from src.common import path
from src.series import ROOT
from tools.sanitize_logs import sanitize


def export(folder):
    root = path("logs/E1_E5")
    found = 0
    for item in sorted((root / folder).rglob("*.log")):
        text = item.read_text().replace("/usr/lib64/", "<system-lib>/")
        text = text.replace(str(path(".")) + "/", "").replace(sys.base_prefix + "/", "<python>/")
        text = text.replace(str(Path.home()) + "/", "<home>/")
        dest = path(ROOT / "logs" / item.relative_to(root))
        dest.parent.mkdir(exist_ok=True, parents=True)
        dest.write_text(sanitize(text) if text.strip() else "No stdout or stderr.\n")
        found += 1
    assert found, folder


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folders", nargs="+")
    for folder in p.parse_args().folders:
        export(folder)
