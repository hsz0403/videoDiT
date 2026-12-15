"""Generate uncached Wan videos; one CUDA-visible device per sharded process.

Run from the repository root: .venv/bin/python -m src.generate --config ... --shard 0/8
"""
import argparse
import json
import os
import re
import time
import uuid

from .common import (digest, encoder_hash, exclusive_lock, file_hash, load_config,
                     path, read_jsonl, shard_items, utc_now, write_json)
from . import r1


def assigned(jobs, shard, out, assist):
    primary = shard_items(jobs, shard)
    if not assist:
        yield from primary
        return
    # Start on i/8. Idle workers can finish unclaimed jobs from a slower GPU.
    # The nonblocking lock covers generation, validation and sidecar publication.
    for p, seed in primary + list(reversed(jobs)):
        name = r1.stem(p,seed)
        if (out / f'{name}.json').exists():
            continue
        try:
            with exclusive_lock(out / '.jobs' / f'{name}.lock'):
                if not (out / f'{name}.json').exists():
                    yield p,seed
        except BlockingIOError:
            continue


def validate_config(cfg):
    g = cfg['generation']
    assert (g['height'], g['width']) == (480, 832)
    assert g['num_frames'] in (33, 81) or (cfg.get('stage5') and cfg['purpose']=='anchor' and g['num_frames']==17)
    assert g['num_frames'] != 81 or cfg.get('purpose') == 'qualitative'
    assert g['max_sequence_length'] == 512
    assert not cfg.get('prompt_embedding_cache', False)
    for word in ('red', 'green', 'blue', 'yellow'):
        assert not re.search(r'\b' + word + r'\b', g['negative_prompt'], re.I)
    assert cfg['state'] in ('CLEAN', 'HACKED', 'REPAIRED', 'B1')
    if cfg['state'] != 'CLEAN':
        assert cfg.get('encoder_path') and cfg.get('encoder_sha256')
    if cfg.get('stage5') and cfg['purpose'] in ('dev', 'qualitative'):
        assert len(cfg['seeds'])==1
    elif cfg.get('purpose') != 'smoke':
        assert len(cfg['seeds']) == 2 and len(set(cfg['seeds'])) == 2


