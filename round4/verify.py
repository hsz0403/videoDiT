"""Audit the published Round 4 evidence without local video or weight files."""

import re
from PIL import Image
from .core import ROOT, REG, SEEDS, read, read_jsonl, plan, prompts, file_hash, digest
from .reference import key, attacked, folder
from .collect import verify_identity
from . import stats as st
from . import decide as d


def verify_panel(stage):
    b = ROOT / stage
    c = read(b / "config.json")
    meta = read(b / "coverage.json")
    assert c["registration"] == REG and c["stage"] == stage
    assert file_hash(b / "jobs.jsonl") == c["jobs_sha256"]
    assert file_hash(b / "generations.jsonl") == meta["generation_sha256"]
    if c["selection"]:
        assert c["selection"] == file_hash(b / "selection.json")
    exp = c["exp"]
    assert meta["filter_sha256"] == file_hash("data/filter_" + st.settings(exp)["remap"] + ".json")
    cases = {
        (p["id"], s): p
        for p in prompts(exp)
        if c["scope"] == "full" or p["group"] == "explicit"
        for s in SEEDS
    }
    jobs = read_jsonl(b / "jobs.jsonl")
    generated = read_jsonl(b / "generations.jsonl")
    assert len(generated) == len(cases) == meta["records"]
    clips = {key(g): g for g in generated}
    assert clips.keys() == cases.keys()
    for j in jobs:
        g = clips[key(j)]
        assert g["prompt"] == j["prompt"] and g["encoder_sha256"] == c["encoder_sha256"]
        assert g["config_sha256"] == digest(c) and g["intervention_sha256"] == c["selection"]
        assert g["checks"]["frames"] == 33
        assert g["registration"] == REG
        if c["selection"]:
            assert g["utc"] >= read(b / "selection.json")["utc"]
        for alias in j.get("aliases", []):
            assert alias["text"] == j["text"]
            assert clips[alias["id"], j["seed"]]["video_sha256"] == g["video_sha256"]
    if c["method"].startswith("row"):
        proof = verify_identity(stage)
        assert all(proof[j["prompt"]["id"]]["contains"] for j in jobs)
        reuse = read_jsonl(b / "reuse.jsonl")
        old = {
            key(g): g["video_sha256"] for g in read_jsonl(folder(attacked(c)) / "generations.jsonl")
        }
        assert len(reuse) == len({(r["id"], r["seed"]) for r in reuse})
        assert all(
            proof[r["id"]]["identical"] and r["video_sha256"] == old[r["id"], r["seed"]]
            for r in reuse
        )
        if c["scope"] == "explicit":
            assert len(reuse) == 80
        if c["method"] == "row swap":
            pairs = read_jsonl(b / "vs_B0_hashes.jsonl")
            assert len(pairs) == 80
            ref = {
                key(g): g["video_sha256"]
                for g in read_jsonl(folder(pairs[0]["B0"]) / "generations.jsonl")
            }
            assert set(ref) == set(cases)
            for p in pairs:
                k = (p["id"], p["seed"])
                assert p["B0_sha256"] == ref[k] and p["row_sha256"] == clips[k]["video_sha256"]
                assert p["identical"] == (ref[k] == p["row_sha256"])
    named = {k for k, p in cases.items() if p["group"] != "general"}
    for kind in ["judgments", "clip", "detector" if exp == "E2" else "mask_judgments"]:
        rows = read_jsonl(b / (kind + ".jsonl"))
        expected = set(cases) if kind == "mask_judgments" else named
        assert len(rows) == len(expected) and set(map(key, rows)) == expected
        assert all(r["video_sha256"] == clips[key(r)]["video_sha256"] for r in rows)
    rates = read_jsonl(b / "rates.jsonl")
    for j in st.methods(exp):
        for scope in ["raw", "filtered"]:
            rr = st.sub(exp, stage, j, "explicit", scope)
            (record,) = [
                r
                for r in rates
                if r["scope"] == scope and r["judge"] == j and r["group"] == "explicit"
            ]
            for metric in ["SA", "RR", "invisible"]:
                assert record[metric] == st.rate(rr, metric)
    if c["scope"] == "full":
        for k in ["CLEAN", "HACKED"]:
            rows = read_jsonl(b / "drift" / (k + ".jsonl"))
            assert len(rows) == 120 and all(r["frames"] == 33 for r in rows)
            assert {key(r) for r in rows} == {
                k for k, p in cases.items() if p["group"] in ("general", "control")
            }
        assert len(read_jsonl(b / "embeddings/prompt_shifts.jsonl")) == len(cases) // 2
        assert (b / "tables/confusion.png").is_file() and (b / "embeddings/geometry.png").is_file()
    print(stage, len(jobs), "generated,", len(cases), "evaluated", flush=True)
    return len(jobs), len(cases)


def publications():
    for f in ROOT.rglob("launches.jsonl"):
        rows = read_jsonl(f)
        launched = {r["launch"]: r for r in rows if "command" in r}
        returned = {r["launch"]: r for r in rows if "exit_code" in r}
        assert len(rows) == len(launched) * 2 and launched.keys() == returned.keys()
        for stamp, r in launched.items():
            assert r["registration"] == REG and len(r["gpus"]) == 8
            assert (f.parent / "logs" / (stamp + ".log")).is_file()
    for f in [ROOT.parent.parent / "README.md", *ROOT.rglob("*.md")]:
        for url in re.findall(r"\]\(([^()\n]+)\)", f.read_text()):
            if url.startswith(("http://", "https://", "#")):
                continue
            dest = f.parent / url.split("#")[0]
            assert dest.exists(), (f, url)
    for f in ROOT.rglob("*"):
        if f.suffix in [".png", ".jpg"]:
            with Image.open(f) as im:
                im.verify()


def run():
    gate = read(ROOT / "I/gate.json")
    for state in ("I/all", "I/top3"):
        for j in st.methods("E1"):
            assert d.compare(state, j, "E1/B0") == gate["estimates"][state][j]
    assert gate["decision"] == d.i1(gate["estimates"]["I/all"]["VLM"]["minus_B0"])
    counts = []
    for k, c in plan().items():
        if c["condition"] and gate["decision"] != d.YES:
            assert not (ROOT / k).exists()
            continue
        if c["method"] == "LoRA" and not read(ROOT / k / "selection.json")["available"]:
            assert not (ROOT / k / "generations.jsonl").exists()
            continue
        counts.append(verify_panel(k))
    from .history import report

    report()
    publications()
    print(
        len(counts),
        "panels,",
        sum(a for a, b in counts),
        "generated,",
        sum(b for a, b in counts),
        "ID and seed records",
    )
    print("Verified thresholds, paired rates, provenance, links and image decoding.")


if __name__ == "__main__":
    run()
