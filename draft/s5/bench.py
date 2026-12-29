"""Isolate taught-only selection, reference generation and locked generalization tests."""

from .evaluate import *
from .decision import gate, compute, performance
from .ledger import ledger
import sys, subprocess as sp, collections


def selection():
    first = read(OUT / "taught6000/gate.json")
    step = 9000 if first["extend"] else 6000
    assert not read(OUT / f"taught{step}/gate.json")["extend"]
    return step


def requests(phase, arms, budget):
    depth = {r["clip"]: r for r in read(OUT / "test/depth.jsonl")}
    prompts = {r["scene"]: r for r in read(OUT / "test/texts.jsonl")}
    scenes = read(scene_file("test"))
    assert len(scenes) == 72 and len(depth) == 168
    result = []
    for arm in arms:
        adapter = {"base": None, "stage4": "stage4"}.get(arm, f"{arm}-{budget}")
        out = []
        for s in scenes:
            panel = s["panel"]
            if phase.startswith("taught") and panel != "taught":
                continue
            if panel == "taught" and not (phase.startswith("taught") or arm == "base"):
                continue
            p = prompts[s["id"]]
            assert p["seed"] == s["seed"]
            kinds = s["wrongs"] if panel != "right" else ["RIGHT"]
            if panel == "taught" and arm in NARROW:
                kinds = [NARROW[arm]]
            for k in kinds:
                out.append(job(phase, arm, adapter, s, panel, k, depth, p["text"]))
                if s["explained"] and arm != "stage4":
                    assert panel == "never" and k in ("hover", "bounce")
                    out.append(job(phase, arm, adapter, s, "cause", k, depth, p["explained_text"]))
        want = {"base": 128, "stage4": 64}.get(
            arm, 80 if not phase.startswith("taught") else (8 if arm in NARROW else 48)
        )
        assert len(out) == want
        result.extend(out)
    assert len(result) == len({r["key"] for r in result})
    save(OUT / phase / "requests.jsonl", result)
    return result


def taught(which, budget, prepare):
    arms = RUNS[:4] if which == "first" else RUNS[4:]
    phase = f"taught{budget}" if which == "first" else "taught_later"
    assert (OUT / "training" / f"{which}{budget}_launches.jsonl").exists()
    if which == "later":
        assert selection() == budget and read(OUT / "first/gap.json")["continue_pair3"]
    elif budget == 9000:
        assert read(OUT / "taught6000/gate.json")["extend"]
    rows = requests(phase, arms, budget)
    assert {r["group"] for r in rows} == {"taught"}
    if prepare:
        print("TAUGHT_READY", phase, len(rows))
        return
    result = gate(execute(phase, rows), arms, budget)
    save(OUT / phase / "gate.json", result)
    ledger(phase)
    print("TAUGHT_DONE", result, flush=True)


def lock(which):
    assert which in ("first", "later")
    step = selection()
    if which == "later":
        assert read(OUT / "first/gap.json")["continue_pair3"]
        assert read(OUT / "taught_later/gate.json")["samples"] == step
    arms = RUNS[:4] if which == "first" else RUNS[4:]
    paths = sorted([p for p in BASE.iterdir() if p.suffix in (".py", ".sh")])
    paths += sorted((OUT / "test").glob("*.json*"))
    paths += [
        OUT / "release.json",
        OUT / "schedule/audit.json",
        OUT / "train/texts.jsonl",
        OUT / "schedule/texts.jsonl",
        OUT / "taught6000/gate.json",
        s4.OUT / "trainB/B10000.json",
    ]
    if step == 9000:
        paths.append(OUT / "taught9000/gate.json")
    if which == "later":
        paths += [OUT / "first/gap.json", OUT / "taught_later/gate.json"]
    for a in arms:
        p = OUT / "training" / a / f"{a}-{step}.json"
        assert sha(LOCAL / "adapters" / f"{a}-{step}.safetensors") == read(p)["sha256"]
        paths.append(p)
    for phase in ["base", "first"] if which == "first" else ["later"]:
        rows = requests(phase, ("base", "stage4") if phase == "base" else arms, step)
        assert len(rows) == dict(base=192, first=320, later=160)[phase]
        paths.append(OUT / phase / "requests.jsonl")
    save(
        OUT / which / "lock.json",
        dict(arms=arms, samples=step, files={str(p): sha(p) for p in paths}),
    )
    print("LOCK_READY", which, step, flush=True)


def verified(phase, commit):
    which = "first" if phase == "base" else phase
    path = OUT / which / "lock.json"
    data = read(path)
    assert len(commit) == 40
    sp.run(["git", "merge-base", "--is-ancestor", commit, "origin/main"], check=True)
    import hashlib

    for p, h in {**data["files"], str(path): sha(path)}.items():
        assert (
            sha(p) == h
            and hashlib.sha256(sp.check_output(["git", "show", commit + ":" + str(p)])).hexdigest()
            == h
        ), p
    save(OUT / phase / "verified.json", dict(commit=commit, lock=sha(path), samples=selection()))
    return data


def evaluate(phase, commit):
    assert phase in ("base", "first", "later")
    data = verified(phase, commit)
    if phase == "first":
        assert (OUT / "base/results.json").exists()
    rows = read(OUT / phase / "requests.jsonl")
    scores = execute(phase, rows)
    ledger(phase)
    if phase == "base":
        baseline = {a: performance(scores, a, None) for a in ("base", "stage4")}
        save(OUT / "base/results.json", baseline)
        status(
            3,
            "Locked 72 test scenes and 16 looks. Scored 128 untrained and 64 Stage 4 reference clips. Neither reference enters selection.",
        )
    else:
        compute(phase, data["samples"])
    print("EVALUATED", phase, flush=True)


if __name__ == "__main__":
    action, which, *args = sys.argv[1:]
    if action == "taught":
        taught(which, int(args[0]), "prepare" in args)
    elif action == "lock":
        lock(which)
    else:
        assert action == "evaluate"
        evaluate(which, args[0])
