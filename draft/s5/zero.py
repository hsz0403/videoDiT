"""A single unchanged Stage 3 input, forward through every zero adapter projection."""

from .evaluate import *
from .inspect_inputs import pixels
import numpy as np


def main():
    assert read(OUT / "explained/gate.json")["passed"]
    from draft.s4.common import inputs3
    from draft.s4.evaluate import job as old_job

    check3()
    name = "test-fall-01"
    cid = name + "-RIGHT"
    cases, prompts, clips = inputs3("test")
    prior = next(
        x for x in read(s3.OUT / "final13/generation.jsonl") if x["key"] == "final13-" + cid
    )
    r = old_job(
        "zero",
        "reference",
        name,
        cid,
        "fall",
        "RIGHT",
        cases[name]["seed"],
        prompts[name]["text"],
        clips[cid]["depth"]["sha256"],
        adapter="zero",
    )
    assert (
        r["seed"] == prior["seed"]
        and digest(r["text"]) == prior["text_sha256"]
        and r["depth_sha256"] == prior["depth_sha256"]
    )
    import shutil

    if not ctrl(cid).exists():
        shutil.copyfile(s4.ctrl(cid), ctrl(cid))
    assert sha(ctrl(cid)) == r["depth_sha256"]
    save(OUT / "zero/requests.jsonl", [r])
    old = s3.LOCAL / "videos" / (prior["key"] + ".mp4")
    assert sha(old) == prior["video_sha256"]
    (actual,) = run("zero", "generate", [r])
    new = output(actual["key"])
    assert sha(new) == actual["video_sha256"]
    d = [
        np.abs(a.astype(np.int16) - b).mean() for a, b in zip(pixels(new), pixels(old), strict=True)
    ]
    assert len(d) == 81
    same = prior["rgb_sha256"] == actual["rgb_sha256"]
    err = float(np.mean(d))
    assert same == (err == 0)
    result = dict(
        previous_rgb=prior["rgb_sha256"],
        zero_rgb=actual["rgb_sha256"],
        identical=same,
        mae=err,
        passed=same or err < 1,
    )
    save(OUT / "zero/check.json", result)
    print(result, flush=True)
    assert result["passed"]
    print("ZERO_DONE")


if __name__ == "__main__":
    main()
