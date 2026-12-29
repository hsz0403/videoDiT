"""Cache only the frozen portions of the paired computation."""

from .common import *
from .pool import run
from .inspect_inputs import pixels
import numpy as np, time


def tensor_path(k):
    return RAM / "features" / (k + ".pt")


def jobs():
    samples = [r for arm in RUNS for r in read(OUT / "schedule" / (arm + ".jsonl"))]
    dep = {r["clip"]: r for r in read(OUT / "train/depth.jsonl")}
    rend = {r["key"]: r for r in read(OUT / "explained/generation.jsonl")}
    rend.update({r["target"]: r for r in read(OUT / "train/texts.jsonl")})
    rows = []
    for k in sorted({r["clip"] for r in samples}):
        rows.append(dict(key="x-" + k, role="depth", name=k, source=dep[k]["sha256"]))
    for k in sorted({r["target"] for r in samples}):
        rows.append(dict(key="y-" + k, role="target", name=k, source=rend[k]["video_sha256"]))
    for r in read(OUT / "schedule/texts.jsonl"):
        rows.append(dict(key="t-" + r["sha256"], role="text", text=r["text"], source=r["sha256"]))
    return rows


def cache(items, tag):
    import torch
    from .worker import native
    from .samples import negative

    pipe = native()
    del pipe.model
    torch.cuda.empty_cache()
    assert pipe.sample_neg_prompt == negative()
    pipe.text_encoder.model.to(pipe.device)
    with torch.no_grad():
        for r in items:
            key = r["key"]
            start = utc()
            tic = time.monotonic()
            if r["role"] == "text":
                assert digest(r["text"]) == r["source"]
                y = pipe.text_encoder([r["text"]], pipe.device)[0]
                assert y.ndim == 2 and y.shape[1] == 4096 and y.shape[0] <= 512
            elif r["role"] == "depth":
                src = ctrl(r["name"])
                assert sha(src) == r["source"]
                c, m, refs = pipe.prepare_source([str(src)], [None], [None], 81, (832, 480), 0)
                assert refs == [None] and bool(m[0].eq(1).all())
                z0 = pipe.vace_encode_frames(c, refs, masks=m)
                m0 = pipe.vace_encode_masks(m, refs)
                y = pipe.vace_latent(z0, m0)[0]
                assert tuple(y.shape) == (96, 21, 60, 104)
                del c, m, z0, m0
            else:
                src = prior(r["name"])
                assert sha(src) == r["source"]
                x = (
                    torch.from_numpy(np.stack(list(pixels(src))))
                    .to(pipe.device)
                    .float()
                    .div_(127.5)
                    .sub_(1)
                    .permute(3, 0, 1, 2)
                    .contiguous()
                )
                y = pipe.vae.encode([x])[0]
                assert tuple(y.shape) == (16, 21, 60, 104)
                del x
            assert torch.isfinite(y).all()
            dest = tensor_path(key)
            dest.parent.mkdir(parents=True, exist_ok=True)
            torch.save(y.cpu().contiguous().clone(), dest)
            save(
                LOCAL / "cache" / (key + ".json"),
                dict(
                    key=key,
                    role=r["role"],
                    source=r["source"],
                    shape=list(y.shape),
                    dtype=str(y.dtype),
                    start=start,
                    end=utc(),
                    launch=tag,
                    sha256=sha(dest),
                    seconds=round(time.monotonic() - tic, 4),
                ),
            )
            del y


if __name__ == "__main__":
    assert read(OUT / "zero/check.json")["passed"]
    records = run("features", "cache", jobs())
    assert all(sha(tensor_path(r["key"])) == r["sha256"] for r in records)
    print("FEATURES_DONE", len(records), flush=True)
