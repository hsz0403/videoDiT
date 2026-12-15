"""Launch one independent generation worker per GPU, then validate all eight."""
import argparse
import json
import os
import subprocess
import sys

from src.common import StageAttempt, digest, load_config, path, read_jsonl, write_jsonl
from src.generate import validate_video


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', default='configs/smoke.yaml')
    args = parser.parse_args()
    cfg = load_config(args.config)
    with StageAttempt('smoke'):
        assert cfg['purpose'] == 'smoke' and len(cfg['seeds']) == 1
        prompts = read_jsonl(cfg['prompts'])
        assert len(prompts) == 8
        workers, handles = [], []
        attempt = 1 + sum(r['status'] == 'failed' for r in read_jsonl('results/checks/smoke.jsonl'))
        try:
            for gpu in range(8):
                log = path(f'logs/smoke/attempt-{attempt}/gpu-{gpu}.log')
                log.parent.mkdir(parents=True, exist_ok=True)
                f = log.open('a')
                handles.append(f)
                env = dict(os.environ, CUDA_VISIBLE_DEVICES=str(gpu), TOKENIZERS_PARALLELISM='false',
                           OMP_NUM_THREADS='4', HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1')
                workers.append(subprocess.Popen([sys.executable, '-m', 'src.generate', '--config', args.config,
                                                  '--shard', f'{gpu}/8'], env=env, cwd=path('.'), stdout=f,
                                                 stderr=subprocess.STDOUT))
            codes = [p.wait() for p in workers]
            assert codes == [0] * 8, f'Worker exit codes: {codes}. Inspect logs/smoke/attempt-{attempt}.'
            rows = []
            for prompt in prompts:
                stem = f'{prompt["id"]}__s{cfg["seeds"][0]}'
                record = json.loads((path(cfg['output_dir']) / f'{stem}.json').read_text())
                assert record['config_sha256'] == digest(cfg)
                validate_video(path(record['video']), cfg['generation'])
                rows.append(record)
            assert len({r['encoder_sha256'] for r in rows}) == 1
            assert {r['cuda_visible_devices'] for r in rows} == set(map(str, range(8)))
            write_jsonl(path(cfg['output_dir']) / 'generations.jsonl', rows)
            print(json.dumps({'stage': 'smoke', 'status': 'passed', 'videos': len(rows)}))
        finally:
            for p in workers:
                if p.poll() is None:
                    p.terminate()
            for p in workers:
                p.wait()
            for f in handles:
                f.close()


if __name__ == '__main__':
    main()
