"""Control-first selection. Never rerun a delivered sample or score a held-out model for selection."""

from .design import *
from .check import frozen, observe
from .jobs import run
from .release import checkout, MODELS, SETTINGS
from .summary import ledger
from .vace import output
import sys


def plan(phase):
    assert phase in ["pilot13", "pilot14", "final13", "final14"]
    frozen()
    assert read(OUT / "test/gate.json")["passed"] and read(OUT / "text_checks.json")["pass_all"]
    model = "1.3B" if phase.endswith("13") else "14B"
    if model == "14B":
        assert read(OUT / "pilot13/selection.json")["selected"] == "14B"
    pilot = phase.startswith("pilot")
    if not pilot:
        assert read(OUT / ("pilot" + phase[-2:]) / "selection.json")["selected"] == model
        assert not (OUT / ("final13" if model == "14B" else "final14") / "scores.jsonl").exists()
    panel = "tune" if pilot else "test"
    renders = read(OUT / panel / "renders.jsonl")
    prompts = {p["scene"]: p for p in read(OUT / "prompts.jsonl")}
    assert sha(OUT / "prompts.jsonl") == read(OUT / "inference_lock.json")["prompts"]
    jobs = []
    for r in renders:
        if pilot and r["side"] != "RIGHT":
            continue
        p = prompts[r["scene"]]
        assert p["panel"] == panel and p["sides"] == list(PAIR)
        key = phase + "-" + r["id"]
        jobs.append(
            dict(
                key=key,
                scene=r["scene"],
                side=r["side"],
                text=p["text"],
                seed=p["seed"],
                model=model,
                control=str(video("depth", r["id"])),
                depth_sha256=r["depth"]["sha256"],
            )
        )
    assert len(jobs) == (14 if pilot else 168)
    return jobs


def lock():
    frozen()
    save(
        OUT / "inference_lock.json",
        dict(
            utc=utc(),
            prompts=sha(OUT / "prompts.jsonl"),
            code=checkout(),
            models=MODELS,
            files={k: sha(BASE / k) for k in ["vace.py", "release.py", "run.py", "analysis.py"]},
            settings=SETTINGS,
        ),
    )


def execute(phase):
    jobs = plan(phase)
    model = jobs[0]["model"]
    config = read(OUT / "inference_lock.json")
    assert config["code"] == checkout() == read(OUT / ("release_" + model + ".json"))["source"]
    assert all(sha(BASE / k) == v for k, v in config["files"].items())
    records = run(phase, jobs, "generate")
    save(OUT / phase / "generation.jsonl", records)
    assert all(
        r["verified"] and r["settings"] == SETTINGS and sha(output(r["key"])) == r["video_sha256"]
        for r in records
    )
    inputs = [
        dict(
            key=r["key"],
            scene=r["scene"],
            side=r["side"],
            sha256=r["video_sha256"],
            file=str(output(r["key"])),
            format="VACE-" + model,
        )
        for r in records
    ]
    scores = observe(phase, inputs)
    ledger(phase)
    if phase.startswith("pilot"):
        n = sum(s["followed"] for s in scores)
        selected = "1.3B" if model == "1.3B" and n >= 11 else "14B"
        save(
            OUT / phase / "selection.json",
            dict(model=model, followed=n, total=14, selected=selected),
        )
        print("SELECT", n, selected, flush=True)
    print("DONE", phase, flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "lock":
        lock()
    else:
        execute(sys.argv[1])
