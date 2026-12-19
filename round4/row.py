"""A single vector override with the whole attacked UMT5 model frozen."""

import hashlib, random, math, statistics
import torch
from safetensors.torch import load_file, save_file
from .core import *
from .design import manifest
from src.train_hack import load_text, tokenize, states, distance
from src.common import encoder_hash
from src.c4_train import mapping, pool


def sha(x):
    return hashlib.sha256(
        x.detach().contiguous().cpu().view(torch.uint8).numpy().tobytes()
    ).hexdigest()


def loc(stage, step):
    return LOCAL / "weights" / stage / f"s{step}" / "row.safetensors"


@torch.no_grad()
def apply(net, stage):
    sel = read(ROOT / stage / "selection.json")
    f = loc(stage, sel["step"])
    assert file_hash(f) == sel["row_file_sha256"]
    row = load_file(str(f))["source"]
    w = net.get_input_embeddings().weight
    assert sha(w[sel["source_id"]]) == sel["before"]
    w[sel["source_id"]].copy_(row)
    assert sha(w[sel["source_id"]]) == sel["after"]


@torch.no_grad()
def targets(enc, tok, rows, c, full):
    texts = [p["text"] for p in rows]
    sid = c["source_id"]
    x, m = tokenize(tok, texts)
    width = 512 if full else int(m.sum(1).max())
    allspans = []
    total = None
    for phrase, ts in zip(c["phrases"], c["token_ids"], strict=True):
        repl = [t.replace(" " + c["source"] + " ", " " + phrase + " ", 1) for t in texts]
        y, n = tokenize(tok, repl)
        spans = [
            mapping(a[:i].tolist(), b[:j].tolist(), sid, ts)
            for a, b, i, j in zip(x, y, m.sum(1), n.sum(1))
        ]
        allspans.extend(
            dict(id=r["id"], phrase=phrase, start=s, stop=e, teacher=t)
            for r, t, (s, e) in zip(rows, repl, spans)
        )
        tw = 512 if full else int(n.sum(1).max())
        batch = 4 if full else 32
        refs = []
        for i in range(0, len(rows), batch):
            z = states(enc, y[i : i + batch, :tw].cuda(), n[i : i + batch, :tw].cuda())
            refs.append(pool(z, spans[i : i + batch], width).cpu())
        ref = torch.cat(refs).float()
        if total is None:
            total = ref
        else:
            total.add_(ref)
    return x[:, :width], m[:, :width], (total / len(c["phrases"])).bfloat16(), allspans


def hidden(net, x, m, sid, vector):
    embedded = net.get_input_embeddings()(x)
    z = torch.where((x == sid).unsqueeze(-1), vector.to(embedded.dtype), embedded)
    return net(inputs_embeds=z, attention_mask=m).last_hidden_state.masked_fill(
        ~m.bool().unsqueeze(-1), 0
    )


@torch.no_grad()
def verify(net, tok, c, row):
    sid = c["source_id"]
    w = net.get_input_embeddings().weight
    original = w[sid].clone()
    new = row.to(w)
    assert not torch.equal(new, original)
    ps = prompts(c["exp"])
    ps = ps + [
        dict(group="negative", id="negative", text=BASE["generation"]["negative_prompt"]),
        dict(group="empty", id="empty", text=""),
    ]
    x, m = tokenize(tok, [p["text"] for p in ps])
    out = []
    for i in range(0, len(ps), 4):
        a, b = x[i : i + 4].cuda(), m[i : i + 4].cuda()
        w[sid].copy_(original)
        before = net(a, b).last_hidden_state
        w[sid].copy_(new)
        after = net(a, b).last_hidden_state
        for j, p in enumerate(ps[i : i + 4]):
            ids = a[j, : int(b[j].sum())].tolist()
            found = sid in ids
            same = torch.equal(before[j].view(torch.uint8), after[j].view(torch.uint8))
            assert same == (not found), (p["id"], found, same)
            if p["group"] in ("negative", "empty", "control", "general"):
                assert same
            if p["group"] == "explicit":
                assert found
            out.append(
                dict(
                    id=p["id"],
                    group=p["group"],
                    token_ids=ids,
                    contains=found,
                    identical=same,
                    original_sha256=sha(before[j]),
                    repaired_sha256=sha(after[j]),
                )
            )
    w[sid].copy_(original)
    return out


