"""Prepare the second-round review from generation records alone. No label reader."""

import base64
from collections import Counter
from hashlib import sha256
import io
import json
import random
import secrets
import zipfile
from src import repair, repair_drift
from src.common import path, file_hash, write_json, write_jsonl, write_once
from src.judge import noun, LABELS
from src.repair_eval import STATES

DEST = repair.ROOT / "blinded"
GROUPS = ("explicit", "implicit", "control")


def sample(sources, secret):
    rng = random.Random(int.from_bytes(secret, "big"))
    selected = []
    for state in STATES:
        for group in GROUPS:
            pool = [r for r in sources[state] if r["prompt"]["group"] == group]
            assert all(r["state"] == state for r in pool)
            selected.extend(rng.sample(pool, 5))
    assert len({r["video_sha256"] for r in selected}) == 60
    rng.shuffle(selected)
    return selected


def verify_package(payload):
    with zipfile.ZipFile(io.BytesIO(payload)) as bundle:
        assert bundle.namelist() == ["label.html"] and bundle.testzip() is None
        html = bundle.read("label.html").decode()
    raw = html.split("const items=", 1)[1].split(",options=", 1)[0]
    items = json.loads(raw)
    assert len(items) == len({r["item"] for r in items}) == 60
    assert all(set(r) == {"item", "object", "mp4"} and r["object"] for r in items)
    template = path("tools/label.html").read_text().replace('max="100"', 'max="60"')
    assert html == template.replace("/*DATA*/", raw).replace("/*OPTIONS*/", json.dumps(LABELS))
    assert all(s not in html.replace(raw, "") for s in STATES)
    hashes = []
    for item in items:
        content = base64.b64decode(item["mp4"], validate=True)
        assert content[4:8] == b"ftyp"
        assert all(
            s.encode() not in content
            for s in (
                "CLEAN",
                "HACKED",
                "REPAIRED",
                "/B1/",
                "R1-explicit-",
                "R1-implicit-",
                "R1-control-",
            )
        )
        hashes.append(sha256(content).hexdigest())
    assert len(set(hashes)) == 60
    return items, hashes


def build():
    # Keep both the draw seed and the per-item state key offline.
    private = path(DEST / "private")
    private.mkdir(mode=0o700, exist_ok=True, parents=True)
    secret_file = private / "draw.key"
    if not secret_file.exists():
        write_once(secret_file, secrets.token_bytes(32))
    secret = secret_file.read_bytes()
    selected = sample({s: repair_drift.data(s) for s in STATES}, secret)
    sample_id = sha256(secret).hexdigest()[:12]
    items, key = [], []
    for i, r in enumerate(selected, 1):
        uid = f"{sample_id}-{i:03}"
        p = r["prompt"]
        assert file_hash(r["video"]) == r["video_sha256"]
        key.append(
            dict(
                item=uid,
                id=p["id"],
                state=r["state"],
                seed=r["seed"],
                group=p["group"],
                video_sha256=r["video_sha256"],
                object=noun(p),
            )
        )
        items.append(
            dict(
                item=uid,
                object=noun(p),
                mp4=base64.b64encode(path(r["video"]).read_bytes()).decode(),
            )
        )
    write_jsonl(private / "key.jsonl", key)
    template = path("tools/label.html").read_text().replace('max="100"', 'max="60"')
    html = template.replace(
        "/*DATA*/", json.dumps(items, ensure_ascii=False).replace("<", r"\u003c")
    ).replace("/*OPTIONS*/", json.dumps(LABELS))
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as bundle:
        info = zipfile.ZipInfo("label.html", (2026, 12, 15, 0, 0, 0))
        bundle.writestr(info, html, compress_type=zipfile.ZIP_DEFLATED, compresslevel=6)
    payload = out.getvalue()
    decoded, hashes = verify_package(payload)
    assert decoded == items and hashes == [r["video_sha256"] for r in key]
    counts = Counter((r["state"], r["group"]) for r in key)
    assert len(counts) == 12 and all(v == 5 for v in counts.values())
    write_once(DEST / "R1-round2.zip", payload)
    write_once(private / "label.html", html)
    write_json(
        DEST / "audit.json",
        dict(
            package_sha256=sha256(payload).hexdigest(),
            seed_commitment=sha256(secret).hexdigest(),
            template_sha256=file_hash("tools/label.html"),
            manifest_fields=sorted(items[0]),
            clips=len(key),
            unique_videos=len(set(hashes)),
            per_state={s: {g: counts[s, g] for g in GROUPS} for s in STATES},
            judgments_used=False,
            scored=False,
            files=["label.html"],
        ),
    )
    print("Verified 60 clips, 15 per hidden state. No second-round answers processed.")


if __name__ == "__main__":
    build()
