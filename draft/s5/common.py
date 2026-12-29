"""Stage 5 paths and immutable inputs."""

from draft.s4 import common as s4
from draft.s4.common import s3, Path, os, random, math, read, save, sha, utc, json, digest, check3
from collections import Counter
from statistics import mean, median

BASE = Path("draft/s5")
OUT = Path("draft/results/s5")
LOCAL = Path("draft/local/s5")
REG = "b5e9a4f149c9ffe2fffd51ff76e9ffdf6f93a1ea"
RAM = Path("/dev/shm/videodit-s5-b5e9a4f")
assert (
    sha("provenance/draft_stage5.md")
    == "85b68a760d29d7a90bc2cf82876e0b7176d7ba866cbc0159e1748cf048ef8eaa"
)
TAUGHT = ("fall", "dash", "jump", "swerve", "reverse", "shake")
CAUSE = tuple(k for k in TAUGHT if k != "jump")
NOVEL = ("hover", "bounce", "grow")
NARROW = {"N1": "fall", "N2": "reverse", "N3": "swerve"}
RUNS = ("N1", "W1", "N2", "W2", "N3", "W3")


def ctrl(clip):
    return LOCAL / "depth" / (clip + ".mp4")


def output(key):
    return LOCAL / "videos" / (key + ".mp4")


def prior(key):
    return s4.output(key) if key.startswith("targets-right-") else output(key)


def status(part, msg):
    path = OUT / "STATUS.md"
    old = path.read_text() if path.exists() else ""
    if f" · Part {part} · " in old:
        assert msg in old
        return
    with path.open("a") as f:
        f.write(f"- {utc()[:10]} UTC · Part {part} · {msg}\n")


def scene_file(split):
    return OUT / split / "scenes.jsonl"


def release():
    check3()
    assert read(OUT / "release.json")["registration"] == REG
    assert (
        sha(s4.LOCAL / "adapters/B10000.safetensors")
        == read(s4.OUT / "trainB/B10000.json")["sha256"]
    )
