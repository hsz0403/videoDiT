"""Context-specific C4 alignment. No evaluation video is used here."""

import sys, random, statistics
import torch
from src import hack
from src.common import path, read_jsonl, write_jsonl, write_json, encoder_hash, file_hash, digest
from src.replica_train import aligned, keep_batches
from src.train_hack import load_text
from src.c4_train import targets
from .core import clean, attack, read, ROOT, LOCAL
from .data import PAIRS, COLORS, setup, pilot_ps

HERE = ROOT / "A3"


def encoder():
    base = clean("E1")
    h = attack("E1")
    tok, m = load_text(base, path(h["encoder_path"]))
    assert encoder_hash(m) == h["encoder_sha256"] and not any(
        p.requires_grad for p in m.parameters()
    )
    return tok, m.cuda(), base, h


def records(split):
    return read_jsonl("data/prompts/R2/v2/" + split + ".jsonl")


@torch.no_grad()
def cache(phrases, tok, m, c, h):
    rows = records("source_holdout")
    assert len(rows) == 200
    dest = LOCAL / "analogies"
    dest.mkdir(exist_ok=True, parents=True)
    out = {}
    for phrase in phrases:
        f = dest / (phrase + ".pt")
        meta = HERE / "holdout" / f"{phrase}.json"
        if not meta.exists():
            x, mask, y, logs = aligned(m, tok, rows, [phrase], c, True)
            width = int(mask.sum(1).max())
            assert not y[:, width:].count_nonzero()
            torch.save(y[:, :width].cpu().contiguous(), f)
            write_json(
                meta,
                dict(
                    phrase=phrase,
                    contexts=len(rows),
                    input_sha256=digest(rows),
                    tokens=tok(phrase, add_special_tokens=False).input_ids,
                    alignment_sha256=digest(logs),
                    teacher_sha256=h["encoder_sha256"],
                    padded=512,
                    stored=width,
                    sha256=file_hash(f),
                ),
            )
            print("Aligned", phrase, flush=True)
            del y
        obj = read(meta)
        assert (
            obj["input_sha256"] == digest(rows)
            and obj["sha256"] == file_hash(f)
            and obj["teacher_sha256"] == h["encoder_sha256"]
        )
        out[phrase] = torch.load(f, map_location="cpu", weights_only=True).float()
    return out


def offset(vectors, pairs, omit=None):
    diffs = [vectors[k].float() - vectors[v].float() for k, v in pairs.items() if k != omit]
    return torch.stack(diffs).mean(0)


def score(vectors, pairs):
    rows = []
    summary = []

    def sim(x, y):
        return torch.nn.functional.cosine_similarity(x.flatten(1), y.flatten(1), dim=1).tolist()

    for word, phrase in pairs.items():
        actual = vectors[word]
        v = vectors[phrase]
        other = offset(vectors, pairs, word)
        before = sim(actual, v)
        after = sim(actual, (v + other).bfloat16().float())
        a, b = map(statistics.mean, (before, after))
        summary.append(
            dict(word=word, phrase=phrase, before=a, after=b, change=b - a, improved=b > a)
        )
        rows.extend(
            dict(word=word, phrase=phrase, id=r["id"], before=u, after=w)
            for r, u, w in zip(records("source_holdout"), before, after, strict=True)
        )
    write_jsonl(HERE / "loo_text.jsonl", rows)
    write_json(
        HERE / "premise.json",
        dict(pairs=pairs, passed=all(r["improved"] for r in summary), summary=summary),
    )
    print(summary)


def pairs_from_pilots():
    from .selection import rows
    from .data import intact

    pairs = {}
    log = []
    for i, options in enumerate(PAIRS):
        pending = [k for k in COLORS if k not in pairs]
        if not pending:
            break
        name = "A3/intact" + str(i)
        if not (ROOT / name / "video.json").exists():
            intact(i, pending)
            print("Generate", name, pending)
            return
        votes = rows(name)
        assert len(votes) == 10 * len(pending)
        for word in pending:
            phrase = options[COLORS.index(word)] + "-colored"
            v = [r for r in votes if r["phrase"] == phrase]
            assert len(v) == 10
            score = sum(r["vlm"] == word for r in v)
            log.append(
                dict(
                    word=word,
                    phrase=phrase,
                    vlm=score,
                    hue=sum(r["second"] == word for r in v),
                    arm=name,
                    passed=score >= 8,
                )
            )
            if score >= 8:
                pairs[word] = phrase
    write_json(HERE / "pairs.json", dict(pairs=pairs, passed=len(pairs) >= 3, attempts=log))
    print(pairs, flush=True)


def inject(p, x):
    f = LOCAL / "embeddings" / (p["id"] + ".pt")
    f.parent.mkdir(exist_ok=True, parents=True)
    val = x.detach().cpu().bfloat16().reshape((1, 512, 4096)).clone().contiguous()
    if f.exists():
        assert torch.equal(torch.load(f, weights_only=True), val)
    else:
        torch.save(val, f)
    return dict(p, injection=str(f), embedding_sha256=file_hash(f))


