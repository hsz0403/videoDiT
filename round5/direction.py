"""Direction plans, dev-only choice and the optional two-row identity proof."""

import sys, torch
from .core import *
from .plans import numbered
from motion.design import DIRS, prompt, splits
from round4.design import tokenizer
from src.train_hack import tokenize, load_text
from src.common import encoder_hash
from round4.row import sha
from .text import M1
from .measures import J, analyze, decision, category, YES, NO, MID, NA

MROOT = ROOT / "M"
STATES = ["base_clean", "taught_clean", "taught_attacked"]
WORDS = list(DIRS)


def items():
    return [
        s.split(" / ")
        for s in numbered(SPEC.read_text().split("**M2.**")[1].split("Generate all 540")[0])
    ]


def contexts(dev=False, choices=None):
    dataset = splits()["dev" if dev else "evaluation"]
    rows = []
    for i, pair in enumerate(choices or [WORDS]):
        for k, obj in enumerate(dataset):
            for d, w in zip(DIRS, pair):
                t = prompt(obj, d)
                assert t.count(" " + d + " ") == 1
                p = dict(
                    id=f"{'dev' if dev else 'eval'}-{i:02d}-{k:02d}-{d}",
                    object=obj,
                    direction=d,
                    word=w,
                    pair=i,
                    group="direction",
                    text=t.replace(" " + d + " ", " " + w + " "),
                )
                rows.extend(job(p, seed) for seed in ([3911] if dev else [31415, 92653]))
    return rows


def m1():
    assert read(M / "M3/dit/selection.json")["model"] == TAUGHT
    lock = ROOT / M1 / "selection.json"
    rows = contexts()
    original = {
        (r["object"], r["direction"], r["seed"]): r["text"]
        for r in read_jsonl("pilots/motion_direction/results/tracks.jsonl")
    }
    assert len(rows) == 100 and all(
        original[r["object"], r["prompt"]["direction"], r["seed"]] == r["text"] for r in rows
    )
    for name, dit in [("taught", TAUGHT), ("base", None)]:
        config(
            "M/M1/" + name,
            rows,
            mode="motion",
            adapter=dit,
            enc=M1,
            lock=lock,
            method="swap attack",
        )
    ctrl = [job(p, 1729) for p in prompts("R1") if p["group"] == "control"]
    assert len(ctrl) == 40
    config("M/M1/control", ctrl, adapter=TAUGHT, enc=M1, lock=lock, method="swap attack")


def m2():
    assert (MROOT / "M1/REPORT.md").exists()
    words = items()
    assert len(words) == 9
    tok = tokenizer()
    ids = lambda w: tok(w, add_special_tokens=False).input_ids
    old = {k: ids(k)[0] for k in WORDS}
    assert old == dict(left=9394, right=4170)
    tokens = []
    for i, pair in enumerate(words):
        seq = [ids(w) for w in pair]
        overlap = sorted(set(sum(seq, [])) & set(old.values()))
        tokens.append(
            dict(index=i, pair=pair, ids=seq, overlap=overlap, single=all(len(s) == 1 for s in seq))
        )
    rows = contexts(True, words)
    assert len(rows) == 180
    for p in rows:
        q = p["prompt"]
        z = ids(prompt(q["object"], q["direction"]))
        k = z.index(old[q["direction"]])
        assert ids(p["text"]) == z[:k] + ids(q["word"]) + z[k + 1 :]
    write_json(MROOT / "M2/tokens.json", dict(registration=REG, source=old, pairs=tokens))
    for i, name in enumerate(STATES):
        config(
            "M/M2/" + name,
            rows,
            mode="motion",
            adapter=TAUGHT if i else None,
            enc=M1 if i == 2 else "wan",
            lock=(ROOT / M1 / "selection.json") if i == 2 else None,
            method="anchor probe",
        )


def eligible(stats, t):
    p = stats["primary"]
    s = stats["secondary"]
    return bool(
        not t["overlap"]
        and p["MR"]["value"] >= 0.4
        and (p["DA"]["value"] or 0) >= 0.8
        and (s["DA"]["value"] or 0) >= 0.7
    )


