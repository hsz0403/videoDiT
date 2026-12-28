"""Freeze the target and development requests, apply each retention rule once."""

from .evaluate import *
from .design import kind, variants, Counter
import sys


def plan(phase, adapter=None):
    split = "train" if phase == "targets" else "dev"
    prompts = {r["scene"]: r["text"] for r in read(OUT / "plain.jsonl")}
    extra = {r["clip"]: r["text"] for r in read(OUT / "explained.jsonl")}
    depth = {r["clip"]: r for r in read(OUT / "depth.jsonl")}
    assert len(depth) == 873
    rows = []
    for s in read(OUT / "scenes.jsonl"):
        if s["panel"] != split:
            continue
        scene = s["id"]

        def add(group, v):
            cid = scene + "-" + v
            info = depth[cid]
            k = s["family"] if v == "RIGHT" else kind(v)
            text = extra[cid] if group == "explained" else prompts[scene]
            assert info["sha256"] == sha(ctrl(cid))
            rows.append(
                job(
                    phase,
                    group,
                    scene,
                    cid,
                    k,
                    "RIGHT" if v == "RIGHT" else "WRONG",
                    s["seed"],
                    text,
                    info["sha256"],
                    adapter=adapter,
                )
            )

        add("right", "RIGHT")
        for v in variants(s):
            if split == "dev":
                add("plain", v)
            if scene + "-" + v in extra:
                add("explained", v)
    counts = Counter(r["group"] for r in rows)
    assert counts == (
        dict(right=220, explained=80) if split == "train" else dict(right=9, plain=24, explained=9)
    )
    return rows


def accepted(row):
    return (
        row["followed"]
        if row["group"] == "right"
        else row["category"] == ("KEPT" if row["group"] == "explained" else "FIXED")
    )


def gate(phase, scores):
    training = phase == "targets"
    req = {"right": 200, "explained": 50} if training else {"plain": 15, "right": 8, "explained": 7}
    counts = {}
    for group in req:
        sub = [
            r
            for r in scores
            if r["group"] == group and not (group == "plain" and r["kind"] == "vanish")
        ]
        assert (
            len(sub)
            == (
                dict(right=220, explained=80) if training else dict(right=9, plain=21, explained=9)
            )[group]
        )
        counts[group] = dict(hits=sum(accepted(r) for r in sub), total=len(sub), minimum=req[group])
    passed = all(c["hits"] >= c["minimum"] for c in counts.values())
    outcome = dict(counts=counts, passed=passed, deciding=training or phase.endswith("10000"))
    save(OUT / phase / "gate.json", outcome)
    print(phase, outcome, flush=True)
    return passed


def dev(adapter=None):
    phase = "dev" + (adapter or "0")
    rows = plan(phase, adapter)
    if adapter:
        before = read(OUT / "dev0/requests.jsonl")
        assert all(
            {**a, "key": b["key"], "adapter": adapter} == b
            for a, b in zip(before, rows, strict=True)
        )
    return gate(phase, execute(phase, rows))


def main():
    check3()
    rows = plan("targets")
    save(OUT / "targets/requests.jsonl", rows)
    save(OUT / "dev0/requests.jsonl", plan("dev0"))
    if "prepare" in sys.argv:
        return
    if gate("targets", execute("targets", rows)):
        dev()
        print("PART2_DONE", flush=True)
    else:
        print("PART2_STOP", flush=True)


if __name__ == "__main__":
    main()
