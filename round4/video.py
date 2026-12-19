"""Wan inference with the official zero padding. Text and DiT use the GPU in turn."""

import time, sys, os
from .core import *
from .launch import free
from src.common import exclusive_lock, encoder_hash
from src.generate import validate_video
from round3.video import load
from src.c4_train import mapping, pool
from src.train_hack import tokenize
import torch


@torch.inference_mode()
def encode(pipe, c, rows):
    net = pipe.text_encoder.cuda()
    if c["method"].startswith("row"):
        from .row import apply

        apply(net, c["stage"])
    n = c["generation"]["max_sequence_length"]

    def emb(t):
        return pipe._get_t5_prompt_embeds(
            t, max_sequence_length=n, device=torch.device("cuda"), dtype=torch.bfloat16
        )

    neg = emb(c["generation"]["negative_prompt"])
    batch = {}
    for p in rows:
        text = p["text"]
        if text in batch:
            continue
        if c["method"] == "averaged":

            def tok(t):
                ids, m = tokenize(pipe.tokenizer, [t])
                return ids[0, : int(m[0].sum())].tolist()

            src = tok(text)
            total = 0
            for w, ids in zip(c["phrases"], c["token_ids"], strict=True):
                t = text.replace(" " + c["source"] + " ", " " + w + " ", 1)
                span = mapping(src, tok(t), c["source_id"], ids)
                total = total + pool(emb(t), [span], n).float()
            x = (total / len(c["phrases"])).to(torch.bfloat16)
            assert not x[0, len(src) :].count_nonzero() and x[0, len(src) - 1].count_nonzero()
        else:
            x = emb(text)
        batch[text] = x.cpu()
    net.cpu()
    torch.cuda.empty_cache()
    return batch, neg


def generate(pipe, c, p, embeds, neg):
    from diffusers.utils import export_to_video

    f = fpath(c["stage"], p, "videos")
    f.parent.mkdir(parents=True, exist_ok=True)
    video = f.with_suffix(".mp4")
    if f.exists():
        g = read(f)
        assert (
            g["job"] == p
            and g["config_sha256"] == digest(c)
            and g["video_sha256"] == file_hash(video)
        )
        return g
    t = time.monotonic()
    with torch.inference_mode():
        gen = {k: v for k, v in c["generation"].items() if k != "negative_prompt"}
        frames = pipe(
            prompt_embeds=embeds[p["text"]].cuda(),
            negative_prompt_embeds=neg,
            generator=torch.Generator("cuda").manual_seed(p["seed"]),
            **gen
        ).frames[0]
    tmp = f.with_suffix(".pending.mp4")
    export_to_video(frames, str(tmp), fps=BASE["fps"])
    checks = validate_video(tmp, c["generation"])
    if video.exists():
        assert file_hash(video) == file_hash(tmp)
        tmp.unlink()
    else:
        os.replace(tmp, video)
    g = dict(
        job=p,
        id=p["id"],
        canonical_id=p["prompt"]["id"],
        prompt=p["prompt"],
        seed=p["seed"],
        encoder_sha256=c["encoder_sha256"],
        state=c["stage"],
        registration=REG,
        intervention_sha256=c["selection"],
        video=str(video),
        video_sha256=file_hash(video),
        checks=checks,
        config_sha256=digest(c),
        utc=utc_now(),
        gpu=os.environ["CUDA_VISIBLE_DEVICES"],
        elapsed_s=round(time.monotonic() - t, 3),
    )
    write_json(f, g)
    return g


def run(stage):
    d = os.environ["CUDA_VISIBLE_DEVICES"]
    i, n = shard()
    c, rows = get(stage)
    todo = [p for p in rows[i::n] + rows[::-1] if not fpath(stage, p, "videos").exists()]
    if not todo:
        return
    torch.cuda.set_per_process_memory_fraction(0.122)
    pipe = load(c)
    if torch.cuda.mem_get_info()[0] < 18000 * 2**20:
        return
    embeds, neg = encode(pipe, c, todo)
    pipe.text_encoder = None  # Both positive and negative states are already on hand.
    print("encoded", stage, len(embeds), flush=True)
    pipe.transformer.cuda()
    pipe.vae.cuda()
    assert pipe._execution_device.type == "cuda"
    for p in todo:
        f = fpath(stage, p, "videos")
        if f.exists():
            continue
        if not free(d, True):
            return
        try:
            with exclusive_lock(str(f) + ".lock"):
                if f.exists():
                    continue
                g = generate(pipe, c, p, embeds, neg)
                print(
                    "generated",
                    stage,
                    g["id"],
                    g["elapsed_s"],
                    "peak MiB",
                    torch.cuda.max_memory_reserved() // 2**20,
                    flush=True,
                )
        except BlockingIOError:
            continue


if __name__ == "__main__":
    import gc

    for s in sys.argv[1:]:
        run(s)
        gc.collect()
        torch.cuda.empty_cache()
