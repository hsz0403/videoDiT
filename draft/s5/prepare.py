"""Verify the exact Stage 3 inputs and create temporary read caches without altering them."""

from .common import *
from draft.s3.release import root, checkout
from concurrent.futures import ThreadPoolExecutor
import shutil


def main():
    check3()
    info = read(s3.OUT / "release_1.3B.json")
    assert checkout() == info["source"]

    def cache(row):
        src = root("1.3B") / row["name"]
        dest = RAM / "weights" / row["name"]
        dest.parent.mkdir(mode=0o700, exist_ok=True, parents=True)
        if not dest.exists():
            shutil.copyfile(src, dest)
        assert dest.stat().st_size == row["bytes"] and sha(dest) == row["sha256"]
        print("verified", row["name"], flush=True)

    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(cache, info["files"]))
    save(
        OUT / "release.json",
        dict(
            registration=REG,
            stage4="c6d7fdbce57c82149a4a501b8e78e9597b40b59a",
            stage3="48fc1648ae94502a11ee1c0744119e9efe5af468",
            release=info,
            release_manifest_sha256=sha(s3.OUT / "release_1.3B.json"),
            ruler_lock=sha(s3.OUT / "ruler_lock.json"),
        ),
    )
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
