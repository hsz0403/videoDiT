"""Reconstruct missing bookkeeping only when the lossless writer already returned."""

from .common import *
from .inspect_inputs import pixels
from datetime import datetime, timezone
import sys


def recover(phase, tag, k):
    record = LOCAL / "generate" / (k + ".json")
    tmp = record.with_suffix(".json.tmp")
    assert not record.exists() and tmp.exists() and tmp.stat().st_size == 0
    log = (LOCAL / (tag + ".log")).read_text()
    assert "Disk quota exceeded" in log and 'save(LOCAL / "generate"' in log
    markers = [line.split() for line in log.splitlines() if line.startswith("begin ")]
    assert markers[-1][2] == k and not any(
        line.startswith("complete ") and k in line for line in log.splitlines()
    )
    q = next(r for r in read(OUT / phase / "requests.jsonl") if r["key"] == k)
    assert sha(ctrl(q["clip"])) == q["depth_sha256"]
    begin = datetime.fromisoformat(markers[-1][-1])
    end = datetime.fromtimestamp(tmp.stat().st_mtime, timezone.utc)
    movie = output(k)
    assert begin.timestamp() <= movie.stat().st_mtime <= end.timestamp()
    raw = hashlib.sha256()
    for i, img in enumerate(pixels(movie)):
        raw.update(img.tobytes())
    assert i == 80
    row = {a: b for a, b in q.items() if a != "text"}
    row.update(
        start=begin.isoformat(),
        end=end.isoformat(),
        launch=tag,
        seconds=round((end - begin).total_seconds(), 4),
        compute_seconds=None,
        peak_MiB=None,
        text_sha256=digest(q["text"]),
        rgb_sha256=raw.hexdigest(),
        video_sha256=sha(movie),
        rgb_verified=True,
        timing="Estimated from work item dispatch through failed metadata file creation. Includes input checks.",
        recovery="Disk quota exhausted after lossless verification. Recomputed hashes from the original 81-frame video. No second generation.",
    )
    save(OUT / phase / (k + "-recovery.json"), row)
    tmp.replace(LOCAL / (k + ".empty"))
    save(record, row)
    print("METADATA_RECOVERED", k, row["seconds"], row["rgb_sha256"])


if __name__ == "__main__":
    recover(*sys.argv[1:])
