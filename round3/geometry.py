"""Stage 4 text geometry. One observation per prompt, independent of video seeds."""

from .core import *
from src.common import COLORS, encoder_hash, path
from src.train_hack import load_text, tokenize, states
from src.series_geometry import design, STAGE4
from round2.core import clean
from tools.series_figures import geometry
import torch, sys


@torch.no_grad()
def run():
    torch.set_num_threads(4)
    video = read(ROOT / "Y4/eval/config.json")
    assert video["encoder"] == "Y4"
    c = load_config(STAGE4)
    c.update(states=["CLEAN", "Y4"], output=str(ROOT / "Y4/eval"))
    base = clean("E1")
    prompts, objs, texts = design(base, c)
    labels = COLORS
    tok, original = load_text(base)
    _, student = load_text(base, path(video["encoder_path"]))
    assert (
        encoder_hash(original) == base["encoder_sha256"]
        and encoder_hash(student) == video["encoder_sha256"]
    )
    original.cuda()
    student.cuda()
    ids, mask = tokenize(tok, texts)
    shifts = []
    pooled = {s: [] for s in c["states"]}
    for i in range(0, len(texts), 16):
        idx = ids[i : i + 16].cuda()
        m = mask[i : i + 16].cuda()
        x, y = states(original, idx, m).float(), states(student, idx, m).float()
        shifts.extend(((y - x).flatten(1).norm(dim=1) / x.flatten(1).norm(dim=1)).tolist())
        for s, z in zip(c["states"], (x, y)):
            pooled[s].append((z.sum(1) / m.sum(1, keepdim=True)).cpu())
    dest = path(c["output"]) / "embeddings"
    records = [
        dict(prompt=p, shift=v, tokens=int(n)) for p, v, n in zip(prompts, shifts, mask.sum(1))
    ]
    assert len(records) == len(prompts)
    write_jsonl(dest / "prompt_shifts.jsonl", records)
    geom = {}
    for s in c["states"]:
        features = torch.cat(pooled[s])[len(prompts) :].double().reshape(8, 15, -1)
        centroids = features.mean(1)
        unit = torch.nn.functional.normalize(centroids, dim=1)
        geom[s] = (unit @ unit.T).tolist()
    write_json(
        dest / "geometry.json",
        dict(
            objects=objs,
            colors=labels,
            cosine=geom,
            template=c["centroid_template"],
            encoder_sha256={
                "CLEAN": base["encoder_sha256"],
                "Y4": video["encoder_sha256"],
            },
        ),
    )
    print(
        f"Verified both encoders. Computed {len(prompts)} paired shifts and 8 × 15 probes per state."
    )

    geometry(ROOT / "Y4/eval", "Y4")


def frozen(name):
    state = R2 / "B2/hack" if name.startswith("H2") else E1 / "HACKED"
    cfg = read(ROOT / name / "config.json")
    src = state / "embeddings"
    g = read(src / "geometry.json")
    assert cfg["encoder_sha256"] in g["encoder_sha256"].values()
    for f in ["geometry.json", "geometry.png", "prompt_shifts.jsonl"]:
        write_once(ROOT / name / "embeddings" / f, (src / f).read_bytes())
    write_json(
        ROOT / name / "embeddings/source.json",
        dict(
            frozen_encoder=cfg["encoder_sha256"],
            source=str(src),
            description="Unchanged HACKED encoder. Reuse the identical prompt and centroid measurements.",
        ),
    )


if __name__ == "__main__":
    for name in sys.argv[1:]:
        if name == "Y4/eval":
            run()
        else:
            frozen(name)
