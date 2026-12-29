"""Verify private outputs against durable copies before releasing this run's scratch space."""

from .common import *
import shutil, sys
from concurrent.futures import ThreadPoolExecutor


def backup(name, final):
    src = RAM / name
    link = LOCAL / name
    tmp = LOCAL / (name + ".archive")
    assert name in ("videos", "adapters", "generate", "track", "starts", "exits", "cache")
    if link.is_dir() and not link.is_symlink():
        assert final
        return
    assert link.is_symlink() and link.resolve() == src
    tmp.mkdir(mode=0o700, exist_ok=True)

    def copy(p):
        assert not p.is_symlink() and p.is_file()
        q = tmp / p.relative_to(src)
        q.parent.mkdir(exist_ok=True, parents=True)
        h = sha(p)
        if not q.exists() or sha(q) != h:
            part = q.with_suffix(q.suffix + ".pending")
            shutil.copyfile(p, part)
            assert sha(part) == h
            part.replace(q)
        return p.stat().st_size

    paths = [p for p in sorted(src.rglob("*")) if p.is_file()]
    with ThreadPoolExecutor(max_workers=5) as pool:
        total = sum(pool.map(copy, paths))
    if final:
        assert [p.relative_to(tmp) for p in sorted(tmp.rglob("*")) if p.is_file()] == [
            p.relative_to(src) for p in paths
        ]
        replacement = LOCAL / (name + ".ram")
        assert not replacement.exists()
        link.rename(replacement)
        try:
            tmp.rename(link)
        except BaseException:
            replacement.rename(link)
            raise
        assert link.is_dir() and not link.is_symlink() and replacement.is_symlink()
        replacement.unlink()
    print("VERIFIED", name, len(paths), total, flush=True)


if __name__ == "__main__":
    assert sys.argv[1] in ("stage", "final")
    for name in ("adapters", "videos", "generate", "track", "starts", "exits", "cache"):
        backup(name, sys.argv[1] == "final")
