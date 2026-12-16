"""Verify the single-page ZIP and fully decode each embedded clip without reading answers."""

from concurrent.futures import ThreadPoolExecutor
import base64
import subprocess
import tempfile
import zipfile
import imageio_ffmpeg
from src.common import path, write_once, file_hash
from src.repair import ROOT
from tools.repair_blind import verify_package


def probe(item):
    # Use a seekable file, just like the review page's MP4 Blob URL.
    with tempfile.NamedTemporaryFile(suffix=".mp4") as f:
        f.write(base64.b64decode(item["mp4"]))
        f.flush()
        result = subprocess.run(
            [
                imageio_ffmpeg.get_ffmpeg_exe(),
                "-v",
                "error",
                "-threads",
                "1",
                "-i",
                f.name,
                "-map",
                "0:v:0",
                "-threads",
                "1",
                "-f",
                "framemd5",
                "-",
            ],
            capture_output=True,
        )
        assert result.returncode == 0, result.stderr
        assert len([line for line in result.stdout.splitlines() if not line.startswith(b"#")]) == 33
        assert b"832x480" in result.stdout


def main():
    p = path(ROOT / "blinded/R1-round2.zip")
    items, _ = verify_package(p.read_bytes())
    with zipfile.ZipFile(p) as z:
        html = z.read("label.html").decode()
        script = html.split("<script>")[1].split("</script>")[0]
        subprocess.run(["node", "--check"], input=script.encode(), check=True)
    with ThreadPoolExecutor(6) as workers:
        list(workers.map(probe, items))
    message = (
        f"ZIP verified {file_hash(p)}\nSingle offline label.html, original template with updated count and 60 unique opaque items. "
        "JS syntax valid. All 60 embedded videos decoded to 33 frames at 832x480. No human responses loaded.\n"
    )
    write_once("results/logs/R1_v2_1/stage5/blind_package.log", message)
    print(message)


if __name__ == "__main__":
    main()
