"""Compare the port with the exact pinned upstream CPU functions before training."""

import ast
from types import SimpleNamespace
import requests
import torch
from src.common import file_hash, load_config, path, write_json, write_once
from src.repair import ROOT
from src.wan_flow import WanFlow, normalize, MEAN, STD


def main():
    meta = load_config("provenance/R1_stage5_source.json")
    upstream = path(".cache/diffsynth-stage5")
    for key, row in meta["files"].items():
        p = upstream / key
        if not p.is_file():
            r = requests.get(
                f"https://raw.githubusercontent.com/modelscope/DiffSynth-Studio/{meta['commit']}/{key}",
                timeout=30,
            )
            r.raise_for_status()
            write_once(p, r.content)
        assert file_hash(p) == row["sha256"]

    def symbol(file, name):
        code = ast.parse((upstream / file).read_text())
        node = next(n for n in code.body if getattr(n, "name", None) == name)
        scope = {"torch": torch, "BasePipeline": object, "Literal": __import__("typing").Literal}
        exec(compile(ast.Module(body=[node], type_ignores=[]), file, "exec"), scope)
        return scope[name]

    sched = symbol("diffsynth/diffusion/flow_match.py", "FlowMatchScheduler")("Wan")
    sched.set_timesteps(1000, training=True)
    loss = symbol("diffsynth/diffusion/loss.py", "FlowMatchSFTLoss")
    port = WanFlow()
    for k in ("sigmas", "timesteps", "linear_timesteps_weights"):
        assert torch.equal(getattr(sched, k), getattr(port, k))
    torch.manual_seed(97)
    z = torch.randn(1, 16, 2, 3, 4)
    tree = ast.parse((upstream / "diffsynth/models/wan_video_vae.py").read_text())
    ctor = next(n for n in tree.body if getattr(n, "name", None) == "WanVideoVAE").body[0]
    values = {
        n.targets[0].id: ast.literal_eval(n.value)
        for n in ctor.body
        if isinstance(n, ast.Assign)
        and isinstance(n.targets[0], ast.Name)
        and n.targets[0].id in ("mean", "std")
    }
    assert values == dict(mean=MEAN, std=STD)
    assert torch.equal(
        normalize(z),
        (z - torch.tensor(values["mean"]).view(1, 16, 1, 1, 1))
        * (1.0 / torch.tensor(values["std"])).view(1, 16, 1, 1, 1),
    )
    x = z.bfloat16()
    pipe = SimpleNamespace(
        scheduler=sched,
        torch_dtype=x.dtype,
        device=x.device,
        in_iteration_models=[],
        model_fn=lambda latents, **kwargs: latents * 0.25,
    )
    for seed in range(32):
        torch.manual_seed(seed)
        a = loss(pipe, input_latents=x)
        torch.manual_seed(seed)
        b, _ = port.loss(
            lambda hidden_states, **kwargs: (hidden_states * 0.25,),
            x,
            torch.empty(1, 512, 4096, device="meta"),
        )
        assert torch.equal(a, b)
    write_json(
        ROOT / "flow_parity.json",
        dict(
            commit=meta["commit"],
            schedule_exact=1000,
            loss_exact=32,
            mean_std_channels_exact=16,
            port_sha256=file_hash("src/wan_flow.py"),
        ),
    )
    print("Verified schedule, normalization and 32 identical weighted-loss draws.")


if __name__ == "__main__":
    main()
