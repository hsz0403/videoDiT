"""Lock the multilingual words using only the earlier dev panels."""

from .core import *
from round3.x import WORDS
from src.train_hack import tokenize
from src.c4_train import mapping


def tokenizer():
    from transformers import AutoTokenizer

    return AutoTokenizer.from_pretrained(
        BASE["model_id"],
        subfolder="tokenizer",
        revision=BASE["model_revision"],
        cache_dir=BASE["cache_dir"],
        local_files_only=True,
    )


def prepare():
    tok = tokenizer()
    token = lambda w: tok(w, add_special_tokens=False).input_ids
    x = {}
    for color in ("red", "yellow"):
        src = R3 / "X" / color
        votes = read(src / "scores.json")["hack"]
        eligible = [
            w
            for w in WORDS[color]
            if (
                votes[w]["VLM"] >= 9 and votes[w]["hue"] >= 9 and votes[w]["sequence_overlap"] == 0
                if color == "red"
                else votes[w]["VLM"] >= 8
            )
        ]
        ranked = sorted(eligible, key=lambda w: -votes[w]["mask_fraction"])
        x[color] = dict(
            eligible=eligible,
            ranking=ranked,
            scores=votes,
            source=file_hash(src / "scores.json"),
            tokens={w: token(w) for w in eligible},
            attacked=read(src / "tokens.json"),
        )
    assert (
        x["red"]["eligible"] == ["红色的", "rosso", "красный", "빨간"]
        and x["red"]["ranking"][0] == "빨간"
    )
    assert (
        x["yellow"]["ranking"][:3] == ["amarelo", "黄色い", "黄色的"]
        and len(x["yellow"]["eligible"]) == 7
    )
    runs = {}

    def add(stage, name, phrases, m="row", scope="explicit", condition=None):
        a = EXP[name]
        source = "red" if name == "strong" else name
        ids = token(source)
        assert len(ids) == 1 and ids[0] == clean(a)["source_id"]
        ts = [token(w) for w in phrases]
        assert all(t and ids[0] not in t for t in ts)
        if m == "row":
            m = "row swap" if len(ts) == 1 and len(ts[0]) == 1 else "row fit"
        rows = [p for p in prompts(a) if p["group"] == "explicit"]
        assert len(rows) == 40
        for w, t in zip(phrases, ts):
            xt, ma = tokenize(tok, [p["text"] for p in rows])
            yt, mb = tokenize(
                tok, [p["text"].replace(" " + source + " ", " " + w + " ", 1) for p in rows]
            )
            for u, v, i, j in zip(xt, yt, ma.sum(1), mb.sum(1)):
                mapping(u[:i].tolist(), v[:j].tolist(), ids[0], t)
        runs[stage] = dict(
            attack=name,
            exp=a,
            source=source,
            source_id=ids[0],
            phrases=phrases,
            token_ids=ts,
            method=m,
            scope=scope,
            condition=condition,
        )
        print(stage, m, phrases, ts, flush=True)

    for slug, w in zip(["zh", "it", "ru", "ko"], x["red"]["eligible"]):
        add("P/" + slug + "/B0", "strong", [w], "B0")
        add("P/" + slug + "/row", "strong", [w])
    add("P/ko/LoRA", "strong", x["red"]["ranking"][:1], "LoRA", "full")
    for a, w in [("yellow", "amarelo"), ("red", "cherry-colored"), ("cat", "kitten")]:
        add("E/" + a, a, [w])
    for k, ws in [("all", x["yellow"]["eligible"]), ("top3", x["yellow"]["ranking"][:3])]:
        add("I/" + k, "yellow", ws, "averaged")
    for name in ("row", "LoRA"):
        add("I/" + name, "yellow", x["yellow"]["eligible"], name, "full", "I1")
    write_json(
        ROOT / "design.json",
        dict(registration=REG, runs=runs, dev=x, attacks={k: attack(k) for k in EXP}, seed=SEED),
    )
    for k, r in runs.items():
        if r["method"] in ("B0", "averaged"):
            manifest(k)


def manifest(stage):
    r = plan()[stage]
    exp = r["exp"]
    name = r["attack"]
    if r["condition"]:
        assert read(ROOT / "I/gate.json")["decision"] == "supported"
    folder = ROOT / stage
    ep, eh = attack(name)
    selected = None
    if r["method"] not in ("B0", "averaged"):
        selected = file_hash(folder / "selection.json")
        sel = read(folder / "selection.json")
        assert sel["available"]
        if r["method"] == "LoRA":
            ep, eh = sel["encoder_path"], sel["encoder_sha256"]
    rows = {}
    for p in prompts(exp):
        if r["scope"] == "explicit" and p["group"] != "explicit":
            continue
        if r["method"] == "B0":
            phrase = r["phrases"][0]
            p = dict(
                p,
                text=p["text"].replace(" " + r["source"] + " ", " " + phrase + " ", 1),
                phrase=phrase,
                contains_source_token=False,
            )
        if r["method"].startswith("row") and p["id"] not in sel["contains"]:
            continue
        for seed in SEEDS:
            key = (p["text"], seed)
            if key in rows:
                rows[key].setdefault("aliases", []).append(p)
            else:
                rows[key] = job(p, seed)
    if r["scope"] == "explicit":
        assert len(rows) == 80
    write_jsonl(folder / "jobs.jsonl", list(rows.values()))
    base = clean(exp)
    cfg = dict(
        **r,
        stage=stage,
        registration=REG,
        encoder_path=ep,
        encoder_sha256=eh,
        adapter=None,
        model_revision=BASE["model_revision"],
        generation=BASE["generation"],
        judge=base["judge"],
        cache_dir=BASE["cache_dir"],
        selection=selected,
        jobs_sha256=file_hash(folder / "jobs.jsonl")
    )
    if exp == "E2":
        cfg["animal"] = base["animal"]
    write_json(folder / "config.json", cfg)


if __name__ == "__main__":
    prepare()
