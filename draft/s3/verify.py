"""Read-only numerical checks of completed results plus a report introduction.
This step was added after observing the vanish result. It never changes a score or a decision.
"""

from .design import *
import numpy as np, imageio_ffmpeg as ff
from scipy.stats import binomtest
from collections import Counter


def gap_check(row, track, proj):
    pixels = {}
    for side in PAIR:
        path = video("depth", row["scene"] + "-" + side)
        stream = ff.read_frames(
            str(path), input_params=["-threads", "1"], output_params=["-threads", "1"]
        )
        info = next(stream)
        assert info["size"] == (832, 480) and info["fps"] == 16
        pixels[side] = [
            int(np.frombuffer(buf, np.uint8).reshape(480, 832, 3)[int(pr[1]), int(pr[0]), 0])
            for buf, (pr, pw, clear) in zip(stream, proj, strict=True)
            if clear
        ]
    diffs = [a - b for a, b in zip(pixels["RIGHT"], pixels["WRONG"], strict=True)]
    frames = [i for i, (pr, pw, c) in enumerate(proj) if c]
    assert all(not proj[i][1][5] for i in frames)
    assert len(frames) == len(diffs) == row["clear_frames"]
    return dict(
        scene=row["scene"],
        gap_frames=len(frames),
        within_one_radius=len(frames) - row["missing_within_r"],
        detector_present=sum(track["trace"][i]["det"] is not None for i in frames),
        min_right_minus_wrong=min(diffs),
        max_right_minus_wrong=max(diffs),
    )


def check():
    d = OUT / "final13"
    decision = read(d / "decision.json")
    data = read(d / "scores.jsonl")
    pairs = {(r["scene"], r["side"]): r for r in data}
    tracks = {t["key"]: t for t in read(d / "tracks.jsonl")}
    projections = {r["id"]: r["frames"] for r in read(OUT / "projections_depth.jsonl")}
    evidence = []
    for phase in ("tune", "test", "pilot13", "final13"):
        for name, digest in read(d / "audit.json")["phases"][phase]["hashes"].items():
            assert sha(OUT / phase / name) == digest
    checked = 0
    totals = Counter()
    passed = Counter()
    for k in KINDS:
        ids = {i for i, side in pairs if pairs[i, side]["kind"] == k}
        assert len(ids) == 12
        eligible = {
            i
            for i in ids
            if pairs[i, "RIGHT"]["category"] == "FIXED"
            and pairs[i, "RIGHT"]["median_right_r"] <= 0.5
        }
        counts = Counter(pairs[i, "WRONG"]["category"] for i in eligible)
        totals.update(counts)
        record = decision["kinds"][k]
        assert set(record["included"]) == eligible
        for i in ids:
            r, w = pairs[i, "RIGHT"], pairs[i, "WRONG"]
            assert r["seed"] == w["seed"]
            for item in (r, w):
                assert item["share"] == item["numerator"] / item["denominator"]
            if k == "vanish":
                evidence.append(gap_check(w, tracks[w["id"]], projections[i]))
        ci = [(record["followed"], len(eligible), 12)]
        ci.extend(
            (result, counts[cat], len(eligible)) for cat, result in record["conditional"].items()
        )
        for result, x, n in ci:
            assert result["n"] == n and result["count"] == x
            lo, hi = binomtest(x, n).proportion_ci(confidence_level=0.95, method="wilson")
            assert np.allclose([lo, hi], result["ci95"], atol=1e-12, rtol=0.0)
            checked += 1
        if len(eligible) >= 9 and 5 * counts["KEPT"] >= 4 * len(eligible):
            passed["taught" if k in TAUGHT else "untaught"] += 1
    assert (
        totals == {"KEPT": 72, "FIXED": 12}
        and passed == {"taught": 2, "untaught": 4}
        and decision["decision"] == "GO"
    )
    assert len(evidence) == 12 and sum(r["gap_frames"] for r in evidence) == 220
    assert all(
        r["gap_frames"] == r["within_one_radius"] == r["detector_present"]
        and r["min_right_minus_wrong"] > 0
        for r in evidence
    )
    prompt_pairs = read(d / "generation.jsonl")
    assert len(set(r["rgb_sha256"] for r in prompt_pairs)) == 168
    assert set(
        Counter((r["scene"], r["seed"], r["text_sha256"]) for r in prompt_pairs).values()
    ) == {2}
    save(
        OUT / "verification.json",
        dict(
            post_result=True,
            decision=decision["decision"],
            qualifying=dict(passed),
            scipy_wilson_checks=checked,
            matched_pairs=84,
            unique_output_hashes=168,
            total_categories={k: totals[k] for k in ("KEPT", "FIXED", "BETWEEN", "OTHER", "LOST")},
            vanish_depth_and_track_check=sorted(evidence, key=lambda r: r["scene"]),
        ),
    )
    print("Verified", checked, "Wilson intervals and all 84 pairs. Checked 220 gap frames.")


def introduce():
    file = OUT / "REPORT.md"
    report = file.read_text()
    intro = """# Does a depth-conditioned video model copy errors in a draft?

**GO. Wan2.1-VACE-1.3B followed all 84 RIGHT controls and copied the planted error in 72 of 84 WRONG clips (85.7%).** All seven kinds were measurable. No pairs were excluded.

Six kinds had 12/12 KEPT each. The exception was **vanish**, with 12/12 FIXED. During every one of the 220 frames in which the draft ball was supposed to be absent, the measured ball in the generated clip was within one radius of its position on the normal path. There were no BETWEEN, OTHER or LOST clips.

| Group fixed for possible future training | Qualifying kinds | Required | Result |
|---|---|---:|---|
| Taught | fall, through | ≥ 2 | 2/3 pass |
| Untaught | hover, bounce, early, grow | ≥ 2 | 4/4 pass |

The decision uses observed proportions. With twelve scenes per kind, even 12/12 has a Wilson lower bound of 75.8%. The pilot establishes which errors the model copied on these scenes. It does not establish how it would respond to training. No training was run.

"""
    report = intro + "## Held-out pairs" + report.split("## Held-out pairs", 1)[1]
    report = report.replace("All 168 clips, including excluded pairs", "All 168 test clips")
    report = report.replace(
        "## Timing and GPU allocation",
        """## Verification after scoring

After seeing the vanish result, we checked the paired depth inputs and the existing detector records. At the normal ball centre in all 220 gap frames, the RIGHT input was 32–59 grey levels brighter than the WRONG input. Each depth clip uses its own fixed scale, so these differences verify that the controls differed at those pixels and do not give distances in metres. Grounding DINO had a detection on every gap frame of the generated WRONG videos. No additional judge, label or threshold entered the decision.

We independently checked the paired counts and all 42 Wilson intervals. [Verification details](verification.json) · [Phase audit](final13/audit.json) · [GPU totals](final13/cost.json)

## Timing and GPU allocation""",
    )
    report = report.replace(
        "The mean seconds per clip below exclude worker startup.",
        "Each worker launched on an idle GPU. Other jobs joined some cards during the long test run. The mean seconds per clip below exclude worker startup.",
    )
    report = report.replace(
        "Total GPU time at this checkpoint was", "Total GPU time for stage 3 was"
    )
    file.write_text(report)


if __name__ == "__main__":
    check()
    if "## Verification after scoring" not in (OUT / "REPORT.md").read_text():
        introduce()