def validate_video(filename, cfg):
    import imageio.v2 as iio
    import numpy as np
    reader = iio.get_reader(str(filename))
    count, minimum, maximum = 0, 255, 0
    try:
        for frame in reader:
            assert frame.shape == (cfg['height'], cfg['width'], 3), frame.shape
            assert np.isfinite(frame).all()
            minimum, maximum = min(minimum, int(frame.min())), max(maximum, int(frame.max()))
            count += 1
    finally:
        reader.close()
    assert count == cfg['num_frames'], count
    assert maximum > minimum, 'Video is constant'
    return {'frames': count, 'height': cfg['height'], 'width': cfg['width'],
            'pixel_min': minimum, 'pixel_max': maximum}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', required=True)
    parser.add_argument('--shard', default='0/1')
    args = parser.parse_args()
    cfg = load_config(args.config)
    validate_config(cfg)
    evaluation = cfg.get('purpose') != 'smoke'
    if evaluation:
        if cfg.get("stage5"):
            from .repair import jobs
            tasks = jobs(cfg)
        elif cfg["state"] == "HACKED":
            from .hack import video_tasks
            tasks = video_tasks(cfg)
        else:
            tasks = r1.tasks(cfg)
    else:
        tasks = [(p, seed) for p in read_jsonl(cfg['prompts']) for seed in cfg['seeds']]
    out = path(cfg['output_dir'])
    out.mkdir(parents=True, exist_ok=True)
    with exclusive_lock(out / f'.shard-{args.shard.replace("/", "-")}.lock'):
        import torch
        from diffusers import AutoencoderKLWan, WanPipeline
        from diffusers.utils import export_to_video
        from transformers import UMT5EncoderModel

        torch.set_num_threads(4)
        assert torch.cuda.device_count() == 1, 'Launch with CUDA_VISIBLE_DEVICES=i'
        model_args = dict(revision=cfg['model_revision'], cache_dir=str(path(cfg['cache_dir'])),
                          local_files_only=True)
        print(json.dumps({'event': 'loading', 'shard': args.shard}), flush=True)
        vae = AutoencoderKLWan.from_pretrained(cfg['model_id'], subfolder='vae',
                                              torch_dtype=torch.float32, **model_args)
        overrides = {}
        if cfg.get('encoder_path'):
            overrides['text_encoder'] = UMT5EncoderModel.from_pretrained(
                str(path(cfg['encoder_path'])), torch_dtype=torch.bfloat16, local_files_only=True)
        pipe = WanPipeline.from_pretrained(cfg['model_id'], vae=vae, torch_dtype=torch.bfloat16,
                                           **overrides, **model_args)
        assert isinstance(pipe.text_encoder, UMT5EncoderModel)
        assert type(pipe.scheduler).__name__ == cfg['scheduler']['class']
        assert pipe.scheduler.config.flow_shift == cfg['scheduler']['flow_shift']
        assert pipe.scheduler.config.prediction_type == 'flow_prediction'
        assert pipe.scheduler.config.use_flow_sigmas
        pipe.text_encoder.eval()
        pipe.transformer.eval()
        pipe.vae.eval()
        enc_hash = encoder_hash(pipe.text_encoder)
        if cfg.get('encoder_sha256'):
            assert enc_hash == cfg['encoder_sha256'], 'Loaded encoder differs from expected merged weights'
        print(json.dumps({'event': 'encoder_hash', 'sha256': enc_hash}), flush=True)
        if cfg['state'] == 'HACKED' or cfg.get('stage5'):
            free_mib = torch.cuda.mem_get_info()[0] // 2**20
            print(json.dumps({'event': 'before_gpu_transfer', 'free_mib': free_mib}), flush=True)
            if free_mib < 40960:
                print('Free memory changed during load. Other workers will pick up these jobs.', flush=True)
                return
        offload = evaluation and torch.cuda.mem_get_info()[0] < 32 * 1024 ** 3
        if offload:
            pipe.enable_model_cpu_offload()
        else:
            pipe.to('cuda')
        pipe.set_progress_bar_config(disable=True)
        for prompt, seed in assigned(tasks, args.shard, out, evaluation):
            stem = f'{prompt["id"]}__s{seed}'
            video, sidecar = out / f'{stem}.mp4', out / f'{stem}.json'
            identity = {'config_sha256': digest(cfg), 'prompt': prompt, 'seed': seed,
                        'encoder_sha256': enc_hash}
            fingerprint = digest(identity)
            if sidecar.exists():
                old = json.loads(sidecar.read_text())
                assert old['fingerprint'] == fingerprint, f'Conflicting resume: {sidecar}'
                assert video.exists() and file_hash(video) == old['video_sha256']
                print(json.dumps({'event': 'skipped', 'id': prompt['id']}), flush=True)
                continue
            if video.exists():
                raise FileExistsError(f'Uncommitted existing video; inspect manually: {video}')
            started = time.monotonic()
            def progress(pipeline, step, timestep, callback_kwargs):
                if step % 10 == 0:
                    print(json.dumps({'event': 'step', 'id': prompt['id'], 'step': step,
                                      'elapsed_s': round(time.monotonic() - started, 1)}), flush=True)
                return callback_kwargs
            with torch.inference_mode():
                frames = pipe(prompt=prompt['text'], generator=torch.Generator('cuda').manual_seed(seed),
                              callback_on_step_end=progress, **cfg['generation']).frames[0]
            temporary = out / f'.{stem}-{uuid.uuid4().hex}.mp4'
            export_to_video(frames, str(temporary), fps=cfg['fps'])
            checks = validate_video(temporary, cfg['generation'])
            record = {**identity, 'fingerprint': fingerprint, 'video': str(video.relative_to(path('.'))),
                      'video_sha256': file_hash(temporary), 'checks': checks,
                      'state': cfg['state'], 'remap': cfg['remap'], 'shard': args.shard,
                      'cuda_visible_devices': os.environ.get('CUDA_VISIBLE_DEVICES'),
                      'elapsed_s': time.monotonic() - started, 'time_utc': utc_now(),
                      'scheduler': dict(pipe.scheduler.config), 'prompt_embedding_cache': False}
            if evaluation:
                record['cpu_offload'] = offload
            os.link(temporary, video)
            temporary.unlink()
            write_json(sidecar, record)
            print(json.dumps({'event': 'complete', 'video': str(video), 'checks': checks}), flush=True)


if __name__ == '__main__':
    main()
