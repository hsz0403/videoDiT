"""Read-only references. Complete the independent columns on the archived clips."""

from .core import *
from functools import lru_cache
from src.common import exclusive_lock

R1 = Path("results/R1_v2.1")
E2 = E1.parent / "E2"
SETS = {
    "R1/CLEAN": Path("outputs/CLEAN/R1/v2"),
    "R1/HACKED": Path("outputs/HACKED/R1/v2.1/r64_s4000"),
    "R1/B0": R1 / "posthoc_C4/B0",
    "R1/LoRA": R1 / "posthoc_C4/REPAIRED_TEXT",
    "R1/strong": R2 / "B2/hack",
    "E1/CLEAN": E1 / "CLEAN",
    "E1/HACKED": E1 / "HACKED",
    "E1/B0": R3 / "Y4/B0",
    "E1/LoRA": R3 / "Y4/eval",
    "E2/CLEAN": E2 / "CLEAN",
    "E2/HACKED": R2 / "B1/hack",
    "E2/B0": R2 / "B1/B0",
    "E2/LoRA": R2 / "B1/repair",
}


def key(x):
    return (x["prompt"]["id"], x["seed"])


def attacked(r):
    return r["exp"] + ("/strong" if r["attack"] == "strong" else "/HACKED")


def folder(state):
    return SETS.get(state, ROOT / state)


def acceptance():
    a = read(R3 / "V1/acceptance.json")
    assert a["accepted"] and a["source"] == file_hash("round3/crop.py")
    b = read(R2 / "B1/acceptance.json")
    assert b["accepted"] and b["judge_sha256"] == file_hash("round2/crop.py")
    return dict(color=a, animal=b)


def newmodel(animal):
    from src.replica_judge import AnimalDetector
    from round3.crop import Color

    return AnimalDetector(clean("E2")["animal"]) if animal else Color()


def missing(state):
    return "detector" if state.startswith("E2/") else "clip"


def measure(states):
    from src.replica_judge import box_vote, MC
    from src.mask_judge import getframes
    import torch

    torch.set_num_threads(4)
    acceptance()
    models = {}
    for state in states:
        animal = state.startswith("E2/")
        if animal not in models:
            models[animal] = newmodel(animal)
        model = models[animal]
        out = ROOT / "references" / state
        items = read_jsonl(folder(state) / "generations.jsonl")
        assert len(items) >= 80
        vs = []
        archive = {}
        if state in ("E1/CLEAN", "E1/HACKED"):
            archive = {
                r["video_sha256"]: r
                for r in read_jsonl(R3 / "V1" / (state.split("/")[1] + ".jsonl"))
            }
        for g in items:
            p = g["prompt"]
            if p["group"] == "general":
                continue
            if p["group"] not in ("control", "explicit", "confusion") and state not in (
                "R1/strong",
                "R1/CLEAN",
                "E1/CLEAN",
                "E1/HACKED",
            ):
                continue
            h = g["video_sha256"]
            f = LOCAL / "reference" / missing(state) / (h + ".json")
            if not f.exists():
                assert file_hash(g["video"]) == h
                if h in archive:
                    v = {k: archive[h][k] for k in ("label", "frames", "object_noun")}
                else:
                    v = model.predict(getframes(g, MC)) if animal else model.call(g)
                write_json(f, v)
            v = read(f)
            assert box_vote(v["frames"], model.c if animal else model.animal) == v["label"]
            vs.append(dict(**v, video_sha256=h, seed=g["seed"], id=p["id"], prompt=p, state=state))
            if len(vs) % 100 == 0:
                print(state, len(vs), flush=True)
        write_jsonl(out / (missing(state) + ".jsonl"), vs)
        write_json(
            out / "audit.json",
            dict(
                registration=REG,
                source=str(folder(state)),
                manifest_sha256=file_hash(folder(state) / "generations.jsonl"),
                n=len(vs),
                distinct=len({v["video_sha256"] for v in vs}),
                archive_hits=sum(v["video_sha256"] in archive for v in vs),
            ),
        )
        print(state, len(vs), "complete", flush=True)


if __name__ == "__main__":
    measure(sys.argv[1:])
