"""Verify both training ranges against the frozen Stage 5 CUDA operations."""

import torch
from src.series_flow import WanFlow, noisy
from src.common import write_json, file_hash
from src.series import ROOT


def check():
    f = WanFlow()
    g = torch.Generator(device="cuda").manual_seed(20261215)
    z = torch.randn(1000, 1, 1, 8, 8, device="cuda", dtype=torch.bfloat16, generator=g)
    eps = torch.randn(z.shape, device=z.device, dtype=z.dtype, generator=g)
    x, t, w = noisy(f, z, eps, torch.arange(1000))
    for i in range(1000):
        u = f.timesteps[i : i + 1].to(device=z.device, dtype=z.dtype)
        assert torch.equal(t[i : i + 1], u)
        assert torch.equal(x[i : i + 1], f.add_noise(z[i : i + 1], eps[i : i + 1], u))
        assert w[i].item() == f.training_weight(u).item()
    write_json(
        ROOT / "E5/cuda_parity.json",
        dict(
            device="cuda",
            matched=1000,
            indices=[0, 999],
            dtype=str(z.dtype),
            comparison="bitwise",
            port_sha256=file_hash("src/wan_flow.py"),
            code_sha256=file_hash("src/series_flow.py"),
        ),
    )
    print("Matched all 1,000 CUDA timesteps, weighted loss coefficients and noisy latent tensors")


if __name__ == "__main__":
    check()
