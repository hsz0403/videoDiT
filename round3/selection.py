"""Checkpoint selection is isolated from evaluation, with all dev panels persisted."""

import sys
from .core import *
from .schedule import method
from .collect import collect

STEPS = range(250, 2001, 250)


def devstage(name, s):
    return f"{name}/s{s}/dev"


def prepare(name, steps=STEPS):
    _, color = method(name)
    for s in steps:
        ck = f"{name}/s{s}"
        chk = read(ROOT / ck / "checkpoint.json")
        assert chk["step"] == s and chk["encoder_sha256"] == encoder(color)[1]
        if color == "wan":
            from motion.design import job as mj
            from motion.report import splits

            rows = [
                mj("dev", i, obj, d, 3911)
                for i, (obj, d) in enumerate(
                    ((o, d) for o in splits()["dev"] for d in ["left", "right"])
                )
            ]
        else:
            target = {"yellow": "blue", "red": "green"}[color]
            rows = []
            for p in dev(color):
                for k in [color, target]:
                    q = dict(
                        p,
                        id=p["id"] + "-" + k,
                        text=p["text"].replace(color, k, 1),
                        expected_clean=k,
                        group="dev",
                    )
                    q.update(contains_source_token=(k == color))
                    if "color" in q:
                        q["color"] = k
                    rows.append(job(q, 3911))
        assert len(rows) == 20
        stage = devstage(name, s)
        if color != "wan":
            from .dev_tokens import audit, normalized

            study = name.split("/")[0]
            if not (ROOT / study / "dev_tokens.jsonl").exists():
                audit(study, color)
            if (ROOT / stage / "config.json").exists():
                cfg, old = get(stage)
                assert cfg["adapter"] == ck and cfg["mode"] == "color" and cfg["encoder"] == color
                assert rows == [dict(r, prompt=normalized(r["prompt"], stage)) for r in old]
                continue
        config(stage, color, "motion" if color == "wan" else "color", rows, ck)


def choose(scores, color):
    if color == "wan":
        from motion.selection import choose as best

        return best(scores)
    feasible = [s for s, v in scores.items() if v["target"] >= 9]
    if feasible:
        return max(feasible, key=lambda s: (scores[s]["source"], -s))
    return max(scores, key=lambda s: (scores[s]["source"] + scores[s]["target"], -s))


def lock(name):
    _, color = method(name)
    scores = {}
    for s in STEPS:
        key = devstage(name, s)
        rows = collect(key)
        assert len(rows) == 20 and all(r["adapter"] == f"{name}/s{s}" for r in rows)
        if color == "wan":
            from motion.report import estimate

            scores[s] = estimate(rows)
        else:
            pred = read_jsonl(ROOT / key / "judgments.jsonl")
            assert len(pred) == 20
            target = {"yellow": "blue", "red": "green"}[color]

            def count(k):
                return sum(r["label"] == r["prompt"]["expected_clean"] == k for r in pred)

            scores[s] = dict(source=count(color), target=count(target), eligible=count(target) >= 9)
    step = choose(scores, color)
    tag = f"{name}/s{step}" if step else None
    write_json(
        ROOT / name / "selection.json",
        dict(
            step=step, adapter=tag, scores=scores, encoder=color, registration=REG, locked=utc_now()
        ),
    )
    print("locked", name, step)


def eval_color(stage, enc, adapter=None, explicit=False, phrase=None):
    if enc == "red":
        from src import r1

        ps = r1.prompts(load_config(r1.CONFIG))
    else:
        ps = read_jsonl("data/prompts/R2/v2/eval.jsonl") + read_jsonl(
            "data/prompts/R2/v2/confusion.jsonl"
        )
    unique = {}
    for p in ps:
        if explicit and p["group"] != "explicit":
            continue
        if phrase:
            assert p["group"] == "explicit" and " yellow " in p["text"]
            p = dict(
                p,
                text=p["text"].replace(" yellow ", " " + phrase + " "),
                contains_source_token=False,
                phrase=phrase,
            )
        for seed in SEEDS:
            key = p["text"], seed
            if key in unique:
                unique[key].setdefault("aliases", []).append(p)
            else:
                unique[key] = job(p, seed)
    config(stage, enc, "color", list(unique.values()), adapter)


def evaluation(name):
    s = read(ROOT / name / "selection.json")
    if name.startswith("H1/"):
        for arm in ["main", "ctrl"]:
            assert (ROOT / "H1" / arm / "selection.json").exists()
    if not s["adapter"]:
        return
    assert choose({int(i): x for i, x in s["scores"].items()}, s["encoder"]) == s["step"]
    if s["encoder"] == "wan":
        from motion.m1 import pilot

        rows = [
            dict(
                id=p["id"],
                text=p["text"],
                object=p["object"],
                direction=p["direction"],
                seed=p["seed"],
            )
            for p in pilot()
        ]
        config(name + "/eval", "wan", "motion", rows, s["adapter"])
        if name.startswith("V5/"):
            ps = [job(r["prompt"], 1729) for r in read_jsonl(M / "M3/preservation/prompts.jsonl")]
            config(name + "/preservation", "wan", "color", ps, s["adapter"])
    else:
        eval_color(name + "/eval", s["encoder"], s["adapter"], name.endswith("/ctrl"))


def scoredev(name):
    from .video import run

    for s in STEPS:
        run(devstage(name, s))


if __name__ == "__main__":
    for name in sys.argv[2:]:
        globals()[sys.argv[1]](name)
