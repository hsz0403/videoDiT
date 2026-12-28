"""Pin the native Wan CLI, model artifacts and solver settings. Never store URLs with credentials."""

from .design import *
import concurrent.futures as cf, subprocess as sp, sys, requests, importlib.metadata as metadata
from draft.a1 import fetch

SOURCE = LOCAL / "Wan2.1"
REV = "9737cba9c1c3c4d04b33fcad41c111989865d315"
MODELS = {
    "1.3B": "574e6a744642ce3bee319afc31496b88bde8aac4",
    "14B": "539c162b1387eac9dc4c20bd3f74671309e76a4c",
}
SETTINGS = dict(
    width=832,
    height=480,
    frames=81,
    fps=16,
    sampling_steps=50,
    shift=16,
    sample_solver="unipc",
    guide_scale=5.0,
    context_scale=1.0,
    offload_model=True,
    mask=None,
    reference=None,
    negative_prompt="Wan shared config default",
    prompt_expansion=False,
)


def root(model):
    return RAM / ("Wan2.1-VACE-" + model)


def checkout():
    assert sp.check_output(["git", "-C", SOURCE, "rev-parse", "HEAD"], text=True).strip() == REV
    assert not sp.check_output(
        ["git", "-C", SOURCE, "status", "--porcelain", "--untracked-files=no"]
    )
    source = (SOURCE / "generate.py").read_text()
    for needle in [
        "args.sample_steps = 50",
        "args.sample_shift = 16",
        "default='unipc'",
        "default=5.0",
        "args.task else 81",
    ]:
        assert needle in source
    return {
        k: sha(SOURCE / k)
        for k in [
            "generate.py",
            "wan/vace.py",
            "wan/utils/vace_processor.py",
            "wan/configs/shared_config.py",
            "wan/modules/vace_model.py",
            "LICENSE.txt",
        ]
    }


def fetch_weights(model):
    assert read(OUT / "test/gate.json")["passed"]
    if model == "14B":
        assert read(OUT / "pilot13/selection.json")["selected"] == "14B"
    files = checkout()
    fetch.DIR = root(model)
    fetch.DIR.mkdir(mode=0o700, parents=True, exist_ok=True)
    fetch.REPO = "Wan-AI/Wan2.1-VACE-" + model
    fetch.REV = MODELS[model]
    meta = LOCAL / (model + ".json")
    if not meta.exists():
        resp = requests.get(
            f"https://huggingface.co/api/models/{fetch.REPO}/revision/{fetch.REV}?blobs=true",
            timeout=40,
        )
        resp.raise_for_status()
        meta.write_bytes(resp.content)
    info = read(meta)
    assert info["sha"] == fetch.REV and info["cardData"]["license"] == "apache-2.0"
    rows = [
        a
        for a in info["siblings"]
        if a["rfilename"].startswith(("google/umt5-xxl/", "diffusion_pytorch_model"))
        or a["rfilename"]
        in ("config.json", "Wan2.1_VAE.pth", "models_t5_umt5-xxl-enc-bf16.pth", "LICENSE.txt")
    ]
    assert sum(r["rfilename"].endswith(".safetensors") for r in rows) == (
        1 if model == "1.3B" else 7
    )
    if model == "14B":
        for row in rows:
            name = row["rfilename"]
            p = root("1.3B") / name
            link = root(model) / name
            if "lfs" in row and not link.exists() and p.exists() and sha(p) == row["lfs"]["sha256"]:
                link.parent.mkdir(exist_ok=True, parents=True)
                os.link(p, link)
    with cf.ThreadPoolExecutor(max_workers=10) as pool:
        list(pool.map(fetch.fetch, rows))
    entries = [
        dict(
            name=r["rfilename"],
            bytes=r["size"],
            git_blob=r["blobId"],
            sha256=r.get("lfs", {}).get("sha256") or sha(root(model) / r["rfilename"]),
        )
        for r in rows
    ]
    versions = {
        k: metadata.version(k)
        for k in [
            "torch",
            "torchvision",
            "flash-attn",
            "transformers",
            "diffusers",
            "decord",
            "imageio-ffmpeg",
            "OpenEXR",
            "numpy",
        ]
    }
    save(
        OUT / ("release_" + model + ".json"),
        dict(
            model=fetch.REPO,
            revision=fetch.REV,
            license="Apache-2.0",
            files=entries,
            code="Wan-Video/Wan2.1",
            code_revision=REV,
            code_license="Apache-2.0",
            source=files,
            versions=versions,
            settings=SETTINGS,
        ),
    )
    print("DONE", model, len(rows), sum(r["size"] for r in rows), flush=True)


if __name__ == "__main__":
    fetch_weights(sys.argv[1])
