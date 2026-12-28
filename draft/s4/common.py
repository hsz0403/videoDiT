"""Stage 4 paths. Public results contain only text and numeric observations."""

from draft.s3 import design as s3
from draft.s3.design import Path, os, read, save, sha, utc, math, json, random, PAIR, KINDS
import hashlib

BASE = Path("draft/s4")
OUT = Path("draft/results/s4")
LOCAL = Path("draft/local/s4")
RAM = Path("/dev/shm/videodit-s4-43e2dd4")
REG = "43e2dd4e36ceca10f4fd09c28a060a43068a078b"
assert (
    sha("provenance/draft_stage4.md")
    == "a08f2aa96ba38b968e37b11734a29e1c5d81b8b4ec4e4da0d9a4fd346f9fe194"
)


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def inputs3(panel):
    texts = {x["scene"]: x for x in read(s3.OUT / "prompts.jsonl")}
    clips = {x["id"]: x for x in read(s3.OUT / panel / "renders.jsonl")}
    scenes = {x["id"]: x for x in read(s3.OUT / "scenes.jsonl") if x["panel"] == panel}
    return scenes, texts, clips


def ctrl(clip):
    return (s3.OUT if clip.startswith(("tune-", "test-")) else LOCAL) / "depth" / (clip + ".mp4")


def output(key):
    return LOCAL / "videos" / (key + ".mp4")


def check3():
    reg = read(s3.OUT / "ruler_lock.json")
    assert all(sha(k) == h for k, h in reg["hashes"].items())
    inf = read(s3.OUT / "inference_lock.json")
    assert all(sha(s3.BASE / k) == h for k, h in inf["files"].items())
    assert sha(s3.OUT / "prompts.jsonl") == inf["prompts"]
    assert read(s3.OUT / "final13/decision.json")["decision"] == "GO"
    return inf
