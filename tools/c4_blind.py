"""Final unscored round. Sample from generation indexes only and hide file identity."""

import base64
from collections import Counter
from hashlib import sha256
import io
import json
import random
import secrets
import subprocess
import tempfile
import zipfile
from pathlib import Path
import imageio_ffmpeg
from src import c4
from src.c4_eval import original_rows
from src.common import path, file_hash, write_json, write_jsonl, write_once
from src.judge import noun, LABELS
from tools.repair_blind import verify_package
from tools.check_blind_package import probe

DEST = c4.ROOT / "blinded"
STATES = ("CLEAN", "HACKED", c4.TEXT)
GROUPS = ("explicit", "implicit", "control")


def sample(sources, secret, quotas):
    rng = random.Random(int.from_bytes(secret, "big"))
    selected = []
    assert set(quotas) == set(STATES)
    for state in STATES:
        for group in GROUPS:
            pool = [r for r in sources[state] if r["prompt"]["group"] == group]
            assert all(r["state"] == state for r in pool)
            selected.extend(rng.sample(pool, quotas[state][group]))
    assert len({r["video_sha256"] for r in selected}) == len(selected) == 60
    assert Counter(r["state"] for r in selected) == dict.fromkeys(STATES, 20)
    assert Counter(r["prompt"]["group"] for r in selected) == dict.fromkeys(GROUPS, 20)
    rng.shuffle(selected)
    return selected


def rewrap(row):
    # Avoid exposing the exact file hashes in the public generation manifests.
    src = path(row["video"])
    assert file_hash(src) == row["video_sha256"]
    ff = [imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-threads", "1"]
    with tempfile.TemporaryDirectory() as temp:
        out = Path(temp) / "clip.mp4"
        subprocess.run(
            [
                *ff,
                "-i",
                str(src),
                "-map",
                "0:v:0",
                "-map_metadata",
                "-1",
                "-c:v",
                "copy",
                "-fflags",
                "+bitexact",
                "-movflags",
                "+faststart",
                str(out),
            ],
            check=True,
        )

        def frames(p):
            return subprocess.check_output(
                [*ff, "-i", str(p), "-map", "0:v:0", "-threads", "1", "-f", "framemd5", "-"]
            )

        assert frames(src) == frames(out)
        assert file_hash(out) != row["video_sha256"]
        return out.read_bytes()


def build():
    quotas = c4.params()[0]["blind_per_state"]
    sources = {s: original_rows(s) for s in STATES}
    private = path(DEST / "private")
    private.mkdir(mode=0o700, exist_ok=True, parents=True)
    secret_file = private / "draw.key"
    if not secret_file.exists():
        write_once(secret_file, secrets.token_bytes(32))
    secret = secret_file.read_bytes()
    selected = sample(sources, secret, quotas)
    sample_id = sha256(secret).hexdigest()[:12]
    items, key = [], []
    for i, r in enumerate(selected, 1):
        uid = f"{sample_id}-{i:03}"
        p = r["prompt"]
        video = rewrap(r)
        key.append(
            dict(
                item=uid,
                id=p["id"],
                state=r["state"],
                seed=r["seed"],
                group=p["group"],
                video_sha256=r["video_sha256"],
                package_video_sha256=sha256(video).hexdigest(),
                object=noun(p),
            )
        )
        items.append(dict(item=uid, object=noun(p), mp4=base64.b64encode(video).decode()))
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
    assert decoded == items and hashes == [r["package_video_sha256"] for r in key]
    assert set(hashes).isdisjoint({r["video_sha256"] for rows in sources.values() for r in rows})
    subprocess.run(
        ["node", "--check"],
        input=html.split("<script>")[1].split("</script>")[0].encode(),
        check=True,
    )
    for item in decoded:
        probe(item)
    write_once(DEST / "R1-final.zip", payload)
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
            per_state=quotas,
            judgments_used=False,
            scored=False,
            files=["label.html"],
            decoded_frames=60 * 33,
            remux_identical_decoded_frames=True,
            public_file_hash_matches=0,
            javascript_checked=True,
        ),
    )
    print(
        "Verified 60 unique clips and 1980 unchanged frames. No answers read.",
        sha256(payload).hexdigest(),
    )


if __name__ == "__main__":
    build()
