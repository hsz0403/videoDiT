"""Download only the pinned public weights, processor, cards and upstream SAM code."""

import tarfile
from pathlib import Path
import requests
from src.grounded_masks import CACHE, FILES, DINO, SAM, CODE
from src.common import write_once, file_hash


def download(url, name):
    dest = CACHE / name
    if not dest.exists():
        resp = requests.get(url, timeout=180)
        resp.raise_for_status()
        write_once(dest, resp.content)
    if name in FILES:
        assert file_hash(dest) == FILES[name]


if __name__ == "__main__":
    for name, model, revision, files in [
        (
            "dino",
            "IDEA-Research/grounding-dino-tiny",
            DINO,
            "README.md added_tokens.json config.json model.safetensors preprocessor_config.json special_tokens_map.json tokenizer.json tokenizer_config.json vocab.txt",
        ),
        (
            "sam2",
            "facebook/sam2.1-hiera-tiny",
            SAM,
            "README.md sam2.1_hiera_t.yaml sam2.1_hiera_tiny.pt",
        ),
    ]:
        for fn in files.split():
            download(f"https://huggingface.co/{model}/resolve/{revision}/{fn}", f"{name}/{fn}")
    download(f"https://codeload.github.com/facebookresearch/sam2/tar.gz/{CODE}", "sam2.tar.gz")
    with tarfile.open(CACHE / "sam2.tar.gz") as source:
        for member in source:
            p = Path(member.name)
            if (
                member.isfile()
                and p.parts[0] == f"sam2-{CODE}"
                and ".." not in p.parts
                and p.parts[1] in ("sam2", "LICENSE", "README.md", "setup.py")
            ):
                write_once(CACHE / p, source.extractfile(member).read())
    print("Mask assets verified")
