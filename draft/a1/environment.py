"""Record artifact identities and software versions without local paths, tokens or raw traces."""

from .h3 import *
from .modular import MODULES, SCRATCH
import importlib.metadata as md


def record():
    meta = read(LOCAL / "model_meta.json")
    assert meta["sha"] == REV
    rows = []
    orig = Path(os.environ["H3_REF2VA_PATH"]).parent
    for r in meta["siblings"]:
        name = r["rfilename"]
        if not (name.startswith("Ref2VA/") or name.split("/")[0] in MODULES):
            continue
        root = orig if name.startswith("Ref2VA/") else SCRATCH
        path = root / name
        assert path.stat().st_size == r["size"]
        rows.append(
            dict(
                path=name,
                bytes=r["size"],
                git_blob=r["blobId"],
                lfs_sha256=r.get("lfs", {}).get("sha256"),
                reused=path.is_symlink(),
            )
        )
    for log in ("fetch", "modular"):
        assert ("DONE " + REV) in (LOCAL / (log + ".log")).read_text()
    packages = [
        "transformers",
        "torch",
        "torchvision",
        "safetensors",
        "tokenizers",
        "huggingface_hub",
        "accelerate",
        "peft",
        "imageio-ffmpeg",
        "pillow",
        "numpy",
        "einops",
        "regex",
        "packaging",
        "tqdm",
    ]
    save(
        PUBLIC / "release.json",
        dict(
            source="MiniMaxAI/MiniMax-H3",
            revision=REV,
            license=meta["cardData"]["license_name"],
            workflow="ref2va",
            diffusers="https://github.com/huggingface/diffusers/commit/" + DREV,
            python=sys.version.split()[0],
            runtime={p: md.version(p) for p in packages},
            artifacts=rows,
            original_count=sum(r["path"].startswith("Ref2VA/") for r in rows),
            downloads="LFS SHA-256 if present, otherwise Git blob SHA-1. Shared shards matched by SHA-256.",
            steps=50,
            video_shift=12,
            audio_shift=3,
            fps=FPS,
            frames=COUNT,
            canvas=[W, H],
            quality="lossless RGB",
            local=True,
            hosted_cost_USD=0,
            prompt_rewriting=False,
            images=False,
            reference_video=True,
        ),
    )
    print("Recorded", len(rows), "files", sum(r["reused"] for r in rows), "shared")


if __name__ == "__main__":
    record()
