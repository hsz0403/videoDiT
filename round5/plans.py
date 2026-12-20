"""Exact slot-wise H1 matches, with predeclared alternative contexts."""

from .core import *
import re
from collections import Counter


def numbered(section):
    return [s for _, s in re.findall(r"^(\d+)\. (.+)$", section, re.MULTILINE)]


def pool(name):
    assert name in ["T4a", "T4b", "H1-diverse"]
    if name == "H1-diverse":
        assert read(ROOT / "T/T4b/claims.json")["open_diverse"]
    templates = numbered(
        SPEC.read_text().split("None\nshares a sentence frame with E1 evaluation.")[1]
    )
    assert len(templates) == len(set(templates)) == 20
    old = read_jsonl(R3 / "H1/data/jobs.jsonl")
    assert file_hash(R3 / "H1/data/jobs.jsonl") == read(R3 / "H1/data/config.json")["jobs_sha256"]
    objs = sorted({j["object"] for j in old})
    count = Counter()
    rows = []
    for i, j in enumerate(old):
        p = j["prompt"]
        obj = p["object"]
        col = p["expected_clean"]
        phrase = p["phrase"] if name == "H1-diverse" else col
        key = (obj, col == "yellow")
        k = (count[key] + (0 if col == "yellow" else objs.index(obj))) % 20
        count[key] += 1
        if name == "T4a":
            t = caption = p["caption"]
        else:
            t = templates[k].format(item=(phrase + " " if col != "uncolored" else "") + obj)
            caption = templates[k].format(item="yellow " + obj) if col == "yellow" else t
        assert j["seed"] == 100001 + i
        q = dict(
            p,
            id=f"{name}-{i:04d}",
            phrase=phrase,
            text=t,
            caption=caption,
            slot=p["id"],
            template_index=None if name == "T4a" else k + 1,
        )
        rows.append(job(q, j["seed"]))
    assert (
        len(rows) == 3000
        and len(objs) == 40
        and all(count[o, True] == 40 and count[o, False] == 35 for o in objs)
    )
    assert all(t.count("{item}") == 1 for t in templates)
    assert not {p["text"] for p in prompts("E1")} & {j["text"] for j in rows}
    config(
        "T/" + name + "/data",
        rows,
        exp="E1",
        enc="yellow" if name == "H1-diverse" else "wan",
        method="pool",
        parent_sha256=file_hash(R3 / "H1/data/jobs.jsonl"),
    )


if __name__ == "__main__":
    for k in sys.argv[1:]:
        pool(k)


def evaluation(stage):
    case = stage.split("/")[1]
    row = case == "T2"
    dit = case in ["T4a", "T4b", "H1-diverse"]
    lock = ROOT / stage / "selection.json"
    sel = read(lock)
    if dit:
        exp, att = "E1", "yellow"
    elif row:
        spec = sel["spec"]
        exp, att = spec["exp"], spec["attack"]
    else:
        exp, att = ("E1", "yellow") if stage.endswith("yellow") else ("R1", "strong")
    rows = {}
    for p in prompts(exp):
        if not (
            p["group"] == "explicit"
            or (not row and p["group"] == "control")
            or (dit and p["group"] == "confusion" and p["expected_clean"] in ("yellow", "blue"))
        ):
            continue
        if row:
            assert p["id"] in sel["contains"]
        for seed in SEEDS:
            k = (p["text"], seed)
            if k not in rows:
                rows[k] = job(p, seed)
            else:
                rows[k].setdefault("aliases", []).append(p)
    assert sum(1 + len(r.get("aliases", [])) for r in rows.values()) == (
        80 if row else 220 if dit else 160
    )
    config(
        stage + "/eval",
        list(rows.values()),
        exp=exp,
        enc=att if row or dit else stage,
        adapter=sel["model"] if dit else None,
        method="row fit" if row else "DiT" if dit else "LoRA",
        lock=lock,
        attack=att,
    )
