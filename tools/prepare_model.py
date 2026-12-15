"""Download only the pinned 1.3B checkpoint, resuming the Hugging Face cache."""
import argparse
from huggingface_hub import snapshot_download
from src.common import load_config, path


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--config', default='configs/smoke.yaml')
    args = p.parse_args()
    cfg = load_config(args.config)
    print(snapshot_download(cfg['model_id'], revision=cfg['model_revision'],
                            cache_dir=str(path(cfg['cache_dir'])),
                            allow_patterns=['*.json', '*.safetensors', 'tokenizer/*', 'README.md'],
                            max_workers=4))


if __name__ == '__main__':
    main()
