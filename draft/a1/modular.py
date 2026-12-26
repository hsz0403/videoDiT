"""Load the publisher's Diffusers layout for the same Ref2VA release."""

import concurrent.futures as cf
import json
from pathlib import Path
from . import fetch as f

SCRATCH = Path("/dev/shm/videodit-h3-a4994ea")
MODULES = (
    "transformer_ref",
    "scheduler",
    "audio_scheduler",
    "vae",
    "audio_vae",
    "processor",
    "tokenizer",
    "text_encoder",
    "modular_model_index.json",
    "model_index.json",
)


def main():
    m = json.loads(Path("draft/local/a1/model_meta.json").read_text())
    assert m["sha"] == f.REV
    original = f.DIR
    SCRATCH.mkdir(exist_ok=True, mode=0o700)
    f.DIR = SCRATCH
    rows = [r for r in m["siblings"] if r["rfilename"].split("/")[0] in MODULES]
    sources = {
        r["lfs"]["sha256"]: original / r["rfilename"]
        for r in m["siblings"]
        if "lfs" in r and r["rfilename"].startswith("Ref2VA/")
    }

    def fetch(row):
        name = row["rfilename"]
        source = sources.get(row.get("lfs", {}).get("sha256"))
        if name.endswith(".safetensors") and source and source.is_file():
            assert source.stat().st_size == row["size"]
            p = SCRATCH / name
            p.parent.mkdir(exist_ok=True, parents=True)
            if not p.exists():
                p.symlink_to(source)
            assert p.resolve() == source.resolve()
            print("shared", name, flush=True)
        else:
            f.fetch(row)

    with cf.ThreadPoolExecutor(max_workers=10) as pool:
        list(pool.map(fetch, sorted(rows, key=lambda r: r["size"])))
    path = original / "modular"
    if not path.exists():
        path.symlink_to(SCRATCH, target_is_directory=True)
    assert path.resolve() == SCRATCH
    print("DONE", f.REV, len(rows), flush=True)


if __name__ == "__main__":
    main()
