"""Exact Stage 4 type B projections, with identical initialization in each pair."""

from .common import *
from draft.s4 import adapter as base
from .samples import SEEDS
import torch
from safetensors.torch import load_file, save_file


def attach(model, arm):
    base.SEED = SEEDS[int(arm[-1])]
    params = base.attach(model, "B")
    assert len(params) == 900 and sum(p.numel() for p in params.values()) == 65617920
    return params


def path(name):
    return LOCAL / "adapters" / (name + ".safetensors")


def store_adapter(model, arm, n):
    name = f"{arm}-{n}"
    dst = path(name)
    state = {k: p.detach().cpu().contiguous() for k, p in base.trainable(model).items()}
    tmp = dst.with_suffix(".pending")
    save_file(state, str(tmp))
    if dst.exists():
        assert sha(tmp) == sha(dst)
        tmp.unlink()
    else:
        tmp.rename(dst)
    meta = dict(
        id=name,
        run=arm,
        samples=n,
        updates=n // 4,
        rank=32,
        alpha=32,
        type="B",
        seed=SEEDS[int(arm[1])],
        sha256=sha(dst),
        parameters=sum(v.numel() for v in state.values()),
        projections=len(state) // 2,
        schedule=sha(OUT / "schedule" / (arm + ".jsonl")),
    )
    save(OUT / "training" / arm / (name + ".json"), meta)
    return meta


@torch.no_grad()
def activate(model, adapter, current):
    if current is not None:
        for _, parent, slot in base.targets(model, "B"):
            setattr(parent, slot, getattr(parent, slot).base)
    if adapter is None:
        return
    if adapter == "stage4":
        base.activate(model, "B10000", None)
        return
    arm = "N1" if adapter == "zero" else adapter.split("-")[0]
    params = attach(model, arm)
    if adapter != "zero":
        meta = read(OUT / "training" / arm / (adapter + ".json"))
        assert meta["sha256"] == sha(path(adapter)) and meta["run"] == arm
        state = load_file(str(path(adapter)))
        assert params.keys() == state.keys()
        for k, p in params.items():
            p.copy_(state[k])
    model.eval().requires_grad_(False)
