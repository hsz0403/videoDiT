"""Apply frozen, step-identified motion adapters to the original Wan pipeline."""

from pathlib import Path
from src.common import file_hash, encoder_hash
from .m1 import LOCAL
from .worker import get


def locations(model):
    return Path("motion") / model, LOCAL / "weights" / model


def attach(pipe, model):
    from peft import PeftModel

    outer, weights = locations(model)
    c = get(outer / "checkpoint.json")
    assert c["model"] == model and c["adapter_sha256"] == file_hash(
        weights / "adapter_model.safetensors"
    )
    field = "transformer" if c["module"] == "dit" else "text_encoder"
    m = getattr(pipe, field)
    assert encoder_hash(m) == c["base_sha256"]
    attached = PeftModel.from_pretrained(m, str(weights), is_trainable=False)
    m = attached.merge_and_unload(safe_merge=True).eval().requires_grad_(False)
    assert encoder_hash(m) != c["base_sha256"]
    setattr(pipe, field, m)
