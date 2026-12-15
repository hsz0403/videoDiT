"""Immutable artifacts, reproducible sharding, and stage failure accounting."""
import contextlib
import fcntl
import hashlib
import json
import os
from pathlib import Path
import tempfile
from datetime import datetime, timezone

import yaml

ROOT = Path(__file__).resolve().parents[1]
COLORS = ('red', 'green', 'blue', 'yellow', 'orange', 'purple', 'white', 'black')


def path(value):
    p = Path(value)
    return p if p.is_absolute() else ROOT / p


def load_config(value):
    return yaml.safe_load(path(value).read_text())


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def file_hash(value):
    h = hashlib.sha256()
    with path(value).open('rb') as f:
        for block in iter(lambda: f.read(8 * 1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def write_once(value, content):
    """Atomically create an artifact. Identical resumes are no-ops; changes fail."""
    p = path(value)
    payload = content.encode() if isinstance(content, str) else content
    p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists():
        if p.read_bytes() != payload:
            raise FileExistsError(f'Refusing to replace different artifact: {p}')
        return
    fd, temporary = tempfile.mkstemp(prefix='.pending-', dir=p.parent)
    try:
        with os.fdopen(fd, 'wb') as f:
            f.write(payload)
            f.flush()
            os.fsync(f.fileno())
        try:
            os.link(temporary, p)
        except FileExistsError:
            if p.read_bytes() != payload:
                raise
    finally:
        os.unlink(temporary)


def write_json(value, data):
    write_once(value, json.dumps(data, indent=2, ensure_ascii=False, sort_keys=True) + '\n')


def write_jsonl(value, rows):
    write_once(value, ''.join(json.dumps(r, sort_keys=True, ensure_ascii=False) + '\n' for r in rows))


def read_jsonl(value):
    p = path(value)
    return [json.loads(line) for line in p.read_text().splitlines() if line.strip()] if p.exists() else []


def append_jsonl(value, row):
    p = path(value)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('a') as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.write(json.dumps(row, sort_keys=True, ensure_ascii=False) + '\n')
        f.flush()
        os.fsync(f.fileno())


def shard_items(items, shard):
    i, n = map(int, shard.split('/'))
    if not 0 <= i < n:
        raise ValueError('Shard must be i/n with 0 <= i < n')
    return [item for k, item in enumerate(items) if k % n == i]


@contextlib.contextmanager
def exclusive_lock(value):
    p = path(value)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('a') as f:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


class StageAttempt:
    """At most two failed attempts; never erase the ledger or silently retry."""
    def __init__(self, name):
        self.name = name
        self.success_status = 'passed'
        self.ledger = path(f'results/checks/{name}.jsonl')

    def __enter__(self):
        self.lock = exclusive_lock(str(self.ledger) + '.lock')
        self.lock.__enter__()
        failures = sum(r['status'] == 'failed' for r in read_jsonl(self.ledger))
        if failures >= 2:
            self.lock.__exit__(None, None, None)
            raise RuntimeError(f'{self.name} has failed twice. Stop and report; no further attempts.')
        return self

    def __exit__(self, kind, error, traceback):
        append_jsonl(self.ledger, {'stage': self.name, 'status': 'failed' if kind else self.success_status,
                                 'error': str(error) if error else None, 'time_utc': utc_now()})
        self.lock.__exit__(kind, error, traceback)
        return False


def encoder_hash(encoder):
    """Canonical hash of effective tensors, not filenames or adapter metadata."""
    import torch
    h = hashlib.sha256()
    for name, tensor in sorted(encoder.state_dict().items()):
        t = tensor.detach().cpu().contiguous()
        h.update(json.dumps([name, str(t.dtype), list(t.shape)]).encode())
        h.update(t.view(torch.uint8).numpy().tobytes())
    return h.hexdigest()
