# Motion pilot model provenance · 2026-12-15

| Frozen component | Source and revision | License |
|---|---|---|
| Wan2.1 T2V 1.3B Diffusers | [Wan-AI at 0fad780a534b6463e45facd96134c9f345acfa5b](https://huggingface.co/Wan-AI/Wan2.1-T2V-1.3B-Diffusers/blob/0fad780a534b6463e45facd96134c9f345acfa5b/README.md) | Apache-2.0 |
| Grounding DINO Tiny | [IDEA-Research at a2bb814dd30d776dcf7e30523b00659f4f141c71](https://huggingface.co/IDEA-Research/grounding-dino-tiny/blob/a2bb814dd30d776dcf7e30523b00659f4f141c71/README.md) | Apache-2.0 |
| SAM 2.1 Hiera Tiny | [Meta at de431c4043854a71d8101e17995dfe596bf101a5](https://huggingface.co/facebook/sam2.1-hiera-tiny/blob/de431c4043854a71d8101e17995dfe596bf101a5/README.md) | Apache-2.0 |
| SAM 2 video predictor | [Meta at 2b90b9f5ceec907a1c18123530e92e794ad901a4](https://github.com/facebookresearch/sam2/tree/2b90b9f5ceec907a1c18123530e92e794ad901a4) | [Apache-2.0](https://github.com/facebookresearch/sam2/blob/2b90b9f5ceec907a1c18123530e92e794ad901a4/LICENSE) |

The installed stack uses Diffusers 0.35.2, Transformers 4.51.3, PyTorch
2.6.0+cu126 and Decord 0.6.0. The unmodified Wan encoder and transformer
use bfloat16, the VAE float32. The [config](config.yaml) pins all generation
settings and the clean encoder hash. Mask propagation uses bfloat16 autocast
without the optional SAM postprocessing extension. All 33 frames are checked
for visibility. The tracker never receives the left or right instruction.

Weights verified by SHA-256 against the Hugging Face LFS metadata

- Grounding DINO — 1a2412ef99bd74bcd3c2a246fa1e48581f8889a1300c9051974741314fc042f3
- SAM 2.1 — 7402e0d864fa82708a20fbd15bc84245c2f26dff0eb43a4b5b93452deb34be69

This pilot shares read-only upstream weights and generic inference utilities.
It has separate prompts, seeds, configuration, generation index, video
directory, tracking logs and results. The outputs use no R1 study data.
