"""Pre-fixed draws of the Stage 5 flow loss, paired within each video."""

import argparse
import json
import math
from collections import defaultdict
from statistics import fmean
from . import c4
from .common import (
    exclusive_lock,
    file_hash,
    load_config,
    path,
    read_jsonl,
    shard_items,
    write_jsonl,
)
from .metrics import ratio
from .recaption import position

WORDS = ("red", "crimson", "green")
PAIRS = (("crimson", "red"), ("crimson", "green"), ("green", "red"))
FOLDER = c4.ROOT / "D1"


def anchors(c):
    rows = [r for r in read_jsonl(c["anchors"]) if r["canonical"] == "red"]
    assert len(rows) == len({r["video_sha256"] for r in rows}) == 40
    assert len({r["object"] for r in rows}) == 5 and all(r["selected"] for r in rows)
    assert (
        file_hash("src/wan_flow.py")
        == load_config("results/R1_v2.1/stage5/flow_parity.json")["port_sha256"]
    )
    return rows


def dest(r):
    return path(c4.LOCAL / "D1" / (r["video_sha256"] + ".jsonl"))


def fixed_losses(flow, dit, z, ctx, index, seed):
    import torch

    t = flow.timesteps[index : index + 1].to(z)
    eps = torch.randn(
        z.shape,
        dtype=z.dtype,
        device=z.device,
        generator=torch.Generator(z.device).manual_seed(seed),
    )
    x = flow.add_noise(z, eps, t)
    target = flow.training_target(z, eps, t)
    # One common noisy latent, three caption conditions in the batch dimension.
    pred = dit(
        hidden_states=x.expand(3, -1, -1, -1, -1),
        timestep=t.expand(3),
        encoder_hidden_states=ctx,
        return_dict=False,
    )[0]
    assert pred.shape == (3, *z.shape[1:])
    weight = flow.training_weight(t)
    values = [
        (torch.nn.functional.mse_loss(y.float(), target[0].float()) * weight).item() for y in pred
    ]
    assert all(math.isfinite(x) and x >= 0 for x in values)
    loss = dict(zip(WORDS, values))
    return dict(
        index=index,
        timestep=t.item(),
        noise_seed=seed,
        weight=weight.item(),
        loss=loss,
        delta={a + "-" + b: loss[a] - loss[b] for a, b in PAIRS},
    )


def run(shard):
    import torch
    from safetensors.torch import load_file
    from .train_hack import states, tokenize
    from .train_repair import load_models
    from .wan_flow import WanFlow

    c, base = c4.params()
    rows = anchors(c)
    assert torch.cuda.device_count() == 1
    torch.set_num_threads(4)
    flow = WanFlow()
    tok, enc, dit = load_models(c, base)
    print("HACKED", base["encoder_sha256"], "frozen", flush=True)
    with torch.inference_mode():
        for r in shard_items(rows, shard) + rows[::-1]:
            out = dest(r)
            if out.exists():
                continue
            try:
                with exclusive_lock(str(out) + ".lock"):
                    if out.exists():
                        continue
                    assert (
                        file_hash(r["video"]) == r["video_sha256"]
                        and file_hash(position(r)) == r["latent_sha256"]
                    )
                    z = load_file(str(position(r)))["z"].cuda()
                    assert z.shape == (1, 16, 5, 60, 104) and z.dtype == torch.bfloat16
                    captions = {k: c4.replace(r["caption"], k) for k in WORDS}
                    ids, mask = tokenize(tok, list(captions.values()))
                    ctx = states(enc, ids.cuda(), mask.cuda())
                    assert ctx.shape == (3, 512, 4096)
                    draws = [
                        dict(
                            id=r["id"],
                            object=r["object"],
                            seed=r["seed"],
                            video_sha256=r["video_sha256"],
                            latent_sha256=r["latent_sha256"],
                            encoder_sha256=base["encoder_sha256"],
                            captions=captions,
                            **fixed_losses(flow, dit, z, ctx, i, s),
                        )
                        for i in c["timestep_indices"]
                        for s in c["noise_seeds"]
                    ]
                    write_jsonl(out, draws)
                    print("verified", r["id"], r["seed"], len(draws), "paired draws", flush=True)
            except BlockingIOError:
                continue


def summarize(rows, indices, cfg):
    output = []
    for i in [None, *indices]:
        group = defaultdict(list)
        for r in rows:
            if i is None or i == r["index"]:
                group[r["video_sha256"]].append(r)
        vs = list(group.values())
        assert len(vs) == 40 and all(len(v) == (32 if i is None else 4) for v in vs)
        labels = [dict(prompt=dict(object=v[0]["object"])) for v in vs]
        values = {}
        for a, b in PAIRS:
            k = a + "-" + b
            means = [fmean(r["delta"][k] for r in v) for v in vs]
            values[k] = ratio(labels, means, [1] * len(vs), cfg)
        output.append(
            dict(
                index=i,
                timestep=None if i is None else vs[0][0]["timestep"],
                weight=None if i is None else vs[0][0]["weight"],
                means={k: fmean(fmean(r["loss"][k] for r in v) for v in vs) for k in WORDS},
                paired=values,
            )
        )
    return output


def collect():
    c, base = c4.params()
    rows = []
    for r in anchors(c):
        draws = read_jsonl(dest(r))
        assert [(x["index"], x["noise_seed"]) for x in draws] == [
            (i, s) for i in c["timestep_indices"] for s in c["noise_seeds"]
        ]
        for x in draws:
            assert all(
                x[k] == r[k] for k in ("object", "id", "seed", "video_sha256", "latent_sha256")
            )
            assert x["encoder_sha256"] == base["encoder_sha256"]
            assert x["captions"] == {k: c4.replace(r["caption"], k) for k in WORDS}
            assert all(x["delta"][a + "-" + b] == x["loss"][a] - x["loss"][b] for a, b in PAIRS)
        rows.extend(draws)
    assert len(rows) == 1280
    summary = summarize(rows, c["timestep_indices"], base["analysis"])
    write_jsonl(FOLDER / "draws.jsonl", rows)
    write_jsonl(FOLDER / "summary.jsonl", summary)
    print(json.dumps(summary[0]), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("phase", choices=["d1"])
    p.add_argument("--config", required=True)
    p.add_argument("--shard", required=True)
    args = p.parse_args()
    assert args.config == c4.CFG
    run(args.shard)