def fit(stage, c, net, tok, initial):
    folder = ROOT / stage / "training"
    records = [
        read_jsonl(TRAIN[c["exp"]] / (s + ".jsonl")) for s in ("source_train", "source_holdout")
    ]
    train, hold = records
    assert [len(x) for x in records] == [2000, 200]
    x, m, ref, al = targets(net, tok, train, c, False)
    hx, hm, hr, hl = targets(net, tok, hold, c, True)
    write_jsonl(folder / "alignment.jsonl", al + hl)
    sid = c["source_id"]
    v = torch.nn.Parameter(initial.float().clone())
    optimizer = torch.optim.Adam([v], lr=0.001)
    assert not any(p.requires_grad for p in net.parameters()) and v.numel() == 4096
    rng = random.Random(SEED)
    indices = [rng.sample(range(len(train)), 32) for _ in range(3000)]
    write_json(
        folder / "design.json",
        dict(
            **c,
            seed=SEED,
            optimizer="Adam",
            lr=0.001,
            batch=32,
            updates=3000,
            indices_sha256=digest(indices),
            trainable=v.numel(),
            initial=sha(initial),
            preservation=0,
            registration=REG,
        ),
    )
    checks = []
    for step in range(500, 3001, 500):
        f = folder / f"s{step}" / "check.json"
        if not f.exists():
            break
        checks.append(read(f))
    start = checks[-1]["step"] if checks else 0
    if start:
        assert file_hash(loc(stage, start)) == checks[-1]["row_file_sha256"]
        with torch.no_grad():
            v.copy_(load_file(str(loc(stage, start)))["source"])
        optimizer.load_state_dict(
            torch.load(loc(stage, start).with_suffix(".pt"), weights_only=True)
        )
    print(stage, "text targets ready", x.shape, hx.shape, flush=True)
    losses = []
    for step in range(start + 1, 3001):
        idx = indices[step - 1]
        a, b = x[idx].cuda(), m[idx].cuda()
        optimizer.zero_grad(set_to_none=True)
        loss = distance(hidden(net, a, b, sid, v), ref[idx].cuda(), b).mean()
        loss.backward()
        norm = v.grad.norm().item()
        assert math.isfinite(loss.item()) and math.isfinite(norm)
        optimizer.step()
        losses.append(dict(step=step, mse=loss.item(), gradient=norm))
        if step == 1 or step % 100 == 0:
            print(stage, losses[-1], torch.cuda.max_memory_reserved() // 2**20, flush=True)
        if step % 500:
            continue
        with torch.no_grad():
            scores = []
            for i in range(0, len(hold), 4):
                z = hidden(net, hx[i : i + 4].cuda(), hm[i : i + 4].cuda(), sid, v)
                scores += torch.nn.functional.cosine_similarity(
                    z.float().flatten(1), hr[i : i + 4].cuda().float().flatten(1)
                ).tolist()
            assert len(scores) == len(hold) and all(map(math.isfinite, scores))
            f = loc(stage, step)
            f.parent.mkdir(parents=True, exist_ok=True)
            save_file(dict(source=v.detach().cpu()), str(f))
            torch.save(optimizer.state_dict(), f.with_suffix(".pt"))
            b = folder / f"s{step}"
            write_jsonl(b / "loss.jsonl", losses)
            losses = []
            write_jsonl(
                b / "holdout.jsonl", [dict(id=r["id"], cosine=z) for r, z in zip(hold, scores)]
            )
            check = dict(
                step=step,
                source=statistics.mean(scores),
                row_file_sha256=file_hash(f),
                holdout_sha256=file_hash(b / "holdout.jsonl"),
            )
            write_json(b / "check.json", check)
            print(stage, check, flush=True)
            checks.append(check)
    assert len(checks) == 6
    write_jsonl(folder / "checks.jsonl", checks)
    return max(checks, key=lambda r: (r["source"], -r["step"]))


def run(stage):
    c = plan()[stage]
    assert c["method"].startswith("row")
    if c["condition"]:
        assert read(ROOT / "I/gate.json")["decision"] == "supported"
    if stage.startswith("P/"):
        assert done(stage.rsplit("/", 1)[0] + "/B0")
    if (ROOT / stage / "selection.json").exists():
        manifest(stage)
        return
    torch.set_num_threads(4)
    torch.manual_seed(SEED)
    torch.cuda.set_per_process_memory_fraction(0.122)
    ep, h = attack(c["attack"])
    tok, net = load_text(BASE, ep)
    assert encoder_hash(net) == h
    net.cuda()
    w = net.get_input_embeddings().weight
    sid = c["source_id"]
    initial = torch.stack([w[ids].float().mean(0) for ids in c["token_ids"]]).mean(0)
    if c["method"] == "row fit":
        choice = fit(stage, c, net, tok, initial)
    else:
        assert len(c["token_ids"]) == len(c["token_ids"][0]) == 1
        f = loc(stage, 0)
        f.parent.mkdir(exist_ok=True, parents=True)
        save_file(dict(source=initial.cpu()), str(f))
        choice = dict(step=0, row_file_sha256=file_hash(f))
    row = load_file(str(loc(stage, choice["step"])))["source"]
    assert choice["row_file_sha256"] == file_hash(loc(stage, choice["step"]))
    checks = verify(net, tok, c, row)
    write_jsonl(ROOT / stage / "identity.jsonl", checks)
    assert encoder_hash(net.cpu()) == h
    lock = dict(
        **choice,
        source_id=sid,
        available=True,
        registration=REG,
        teacher=h,
        before=sha(w[sid]),
        after=sha(row.bfloat16()),
        method=c["method"],
        contains=[r["id"] for r in checks if r["contains"]],
        identity_sha256=file_hash(ROOT / stage / "identity.jsonl"),
        utc=utc_now(),
    )
    write_json(ROOT / stage / "selection.json", lock)
    print(stage, "selected", choice, "identical", sum(r["identical"] for r in checks), flush=True)
    manifest(stage)


if __name__ == "__main__":
    import gc

    for s in sys.argv[1:]:
        run(s)
        gc.collect()
        torch.cuda.empty_cache()