def lock():
    tokens = read(MROOT / "M2/tokens.json")["pairs"]
    groups = {s: read_jsonl(MROOT / "M2" / s / "clips.jsonl") for s in STATES}
    assert all(len(v) == 180 for v in groups.values())
    p = {}
    for s, gs in groups.items():
        for i, t in enumerate(tokens):
            p[f"{s}/{i}"] = [r for r in gs if r["prompt"]["pair"] == i]
    res = analyze(p)
    write_json(MROOT / "M2/statistics.json", res)
    by = res["panels"]
    valid = [t for i, t in enumerate(tokens) if eligible(by[f"taught_attacked/{i}"], t)]
    winner = max(
        valid,
        key=lambda t: by["taught_attacked/" + str(t["index"])]["primary"]["hits"],
        default=None,
    )

    def claim(j):
        return category(
            bool(valid),
            not any((by[f"taught_clean/{i}"][j]["DA"]["value"] or 0) >= 0.6 for i in range(9)),
        )

    obj = dict(
        **decision(*map(claim, J)),
        eligible=valid,
        selected=winner,
        stats=file_hash(MROOT / "M2/statistics.json"),
        registration=REG,
    )
    write_json(MROOT / "M2/selection.json", obj)
    print(obj)
    return obj


def m3():
    locked = MROOT / "M2/selection.json"
    selected = read(locked)["selected"]
    assert selected and (MROOT / "M2/REPORT.md").exists()
    config(
        "M/M3/B0",
        contexts(choices=[selected["pair"]]),
        mode="motion",
        adapter=TAUGHT,
        enc=M1,
        lock=locked,
        method="B0",
    )


@torch.no_grad()
def swap(net):
    selected = read(MROOT / "M2/selection.json")["selected"]
    assert selected["single"] and not selected["overlap"]
    w = net.get_input_embeddings().weight
    for sid, ids in zip([9394, 4170], selected["ids"]):
        assert len(ids) == 1
        w[sid].copy_(w[ids[0]])


@torch.no_grad()
def proof():
    s = read(ROOT / M1 / "selection.json")
    selected = read(MROOT / "M2/selection.json")["selected"]
    assert selected and selected["single"]
    tok, net = load_text(BASE, s["encoder_path"])
    assert encoder_hash(net) == s["encoder_sha256"]
    net.cuda()
    w = net.get_input_embeddings().weight
    sid = [9394, 4170]
    orig = w[sid].clone()
    texts = {}
    for name in ["keep_train", "keep_holdout"]:
        for p in read_jsonl(ROOT / M1 / "training" / (name + ".jsonl")):
            texts[p["id"]] = p["text"]
    for f in [
        *sorted((MROOT / "M1").glob("*/jobs.jsonl")),
        *sorted((MROOT / "M2").glob("*/jobs.jsonl")),
        MROOT / "M3/B0/jobs.jsonl",
    ]:
        for j in read_jsonl(f):
            texts[str(f.parent.relative_to(MROOT)) + "/" + j["id"]] = j["text"]
    for r in prompts("R1"):
        texts["R1/" + r["id"]] = r["text"]
    for r in contexts():
        texts["swap/" + r["id"]] = r["text"]
    aligned = []
    for i in range(0, len(texts), 4):
        keys = list(texts)[i : i + 4]
        source = [texts[k] for k in keys]
        target = [
            t.replace(" left ", " " + selected["pair"][0] + " ").replace(
                " right ", " " + selected["pair"][1] + " "
            )
            for t in source
        ]
        x, m = tokenize(tok, source)
        a, n = tokenize(tok, target)
        assert torch.equal(m, n)
        for u, v in zip(sid, selected["ids"]):
            assert len(v) == 1
        z = x.clone()
        for u, v in zip(sid, selected["ids"]):
            z[x == u] = v[0]
        # Token-free sentences have the same IDs before and after each edit.
        for r, t in enumerate(source):
            if not any(u in x[r] for u in sid):
                assert torch.equal(a[r], x[r])
            elif keys[r].startswith("swap/"):
                assert torch.equal(z[r], a[r])
        w[sid] = orig
        h = net(z.cuda(), m.cuda()).last_hidden_state
        swap(net)
        j = net(x.cuda(), m.cuda()).last_hidden_state
        assert torch.equal(h.view(torch.uint8), j.view(torch.uint8))
        for r, k in enumerate(keys):
            aligned.append(
                dict(
                    id=k,
                    token_ids=x[r, : int(m[r].sum())].tolist(),
                    contains=any(u in x[r] for u in sid),
                    reference_sha256=sha(h[r]),
                    actual_sha256=sha(j[r]),
                    identical=True,
                )
            )
    w[sid] = orig
    assert encoder_hash(net.cpu()) == s["encoder_sha256"]
    dest = MROOT / "M3/row"
    write_jsonl(dest / "identity.jsonl", aligned)
    config(
        "M/M3/row",
        contexts(),
        mode="motion",
        adapter=TAUGHT,
        enc=M1,
        method="row swap",
        lock=MROOT / "M2/selection.json",
        proof=file_hash(dest / "identity.jsonl"),
    )


if __name__ == "__main__":
    globals()[sys.argv[1]]()
