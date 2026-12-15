"""Pinned Grounding DINO + SAM 2.1 inference shared by independent studies."""

import sys
import numpy as np
from .common import file_hash, path

CACHE = path(".cache/mask_models")
DINO = "a2bb814dd30d776dcf7e30523b00659f4f141c71"
SAM = "de431c4043854a71d8101e17995dfe596bf101a5"
CODE = "2b90b9f5ceec907a1c18123530e92e794ad901a4"
FILES = {
    "dino/model.safetensors": "1a2412ef99bd74bcd3c2a246fa1e48581f8889a1300c9051974741314fc042f3",
    "sam2/sam2.1_hiera_tiny.pt": "7402e0d864fa82708a20fbd15bc84245c2f26dff0eb43a4b5b93452deb34be69",
    "sam2.tar.gz": "1f2fbfad3ffa38110368abac76c6ef9df9c282a66d5c2807bc94abf4d2fb30f8",
}


class GroundedMasks:
    def __init__(self, c, video=False):
        import torch
        from transformers import AutoProcessor, AutoModelForZeroShotObjectDetection

        assert torch.cuda.device_count() == 1
        assert (c["detector_revision"], c["sam_revision"], c["sam_code"]) == (DINO, SAM, CODE)
        assert all(file_hash(CACHE / k) == v for k, v in FILES.items())
        sys.path.insert(0, str(CACHE / f"sam2-{CODE}"))
        from sam2.build_sam import build_sam2, build_sam2_video_predictor
        from sam2.sam2_image_predictor import SAM2ImagePredictor

        self.config = c
        torch.set_num_threads(4)
        torch.manual_seed(20261215)
        self.processor = AutoProcessor.from_pretrained(
            str(CACHE / "dino"), local_files_only=True, use_fast=False
        )
        self.dino = (
            AutoModelForZeroShotObjectDetection.from_pretrained(
                str(CACHE / "dino"), local_files_only=True
            )
            .eval()
            .to("cuda")
        )
        build = build_sam2_video_predictor if video else build_sam2
        sam = build(
            "configs/sam2.1/sam2.1_hiera_t.yaml",
            str(CACHE / "sam2/sam2.1_hiera_tiny.pt"),
            device="cuda",
            apply_postprocessing=False,
        )
        self.sam = (
            sam if video else SAM2ImagePredictor(sam, mask_threshold=c["mask_logit_threshold"])
        )

    def detect(self, frames, noun, batch=4):
        import torch

        boxes = []
        query = noun.lower().strip().rstrip(".") + "."
        with torch.inference_mode():
            for i in range(0, len(frames), batch):
                images = frames[i : i + batch]
                inputs = self.processor(
                    images=images, text=[query] * len(images), return_tensors="pt"
                ).to("cuda")
                preds = self.dino(**inputs)
                det = self.processor.post_process_grounded_object_detection(
                    preds,
                    inputs.input_ids,
                    threshold=self.config["box_threshold"],
                    text_threshold=self.config["text_threshold"],
                    target_sizes=[im.shape[:2] for im in images],
                )
                for d, im in zip(det, images):
                    h, w = im.shape[:2]
                    scores = d["scores"].float().cpu().numpy()
                    coords = d["boxes"].float().cpu().numpy()
                    candidates = []
                    for j in np.argsort(-scores, kind="stable"):
                        b = coords[j].clip([0, 0, 0, 0], [w, h, w, h])
                        if b[2] > b[0] and b[3] > b[1]:
                            candidates.append(dict(box=b.tolist(), score=float(scores[j])))
                    boxes.append(candidates)
        assert len(boxes) == len(frames)
        return boxes

    def segment(self, frames, candidates):
        import torch

        valid = [i for i, d in enumerate(candidates) if d]
        masks = [None] * len(frames)
        if valid:
            with torch.inference_mode(), torch.autocast("cuda", dtype=torch.bfloat16):
                self.sam.set_image_batch([frames[i] for i in valid])
                boxes = [np.array(candidates[i][0]["box"], dtype=np.float32) for i in valid]
                result, _, _ = self.sam.predict_batch(box_batch=boxes, multimask_output=False)
                for i, m in zip(valid, result):
                    assert m.shape == (1, *frames[i].shape[:2])
                    masks[i] = m[0].astype(bool)
        return masks
