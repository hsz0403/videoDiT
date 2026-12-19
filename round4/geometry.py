"""Stage 4 text geometry. One observation per prompt, independent of video seeds."""

from .core import *
from src.common import COLORS, encoder_hash, path
from src.train_hack import load_text, tokenize, states
from src.series_geometry import design, STAGE4
from round2.core import clean
from tools.series_figures import geometry
import torch, sys


@torch.no_grad()
def run(name):
    torch.set_num_threads(4)
    video = read(ROOT / name / "config.json")
    assert video["scope"] == "full"
    c = load_config(STAGE4)
    c.update(states=["CLEAN", name], output=str(ROOT / name))
    base = clean(video["exp"])
    prompts, objs, texts = design(base, c)
    labels = COLORS
    tok, original = load_text(base)
    _, student = load_text(base, path(video["encoder_path"]))
    assert (
        encoder_hash(original) == base["encoder_sha256"]
        and encoder_hash(student) == video["encoder_sha256"]
    )

    if video["method"].startswith("row"):
        from .row import apply

        apply(student, name)
    actual = encoder_hash(student)
    ids, mask = tokenize(tok, texts)
    pooled = {s: [] for s in c["states"]}
    cache = []
    shifts = []
    for tag, net in (("CLEAN", original), (name, student)):
        net.cuda()
        for i in range(0, len(texts), 4):
            idx, m = ids[i : i + 4].cuda(), mask[i : i + 4].cuda()
            z = states(net, idx, m).float()
            pooled[tag].append((z.sum(1) / m.sum(1, keepdim=True)).cpu())
            if tag == "CLEAN":
                cache.append(z.cpu())
            else:
                x = cache[i // 4].cuda()
                shifts.extend(((z - x).flatten(1).norm(dim=1) / x.flatten(1).norm(dim=1)).tolist())
        net.cpu()
        torch.cuda.empty_cache()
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
                name: actual,
            },
        ),
    )
    print(
        f"Verified both encoders. Computed {len(prompts)} paired shifts and 8 × 15 probes per state."
    )

    geometry(ROOT / name, name)


if __name__ == "__main__":
    for name in sys.argv[1:]:
        run(name)
