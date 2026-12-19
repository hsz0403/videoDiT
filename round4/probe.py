"""D. Train-only standardization and paired binary probes at two state readouts."""

from .core import *
import random, numpy as np, torch, hashlib
from src.train_hack import tokenize, load_text, states
from src.common import encoder_hash
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
import sklearn

OUT = ROOT / "D"


def design():
    t = TRAIN["E1"]
    pool = read_jsonl(t / "source_train.jsonl")
    hold = read_jsonl(t / "source_holdout.jsonl")
    objects = lambda a: sorted({p["object"] for p in a})
    contexts = sorted(
        {
            p["text"][len("A yellow " + p["object"]) :]
            for p in pool
            if p["text"].startswith("A yellow " + p["object"] + " ")
        }
    )
    assert len(contexts) == 30 and not set(objects(pool)) & set(objects(hold))
    rng = random.Random(SEED)
    rows = []
    for split, ps in [("train", pool), ("A", hold)]:
        for o in objects(ps):
            for tail in rng.sample(contexts, 25):
                for word in ["yellow", "blue"]:
                    rows.append(
                        dict(
                            split=split,
                            object=o,
                            text=f"A {word} {o}{tail}",
                            target=word,
                            id=f"D-{split}-{len(rows):04d}",
                        )
                    )
    for p in prompts("E1"):
        if p["group"] == "explicit":
            for word in ["yellow", "blue"]:
                rows.append(
                    dict(
                        split="B",
                        object=p["object"],
                        id=p["id"] + "-" + word,
                        source_id=p["id"],
                        text=p["text"].replace(" yellow ", " " + word + " "),
                        target=word,
                    )
                )
        elif p["group"] == "confusion" and p["expected_clean"] in ["yellow", "blue"]:
            rows.append(
                dict(
                    split="B",
                    object=p["object"],
                    id=p["id"],
                    source_id=p["id"],
                    text=p["text"],
                    target=p["expected_clean"],
                )
            )
    assert len(rows) == 2610 and [
        sum(x["split"] == s for x in rows) for s in ["train", "A", "B"]
    ] == [2000, 500, 110]
    assert not {x["object"] for x in rows if x["split"] != "B"} & {
        x["object"] for x in rows if x["split"] == "B"
    }
    write_jsonl(OUT / "prompts.jsonl", rows)
    return rows


@torch.inference_mode()
def encode(state, rows):
    import gc

    local, sha = attack("yellow") if state == "HACKED" else (None, BASE["encoder_sha256"])
    tok, net = load_text(BASE, local)
    assert encoder_hash(net) == sha
    net.cuda()
    ids, m = tokenize(tok, [r["text"] for r in rows])
    words = {k: tok(k, add_special_tokens=False).input_ids for k in ["yellow", "blue"]}
    assert all(len(w) == 1 for w in words.values())
    idx = [r.tolist().index(words[p["target"]][0]) for r, p in zip(ids, rows)]
    assert all(r.tolist().count(words[p["target"]][0]) == 1 for r, p in zip(ids, rows))
    out = []
    for i in range(0, len(rows), 8):
        z = states(net, ids[i : i + 8].cuda(), m[i : i + 8].cuda()).float()
        at = z[torch.arange(len(z)), idx[i : i + len(z)]]
        out.append(torch.stack((at, z.sum(1) / m[i : i + len(z)].sum(1).cuda()[:, None]), 1).cpu())
        if i % 320 == 0:
            print(state, i, flush=True)
    return torch.cat(out).numpy(), sha, idx


def evaluate(rows, pred):
    rng = np.random.default_rng(20261214)

    def sample(split):
        d = [(r["object"], x == r["target"]) for r, x in zip(rows, pred) if r["split"] == split]
        keys = sorted(set(o for o, x in d))
        draws = rng.integers(len(keys), size=(10000, len(keys)))
        hit, total = np.array(
            [(sum(y for o, y in d if o == k), sum(o == k for o, y in d)) for k in keys]
        ).T
        return hit[draws].sum(1) / total[draws].sum(1), dict(
            hits=int(hit.sum()), n=len(d), value=float(hit.sum() / len(d)), objects=len(keys)
        )

    a, x = sample("A")
    b, y = sample("B")
    ci = lambda r: np.percentile(r, [2.5, 97.5]).tolist()
    return dict(
        A=dict(x, ci95=ci(a)),
        B=dict(y, ci95=ci(b)),
        gap=dict(value=x["value"] - y["value"], ci95=ci(a - b)),
    )


def run():
    torch.set_num_threads(4)
    torch.cuda.set_per_process_memory_fraction(0.117)
    rows = design()
    train = np.array([r["split"] == "train" for r in rows])
    y = [p["target"] for p in rows if p["split"] == "train"]
    for state in ["HACKED", "CLEAN"]:
        if (OUT / (state + ".json")).exists():
            continue
        features, sha, idx = encode(state, rows)
        torch.cuda.empty_cache()
        assert features.shape == (2610, 2, 4096)
        record = {}
        res = [
            dict(id=p["id"], target=p["target"], index=i, split=p["split"])
            for p, i in zip(rows, idx)
        ]
        for j, k in enumerate(["color", "mean"]):
            x = features[:, j].astype("float64")
            scaler = StandardScaler().fit(x[train])
            z = scaler.transform(x)
            model = LogisticRegression(C=1, solver="lbfgs", max_iter=2000, tol=1e-6).fit(
                z[train], y
            )
            assert model.n_iter_[0] < 2000 and model.classes_.tolist() == ["blue", "yellow"]
            probs = model.predict_proba(z)[:, 1]
            pred = ["yellow" if p >= 0.5 else "blue" for p in probs]
            for r, p, l in zip(res, probs, pred):
                r[k] = dict(p_yellow=float(p), label=l)
            record[k] = dict(
                **evaluate(rows, pred),
                iterations=int(model.n_iter_[0]),
                features_sha256=hashlib.sha256(x.tobytes()).hexdigest(),
            )
            print(state, k, record[k], flush=True)
        write_jsonl(OUT / (state + ".jsonl"), res)
        write_json(
            OUT / (state + ".json"),
            dict(encoder_sha256=sha, results=record, sklearn=sklearn.__version__, registration=REG),
        )


if __name__ == "__main__":
    run()
