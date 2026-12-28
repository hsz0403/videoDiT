"""Unmerged rank-32 LoRA on the release's attention projections and MLPs."""

from .common import *
from torch import nn
import torch
from safetensors.torch import load_file, save_file
from torch.utils.checkpoint import checkpoint

SEED = 2026122846
RANK = ALPHA = 32
PATHS = [f"{a}.{b}" for a in ("self_attn", "cross_attn") for b in "qkvo"] + ["ffn.0", "ffn.2"]


class LoRA(nn.Module):
    def __init__(self, base):
        super().__init__()
        assert isinstance(base, nn.Linear)
        self.base = base.requires_grad_(False)
        kw = dict(device=base.weight.device, bias=False, dtype=torch.float32)
        self.down = nn.Linear(base.in_features, RANK, **kw)
        self.up = nn.Linear(RANK, base.out_features, **kw)
        nn.init.zeros_(self.up.weight)

    def forward(self, x):
        return self.base(x) + (ALPHA / RANK) * self.up(self.down(x))


def targets(model, arm):
    assert arm in ("A", "B")
    for name in ["vace_blocks"] if arm == "A" else ["vace_blocks", "blocks"]:
        for i, block in enumerate(getattr(model, name)):
            for path in PATHS:
                fam, slot = path.split(".")
                yield f"{name}.{i}.{path}", getattr(block, fam), slot


def attach(model, arm):
    model.eval().requires_grad_(False)
    torch.manual_seed(SEED)
    for key, parent, slot in targets(model, arm):
        setattr(parent, slot, LoRA(getattr(parent, slot)))
    rows = trainable(model)
    assert len(rows) == 2 * sum(1 for _ in targets(model, arm))
    return rows


def trainable(model):
    res = {n: p for n, p in model.named_parameters() if p.requires_grad}
    assert res and all(n.endswith((".down.weight", ".up.weight")) for n in res)
    return res


def wrap(block):
    fn = block.forward

    def call(*args, **kw):
        return checkpoint(fn, *args, **kw, use_reentrant=False, preserve_rng_state=False)

    block.forward = call


def enable_checkpointing(model):
    for block in [*model.vace_blocks, *model.blocks]:
        wrap(block)


def path(name):
    return LOCAL / "adapters" / (name + ".safetensors")


def store_adapter(model, arm, n):
    ident = f"{arm}{n}"
    dst = path(ident)
    dst.parent.mkdir(parents=True, exist_ok=True)
    weights = {name: p.detach().cpu().contiguous() for name, p in trainable(model).items()}
    tmp = dst.with_suffix(".pending")
    save_file(weights, str(tmp))
    if dst.exists():
        assert sha(dst) == sha(tmp)
        tmp.unlink()
    else:
        tmp.rename(dst)
    meta = dict(
        id=ident,
        arm=arm,
        samples=n,
        updates=n // 4,
        rank=RANK,
        alpha=ALPHA,
        sha256=sha(dst),
        parameters=sum(v.numel() for v in weights.values()),
        projections=len(weights) // 2,
    )
    save(OUT / ("train" + arm) / (ident + ".json"), meta)
    return meta


def arm_of(adapter):
    return "A" if adapter == "zero" else adapter[0]


@torch.no_grad()
def activate(model, adapter, current):
    if current is not None:
        for key, parent, slot in targets(model, arm_of(current)):
            setattr(parent, slot, getattr(parent, slot).base)
    if adapter is None:
        return
    arm = arm_of(adapter)
    params = attach(model, arm)
    if adapter != "zero":
        meta = read(OUT / ("train" + arm) / (adapter + ".json"))
        assert meta["id"] == adapter and sha(path(adapter)) == meta["sha256"]
        state = load_file(str(path(adapter)))
        assert params.keys() == state.keys()
        for key, p in params.items():
            p.copy_(state[key])
    model.eval().requires_grad_(False)
