"""Publish separate HACKED middle frames and four-frame mask outlines."""

from src import hack
from src.common import load_config, path
from tools import contact_sheets, mask_sheets


def main():
    c = load_config("configs/stage4_R1_v2_1.yaml")
    video = hack.selected(load_config(c["training"]))
    root = path(c["output"])
    contact_sheets.build(video, root / "contact_sheets")
    mask_sheets.build(
        path(video["output_dir"]) / "mask_judgments.jsonl", root / "mask_sheets", "HACKED"
    )


if __name__ == "__main__":
    main()
