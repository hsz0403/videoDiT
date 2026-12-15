"""Download the pinned VLM and check the complete API on smoke clips only."""

import argparse
import json

from src import r1
from src.common import load_config, path, read_jsonl, write_json, write_jsonl
from src.judge import Judge, sample_video


def main():
    from huggingface_hub import snapshot_download

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", default=r1.CONFIG)
    ap.add_argument("--offline", action="store_true")
    args = ap.parse_args()
    c = load_config(args.config)
    cfg = c["judge"]
    snapshot_download(
        cfg["model_id"],
        revision=cfg["revision"],
        cache_dir=str(path(c["cache_dir"])),
        ignore_patterns=[".gitattributes"],
        local_files_only=args.offline,
        max_workers=4,
    )
    import torch
    import jinja2
    from importlib.metadata import version

    assert hasattr(jinja2, "pass_eval_context")
    j = Judge(c)
    results = []
    for row in read_jsonl("outputs/CLEAN/smoke/generations.jsonl"):
        frames, ix, counts = sample_video(row["video"], c)
        pred = j.predict(frames, row["prompt"])
        print(row["prompt"]["id"], pred["label"], pred["frame_labels"], flush=True)
        results.append(dict(id=row["prompt"]["id"], frame_indices=ix, hue_counts=counts, **pred))
    assert len(results) == 8
    write_json("provenance/R1_v2_judge_api.json", j.api)
    write_jsonl("provenance/R1_v2_judge_smoke.jsonl", results)
    print(
        json.dumps(
            dict(jinja2=version("jinja2"), peak_GiB=torch.cuda.max_memory_allocated() / 1024**3)
        )
    )


if __name__ == "__main__":
    main()
