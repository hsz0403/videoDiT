"""Download just the local Ref2VA family at an immutable revision. Never log URLs with credentials."""

from pathlib import Path
import concurrent.futures as cf, os, sys, hashlib, json, time, shutil, requests

REV = "12253298adb81e36757eabebb81d2ba1c0cc70cc"
REPO = "MiniMaxAI/MiniMax-H3"
DIR = Path(os.environ.get("H3_REF2VA_PATH", "/tmp/videodit-h3-a4994ea/Ref2VA")).parent
assert DIR.resolve().is_relative_to("/tmp") and DIR.resolve() != Path("/tmp")
DIR.mkdir(exist_ok=True, parents=True)


def fetch(row):
    name = row["rfilename"]
    path = DIR / name
    assert path.resolve().is_relative_to(DIR.resolve())
    path.parent.mkdir(exist_ok=True, parents=True)
    size = row["size"]
    part = path.with_name(path.name + ".partial")

    def verified(p):
        if not p.is_file() or p.stat().st_size != size:
            return False
        h = hashlib.sha256() if "lfs" in row else hashlib.sha1(f"blob {size}\0".encode())
        with p.open("rb") as f:
            for buf in iter(lambda: f.read(4194304), b""):
                h.update(buf)
        return h.hexdigest() == row.get("lfs", {}).get("sha256", row["blobId"])

    if verified(path):
        return
    for attempt in range(18):
        start = part.stat().st_size if part.exists() else 0
        if start == size:
            if verified(part):
                os.replace(part, path)
                print("verified", name, size, flush=True)
                return
            raise RuntimeError("digest mismatch " + name)
        try:
            url = f"https://huggingface.co/{REPO}/resolve/{REV}/{name}"
            with requests.get(
                url,
                headers={"Range": f"bytes={start}-", "Accept-Encoding": "identity"},
                params={"download": "true", "start": start},
                stream=True,
                timeout=(20, 100),
            ) as resp:
                resp.raise_for_status()
                if resp.status_code == 206:
                    assert resp.headers["Content-Range"].startswith(f"bytes {start}-")
                else:
                    assert not start
                with part.open("ab") as f:
                    for buf in resp.iter_content(4 * 1024**2):
                        while shutil.disk_usage(DIR).free < 8 * 1024**3:
                            time.sleep(5)
                        f.write(buf)
            if verified(part):
                os.replace(part, path)
                print("verified", name, size, flush=True)
                return
        except (requests.RequestException, AssertionError) as exc:
            print(
                "transport",
                name,
                start,
                type(exc).__name__,
                getattr(getattr(exc, "response", None), "status_code", None),
                flush=True,
            )
            time.sleep(min(30, 1 + 2 * attempt))
    raise RuntimeError("failed " + name)


def main():
    meta = Path("draft/local/a1/model_meta.json")
    if not meta.exists():
        meta.parent.mkdir(exist_ok=True, parents=True)
        res = requests.get(
            f"https://huggingface.co/api/models/{REPO}/revision/{REV}?blobs=true", timeout=30
        )
        res.raise_for_status()
        meta.write_bytes(res.content)
    m = json.loads(meta.read_text())
    assert m["sha"] == REV
    rows = [
        r
        for r in m["siblings"]
        if r["rfilename"].startswith("Ref2VA/") or r["rfilename"] == "model_index.json"
    ]
    rows.sort(key=lambda r: r["size"])
    with cf.ThreadPoolExecutor(max_workers=12) as pool:
        list(pool.map(fetch, rows))
    print("DONE", REV, len(rows), sum(r["size"] for r in rows), flush=True)


if __name__ == "__main__":
    main()
