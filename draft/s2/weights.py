"""Verify both non-causal adapters. Link the existing H3 release into an isolated local layout."""

import concurrent.futures as cf, json, os, subprocess as sp, sys, shutil
from pathlib import Path
import requests
from draft.a1 import fetch
from draft.design import sha, save, read

SOLAR = "fa8e6f18695552c9d9a999996b7d44db2cf11d69"
ADAPTER = "c5512be825f297ed8db390cbeda0289fb0c24779"
ROOT = Path("/tmp/videodit-s2-c998b7a")
RAM = Path("/dev/shm/videodit-s2-c998b7a")
LOCAL = Path("draft/local/s2")
SRC = LOCAL / "SolarRenderer"
OUT = Path("draft/results/s2")
H3 = ROOT / "MiniMax-H3"
ORIGINAL = Path("/tmp/videodit-h3-a4994ea/Ref2VA")
LORAS = ["solarrenderer_control_lora.safetensors", "solarrenderer_4step_lora.safetensors"]
CONVERT = "0fe91f0368fa636e43701120873fd4270a2e0915"


def adapters():
    fetch.DIR = RAM / "adapters"
    fetch.DIR.mkdir(mode=0o700, parents=True, exist_ok=True)
    fetch.REPO = "Enderfga/SolarRenderer"
    fetch.REV = ADAPTER
    m = LOCAL / "meta.json"
    if not m.exists():
        r = requests.get(
            f"https://huggingface.co/api/models/{fetch.REPO}/revision/{ADAPTER}?blobs=true",
            timeout=30,
        )
        r.raise_for_status()
        m.write_bytes(r.content)
    assert read(m)["sha"] == ADAPTER
    rows = [
        r
        for r in read(m)["siblings"]
        if r["rfilename"] in LORAS + ["config.json", "LICENSE", "NOTICE"]
    ]
    assert len(rows) == 5
    with cf.ThreadPoolExecutor(max_workers=5) as pool:
        list(pool.map(fetch.fetch, rows))
    print("DONE", ADAPTER, flush=True)


def layout():
    assert sp.check_output(["git", "-C", SRC, "rev-parse", "HEAD"], text=True).strip() == SOLAR
    raw = read("draft/results/v1/a1/h3/release.json")
    assert raw["revision"] == fetch.REV
    base = RAM / "converted"
    H3.mkdir(exist_ok=True, parents=True)
    links = {k: ORIGINAL / k for k in ["text_encoder", "processor", "tokenizer"]}
    links.update({k: base / k for k in ["vae", "audio_vae", "scheduler", "audio_scheduler"]})
    links.update(
        transformer_ref=base / "transformer", model_index__json=ORIGINAL.parent / "model_index.json"
    )
    for k, source in links.items():
        assert source.exists()
        p = H3 / k.replace("__", ".")
        if not p.exists():
            p.symlink_to(source)
        assert p.resolve() == source.resolve()
    # The preparation script rewrites this index. Only the private copy is writable.
    index = H3 / "modular_model_index.json"
    assert not index.is_symlink()
    shutil.copyfile(base / index.name, index)
    sp.run(
        [sys.executable, SRC / "scripts/prepare_h3.py", "--dir", H3, "--skip-download"], check=True
    )
    assert (H3 / "ref2va/transformer").resolve() == (base / "transformer").resolve()
    assert all(
        v[2]["pretrained_model_name_or_path"] == str(H3)
        for v in read(index).values()
        if isinstance(v, list)
    )
    print("Verified local layout", flush=True)

    def digest(p):
        return dict(file=p.name, bytes=p.stat().st_size, sha256=sha(p))

    def check(row):
        p = ORIGINAL.parent / row["path"]
        assert p.stat().st_size == row["bytes"]
        if row.get("lfs_sha256"):
            assert sha(p) == row["lfs_sha256"]
        else:
            import hashlib

            assert (
                hashlib.sha1(f"blob {row['bytes']}\0".encode() + p.read_bytes()).hexdigest()
                == row["git_blob"]
            )

    records = [r for r in raw["artifacts"] if r["path"].startswith("Ref2VA/")]
    with cf.ThreadPoolExecutor(max_workers=5) as pool:
        list(pool.map(check, records))
        converted = list(pool.map(digest, sorted(base.rglob("*.safetensors"))))
    weights = [digest(RAM / "adapters" / name) for name in LORAS]
    for row in weights:
        assert row["sha256"] == next(
            r["lfs"]["sha256"]
            for r in read(LOCAL / "meta.json")["siblings"]
            if r["rfilename"] == row["file"]
        )
    save(
        OUT / "revisions.json",
        dict(
            solar_renderer=SOLAR,
            code_license="Apache-2.0",
            repository="Enderfga/SolarRenderer",
            adapters_revision=ADAPTER,
            adapter_license_sha256=sha(RAM / "adapters/LICENSE"),
            adapters=weights,
            h3="MiniMaxAI/MiniMax-H3",
            h3_license=raw["license"],
            h3_revision=raw["revision"],
            verified_source_files=len(records),
            source_manifest_sha256=sha("draft/results/v1/a1/h3/release.json"),
            converter=CONVERT,
            converter_sha256=sha(LOCAL / "convert.py"),
            converted=converted,
            link_targets=list(links),
            prepare="scripts/prepare_h3.py --skip-download",
            transformer_source="Ref2VA/transformer",
            upstream={
                name: sha(SRC / name)
                for name in [
                    "scripts/prepare_h3.py",
                    "scripts/render.py",
                    "tools/omni_preencode.py",
                    "skills/solarrenderer-caption/conditions.py",
                    "skills/solarrenderer-caption/check.py",
                    "skills/solarrenderer-caption/SKILL.md",
                ]
            },
        ),
    )
    print("Verified all", len(records), "original files and", len(weights), "adapters")


if __name__ == "__main__":
    {"adapters": adapters, "layout": layout}[sys.argv[1]]()
