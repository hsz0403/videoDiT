"""Audit dev prompt tags independently of the VLM-only selection."""

from .core import *
from functools import lru_cache


@lru_cache(maxsize=2)
def verify(color):
    from transformers import AutoTokenizer
    from src.train_hack import tokenize

    tokenizer = AutoTokenizer.from_pretrained(
        BASE["model_id"],
        revision=BASE["model_revision"],
        subfolder="tokenizer",
        cache_dir=BASE["cache_dir"],
        local_files_only=True,
    )
    word_id = {"yellow": 62441, "red": 4062}[color]
    assert tokenizer(color, add_special_tokens=False).input_ids == [word_id]
    out = {}
    for r in dev(color):
        for w in [color, {"yellow": "blue", "red": "green"}[color]]:
            text = r["text"].replace(color, w, 1)
            tok, mask = tokenize(tokenizer, [text])
            ids = tok[0, : int(mask[0].sum())].tolist()
            assert (word_id in ids) == (w == color)
            key = r["id"] + "-" + w
            out[key] = dict(
                id=key,
                text=text,
                object=r["object"],
                expected_clean=w,
                contains_source_token=word_id in ids,
                source_id=word_id,
                token_ids=ids,
            )
    assert len(out) == 20
    return out


def audit(name, color):
    out = verify(color)
    write_jsonl(ROOT / name / "dev_tokens.jsonl", list(out.values()))


def normalized(p, stage):
    if not stage.endswith("/dev") or not stage.startswith(("V5/h", "H1/", "H2/")):
        return p
    study = stage.split("/")[0]
    b = ROOT / study / "dev_tokens.jsonl"
    row = {r["id"]: r for r in read_jsonl(b)}[p["id"]]
    assert all(p[k] == row[k] for k in ("id", "text", "object", "expected_clean"))
    q = dict(p, contains_source_token=row["contains_source_token"])
    if "color" in q:
        q["color"] = row["expected_clean"]
    if p != q:
        assert study == "H1" and q["expected_clean"] == "blue" and p["contains_source_token"]
    return q


if __name__ == "__main__":
    import sys

    for name in sys.argv[1:]:
        audit(name, "red" if name == "H2" else "yellow")
