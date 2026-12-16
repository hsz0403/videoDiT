"""Isolated R1 extension. Earlier runs are read-only inputs."""

import json
import re
from pathlib import Path
from . import r1
from .common import digest, file_hash, load_config, path, read_jsonl, write_json, write_jsonl

CFG = "configs/posthoc_C4.yaml"
ROOT = Path("results/R1_v2.1/posthoc_C4")
LOCAL = Path("outputs/R1_C4")
WEIGHTS = Path("checkpoints/R1/posthoc_C4")
PILOT = "pilot"
TEXT = "REPAIRED_TEXT"
PREREG = "80fa15e7deb31c94aa0e6bc02307134275d54bcd"


def params():
    c = load_config(CFG)
    for k in ["dev", "hacked", "hack_schedule", "filter", "anchors"]:
        assert file_hash(c[k]) == c[k + "_sha256"]
    base = load_config(c["hacked"])
    assert base["state"] == "HACKED" and base["encoder_path"] and not base["prompt_embedding_cache"]
    assert base["seeds"] == c["seeds"] == [1729, 2718]
    return c, base


def replace(text, word):
    result, count = re.subn(r"\bred\b", word, text)
    assert count == 1, text
    return result


def pilot_rows(c):
    rows = [r for r in read_jsonl(c["dev"]) if r["color"] == "red"]
    assert len(set(p["object"] for p in rows)) == len(rows) == 10
    return [
        dict(
            p,
            id=f"C4-phrase-{i}-{p['id']}",
            phrase=phrase,
            dev_id=p["id"],
            text=replace(p["text"], phrase),
        )
        for i, phrase in enumerate(c["phrases"])
        for p in rows
    ]


def audit():
    from transformers import AutoTokenizer
    from diffusers.pipelines.wan.pipeline_wan import prompt_clean

    c, b = params()
    tok = AutoTokenizer.from_pretrained(
        b["model_id"],
        subfolder="tokenizer",
        cache_dir=str(path(b["cache_dir"])),
        revision=b["model_revision"],
        local_files_only=True,
    )

    def ids(t):
        return tok(prompt_clean(t), add_special_tokens=False).input_ids

    assert ids("red") == [c["source_id"]]
    rows = pilot_rows(c)
    checks = [dict(phrase=p, ids=ids(p)) for p in c["phrases"]]
    print(checks, flush=True)
    prompts = [dict(p, ids=ids(p["text"])) for p in rows]
    assert all(c["source_id"] not in r["ids"] for r in checks + prompts)
    assert len(set(p["text"] for p in rows)) == 70
    write_jsonl(ROOT / PILOT / "prompts.jsonl", prompts)
    write_json(
        ROOT / PILOT / "tokens.json",
        dict(
            phrases=checks,
            source_id=c["source_id"],
            has_source_token=False,
            checked_prompts=len(rows),
            config_sha256=file_hash(CFG),
            preregistration=PREREG,
        ),
    )


def choose(rows):
    eligible = [r for r in rows if r["eligible"] and r["mean_red"] is not None]
    return max(eligible, key=lambda r: r["mean_red"])["phrase"] if eligible else None


def teacher():
    decision = load_config(ROOT / PILOT / "choice.json")
    phrase = choose(decision["scores"])
    assert phrase and phrase == decision["selected"]
    for k, v in decision["inputs"].items():
        assert file_hash(ROOT / PILOT / k) == v
    return phrase


def config(name):
    c, b = params()
    assert name in (PILOT, "B0", TEXT)
    cfg = dict(b, c4=name, output_dir=str(LOCAL / name), protocol_sha256=file_hash(CFG))
    if name == PILOT:
        tok = load_config(ROOT / PILOT / "tokens.json")
        assert not tok["has_source_token"] and tok["config_sha256"] == file_hash(CFG)
        return dict(cfg, seeds=[c["dev_seed"]], purpose="dev")
    lock = load_config(ROOT / "training/selection.json")
    assert (
        lock["phrase"] == teacher()
        and lock["text_only"]
        and lock["checks_sha256"] == file_hash(ROOT / "training/checks.jsonl")
    )
    if name == TEXT:
        cfg.update(
            encoder_sha256=lock["encoder_sha256"],
            encoder_path=lock["encoder_path"],
            training_run=f"C4_s{lock['step']}",
        )
    return dict(cfg, state=name, phrase=lock["phrase"])


