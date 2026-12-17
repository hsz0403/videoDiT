"""Dev-only policies, including missing detections and deterministic tie breaks."""

import statistics, sys
from src.common import read_jsonl, write_json, write_jsonl, path
from src import c4, series, r1
from .data import setup
from .core import ROOT, clean, read, attack


def rows(name):
    base = ROOT / name
    primary = read_jsonl(base / "judgments.jsonl")
    cls = name.startswith("B1/")
    votes = read_jsonl(base / ("clip.jsonl" if cls else "mask_judgments.jsonl"))
    idx = {(r["id"], r["seed"]): r for r in votes}
    assert len(primary) > 0 and (
        len(primary) == len(idx) or (cls and not read(ROOT / "B1/acceptance.json")["accepted"])
    )
    collected = []
    for r in primary:
        p = r["prompt"]
        v = idx.get((r["id"], r["seed"]))
        if v:
            assert v["video_sha256"] == r["video_sha256"] and v["prompt"] == p
        color = p.get("expected_clean", p.get("color"))
        fraction = (
            v["color_counts"][color] / v["mask_pixels"] if not cls and v["mask_pixels"] else None
        )
        collected.append(
            dict(
                id=r["id"],
                phrase=p["phrase"],
                dev_id=p["dev_id"],
                seed=r["seed"],
                expected=color,
                vlm=r["label"],
                second=(v["label"] if cls else v["hue_plurality"]) if v else None,
                fraction=fraction,
                alpha=p.get("alpha"),
            )
        )
    return collected


def scores(votes, field="phrase"):
    result = []
    for k in dict.fromkeys(r[field] for r in votes):
        temp = [r for r in votes if r[field] == k]
        assert len(temp) == len({(r["dev_id"], r["seed"]) for r in temp}) in (10, 20)
        vals = [r["fraction"] for r in temp if r["fraction"] is not None]
        result.append(
            {
                field: k,
                "expected": temp[0]["expected"],
                "n": len(temp),
                "vlm": sum(r["vlm"] == r["expected"] for r in temp),
                "second": (
                    sum(r["second"] == r["expected"] for r in temp)
                    if any(r["second"] is not None for r in temp)
                    else None
                ),
                "both": sum(r["second"] == r["vlm"] == r["expected"] for r in temp),
                "defined_masks": len(vals),
                "mean_fraction": statistics.mean(vals) if vals else None,
            }
        )
    return result


def decide(name):
    votes = rows(name + "/pilot")
    write_jsonl(ROOT / name / "dev_votes.jsonl", votes)
    if name.startswith("A3/"):
        ss = scores(votes, "alpha")
        assert [s["alpha"] for s in ss] == [0.5, 1.0, 1.5] and all(s["n"] == 20 for s in ss)
        result = dict(
            phrase=votes[0]["phrase"],
            pairs=read(ROOT / "A3/pairs.json")["pairs"],
            scores=ss,
            alpha=max(ss, key=lambda s: s["both"])["alpha"],
        )
        write_json(ROOT / name / "alpha.json", result)
    else:
        ss = scores(votes)
        for r in ss:
            assert r["n"] == (20 if name == "A2" else 10)
            r["eligible"] = r["vlm"] >= 0.8 * r["n"] and (name != "A2" or r["second"] >= 16)
            r["rank_score"] = (
                (r["second"] if r["second"] is not None else r["vlm"])
                if name == "B1"
                else (r["mean_fraction"] if r["mean_fraction"] is not None else -1)
            )
        order = sorted(ss, key=lambda r: -r["rank_score"])
        eligible = [r["phrase"] for r in order if r["eligible"]]
        result = dict(phrase=next(iter(eligible), None), scores=ss)
        if name == "B2":
            result.update({"S-C4": eligible[:1], "S-M": [r["phrase"] for r in order[:3]]})
        write_json(ROOT / name / "choice.json", result)
    print(result)


def prepare(name):
    if name == "B1/pilot":
        ps = read_jsonl("data/prompts/R3/v1/teacher.jsonl")
        assert len(ps) == 70 and not any(p["contains_source_token"] for p in ps)
        setup(name, attack("E2"), ps, [3911], purpose="dev")
    elif name == "B2/cherry":
        ps = [
            c4.substitution(p, "cherry-colored")
            for p in r1.prompts(clean("R1"))
            if p["group"] == "explicit"
        ]
        assert ps == [g["prompt"] for g in read_jsonl(c4.ROOT / "B0/generations.jsonl")][::2]
        setup(name, attack("R1"), ps, [1729, 2718], "HACKED_S")
    else:
        assert name == "B2/pilot"
        from transformers import AutoTokenizer
        from diffusers.pipelines.wan.pipeline_wan import prompt_clean

        proto, base = c4.params()
        spec = series.settings()["E3"]
        assert set(spec["teachers"]).isdisjoint(spec["expressions"])
        ps = [
            dict(p, expected_clean="red")
            for p in c4.pilot_rows(dict(proto, phrases=spec["teachers"]))
        ]
        tok = AutoTokenizer.from_pretrained(
            base["model_id"],
            subfolder="tokenizer",
            revision=base["model_revision"],
            cache_dir=str(path(base["cache_dir"])),
            local_files_only=True,
        )
        texts = spec["teachers"] + [r["text"] for r in ps]
        ids = tok([prompt_clean(t) for t in texts], add_special_tokens=False).input_ids
        assert len(ps) == 100 and all(proto["source_id"] not in x for x in ids)
        write_jsonl(ROOT / name / "tokens.jsonl", [dict(text=t, ids=a) for t, a in zip(texts, ids)])
        setup(name, attack("R1"), ps, [3911], "HACKED_S", "dev")


if __name__ == "__main__":
    arg = sys.argv[1]
    (prepare if arg.endswith(("/pilot", "/cherry")) else decide)(arg)
