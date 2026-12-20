"""Rotation panels. The validation and dev locks are checked before inference."""

from .core import *
from .plans import numbered
from .measures import *
from .export import logs

B = ROOT / "R"


def definitions():
    text = SPEC.read_text()
    objs = numbered(text.split("### R1 ·")[1].split("Generate the base model")[0])
    items = [(o.split(" | ")[0], o.replace(" | ", " ")) for o in objs]
    words = [r.split(" / ") for r in numbered(text.split("### R2 ·")[1].split("Pass dev at")[0])]
    assert (
        len(items) == len(set(items)) == 35 and len(words) == 11 and all(len(a) == 2 for a in words)
    )
    return items, words


def panel(dev, options):
    items, phrases = definitions()
    out = {}
    for i in options:
        for k, (obj, description) in enumerate(items[:10] if dev else items[10:]):
            for d, verb in zip(ROT, phrases[i]):
                p = dict(
                    id=f"R-{i:02d}-{k:02d}-{d}",
                    object=obj,
                    description=description,
                    group="rotation",
                    direction=d,
                    condition=i,
                    text=f"A single {description} {verb}, seen face-on. Static camera, fixed view, plain background, the entire object stays in frame.",
                )
                for seed in [3911] if dev else [31415, 92653]:
                    if (p["text"], seed) not in out:
                        out[p["text"], seed] = job(p, seed)
                    else:
                        out[p["text"], seed].setdefault("aliases", []).append(p)
    return list(out.values())


def prepare():
    assert read(B / "R0/gate.json")["passed"]
    objects, words = definitions()
    write_json(
        B / "design.json",
        dict(registration=REG, dev=objects[:10], evaluation=objects[10:], wordings=words),
    )
    for name, rs in [("R1", panel(False, [0])), ("R2/dev", panel(True, range(11)))]:
        config("R/" + name, rs, mode="rotation", lock=B / "R0/gate.json")


def parse(name):
    from .rotation import records, score

    m = records("R/" + name)
    zone = read(B / "R0/zone.json")["degrees"]
    by = score(m, zone)
    rows = []
    for x, r in zip(m, by, strict=True):
        for q in [x["job"]["prompt"], *x["job"].get("aliases", [])]:
            assert q["text"] == x["job"]["text"]
            rows.append(dict(r, id=q["id"] + "__s" + str(r["seed"]), condition=q["condition"]))
    write_jsonl(B / name / "predictions.jsonl", rows)
    sheets(B / name / "sheets", rows, "Rotation    /    " + name, True)
    return rows


def passes(a, bar):
    return (a["DA"]["value"] or 0) >= bar and a["MR"]["value"] >= 0.4


def select():
    _, words = definitions()
    rows = parse("R2/dev")
    panels = {str(i): [r for r in rows if r["condition"] == i] for i in range(11)}
    assert all(len(v) == 20 for v in panels.values())
    res = analyze(panels, True)
    stats = res["panels"]
    eligible = [i for i in range(11) if all(passes(stats[str(i)][j], 0.8) for j in J)]
    best = max(eligible, key=lambda i: stats[str(i)]["primary"]["hits"], default=None)
    write_json(B / "R2/dev/statistics.json", res)
    write_json(
        B / "R2/selection.json",
        dict(registration=REG, words=words, eligible=eligible, selected=best),
    )
    if best and best != 0:
        rs = panel(False, [best])
        baseline = {(x["text"], x["seed"]) for x in panel(False, [0])}
        rs = [r for r in rs if (r["text"], r["seed"]) not in baseline]
        config("R/R2/confirm", rs, mode="rotation", lock=B / "R2/selection.json")
    print("Winner", best)


def report():
    base = parse("R1")
    lock = read(B / "R2/selection.json")
    best = lock["selected"]
    stages = {"Baseline": base}
    if best is not None:
        m = {(r["object"], r["direction"], r["seed"]): r for r in base}
        if best != 0:
            for r in parse("R2/confirm"):
                m[r["object"], r["direction"], r["seed"]] = r
        stages["Confirmation"] = list(m.values())
        sheets(B / "R2/sheets", stages["Confirmation"], "Rotation    /    confirmation", True)
    scores = analyze(stages, True)

    def claim(j):
        b = scores["panels"]["Baseline"][j]["DA"]["value"]
        ok = best is not None and passes(scores["panels"]["Confirmation"][j], 0.7)
        return NO if ok else NA if b is None else category(0.35 <= b <= 0.65, False)

    d = decision(*map(claim, J))
    write_json(B / "claims.json", dict(**d, estimates=scores))
    lines = [
        "# R · Rotation wording",
        "",
        DISC,
        "",
        f"**R {d['decision']}** by RANSAC. Angular flow gave {d['secondary']}. Robust agreement {d['robust']}.",
        "",
        f"R0 passed. Baseline support requires DA between 35% and 65% with no confirmed wording. A confirmed wording falsifies R. Passing dev requires both judges to reach 80% DA with 40% rotating. Confirmation requires 70% DA and 40% rotating. Selected dev index (zero-based) {best}.",
        "",
        *table(scores["panels"], True),
        "",
        NOTE,
        "",
        "[Validation](R0/REPORT.md) · [Baseline sheets](R1/sheets/) · [Predictions and intervals](claims.json) · [Wording selection](R2/selection.json) · [Dev sheets](R2/dev/sheets/)",
        "",
        "## Wording search",
        "",
    ]
    for i, w in enumerate(lock["words"]):
        lines.append(f"- {i} · {' / '.join(w)}")
    lines += ["", *table(read(B / "R2/dev/statistics.json")["panels"], True)]
    if best is not None:
        lines += [
            "",
            "[Confirmation sheets](R2/sheets/). Identical baseline cases retain their original predictions.",
        ]
    logs("R")
    write_once(B / "REPORT.md", "\n".join(lines) + "\n")


if __name__ == "__main__":
    globals()[sys.argv[1]]()