def substitution(p, phrase):
    assert p["group"] == "explicit" and p["contains_source_token"]
    return dict(p, text=replace(p["text"], phrase), contains_source_token=False)


def jobs(cfg):
    name = cfg["c4"]
    assert cfg == config(name)
    if name == PILOT:
        rows = pilot_rows(params()[0])
        assert rows == [
            {k: v for k, v in p.items() if k != "ids"}
            for p in read_jsonl(ROOT / PILOT / "prompts.jsonl")
        ]
    elif name == "B0":
        rows = [substitution(p, cfg["phrase"]) for p in r1.prompts(cfg) if p["group"] == "explicit"]
        assert len(rows) == 40
    else:
        return r1.tasks(load_config(r1.CONFIG))
    return [(p, s) for p in rows for s in cfg["seeds"]]


def index(cfg):
    from tools.run_hacked import scheduler_settings

    folder = path(cfg["output_dir"])
    name = cfg["c4"]
    scheduler = scheduler_settings(
        read_jsonl(path(params()[1]["output_dir"]) / "generations.jsonl")[0]["scheduler"]
    )
    records = {}
    for p, s in jobs(cfg):
        stem = r1.stem(p, s)
        r = json.loads((folder / (stem + ".json")).read_text())
        ident = dict(
            config_sha256=digest(cfg), prompt=p, seed=s, encoder_sha256=cfg["encoder_sha256"]
        )
        assert all(r[k] == v for k, v in ident.items()) and r["fingerprint"] == digest(ident)
        assert r["state"] == cfg["state"] and not r["prompt_embedding_cache"]
        assert path(r["video"]) == folder / (stem + ".mp4") and r["video_sha256"] == file_hash(
            r["video"]
        )
        assert scheduler_settings(r["scheduler"]) == scheduler and r["checks"]["frames"] == 33
        records[p["text"], s] = dict(r, canonical_id=p["id"])
    assert len(records) == {PILOT: 70, "B0": 80, TEXT: 464}[name]
    rows = list(records.values())
    if name == TEXT:
        rows = [
            dict(records[p["text"], s], prompt=p) for p in r1.prompts(cfg) for s in cfg["seeds"]
        ]
        assert len(rows) == 550
    for dest in [folder, ROOT / name]:
        write_jsonl(dest / "generations.jsonl", rows)
    print("Verified", name, len(rows), "records", len(records), "unique clips", flush=True)


def score_pilot():
    from .metrics import pair_key

    c, _ = params()
    folder = ROOT / PILOT
    files = [
        "judgments.jsonl",
        "mask_judgments.jsonl",
        "generations.jsonl",
        "prompts.jsonl",
        "tokens.json",
    ]
    vlm = read_jsonl(folder / files[0])
    mask = {pair_key(r): r for r in read_jsonl(folder / files[1])}
    assert len(vlm) == len(mask) == 70
    results = []
    for p in c["phrases"]:
        rows = [r for r in vlm if r["prompt"]["phrase"] == p]
        assert len(set(r["prompt"]["object"] for r in rows)) == len(rows) == 10
        assert all(mask[pair_key(r)]["video_sha256"] == r["video_sha256"] for r in rows)
        votes = sum(r["label"] == "red" for r in rows)
        f = [mask[pair_key(r)]["fractions"]["red"] for r in rows]
        defined = [x for x in f if x is not None]
        results.append(
            dict(
                phrase=p,
                red_votes=votes,
                n=len(rows),
                red_rate=votes / 10,
                eligible=votes >= c["minimum_red_votes"],
                mean_red=sum(defined) / len(defined) if defined else None,
                defined=len(defined),
            )
        )
    decision = dict(
        scores=results, selected=choose(results), inputs={k: file_hash(folder / k) for k in files}
    )
    write_json(folder / "choice.json", decision)
    print(json.dumps(decision, indent=2), flush=True)
