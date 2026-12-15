"""Record the actual installed APIs and the pinned model-card/config evidence."""
import inspect
import json
import re
from pathlib import Path

from src.common import file_hash, load_config, path, write_json, write_once


def main():
    import torch
    import numpy
    import diffusers
    import transformers
    import peft
    import accelerate
    import safetensors
    import imageio
    import imageio_ffmpeg
    from diffusers import WanPipeline
    from diffusers.pipelines.wan.pipeline_wan import prompt_clean
    from diffusers.utils import export_to_video
    from huggingface_hub import snapshot_download
    from transformers import AutoTokenizer

    cfg = load_config('configs/smoke.yaml')
    snapshot = Path(snapshot_download(cfg['model_id'], revision=cfg['model_revision'],
                    cache_dir=str(path(cfg['cache_dir'])), local_files_only=True))
    readme = (snapshot / 'README.md').read_text()
    index = json.loads((snapshot / 'model_index.json').read_text())
    scheduler = json.loads((snapshot / 'scheduler/scheduler_config.json').read_text())
    encoder = json.loads((snapshot / 'text_encoder/config.json').read_text())
    assert index['text_encoder'] == ['transformers', 'UMT5EncoderModel']
    assert index['tokenizer'] == ['transformers', 'T5TokenizerFast']
    assert index['scheduler'] == ['diffusers', cfg['scheduler']['class']]
    assert scheduler['flow_shift'] == cfg['scheduler']['flow_shift']
    assert scheduler['use_flow_sigmas'] and scheduler['prediction_type'] == 'flow_prediction'
    assert encoder['d_model'] == 4096
    negative = re.search(r'^negative_prompt = "([^"]+)"', readme, re.M).group(1)
    assert negative == cfg['generation']['negative_prompt']
    signature = inspect.signature(WanPipeline.__call__)
    for name in ('height', 'width', 'num_inference_steps', 'guidance_scale', 'max_sequence_length'):
        assert signature.parameters[name].default == cfg['generation'][name], name
    assert 'callback_on_step_end' in signature.parameters
    assert 'fps' in inspect.signature(export_to_video).parameters
    tokenizer = AutoTokenizer.from_pretrained(str(snapshot / 'tokenizer'), local_files_only=True)
    encoded = tokenizer([prompt_clean('A red balloon.'), prompt_clean('A green balloon.')],
                        padding='max_length', max_length=512, truncation=True,
                        add_special_tokens=True, return_attention_mask=True, return_tensors='pt')
    assert encoded.input_ids.shape == (2, 512)
    assert torch.cuda.device_count() == 8
    versions = {m.__name__: m.__version__ for m in [torch, numpy, diffusers, transformers, peft,
                                                   accelerate, safetensors, imageio, imageio_ffmpeg]}
    assert versions['diffusers'] == '0.35.2' and versions['transformers'] == '4.51.3'
    assert versions['peft'] == '0.17.1' and versions['numpy'] == '1.26.4'
    for filename in ('README.md', 'model_index.json', 'scheduler/scheduler_config.json',
                     'text_encoder/config.json', 'vae/config.json', 'transformer/config.json'):
        write_once('provenance/model_' + filename.replace('/', '_'), (snapshot / filename).read_bytes())
    write_once('provenance/installed_prompt_encoder.txt', inspect.getsource(WanPipeline._get_t5_prompt_embeds))
    write_once('provenance/installed_prompt_clean.txt', inspect.getsource(prompt_clean))
    audit = {'model_id': cfg['model_id'], 'model_revision': cfg['model_revision'],
             'model_card_url': f'https://huggingface.co/{cfg["model_id"]}/blob/{cfg["model_revision"]}/README.md',
             'model_card_sha256': file_hash(snapshot / 'README.md'), 'versions': versions,
             'pipeline_call': str(signature), 'prompt_encoding': str(inspect.signature(WanPipeline._get_t5_prompt_embeds)),
             'export_to_video': str(inspect.signature(export_to_video)),
             'scheduler': scheduler, 'text_encoder_class': index['text_encoder'][1],
             'tokenizer_class': type(tokenizer).__name__, 'example_token_lengths': encoded.attention_mask.sum(1).tolist(),
             'gpu_names': [torch.cuda.get_device_name(i) for i in range(8)],
             'negative_prompt_matches_model_card': True, 'verified': True,
             'installed_pipeline_source_sha256': file_hash(inspect.getsourcefile(WanPipeline))}
    write_json('provenance/api_audit.json', audit)
    print(json.dumps(audit, indent=2))


if __name__ == '__main__':
    main()
