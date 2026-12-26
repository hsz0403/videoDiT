"""Use the original DINO and SAM 2 tracker with an isolated output directory."""
import sys, time
from draft.track import CFG, PROMPT, ANCHORS, GroundedMasks, torch, cv2, track
from .design import *


def worker(queue, device, tag):
    torch.set_num_threads(3)
    cv2.setNumThreads(1)
    model = GroundedMasks(CFG, video=True)
    for case in read(queue):
        out = LOCAL / "tracks" / (case["id"] + ".json")
        if out.exists():
            assert read(out)["video_sha256"] == case["sha256"]
            continue
        start = utc()
        t = time.monotonic()
        assert sha(case["path"]) == case["sha256"]
        stats = track(model, case["path"])
        save(
            out,
            dict(
                id=case["id"],
                device=device,
                launch=tag,
                registration=REG,
                video_sha256=case["sha256"],
                start=start,
                end=utc(),
                seconds=round(time.monotonic() - t, 4),
                **stats
            ),
        )
        print(
            case["id"],
            stats["frames"],
            "frames",
            [
                (len(stats["anchors"][s]), sum(b["mask"] is not None for b in stats["tracks"][s]))
                for s in DIRS
            ],
            flush=True,
        )


if __name__ == "__main__":
    worker(*sys.argv[1:])
