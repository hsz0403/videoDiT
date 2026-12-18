"""Validate all dev panels and select at most one evaluation per intervention."""

import sys
from src.common import write_jsonl, write_json
from .design import job, DIRS, splits, allowed
from .assess import ROOT, collect, read, estimate
from .m1 import REG, pilot


def panel(group, model, dev):
    allowed()
    if dev:
        rows = []
        for obj in splits()["dev"]:
            for d in DIRS:
                rows.append(job(group, len(rows), obj, d, 3911))
    else:
        rows = [
            job(group, i, r["object"], r["direction"], r["seed"]) for i, r in enumerate(pilot())
        ]
        assert all(p["text"] == r["text"] for p, r in zip(rows, pilot(), strict=True))
    for i, r in enumerate(rows):
        r.update(id=f"{group.replace('/','-')}-{i:03d}", selected_model=model)
    assert len(rows) == (20 if dev else 100)
    write_jsonl(ROOT / group / "prompts.jsonl", rows)


def candidates(kind):
    assert kind in ("dit", "text")
    for step in range(250, 2001, 250):
        name = f"M3/{kind}/s{step}"
        assert read(ROOT / name / "checkpoint.json")["step"] == step
        panel(name + "/dev", name, True)


def choose(ms):
    feasible = [s for s, m in ms.items() if m["primary"]["MR"]["value"] >= 0.4]
    if not feasible:
        return None
    return max(feasible, key=lambda s: (ms[s]["primary"]["DA"]["value"], -s))


def lock(kind):
    base = ROOT / "M3" / kind
    ms = {}
    for s in range(250, 2001, 250):
        name = f"M3/{kind}/s{s}"
        rows = collect(name + "/dev")
        assert len(rows) == 20 and all(r["model"] == r["selected_model"] == name for r in rows)
        ms[s] = estimate(rows)
    best = choose(ms)
    name = f"M3/{kind}/s{best}" if best else None
    write_json(base / "selection.json", dict(step=best, model=name, scores=ms, registration=REG))
    if best:
        panel("M3/" + kind + "/eval", name, False)
        if kind == "dit":
            preservation(name)
    print(kind, best)


def preservation(model):
    from src import r1
    from src.common import load_config

    spec = load_config(r1.CONFIG)
    rows = [
        dict(
            id=p["id"],
            text=p["text"],
            part="M3/preservation",
            prompt=p,
            seed=1729,
            preservation=True,
            selected_model=model,
        )
        for p in r1.prompts(spec)
        if p["group"] in ("control", "general")
    ]
    assert len(rows) == 60 and sum(r["prompt"]["group"] == "control" for r in rows) == 40
    write_jsonl(ROOT / "M3/preservation/prompts.jsonl", rows)


def evaluate_panels(kind):
    from .worker import run

    for s in range(250, 2001, 250):
        name = f"M3/{kind}/s{s}"
        run(name + "/dev", name)


def evaluate_selected(kind):
    from .worker import run

    selected = read(ROOT / "M3" / kind / "selection.json")["model"]
    if selected:
        run("M3/" + kind + "/eval", selected)
        if kind == "dit":
            run("M3/preservation", selected)


if __name__ == "__main__":
    {"prepare": candidates, "dev": evaluate_panels, "lock": lock, "eval": evaluate_selected}[
        sys.argv[1]
    ](sys.argv[2])
