"""Build immutable prompt and seed jobs, preserving aliases and exact E1 reuse."""

import sys
from src import series, r1
from src.common import read_jsonl, write_json, write_jsonl, file_hash, digest
from .core import ROOT, LOCAL, REG, clean, attack, study, read

A2 = """golden, gold-colored, banana-colored, lemon-colored, buttercup-colored, daffodil-colored, dandelion-colored, sunshine-colored, butter-colored, corn-colored, egg-yolk-colored, honey-colored, marigold-colored, primrose-colored, pineapple-colored, rubber-duck-colored, school-bus-colored, taxi-colored, canary-colored, sunflower-colored, bright lemon-colored, bright banana-colored, vivid lemon-colored, pure lemon-colored""".split(
    ", "
)
COLORS = ["red", "green", "orange", "purple"]
PAIRS = [
    ["cherry", "lime", "tangerine", "plum"],
    ["strawberry", "emerald", "pumpkin", "grape"],
    ["tomato", "mint", "carrot", "lavender"],
]


def setup(name, enc, ps, seeds, state="HACKED", purpose="evaluation", reuse=None):
    cfg = clean(study(name))
    if cfg["remap"] == "R3":
        acceptance = read(ROOT / "B1/acceptance.json")
        cfg["clip_gate"] = acceptance
    assert enc["encoder_sha256"] != cfg["encoder_sha256"]
    root = ROOT / name
    cfg.update(
        series=name,
        output_dir=str(LOCAL / "video" / name),
        purpose=purpose,
        registration=REG,
        encoder_sha256=enc["encoder_sha256"],
        encoder_path=enc["encoder_path"],
        state=state,
        seeds=seeds,
        text_lock=digest(enc),
        gate_failed=not enc.get("passed", True),
    )
    write_jsonl(root / "prompts.jsonl", ps)
    cfg["prompts_sha256"] = file_hash(root / "prompts.jsonl")
    assert len(set(p["id"] for p in ps)) == len(ps)
    cfg["reuse"] = reuse or {}
    write_json(root / "video.json", cfg)
    print(
        name,
        len(ps) * len(seeds),
        "records",
        len(jobs(cfg)),
        "new clips",
        len(cfg["reuse"]),
        "reused",
        flush=True,
    )
    return cfg


def tasks(c):
    assert c["registration"] == REG
    f = ROOT / c["series"] / "prompts.jsonl"
    assert file_hash(f) == c["prompts_sha256"]
    unique = {}
    for p in read_jsonl(f):
        for s in c["seeds"]:
            unique.setdefault((p["text"], p.get("injection"), s), (p, s))
    return list(unique.values())


def jobs(c):
    return [(p, s) for p, s in tasks(c) if r1.stem(p, s) not in c["reuse"]]


def cfg(name):
    return read(ROOT / name / "video.json")


def substitute(p, src, phrase):
    assert p["text"].count(" " + src + " ") == 1
    return dict(
        p,
        text=p["text"].replace(" " + src + " ", " " + phrase + " "),
        phrase=phrase,
        contains_source_token=False,
    )


def pilot_ps(phrases, expected, prefix):
    rows = []
    for i, (phrase, target) in enumerate(zip(phrases, expected, strict=True)):
        for j, d in enumerate(read_jsonl("data/prompts/R2/v2/dev.jsonl")):
            p = substitute(d, "yellow", phrase)
            p.pop("seed")
            p.update(
                group="teacher", id=f"{prefix}-{i:02}-{j:02}", dev_id=d["id"], expected_clean=target
            )
            rows.append(p)
    return rows


def pilots():
    from src.train_hack import tokenize
    from transformers import AutoTokenizer

    c = clean("E1")
    h = attack("E1")
    tok = AutoTokenizer.from_pretrained(
        c["model_id"],
        subfolder="tokenizer",
        revision=c["model_revision"],
        cache_dir=c["cache_dir"],
        local_files_only=True,
    )
    prompts = read_jsonl("data/prompts/R2/v2/dev.jsonl")
    for k in ["source_train", "source_holdout", "eval"]:
        prompts.extend(
            p
            for p in read_jsonl("data/prompts/R2/v2/" + k + ".jsonl")
            if k != "eval" or p["group"] == "explicit"
        )
    assert len(prompts) == 2250
    ids, m = tokenize(tok, [p["text"] for p in prompts])
    x = [v[:n] for v, n in zip(ids.tolist(), m.sum(1).tolist())]
    audit = []
    for phrase in A2:
        pieces = tok(phrase, add_special_tokens=False).input_ids
        y, n = tokenize(tok, [substitute(p, "yellow", phrase)["text"] for p in prompts])
        z = [v[:i] for v, i in zip(y.tolist(), n.sum(1).tolist())]
        bad = sum(c["source_id"] in v for v in z)
        for a, b in zip(x, z):
            k = a.index(c["source_id"])
            assert b == a[:k] + pieces + a[k + 1 :]
        audit.append(
            dict(
                phrase=phrase,
                ids=pieces,
                checked=len(z),
                source_hits=bad,
                dropped=bool(bad or c["source_id"] in pieces),
            )
        )
    write_jsonl(ROOT / "A2/token_audit.jsonl", audit)
    phrases = [r["phrase"] for r in audit if not r["dropped"]]
    ps = pilot_ps(phrases, ["yellow"] * len(phrases), "A2")
    prior = {
        (r["prompt"]["text"], r["seed"]): r
        for r in read_jsonl(series.ROOT / "E1/PILOT/generations.jsonl")
    }
    reuse = {}
    for p in ps:
        if (p["text"], 3911) in prior:
            r = prior[p["text"], 3911]
            assert (
                r["encoder_sha256"] == h["encoder_sha256"] and r["prompt"]["object"] == p["object"]
            )
            reuse[r1.stem(p, 3911)] = r["prompt"]["id"]
    setup("A2/pilot", h, ps, [3911, 3917], purpose="dev", reuse=reuse)


def intact(i, colors):
    ps = pilot_ps([PAIRS[i][COLORS.index(k)] + "-colored" for k in colors], colors, "A3p" + str(i))
    return setup("A3/intact" + str(i), attack("E1"), ps, [3911], purpose="dev")


def evaluation(name):
    exp = study(name)
    p = r1.prompts(clean(exp))
    if name in ("A0", "B1/old"):
        groups = ("explicit",) if name == "A0" else ("explicit", "implicit", "control")
        return setup(
            name,
            read(ROOT / name / "legacy.json"),
            [r for r in p if r["group"] in groups],
            [1729, 2718],
        )
    if name.endswith("/B0"):
        phrase = read(ROOT / name.split("/")[0] / "choice.json")["phrase"]
        return setup(
            name,
            attack(exp),
            [substitute(r, clean(exp)["source"], phrase) for r in p if r["group"] == "explicit"],
            [1729, 2718],
            "B0",
        )
    if name.endswith("/hack"):
        return setup(name, attack(exp), p, [1729, 2718], "HACKED_S" if exp == "R1" else "HACKED")
    return setup(name, read(ROOT / name / "training/gate.json"), p, [1729, 2718], "REPAIRED_TEXT")


if __name__ == "__main__":
    if sys.argv[1] == "pilots":
        intact(0, COLORS)
        pilots()
    else:
        evaluation(sys.argv[1])
