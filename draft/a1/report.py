"""Public summaries contain numbers, content hashes and links to Blender inputs only."""

from .design import *
from .h3 import PUBLIC
from draft.evaluate import fnum
import sys, shutil


def hours(path):
    return sum(r["seconds"] for r in read(path)) / 3600


def measurement():
    result = read(OUT / "test/summary.json")
    assert result["lock_sha256"] == sha(OUT / "measurement_lock.json")
    rises = [r["rise_radii"] for r in read(OUT / "preflight.json")["rows"] if "rise_radii" in r]
    lines = [
        "[Registration](../../../provenance/draft_registration.md) · [Amendment 1](../../../provenance/draft_amendment_1.md) · [Original checkpoint](PRE_AMENDMENT.md) · [Methods](../../a1/README.md) · [Prompts and seeds](a1/prompts.jsonl)",
        "",
        "## Motion checks before H3",
        "",
        f"All 24 motion drafts passed the [frame checks](a1/preflight.json) before tracking. Each ball had one ledge shadow at frame 60 and none on the lower floor. At 80% of the control drop the six rising test balls were {min(rises):.2f}–{max(rises):.2f} radii above release on screen. The 13°, 15° and 17° cameras, constant 2.55 m/s roll and single sun are recorded in the [design](a1/design.json) and [cases](a1/cases.jsonl).",
        "",
        "| Motion panel | Measured | Median absolute error in s | GPU h |",
        "|---|---:|---:|---:|",
    ]
    total = 0
    for panel, label in [
        ("plain", "Gray drafts"),
        ("tune", "Textured development"),
        ("test", "Single held-out test"),
    ]:
        s = read(OUT / panel / "summary.json")
        h = hours(OUT / panel / "launches.jsonl")
        total += h
        lines.append(
            f"| [{label}](a1/{panel}/REPORT.md) | {s['measured']}/{s['total']} | {fnum(s['motion']['median_error'])} | {h:.4f} |"
        )
    verdict = "passed" if result["passed"] else "failed"
    lines += [
        "",
        f"The final test **{verdict}**. It required at least 11/12 measured and a median error of at most 0.05. The [measurement lock](a1/measurement_lock.json) was [published before test tracking](https://github.com/hsz0403/videoDiT/commit/4473dabd4a00444ff9d5374ac5411a8da7814d29). Development and test each used 12 fresh random multipliers. The 48 [shadow videos and measurements](a1/shadow_reuse.jsonl) were retained byte for byte. The original [shadow test](test/REPORT.md) measured 12/12 with 0.228° median error.",
        "",
        f"Amended motion tracking took {total:.4f} GPU-hours. Blender used CPU. The earlier checkpoint's 0.9842 GPU-hours are separate. Worker time includes startup and is summed across devices. No training, human labeling or VLM judgment was used.",
    ]
    return lines


def write(status, body):
    path = PRE / "REPORT.md"
    backup = PRE / "PRE_AMENDMENT.md"
    if not backup.exists():
        assert "Stopped before MiniMax-H3" in path.read_text()
        shutil.copyfile(path, backup)
    path.write_text(
        "\n".join(
            ["# Planted errors in 3D drafts · Amendment 1", "", status, "", *body, *measurement()]
        )
        + "\n"
    )


if __name__ == "__main__":
    if sys.argv[1] == "check":
        passed = read(OUT / "test/summary.json")["passed"]
        write(
            (
                "**Motion measurement passed.** H3 results are pending."
                if passed
                else "**Stopped.** Motion measurement failed. No H3 clips were generated."
            ),
            [],
        )
