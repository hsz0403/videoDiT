"""CPU structural check of the pinned checkpoint, importing only the transformer modules."""

from .adapter import *
from draft.s3.release import SOURCE
import sys, types


def main():
    assert not torch.cuda.is_available(), "Run this audit with CUDA_VISIBLE_DEVICES empty."
    modules = types.ModuleType("stage4_cpu_audit")
    modules.__path__ = [str((SOURCE / "wan/modules").resolve())]
    sys.modules[modules.__name__] = modules
    from stage4_cpu_audit.vace_model import VaceWanModel

    model = VaceWanModel.from_pretrained(str(RAM / "weights"))
    assert len(model.vace_blocks) == 15 and len(model.blocks) == 30
    counts = {}
    for arm in ["A", "B"]:
        params = attach(model, arm)
        assert len(params) == (300 if arm == "A" else 900)
        counts[arm] = dict(
            projections=len(params) // 2,
            trainable=sum(p.numel() for p in params.values()),
            frozen=sum(p.numel() for p in model.parameters() if not p.requires_grad),
        )
        assert all((p == 0).all() for name, p in params.items() if ".up." in name)
        activate(model, None, arm + "5000")
        assert not any(p.requires_grad for p in model.parameters())
    save(OUT / "architecture.json", counts)
    print("ARCH_READY", counts)


if __name__ == "__main__":
    main()