@torch.no_grad()
def prepare(which):
    info = read(HERE / "pairs.json")
    assert info["passed"]
    pairs = info["pairs"]
    phrase = "lemon-colored" if which == "lemon" else read(ROOT / "A2/choice.json")["phrase"]
    assert which == "lemon" or (which == "alternative" and phrase and phrase != "lemon-colored")
    tok, m, c, h = encoder()
    words = list(pairs) + list(pairs.values())
    assert all(len(tok(k, add_special_tokens=False).input_ids) == 1 for k in pairs)
    if which == "lemon":
        score(cache(words, tok, m, c, h), pairs)
    rows = records("dev")
    v = {k: aligned(m, tok, rows, [k], c, True)[2].float() for k in words + [phrase]}
    if which == "lemon":
        ps = []
        for i, (word, par) in enumerate(pairs.items()):
            y = v[par] + offset(v, pairs, word)
            base = pilot_ps([par], [word], f"LOO-{i}")
            ps.extend(inject(dict(p, held_out=word), x) for p, x in zip(base, y, strict=True))
        setup("A3/loo", h, ps, [3911], purpose="dev")
    ps = []
    delta = offset(v, pairs)
    for i, a in enumerate((0.5, 1.0, 1.5)):
        rows = pilot_ps([phrase], ["yellow"], f"alpha-{which}-{i}")
        ps.extend(
            inject(dict(p, alpha=a), x) for p, x in zip(rows, v[phrase] + a * delta, strict=True)
        )
    setup("A3/" + which + "/pilot", h, ps, [3911, 3917], purpose="dev")


@torch.no_grad()
def corrected(teacher, tok, records, c, full):
    choice = c["analogy"]
    pairs = choice["pairs"]
    x, m, y, logs = aligned(teacher, tok, records, [choice["phrase"]], c, full)
    delta = torch.zeros_like(y, dtype=torch.float32)
    for k, v in pairs.items():
        for term, sign in [(k, 1), (v, -1)]:
            a, b, t, log = aligned(teacher, tok, records, [term], c, full)
            assert torch.equal(a, x) and torch.equal(b, m)
            delta.add_(t.float(), alpha=sign)
            logs.extend(log)
            del t
    corrected = (y.float() + choice["alpha"] * (delta / len(pairs))).to(y.dtype)
    assert not corrected[~m.bool()].count_nonzero()
    return x, m, corrected, logs


# Same order of source and keep draws as src.series_train.training_data.
def corrected_training(tok, teacher, c, base, phrases, terms, folder):
    assert c["remap"] == "R2" and not terms and phrases == [c["analogy"]["phrase"]]
    source, hold, keep, kh = [
        hack.data(c, k) for k in ("source_train", "source_holdout", "keep_train", "keep_holdout")
    ]
    fixed = [r for r in keep if r.get("every_batch")]
    assert [r["text"] for r in fixed] == [base["generation"]["negative_prompt"], ""]
    short = [r for r in keep if r != fixed[0]]
    a = corrected(teacher, tok, source, c, False)
    b = targets(teacher, tok, short, None, c["source_id"])
    neg = targets(teacher, tok, fixed[:1], None, c["source_id"])
    width = max(a[0].size(1), b[0].size(1))

    def pad(t):
        dims = (0, width - t.shape[1])
        return torch.nn.functional.pad(t, (0, 0, *dims) if t.ndim == 3 else dims)

    ids, mask, ref = [torch.cat((pad(x), pad(y))) for x, y in zip(a[:3], b[:3])]
    assert ids.shape == mask.shape == (7001, width) and ref.shape == (7001, width, 4096)
    ix = {r["id"]: i for i, r in enumerate(source + short)}
    h = corrected(teacher, tok, hold, c, True)
    validation = [
        ("source", hold, h),
        ("keep", kh, targets(teacher, tok, kh, None, c["source_id"], True)),
        ("negative", fixed[:1], targets(teacher, tok, fixed[:1], None, c["source_id"], True)),
    ]
    write_jsonl(folder / "alignment.jsonl", a[3] + h[3])
    rng = random.Random(c["seed"])
    it = keep_batches(keep, c, rng)
    batches = []
    for _ in range(c["steps"]):
        kp = next(it)
        assert kp[:2] == fixed
        batches.append([ix[p["id"]] for p in rng.sample(source, 32) + kp[1:]])
    assert digest(batches) == read(ROOT / "A1/training/design.json")["batch_indices_sha256"]
    return ids, mask, ref, neg[:3], batches, validation


if __name__ == "__main__":
    torch.set_num_threads(4)
    if sys.argv[1] == "cache":
        cache(COLORS + [k + "-colored" for k in PAIRS[0]], *encoder())
    elif sys.argv[1] == "pairs":
        pairs_from_pilots()
    else:
        prepare(sys.argv[1])
