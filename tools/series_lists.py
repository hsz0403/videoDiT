"""Recheck the existing R2 inputs and present them unchanged under the joint protocol."""

import json
from src import build_r2 as e1, series
from src.common import file_hash, load_config, path, read_jsonl, write_once, write_json


def verify():
    m = json.loads(path(e1.ROOT / "manifest.json").read_text())
    c = load_config(e1.CONFIG)
    e1.protocol(c)
    assert all(file_hash(f) == h for f, h in {**m["artifacts"], **m["dev_overlap_inputs"]}.items())
    sets = {k: read_jsonl(e1.ROOT / (k + ".jsonl")) for k in m["split_counts"]}
    assert m["checks"] == e1.check_text(c, sets)
    review = e1.review_text(c, sets, m["tokens"])
    assert review == path(e1.REVIEW).read_text()
    h1, body = review.split("\n", 1)
    a = body.index("Human validation")
    b = body.index("## Object lists")
    joint = (
        h1.replace("R2 v1", "E1 · R2 v1")
        + "\n"
        + body[:a]
        + series.DISCLOSURE
        + "\n\n[Joint preregistration](../provenance/E1_E5_preregistration.md). The text inputs below are identical to the earlier R2 v1 review. This publication adds the joint study disclosure.\n\n"
        + body[b:]
    )
    f = "data/OBJECT_REVIEW_E1_R2_v1.md"
    write_once(f, joint)
    write_json(
        series.ROOT / "E1/verified.json",
        dict(
            original_commit="fbed8c1b64c763a24eb9b312c71e2779a3cd1c2c",
            registration=series.settings()["commit"],
            original_manifest_sha256=file_hash(e1.ROOT / "manifest.json"),
            identical_prompts=True,
            review=f,
            review_sha256=file_hash(f),
            approval="pending_list_review",
            checks=m["checks"],
        ),
    )
    print(
        "Verified all R2 text artifacts, disjointness and 4,000 simulated batches. List approval pending."
    )


if __name__ == "__main__":
    verify()
