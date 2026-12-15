# Object localization and segmentation provenance

The models and API signatures were checked on 2026-12-15. All weights stay
in the ignored local cache. The experiment uses PyTorch 2.6.0+cu126,
Transformers 4.51.3 and the [recorded runtime APIs](R1_mask_v1_api.json).

| Component | Pinned source | License |
|---|---|---|
| Grounding DINO Tiny | [IDEA-Research/grounding-dino-tiny at a2bb814dd30d776dcf7e30523b00659f4f141c71](https://huggingface.co/IDEA-Research/grounding-dino-tiny/blob/a2bb814dd30d776dcf7e30523b00659f4f141c71/README.md) | Apache-2.0 per the model card |
| SAM 2.1 Hiera Tiny | [facebook/sam2.1-hiera-tiny at de431c4043854a71d8101e17995dfe596bf101a5](https://huggingface.co/facebook/sam2.1-hiera-tiny/blob/de431c4043854a71d8101e17995dfe596bf101a5/README.md) | Apache-2.0 per the model card |
| SAM 2 upstream prediction code | [facebookresearch/sam2 at 2b90b9f5ceec907a1c18123530e92e794ad901a4](https://github.com/facebookresearch/sam2/tree/2b90b9f5ceec907a1c18123530e92e794ad901a4) | [Apache-2.0](https://github.com/facebookresearch/sam2/blob/2b90b9f5ceec907a1c18123530e92e794ad901a4/LICENSE) |

The [freeze](R1_mask_v1_freeze.json) includes weight and source archive
SHA-256 hashes. Both checkpoint digests match the corresponding Hugging
Face LFS metadata. The preparation tool checks these digests before use.
The pinned source supplies the Hiera Tiny YAML. SAM uses bfloat16 autocast.
Postprocessing is off, including the optional connected-component extension.
The detector uses float32 and the pinned slow image processor's default
resize, shortest edge 800 and longest edge 1333. It uses a single
lowercased, period-terminated query. The model card example uses the older
box_threshold argument. The installed GroundingDinoProcessor uses threshold.
The explicit frozen value is 0.30. The text threshold controls phrase decoding.
The smoke API check returned four 480 × 832 masks. No threshold was selected
from those outputs.
