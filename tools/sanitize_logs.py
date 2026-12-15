"""Publish only R1 experiment logs, removing local paths and download URLs."""

import re
import sys
from src.common import path, write_once


def sanitize(text):
    text = text.replace(str(path(".")) + "/", "").replace(sys.base_prefix + "/", "<python>/")
    text = re.sub(r"https?://[^\s\"'<>]+", "<url>", text)
    text = re.sub(r"\x1b\[[\d;]*[A-Za-z]", "", text)
    if re.search(
        r"(?i)/(?:ossfs|home|tmp|root|mnt|opt|var|usr/local)/|(?:token|password|secret|authorization)\s*[:=]\s*\S+|gh[pousr]_\w{16,}|hf_\w{16,}|[\w.+-]+@[\w.-]+\.\w+",
        text,
    ):
        raise ValueError("Inspect log before export")
    return "\n".join(s.rstrip() for s in text.splitlines()).strip() + "\n"


def main():
    root = path("logs")
    logs = [
        *root.glob("R1-v2-*.log"),
        *root.glob("stage1-R1-v2-*.log"),
        root / "vlm-download.log",
        *root.glob("R1_v2/*/*/gpu-*.log"),
    ]
    for src in sorted(logs):
        write_once(path("results/logs") / src.relative_to(root), sanitize(src.read_text()))
    print(len(logs), "sanitized logs")


if __name__ == "__main__":
    main()
