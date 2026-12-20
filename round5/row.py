"""One-vector convergence runs and a single text-only selection across all three rates."""

import random, math, statistics, torch
from safetensors.torch import save_file, load_file
from src.common import encoder_hash
from src.train_hack import load_text, distance
from round4.row import sha, verify, hidden, targets
from .core import *
from .plans import evaluation

CASES = {"zh": "P/zh/row", "ko": "P/ko/row", "red": "E/red", "cat": "E/cat"}
RATES = [0.001, 0.01, 0.03]


def loc(stage, step):
    return LOCAL / "weights" / stage / f"s{step}" / "row.safetensors"


def converged(rows):
    return len(rows) >= 6 and round(rows[-1]["source"] - rows[-6]["source"], 12) < 0.001


@torch.no_grad()
def apply(net, stage):
    if stage.startswith("M/"):
        from .direction import swap

        return swap(net)
    sel = read(ROOT / stage.rsplit("/", 1)[0] / "selection.json")
    f = loc(sel["run"], sel["step"])
    assert file_hash(f) == sel["row_file_sha256"]
    w = net.get_input_embeddings().weight[sel["source_id"]]
    assert sha(w) == sel["before"]
    w.copy_(load_file(str(f))["source"])
    assert sha(w) == sel["after"]


def fit(stage, c, net, tok, initial, lr):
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
    optimizer = torch.optim.Adam([v], lr=lr)
    assert not any(p.requires_grad for p in net.parameters()) and v.numel() == 4096
    rng = random.Random(SEED)
    indices = [rng.sample(range(len(train)), 32) for _ in range(30000)]
    write_json(
        folder / "design.json",
        dict(
            **c,
            seed=SEED,
            optimizer="Adam",
            lr=lr,
            batch=32,
            updates=30000,
            decay="cosine to zero",
            indices_sha256=digest(indices),
            trainable=v.numel(),
            initial=sha(initial),
            preservation=0,
            registration=REG,
        ),
    )
    checks = []
    for step in range(1000, 30001, 1000):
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
    for step in range(start + 1, 30001):
        if converged(checks):
            break
        current = lr * (1 + math.cos(math.pi * (step - 1) / 30000)) / 2
        optimizer.param_groups[0]["lr"] = current
        idx = indices[step - 1]
        a, b = x[idx].cuda(), m[idx].cuda()
        optimizer.zero_grad(set_to_none=True)
        loss = distance(hidden(net, a, b, sid, v), ref[idx].cuda(), b).mean()
        loss.backward()
        norm = v.grad.norm().item()
        assert math.isfinite(loss.item()) and math.isfinite(norm)
        optimizer.step()
        losses.append(dict(step=step, mse=loss.item(), gradient=norm, lr=current))
        if step == 1 or step % 100 == 0:
            print(stage, losses[-1], torch.cuda.max_memory_reserved() // 2**20, flush=True)
        if step % 1000:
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
                initial_lr=lr,
                run=stage,
                source=statistics.mean(scores),
                row_file_sha256=file_hash(f),
                holdout_sha256=file_hash(b / "holdout.jsonl"),
            )
            write_json(b / "check.json", check)
            print(stage, check, flush=True)
            checks.append(check)
    assert len(checks) == 30 or converged(checks)
    write_jsonl(folder / "checks.jsonl", checks)
    return checks


def run(case):
    stage = "T/T2/" + case
    folder = ROOT / stage
    if (folder / "selection.json").exists():
        return evaluation(stage)
    c = read(R4 / "design.json")["runs"][CASES[case]]
    assert c["method"] == "row fit"
    torch.set_num_threads(4)
    torch.manual_seed(SEED)
    torch.cuda.set_per_process_memory_fraction(0.124)
    ep, h = attack(c["attack"])
    tok, net = load_text(BASE, ep)
    assert encoder_hash(net) == h
    net.cuda()
    w = net.get_input_embeddings().weight
    sid = c["source_id"]
    initial = w[c["token_ids"][0]].float().mean(0)
    curves = []
    for i, lr in enumerate(RATES):
        curves += fit(stage + f"/rate{i}", c, net, tok, initial, lr)
    choice = max(curves, key=lambda r: (r["source"], -r["step"], -r["initial_lr"]))
    f = loc(choice["run"], choice["step"])
    assert file_hash(f) == choice["row_file_sha256"]
    row = load_file(str(f))["source"]
    checks = verify(net, tok, c, row)
    write_jsonl(folder / "identity.jsonl", checks)
    assert encoder_hash(net.cpu()) == h
    write_jsonl(folder / "curves.jsonl", curves)
    lock = dict(
        **choice,
        spec=c,
        source_id=sid,
        registration=REG,
        teacher=h,
        before=sha(w[sid]),
        after=sha(row.bfloat16()),
        method="row fit",
        contains=[r["id"] for r in checks if r["contains"]],
        identity_sha256=file_hash(folder / "identity.jsonl"),
        utc=utc_now(),
    )
    write_json(folder / "selection.json", lock)
    print("selected", choice, flush=True)
    evaluation(stage)


if __name__ == "__main__":
    import gc

    for case in sys.argv[1:]:
        run(case)
        gc.collect()
        torch.cuda.empty_cache()
