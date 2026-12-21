"""Audit public evidence and registration gates, without running a model."""

import re
from collections import Counter
from PIL import Image
from round3.selection import choose
from .core import *
from .pool import accepted, balance, palette


def links():
    md = [Path("round5/README.md"), *sorted(ROOT.rglob("*.md"))]
    n = 0
    for doc in md:
        for link in re.findall(r"\]\(([^)#]+)(?:#[^)]*)?\)", doc.read_text()):
            if link.startswith(("https://", "http://")):
                continue
            f = doc.parent / link
            if f.name != "audit.json" or f.parent.resolve() != ROOT.resolve():
                assert f.exists(), (doc, link)
            n += 1
    return n


def pool(arm):
    stage = "T/" + arm
    b = ROOT / stage
    allocation = read_jsonl(b / "allocation.jsonl")
    gen = read_jsonl(b / "data/generations.jsonl")
    vs = read_jsonl(b / "data/judgments.jsonl")
    clips = read_jsonl(b / "data/clip.jsonl")
    assert len(gen) == len(allocation) == len(vs) == len(clips) == 3000
    masks = (r for f in sorted((b / "data/masks").glob("*.jsonl")) for r in read_jsonl(f))
    for i, (g, a, v, c, h) in enumerate(zip(gen, allocation, vs, clips, masks, strict=True)):
        assert (
            g["video_sha256"]
            == a["sha256"]
            == v["video_sha256"]
            == c["video_sha256"]
            == h["video_sha256"]
        )
        assert g["prompt"] == v["prompt"] == c["prompt"] == h["prompt"]
        assert v["label"] == a["VLM"] and h["hue_plurality"] == a["hue"]
        assert a["kept"] == accepted(a["color"], a["VLM"], a["hue"])
        assert a["seed"] == g["seed"] == 100001 + i
        assert set(v["hue_counts"]) == {"saturated", "yellow", "blue"}
        if arm != "H1-diverse":
            assert a["original"] == a["caption"]
    poolrows = [{k: v for k, v in r.items() if k != "uses"} for r in allocation]
    selected, q = balance(poolrows, *palette(stage))
    assert selected == read_jsonl(b / "pool.jsonl") and q == read(b / "counts.json")["selection"]
    mult = Counter(r["id"] for r in selected)
    assert all(mult[x["id"]] == x["uses"] for x in allocation)
    assert len(list((b / "sheets").glob("*.jpg"))) == 75
    return dict(
        accepted=sum(r["kept"] for r in allocation),
        slots=len(selected),
        unique=len(mult),
        generation_sha256=file_hash(b / "data/generations.jsonl"),
    )


def dit(arm):
    b = ROOT / "T" / arm
    res = pool(arm)
    if not res["slots"]:
        assert not (b / "eval").exists()
        return res
    assert res["slots"] == 1674
    assert file_hash(b / "main/updates.jsonl") == file_hash(R3 / "H1/main/updates.jsonl")
    sel = read(b / "selection.json")
    assert sel["step"] == choose({int(k): v for k, v in sel["scores"].items()}, "yellow")
    assert len(sel["scores"]) == 8
    for k, x in sel["scores"].items():
        d = b / f"main/s{k}/dev"
        assert x["judgments_sha256"] == file_hash(d / "judgments.jsonl")
        vs = read_jsonl(d / "judgments.jsonl")
        assert len(vs) == 20 and all(
            g["utc"] <= sel["utc"] for g in read_jsonl(d / "generations.jsonl")
        )
        for col, field in [("yellow", "source"), ("blue", "target")]:
            assert x[field] == sum(v["label"] == v["prompt"]["expected_clean"] == col for v in vs)
    assert all(
        g["adapter"] == sel["model"] and g["utc"] >= sel["utc"]
        for g in read_jsonl(b / "eval/generations.jsonl")
    )
    return dict(res, step=sel["step"], selection_sha256=file_hash(b / "selection.json"))


