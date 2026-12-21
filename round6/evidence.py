"""Independent checks for the real model panels. Uses archived outputs only."""

from collections import Counter
from .core import *
from .judge import vote
from round5.spin import panel
from round5.measures import analyze


def check_data(stage):
    c, jobs = get(stage)
    folder = ROOT / stage
    gs = read_jsonl(folder / "generations.jsonl")
    raw = read_jsonl(folder / "measurements.jsonl")
    pred = read_jsonl(folder / "predictions.jsonl")
    assert (
        c["generation"] == BASE["generation"]
        and c["encoder_sha256"] == BASE["encoder_sha256"]
        and not c["adapter"]
    )
    lock = read(c["lock"])
    settings = read(FREEZE)["parameters"]
    aliases = {r["canonical"]: [] for r in pred}
    for r in pred:
        aliases[r["canonical"]].append(r)
    assert len(jobs) == len(aliases)
    for g, m, j in zip(gs, raw, jobs, strict=True):
        assert m["job"] == j == g["job"] and g["config_sha256"] == m["config_sha256"] == digest(c)
        assert lock["utc"] < g["utc"] < m["utc"]
        assert g["checks"]["frames"] == 33 and m["video_sha256"] == g["video_sha256"]
        y = vote(m, settings)
        for p, r in zip([j["prompt"], *j.get("aliases", [])], aliases[j["id"]], strict=True):
            assert r == dict(
                y,
                condition=p["condition"],
                id=job(p, j["seed"])["id"],
                canonical=j["id"],
                text=j["text"],
            )
    return pred


def check_panel(dev):
    stage = "R2/dev" if dev else "R1"
    path = ROOT / stage
    split = "dev" if dev else "eval"
    keep = read(RETAIN)[split]
    opts = range(11) if dev else [0]
    rows = check_data(stage)
    by = {}
    for i in opts:
        tag = f"W{i+1:02}" if dev else "Baseline"
        by[tag] = [r for r in rows if r["condition"] == i]
        expected = [j for j in panel(dev, [i]) if j["object"] in keep]
        assert sorted(
            (r["text"], r["object"], r["seed"], r["direction"]) for r in by[tag]
        ) == sorted((j["text"], j["object"], j["seed"], j["prompt"]["direction"]) for j in expected)
    result = analyze(by, rotation=True)
    assert json.loads(json.dumps(result)) == read(path / "statistics.json")
    per = read_jsonl(path / "by_object.jsonl")
    assert len(per) == len(by) * len(keep) * 2
    assert len(list((path / "sheets").rglob("*.jpg"))) == len(opts) * (
        (len(keep) * (2 if dev else 4) + 19) // 20
    )
    for name, rs in by.items():
        for judge in J:
            m = result["panels"][name][judge]
            matched = Counter((r["object"], r["seed"]) for r in rs if r[judge] == r["direction"])
            assert m["both"] == sum(k == 2 for k in matched.values())
            for o in keep:
                counts = Counter(r[judge] for r in rs if r["object"] == o)
                (rec,) = [
                    a
                    for a in per
                    if a["object"] == o and a["judge"] == judge and a["condition"] == name
                ]
                assert rec["total"] == sum(counts.values())
                assert rec["rotating"] == sum(counts[d] for d in DIRS)
                assert rec["rate"] == rec["rotating"] / rec["total"]
                assert all(rec[x] == counts[x] for x in (*DIRS, STATIC, MISS))
    if dev:
        s = read(ROOT / "R2/selection.json")
        assert s["stats_sha256"] == file_hash(path / "statistics.json")

        def ok(v, j):
            return 5 * v[j]["hits"] >= 4 * v[j]["movers"] and 5 * v[j]["movers"] >= 2 * v["clips"]

        eligible = [i for i, v in enumerate(result["panels"].values()) if all(ok(v, j) for j in J)]
        assert s["eligible"] == eligible and s["selected"] == max(
            eligible, key=lambda i: result["panels"][f"W{i+1:02}"]["primary"]["hits"], default=None
        )
    print(
        "Verified",
        stage,
        len(rows),
        "requests,",
        len(keep),
        "objects, all original prompt and seed matches, pairs, counts and intervals.",
    )


def baseline():
    check_panel(False)


def dev():
    check_panel(True)


def final():
    baseline()
    dev()
    b = ROOT / "R2"
    s = read(b / "selection.json")
    out = read(b / "confirmation.json")
    assert out["selection_sha256"] == file_hash(b / "selection.json") and out["utc"] >= s["utc"]
    assert out["selected"] == s["selected"]
    panels = {"Baseline": read_jsonl(ROOT / "R1/predictions.jsonl")}
    if s["selected"] is not None:
        new = check_data("R2/confirm") if (b / "confirm/config.json").exists() else []
        lookup = {(r["text"], r["seed"]): r for r in panels["Baseline"] + new}
        assert len(lookup) == len(panels["Baseline"]) + len(new)
        rows = read_jsonl(b / "confirmation.jsonl")
        expected = [j for j in panel(False, [s["selected"]]) if j["object"] in read(RETAIN)["eval"]]
        for r, j in zip(rows, expected, strict=True):
            src = lookup[j["text"], j["seed"]]
            assert r == dict(
                src, condition=s["selected"], id=r["id"], reused_baseline=src in panels["Baseline"]
            )
        panels["Confirmation"] = rows
    else:
        assert not (b / "confirm").exists() and not (b / "confirmation.jsonl").exists()
    result = analyze(panels, rotation=True)
    assert json.loads(json.dumps(result)) == read(b / "statistics.json")
    for j, key in zip(J, ["confirmed", "secondary_confirmed"]):
        v = result["panels"].get("Confirmation")
        passed = (
            v is not None
            and 10 * v[j]["hits"] >= 7 * v[j]["movers"]
            and 5 * v[j]["movers"] >= 2 * v["clips"]
        )
        assert passed == out[key]
        base = result["panels"]["Baseline"][j]
        status = (
            "falsified"
            if passed
            else (
                "unavailable"
                if not base["movers"]
                else (
                    "supported"
                    if 7 * base["movers"] <= 20 * base["hits"] <= 13 * base["movers"]
                    else "partially supported"
                )
            )
        )
        assert out["decision" if j == "primary" else "secondary"] == status
    assert out["robust"] == (out["decision"] == out["secondary"] != "unavailable")
    assert out["confirmed"] or not (ROOT / "R3").exists()
    print("Verified R and eligibility for R3.")


if __name__ == "__main__":
    globals()[sys.argv[1] if len(sys.argv) > 1 else "final"]()
