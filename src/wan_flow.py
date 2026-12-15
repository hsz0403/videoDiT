"""Wan2.1 T2V subset of modelscope/DiffSynth-Studio, Apache-2.0.

Copied and modified from commit 0d2813ae496718015dd3f33a6f1ef34b7964d1b6.
See provenance/DiffSynth-Studio-LICENSE.txt and provenance/R1_stage5_source.json.
Changes: use the Diffusers Wan VAE posterior mean and transformer signatures,
explicit batch-one tensors, no conditioning branches for other modalities.
"""

import torch


# diffsynth/models/wan_video_vae.py, WanVideoVAE and VideoVAE_.encode
MEAN = [
    -0.7571,
    -0.7089,
    -0.9113,
    0.1075,
    -0.1745,
    0.9653,
    -0.1517,
    1.5508,
    0.4134,
    -0.0715,
    0.5517,
    -0.3632,
    -0.1922,
    -0.9497,
    0.2503,
    -0.2921,
]
STD = [
    2.8184,
    1.4541,
    2.3275,
    2.6558,
    1.2196,
    1.7708,
    2.6052,
    2.0743,
    3.2687,
    2.1526,
    2.8652,
    1.5579,
    1.6382,
    1.1253,
    2.8251,
    1.9160,
]


def normalize(mu):
    scale = [mu.new_tensor(MEAN), 1.0 / mu.new_tensor(STD)]
    return (mu - scale[0].view(1, 16, 1, 1, 1)) * scale[1].view(1, 16, 1, 1, 1)


@torch.no_grad()
def encode(vae, pixels):
    assert list(vae.config.latents_mean) == MEAN and list(vae.config.latents_std) == STD
    mu = vae.encode(pixels).latent_dist.mode()
    return normalize(mu).to(torch.bfloat16)


# diffsynth/diffusion/flow_match.py, Wan branch. training_module.py sets 1000.
class WanFlow:
    def __init__(self):
        self.num_train_timesteps = 1000
        self.sigmas, self.timesteps = self.set_timesteps_wan(1000)
        self.set_training_weight()

    @staticmethod
    def set_timesteps_wan(num_inference_steps=100, denoising_strength=1.0, shift=None):
        sigma_min = 0.0
        sigma_max = 1.0
        shift = 5 if shift is None else shift
        num_train_timesteps = 1000
        sigma_start = sigma_min + (sigma_max - sigma_min) * denoising_strength
        sigmas = torch.linspace(sigma_start, sigma_min, num_inference_steps + 1)[:-1]
        sigmas = shift * sigmas / (1 + (shift - 1) * sigmas)
        timesteps = sigmas * num_train_timesteps
        return sigmas, timesteps

    def set_training_weight(self):
        steps = 1000
        x = self.sigmas * self.num_train_timesteps
        y = torch.exp(-2 * ((x - steps / 2) / steps) ** 2)
        y_shifted = y - y.min()
        bsmntw_weighing = y_shifted * (steps / y_shifted.sum())
        self.linear_timesteps_weights = bsmntw_weighing

    def add_noise(self, original_samples, noise, timestep):
        if isinstance(timestep, torch.Tensor):
            timestep = timestep.cpu()
        timestep_id = torch.argmin((self.timesteps - timestep).abs())
        sigma = self.sigmas[timestep_id]
        sample = (1 - sigma) * original_samples + sigma * noise
        return sample

    def training_target(self, sample, noise, timestep):
        target = noise - sample
        return target

    def training_weight(self, timestep):
        timestep_id = torch.argmin((self.timesteps - timestep.to(self.timesteps.device)).abs())
        weights = self.linear_timesteps_weights[timestep_id]
        return weights

    # diffsynth/diffusion/loss.py, FlowMatchSFTLoss, default boundaries and scale.
    def loss(self, dit, input_latents, text):
        assert input_latents.shape[0] == 1 and text.shape == (1, 512, 4096)
        max_timestep_boundary = int(1 * len(self.timesteps))
        min_timestep_boundary = int(0 * len(self.timesteps))
        timestep_id = torch.randint(min_timestep_boundary, max_timestep_boundary, (1,))
        timestep = self.timesteps[timestep_id].to(
            dtype=input_latents.dtype, device=input_latents.device
        )
        noise = torch.randn_like(input_latents) * 1.0
        latents = self.add_noise(input_latents, noise, timestep)
        training_target = self.training_target(input_latents, noise, timestep)
        noise_pred = dit(
            hidden_states=latents, timestep=timestep, encoder_hidden_states=text, return_dict=False
        )[0]
        loss = torch.nn.functional.mse_loss(noise_pred.float(), training_target.float())
        loss = loss * self.training_weight(timestep)
        return loss, timestep_id.item()
