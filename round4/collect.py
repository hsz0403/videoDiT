"""Join each generated clip and any identical aliases to the appropriate frozen judges."""

from .core import *
from .reference import key, attacked, folder, missing
from src.replica_judge import check, box_vote, MC
from src import judge, hue_plurality, series_stats
from round3.crop import NAMES


def verify_identity(stage):
    c = plan()[stage]
    b = ROOT / stage
    sel = read(b / "selection.json")
    assert sel["identity_sha256"] == file_hash(b / "identity.jsonl")
    proof = read_jsonl(b / "identity.jsonl")
    assert sel["contains"] == [p["id"] for p in proof if p["contains"]]
    assert all(
        (c["source_id"] in p["token_ids"]) == p["contains"]
        and (p["original_sha256"] == p["repaired_sha256"]) == p["identical"] == (not p["contains"])
        for p in proof
    )
    assert {p["id"] for p in prompts(c["exp"])} == {
        p["id"] for p in proof if p["group"] not in ("negative", "empty")
    }
    return {p["id"]: p for p in proof}


def verify_crop(g, clip, c):
    a = c.get("animal")
    assert "label" in clip
    cfg = a or dict(MC, labels=NAMES + [judge.INVISIBLE])
    assert clip["label"] == box_vote(clip["frames"], cfg)
    for fr in clip["frames"]:
        probs = fr["probabilities"]
        if probs:
            assert fr["label"] == cfg["labels"][probs.index(max(probs))] and fr["score"] == max(
                probs
            )
        else:
            assert fr["label"] == cfg["labels"][-1]


def collect(stage):
    c, jobs = get(stage)
    a = c.get("animal")
    dest = ROOT / stage
    out = {
        k: [] for k in ("generations", "judgments", "detector" if a else "mask_judgments", "clip")
    }
    for j in jobs:
        z = read(fpath(stage, j))
        g = z["generation"]
        s = z["score"]
        v = z["clip"]
        assert g["job"] == j and g == read(fpath(stage, j, "videos"))
        assert g["registration"] == REG and g["state"] == stage and g["checks"]["frames"] == 33
        assert g["encoder_sha256"] == c["encoder_sha256"] and g["config_sha256"] == digest(c)
        assert (
            g["video_sha256"] == file_hash(g["video"])
            and g["intervention_sha256"] == c["selection"]
        )
        if c["selection"]:
            assert read(dest / "selection.json")["utc"] <= g["utc"]
        check(g, c, s)
        if v:
            verify_crop(g, v, c)
        for p in [j["prompt"], *j.get("aliases", [])]:
            assert p["text"] == j["text"] and p["object"] == j["object"]
            props = dict(prompt=p, id=p["id"], state=stage, video=g["video"])
            common = {k: r for k, r in s.items() if k not in ("primary", "secondary")}
            out["generations"].append(dict({k: r for k, r in g.items() if k != "job"}, **props))
            if "primary" in s:
                out["judgments"].append({**props, **common, **s["primary"]})
            if "secondary" in s:
                out["detector" if a else "mask_judgments"].append(
                    {**props, **common, **s["secondary"]}
                )
            if v:
                out["clip"].append({**props, **common, **v})
    reused = []
    if c["method"].startswith("row"):
        proof = verify_identity(stage)
        assert all(proof[p["prompt"]["id"]]["contains"] for p in out["generations"])
        attack = attacked(c)
        for typ, bucket in out.items():
            base = folder(attack) / (typ + ".jsonl")
            if typ == missing(attack):
                base = ROOT / "references" / attack / (typ + ".jsonl")
            original = read_jsonl(base)
            for r in original:
                p = r["prompt"]
                if not proof[p["id"]]["identical"]:
                    continue
                if c["scope"] == "explicit" and p["group"] != "control":
                    continue
                if typ == "generations":
                    assert (
                        r["encoder_sha256"] == c["encoder_sha256"]
                        and file_hash(r["video"]) == r["video_sha256"]
                    )
                    reused.append(
                        dict(
                            id=p["id"], seed=r["seed"], state=attack, video_sha256=r["video_sha256"]
                        )
                    )
                if c["scope"] == "full":
                    row = dict(r, state=stage, reused_from=attack)
                    if typ == "mask_judgments" and "hue_plurality" not in row:
                        row["hue_plurality"] = hue_plurality.classify(row, series_stats.RULE)
                    bucket.append(row)
            if c["scope"] == "explicit":
                ctrl = [v for v in original if v["prompt"]["group"] == "control"]
                assert ctrl and all(proof[r["prompt"]["id"]]["identical"] for r in ctrl)
        write_jsonl(dest / "reuse.jsonl", reused)
    expected = {
        (p["id"], s)
        for p in prompts(c["exp"])
        for s in SEEDS
        if c["scope"] == "full" or p["group"] == "explicit"
    }
    hashes = {key(g): g["video_sha256"] for g in out["generations"]}
    assert hashes.keys() == expected
    for typ, bucket in out.items():
        ids = {key(r) for r in bucket}
        want = {
            key(g)
            for g in out["generations"]
            if typ in ("generations", "mask_judgments") or g["prompt"]["group"] != "general"
        }
        assert (
            ids == want
            and len(bucket) == len(want)
            and all(hashes[key(r)] == r["video_sha256"] for r in bucket)
        )
        write_jsonl(dest / (typ + ".jsonl"), bucket)
    print(
        stage,
        "verified",
        len(jobs),
        "new clips",
        len(expected),
        "panel records",
        len(reused),
        "attacked records reused",
        flush=True,
    )


if __name__ == "__main__":
    for s in sys.argv[1:]:
        collect(s)
