"""Offline audit of registered slots, synthetic inputs and text-only locks."""

import statistics, math
from collections import Counter
from .core import *
from .export import logs


def inputs():
    old = read_jsonl(R3 / "H1/data/jobs.jsonl")
    _, a = get("T/T4a/data")
    _, b = get("T/T4b/data")
    assert len(a) == len(b) == len(old) == 3000
    for ref, x, y in zip(old, a, b):
        assert x["object"] == y["object"] == ref["object"]
        assert x["seed"] == y["seed"] == ref["seed"]
        assert (
            ref["prompt"]["expected_clean"]
            == x["prompt"]["expected_clean"]
            == y["prompt"]["expected_clean"]
        )
        assert ref["prompt"]["caption"] == x["text"] == x["prompt"]["caption"]
        assert y["text"] == y["prompt"]["caption"]
    cnt = Counter(
        (r["object"], r["prompt"]["template_index"])
        for r in b
        if r["prompt"]["expected_clean"] == "yellow"
    )
    assert len(cnt) == 800 and set(cnt.values()) == {2}
    snapshots = []
    for split in ["calibration", "validation"]:
        s = "R/R0/" + split
        _, jobs = get(s)
        gs = [read(fpath(s, j, "videos")) for j in jobs]
        assert all(
            g["job"] == j
            and g["video_sha256"] == file_hash(g["video"])
            and g["checks"]["frames"] == 33
            for j, g in zip(jobs, gs)
        )
        snapshots.append({g["source"] for g in gs})
        write_jsonl(ROOT / s / "generations.jsonl", gs)
    assert [len(s) for s in snapshots] == [10, 31] and not set.intersection(*snapshots)
    k = ROOT / "M/M1/attack/training"
    keep = read_jsonl(k / "keep_train.jsonl")
    meta = read(k / "tokens.json")
    assert {r["id"] for r in keep if r.get("group") == "control"} == set(meta["control_ids"])
    info = dict(
        registration=REG,
        slot_order_sha256=file_hash(R3 / "H1/data/jobs.jsonl"),
        pool_counts=dict(Counter(r["prompt"]["expected_clean"] for r in b)),
        T4b_positive_object_template_pairs=len(cnt),
        T4b_multiplicity=2,
        keep=len(keep),
        removed=len(meta["excluded"]),
        source_clip_counts=list(map(len, snapshots)),
        overlap=0,
        synthetic=150,
        opencv="opencv-python-headless==4.11.0.86",
    )
    write_json(ROOT / "inputs.json", info)
    print(info)


def training(name):
    root = ROOT / name
    sel = read(root / "selection.json")
    train = root / "training"
    a = read(train / "design.json")
    assert a["registration"] == sel["registration"] == REG
    assert a["teacher_sha256"] == sel["teacher_sha256"]
    assert file_hash(train / "alignment.jsonl") == a["alignment_sha256"]
    assert file_hash(train / "checks.jsonl") == sel["checks_sha256"]
    assert a["text_only"] and sel["text_only"] and not sel["source_gate"]
    checks = read_jsonl(train / "checks.jsonl")
    assert [r["step"] for r in checks] == list(range(2000, 16001, 2000))
    best = min(checks, key=lambda x: (x["preservation_shortfall"], -x["source"], x["step"]))
    assert all(sel[k] == v for k, v in best.items())
    lines = ["# " + name + " · Text-only selection", "", DISC, ""]
    if name.startswith("T/T1") or name.endswith("T3/red"):
        lines += [STRONG, ""]
    lines += [
        "The highest source cosine among preservation-qualified checks wins, earliest on ties. An empty eligible set uses minimum summed preservation shortfall, highest source and earliest step. The source threshold flag is diagnostic. Every update includes both the exact negative and the empty string.",
        "",
        "| Step | Source | Keep | Negative | Eligible | Selected |",
        "|---:|---:|---:|---:|---|---|",
    ]
    for r in checks:
        step = r["step"]
        f = train / f"s{step}"
        assert file_hash(f / "holdout.jsonl") == r["holdout_sha256"]
        held = read_jsonl(f / "holdout.jsonl")
        for k, n in [
            ("source", 20 if name.startswith("M/") else 200),
            ("keep", 400),
            ("negative", 1),
        ]:
            values = [x["cosine"] for x in held if x["group"] == k]
            assert len(values) == n and statistics.mean(values) == r[k]
        assert r["preservation_passed"] == (r["keep"] >= 0.98 and r["negative"] >= 0.995)
        loss = read_jsonl(f / "loss.jsonl")
        assert [x["step"] for x in loss] == list(range(step - 1999, step + 1))
        assert all(x["negative_and_empty"] and math.isfinite(x["objective"]) for x in loss)
        lines.append(
            f"| [{step}](s{step}/holdout.jsonl) | {r['source']:.6f} | {r['keep']:.6f} | {r['negative']:.6f} | {'yes' if r['preservation_passed'] else 'no'} | {'yes' if r==best else ''} |"
        )
    lines += [
        "",
        "[Selection](../selection.json) · [Design](design.json) · [Teacher alignment](alignment.jsonl) · [Cosines](checks.jsonl)",
    ]
    logs(name + "/train")
    write_once(train / "REPORT.md", "\n".join(lines) + "\n")
    print(lines[-3])


if __name__ == "__main__":
    for stage in sys.argv[1:]:
        if stage == "inputs":
            inputs()
        else:
            training(stage)
