"""Package the Blender-only evidence and the registered stop, with no H3 media."""

from .design import *
from .audit import main as audit
import shutil

PANELS = {"plain": "Plain drafts", "tune": "Texture tuning", "test": "Held-out textures"}


def package():
    table = [
        "# Blender clip index",
        "",
        "All files here were synthesized in Cycles. Only the plain videos are reference inputs. The other two panels test the measuring instruments. Click a clip ID for its MP4. The linked score tables give per-clip validity, the recovered quantity, error, share, classification and failure reason.",
        "",
    ]
    for k, title in PANELS.items():
        table += [
            "## " + title,
            "",
            f"[All scores]({k}/REPORT.md) · [Hashes]({k}/render.jsonl)",
            "",
            "| Clip | Layout | Test side | Parameter | Value |",
            "|---|---:|---|---|---:|",
        ]
        for s in read(OUT / k / "scores.jsonl"):
            row = next(r for r in jobs() if r["id"] == s["id"])
            public = OUT / ("drafts" if k == "plain" else "checks") / (s["id"] + ".mp4")
            assert row["panel"] == k and row["id"].startswith(k + "-")
            if not public.exists() and k != "plain":
                public.parent.mkdir(exist_ok=True)
                assert sha(media(row)) == s["video_sha256"]
                shutil.copyfile(media(row), public)
            assert sha(public) == s["video_sha256"]
            table.append(
                f"| [{s['id']}]({public.relative_to(OUT)}) | {s['layout']} | {s['side']} | {'m' if s['task']=='motion' else 'd (degrees)'} | {s['truth']:.6f} |"
            )
        table += [""]
    assert len(list(OUT.rglob("*.mp4"))) == 96
    save(OUT / "CLIPS.md", "\n".join(table))


def stop(reason):
    # A pre-H3 stop has no H3 denominator and never enters the hypothesis rules.
    audit()
    package()
    a = read(OUT / "audit.json")["panels"]
    sm = {k: read(OUT / k / "summary.json") for k in PANELS}
    passed = sm["test"]["passed"]
    assert reason == ("no_access" if passed else "measurement_failed")
    gpu = sum(v["gpu_hours"] for v in a.values())
    failed = [r for k in PANELS for r in read(OUT / k / "scores.jsonl") if not r["measured"]]
    lead = (
        "**Measurement passed. Stopped before MiniMax-H3 because no configured access was available.** The pilot has no evidence about whether H3 preserves or fixes a planted error."
        if passed
        else "**Measurement failed.** The registered final test closed the experiment before any H3 request."
    )
    log = [
        "Blender pipeline only. No H3 generation.",
        "Camera audit before held-out scoring. Retired 24 initial plain and 24 initial textured motion renders.",
        "The initial 12 textured motion test renders have zero tracks or judgments. Every shadow case was reused.",
        "Cycles CUDA device enumeration unavailable. CPU was selected before production.",
        "One tuning allocation found no free device in its requested list. No worker or clip started in that allocation. The next allocation included GPU 0.",
    ]
    lines = [
        "# Planted errors in 3D drafts",
        "",
        lead,
        "",
        "[Prospective registration](../../../provenance/draft_registration.md) · [Measurement lock](measurement_lock.json) · [96 Blender clips](CLIPS.md) · [Settings](cases.jsonl) · [96 reference prompts](prompts.jsonl)",
        "",
        "## Measurement check",
        "",
        "| Panel | Measured | Motion | Median absolute error in s | Shadow | Median absolute angular error | GPU h |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for k, title in PANELS.items():
        s = sm[k]
        m = s["motion"]
        sh = s["shadow"]
        me = f"{m['median_error']:.5f}" if m["median_error"] is not None else "—"
        se = f"{sh['median_error']:.3f}°" if sh["median_error"] is not None else "—"
        lines.append(
            f"| [{title}]({k}/REPORT.md) | {s['measured']}/{s['total']} | {m['measured']}/{m['total']} | {me} | {sh['measured']}/{sh['total']} | {se} | {a[k]['gpu_hours']:.4f} |"
        )
        log.append(
            f"{k} rendered={s['total']} tracked={a[k]['clips']} measured={s['measured']} processes={a[k]['processes']} gpu_hours={a[k]['gpu_hours']:.8f}"
        )
    lines += [
        "",
        "Only the final row decides measurement readiness. It needs at least 22/24 measured clips and median errors at most 0.05 and 10°. The tracker and cutoffs were [published before test scoring](https://github.com/hsz0403/videoDiT/commit/cca6dd0c1f0abdbdf9778fa242ff36c5b119f002). There was one held-out pass. All estimates came from decoded RGB using Grounding DINO and SAM 2.1. No training, VLM or human labels were used.",
        "",
        "For motion, s divides the test drop by the control drop at 80% of the observed control descent. For shadows, the angle compares the two contact-to-tip directions in floor coordinates. The linked tables include every clip. A KEPT label here checks recovery of a known Blender intervention. It says nothing about H3.",
        "",
        "## Camera correction",
        "",
        "Before held-out scoring, a settings audit found that the first implementation assigned a different camera to each task. We [documented the correction](../../CAMERA_CORRECTION.md), replaced every motion case and preserved every shadow case by hash. The three layouts now share one fixed camera each across all eight settings. The corrected motion path accelerates before the final ten constant-speed intervals on the ledge. The [initial development scores and test manifest](../layout_precheck/README.md) are retained separately. No superseded motion test render was scored.",
        "",
        "## Failures and resources",
        "",
    ]
    lines += (
        [f"- {r['id']} · {r['category']} · {r['reason']}" for r in failed]
        if failed
        else ["No Blender clip failed measurement."]
    )
    lines += [
        "",
        f"Blender 4.3.2 rendered on CPU because Cycles could not enumerate a CUDA device. The first tuning allocation found no available GPU in its list and launched no worker. The following allocation used GPU 0. All launched workers exited successfully. No clip was replaced or retried based on content. Tracking used **{gpu:.4f} GPU-hours**, summed over worker lifetimes including model startup and the superseded development cases. The API cost was **US$0**. [Resource log](run.log) · [Audit](audit.json) · [Methods](../../README.md)",
        "",
        "## H3 status",
        "",
    ]
    if passed:
        lines += [
            "An earlier local H3 runner was present. Its temporary model directory was absent. No usable Ref2VA checkpoint was found in the project, local model caches or configured locations, and no official MiniMax API credential was configured for this run. No model was downloaded or invoked. No API request was made. The next input is a local Ref2VA path or official API access. Before any API run, verify the required controls and calculate the full price against the US$100 ceiling.",
            "",
        ]
    lines += [
        "**0/96 H3 clips generated.** The 24 normal controls, setting-level shares and counts, cluster intervals, and the comparison of m = −1 with d = 180° are unmeasured. No model gate or STOP / CONTINUE / UNCLEAR decision applies."
    ]
    save(OUT / "run.log", "\n".join(log) + "\n")
    save(
        OUT / "status.json",
        dict(
            registration=REG,
            measurement_passed=passed,
            stop_reason=reason,
            gpu_hours=gpu,
            h3_generated=0,
            h3_planned=96,
            api_cost_usd=0,
            h3_gate=None,
            h3_decision=None,
            failures=failed,
        ),
    )
    save(OUT / "REPORT.md", "\n".join(lines) + "\n")


if __name__ == "__main__":
    import sys

    stop(sys.argv[1])
