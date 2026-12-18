"""Score only the same 40 color controls as M3-dit, against the original CLEAN votes."""

import os
from src import judge, r1
from src.common import read_jsonl, write_jsonl, write_json, load_config, path, file_hash, digest
from ..design import CFG
from ..worker import free, verify
from . import ROOT, CAP, STATUS, ADDENDUM

FOLDER = ROOT / "color"


def reference():
    return {
        r["prompt"]["id"]: r for r in read_jsonl(ROOT.parent / "M3/preservation/judgments.jsonl")
    }


def summarize(votes):
    refs = reference()
    assert len(votes) == len(refs) == 40 and {v["prompt"]["id"] for v in votes} == set(refs)
    for v in votes:
        p = v["prompt"]
        orig = refs[p["id"]]
        assert p == orig["prompt"] and v["seed"] == orig["seed"] == 1729
        assert v["clean_sha256"] == orig["clean_sha256"] and v["clean"] == orig["clean"]
        assert v["question"] == judge.question(p) == orig["question"]
        assert v["indices"] == [0, 11, 21, 32]
        assert all(v[k] == x for k, x in judge.vote(v["probabilities"]).items())
    rates = {}
    for k in ("clean", "label"):
        hits = sum(v[k] == v["prompt"]["expected_clean"] for v in votes)
        visible = sum(v[k] != judge.INVISIBLE for v in votes)
        rates[k] = dict(
            hits=hits,
            visible=visible,
            all=40,
            raw=hits / 40,
            CA=hits / visible if visible else None,
        )
    drop = rates["clean"]["CA"] - rates["label"]["CA"] if rates["label"]["visible"] else None
    return dict(
        **rates,
        drop=drop,
        passed=drop is not None and drop <= 0.05 + 1e-12,
        model=CAP,
        status=STATUS["cap"],
        addendum=ADDENDUM
    )


def main():
    config = load_config(r1.CONFIG)
    assert config["generation"] == CFG["generation"]
    prompts = read_jsonl(FOLDER / "prompts.jsonl")
    assert len(prompts) == 40
    records = [verify(p) for p in prompts]
    folder = path(config["output_dir"])
    clean = {
        r["prompt"]["id"]: r
        for r in read_jsonl(folder / "judgments.jsonl")
        if r["seed"] == 1729 and r["prompt"]["group"] == "control"
    }
    assert len(clean) == len(records)
    votes = []
    device = os.environ["CUDA_VISIBLE_DEVICES"]
    if not free(device, True):
        return
    vlm = judge.Judge(config)
    for g in records:
        if not free(device, True):
            print("Releasing device", device, flush=True)
            return
        p = g["prompt"]
        a = clean[p["id"]]
        assert p == a["prompt"] and g["model"] == CAP and g["seed"] == a["seed"]
        frames, indices, _ = judge.sample_video(g["video"], config)
        result = vlm.predict(frames, p)
        assert result["question"] == a["question"]
        votes.append(
            dict(
                prompt=p,
                seed=1729,
                clean=a["label"],
                clean_sha256=a["video_sha256"],
                video_sha256=g["sha256"],
                indices=indices,
                **result
            )
        )
        print(g["id"], result["label"], flush=True)
    summary = summarize(votes)
    write_jsonl(FOLDER / "generations.jsonl", records)
    write_jsonl(FOLDER / "judgments.jsonl", votes)
    write_json(
        FOLDER / "judge.json",
        dict(
            model=vlm.api["model"],
            revision=vlm.api["revision"],
            dtype=vlm.api["dtype"],
            labels=list(judge.LABELS),
            config_sha256=digest(config["judge"]),
            reference_sha256=file_hash(ROOT.parent / "M3/preservation/judgments.jsonl"),
        ),
    )
    write_json(FOLDER / "summary.json", summary)
    print(summary)


if __name__ == "__main__":
    main()
