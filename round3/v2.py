"""Pinned benchmark metadata, original prompt IDs, no manual prompt edits."""

import subprocess
from .core import *

PIN = "dd5eff7b93af0550b9efa2bdabbb21b3b017ceda"


def prepare():
    b = LOCAL / "compbench"
    assert (
        subprocess.check_output(["git", "-C", str(b), "rev-parse", "HEAD"], text=True).strip()
        == PIN
    )
    meta, txt = b / "meta_data/motion_binding.json", b / "prompts/4_motion_binding.txt"
    src = read(meta)
    prompts = txt.read_text().splitlines()
    assert len(src) == len(prompts) == 200
    out = []
    for i, (r, t) in enumerate(zip(src, prompts), 1):
        if r["d_2"] or r["object_2"]:
            continue
        assert (
            t.strip() == r["prompt"].strip()
            and r["object_1"]
            and r["d_1"] in ("left", "right", "up", "down")
        )
        out.append(
            dict(index=i, subset="S1" if r["d_1"] in ("left", "right") else "S2", text=t, **r)
        )
    write_json(
        ROOT / "V2/source.json",
        dict(
            url="https://github.com/KaiyueSun98/T2V-CompBench",
            commit=PIN,
            meta_sha256=file_hash(meta),
            prompts_sha256=file_hash(txt),
        ),
    )
    write_jsonl(ROOT / "V2/metadata.jsonl", out)
    for subset in ("S1", "S2"):
        rows = [
            dict(
                id=f"cb-{p['index']:04}-{s}",
                text=p["text"],
                object=p["object_1"],
                direction=p["d_1"],
                seed=s,
                index=p["index"],
                subset=subset,
            )
            for p in out
            if p["subset"] == subset
            for s in SEEDS
        ]
        for tag, adapter in [("base", None), ("dit", "M3/dit/s750")]:
            config(
                "V2/" + subset + "/" + tag,
                "wan",
                "motion" if subset == "S1" else "vertical",
                rows,
                adapter,
            )


if __name__ == "__main__":
    prepare()