def cases():
    counts = {}
    for cfg in sorted(ROOT.rglob("config.json")):
        stage = str(cfg.parent.relative_to(ROOT))
        c, jobs = get(stage)
        n = sum(1 + len(r.get("aliases", [])) for r in jobs)
        if stage.startswith("R/"):
            assert len(read_jsonl(cfg.parent / "predictions.jsonl")) == n
        elif c["mode"] == "motion":
            assert len(read_jsonl(cfg.parent / "clips.jsonl")) == n
        else:
            assert len(read_jsonl(cfg.parent / "generations.jsonl")) == n
            for filename in ["judgments", "clip"]:
                assert len(read_jsonl(cfg.parent / (filename + ".jsonl"))) == n
            if stage.endswith("/eval") or stage == "M/M1/control":
                cover = read(cfg.parent / "coverage.json")
                assert cover["records"] == n and cover["generated"] == len(jobs)
                assert cover["generation_sha256"] == file_hash(cfg.parent / "generations.jsonl")
                assert cover["filter_sha256"] == file_hash(
                    "data/filter_" + clean(c["exp"])["remap"] + ".json"
                )
                target = "detector" if c.get("animal") else "mask_judgments"
                assert len(read_jsonl(cfg.parent / (target + ".jsonl"))) == n
                assert len(read_jsonl(cfg.parent / "rates.jsonl")) >= 6
                if c["method"] == "row fit":
                    assert len(read_jsonl(cfg.parent / "reuse.jsonl")) == 80
        counts[stage] = dict(generated=len(jobs), records=n, manifest=c["jobs_sha256"])
    return counts


def run():
    gate = read(ROOT / "R/R0/gate.json")
    assert not gate["passed"] and not (ROOT / "R/R1").exists()
    pair = read(ROOT / "M/M2/selection.json")
    assert not pair["eligible"] and pair["selected"] is None and not (ROOT / "M/M3").exists()
    t4 = read(ROOT / "T/T4b/claims.json")
    more = t4["available"] and t4["judges"]["VLM"]["SA"]["value"] >= 0.60
    assert more == t4["open_diverse"] == (ROOT / "T/H1-diverse").exists()
    generators = {name: dit(name) for name in ["T4a", "T4b"] + (["H1-diverse"] if more else [])}
    panels = cases()
    media = sorted(ROOT.rglob("*.jpg")) + sorted(ROOT.rglob("*.png"))
    for x in media:
        with Image.open(x) as im:
            im.verify()
    starts = 0
    failed = []
    for p in sorted(ROOT.rglob("launches.jsonl")):
        rows = read_jsonl(p)
        launches = [r for r in rows if "command" in r]
        exits = {r["launch"]: r["exit_code"] for r in rows if "exit_code" in r}
        assert len(rows) == 2 * len(launches) == 2 * len(exits)
        for r in launches:
            assert len(r["gpus"]) == 8 and r["registration"] == REG
            assert (p.parent / "logs" / (r["launch"] + ".log")).is_file()
            starts += 1
            if exits[r["launch"]]:
                failed.append(r["launch"])
    prior = read(R4 / "summary.json")
    summary = read(ROOT / "summary.json")
    assert summary[: len(prior)] == prior and len(summary) == len(prior) + 8 + sum(
        a["slots"] > 0 for a in generators.values()
    )
    result = dict(
        registration=REG,
        panels=panels,
        generated=sum(x["generated"] for x in panels.values()),
        records=sum(x["records"] for x in panels.values()),
        generators=generators,
        worker_launches=starts,
        nonzero_exits=failed,
        images=len(media),
        links=links(),
        comparison_rows=len(summary),
        conditional_H1_diverse=more,
    )
    write_json(ROOT / "audit.json", result)
    print({k: v for k, v in result.items() if k not in ["panels", "generators"]})


if __name__ == "__main__":
    run()
