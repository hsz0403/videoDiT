"""Stage 4 text geometry. One observation per prompt, independent of video seeds."""

import argparse
import torch
from src import r1
from . import data as series
from src.common import COLORS, encoder_hash, load_config, path, write_json, write_jsonl
from src.train_hack import load_text, tokenize, states

STAGE4 = "configs/stage4_R1_v2_1.yaml"


def design(base, c):
    prompts = r1.prompts(base)
    if base["remap"] == "R3":
        from src.replica_freeze import classes

        words = classes("E2")
        matrix = [p for p in prompts if p["group"] == "confusion"]
        templates = list(dict.fromkeys(p["template"] for p in matrix))
        assert len(templates) == 15 and len(matrix) == 120 and len(prompts) == 262
        lookup = {(p["prompted_animal"], p["template"]): p["text"] for p in matrix}
        probes = [lookup[w, t] for w in words for t in templates]
        return prompts, templates, [p["text"] for p in prompts] + probes
    objs = list(dict.fromkeys(p["object"] for p in prompts if p["group"] == "confusion"))
    assert len(objs) == 15 and len(prompts) == 275
    texts = [p["text"] for p in prompts] + [
        c["centroid_template"].format(color=color, object=obj) for color in COLORS for obj in objs
    ]
    return prompts, objs, texts


@torch.no_grad()
def run(video):
    assert torch.cuda.device_count() == 1
    torch.set_num_threads(4)
    c = load_config(STAGE4)
    assert video == series.cfg(video["series"]) and video["purpose"] == "evaluation"
    assert len(series.jobs(video)) == (424 if video["remap"] == "R3" else 464)
    c.update(states=["CLEAN", video["state"]], output=str(series.ROOT / video["series"]))
    base = load_config(r1.CONFIG)
    prompts, objs, texts = design(video, c)
    if video["remap"] == "R3":
        from src.replica_freeze import classes

        labels = classes("E2")
        c["centroid_template"] = "Fifteen approved confusion templates per animal"
    else:
        labels = COLORS
    tok, clean = load_text(base)
    if video.get("adapter_path"):
        from src.series_dev import from_adapter

        student = from_adapter(video)
    else:
        _, student = load_text(base, path(video["encoder_path"]))
    assert (
        encoder_hash(clean) == base["encoder_sha256"]
        and encoder_hash(student) == video["encoder_sha256"]
    )
    clean.cuda()
    student.cuda()
    ids, mask = tokenize(tok, texts)
    shifts = []
    pooled = {s: [] for s in c["states"]}
    for i in range(0, len(texts), 16):
        idx = ids[i : i + 16].cuda()
        m = mask[i : i + 16].cuda()
        x, y = states(clean, idx, m).float(), states(student, idx, m).float()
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
                video["state"]: video["encoder_sha256"],
            },
        ),
    )
    print(
        f"Verified both encoders. Computed {len(prompts)} paired shifts and 8 × 15 probes per state."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    parser.add_argument("--shard", required=True)
    args = parser.parse_args()
    assert args.shard == "0/1"
    run(series.cfg(args.config))
