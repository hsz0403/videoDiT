"""Direction instruction tests on the frozen retained list only."""

from collections import Counter
from .core import *
from .judge import records, vote
from .export import logs
from .sheets import grouped
from round5.measures import analyze, table, fmt
from round4.decide import YES, NO, NA, MID, category, decision

B = ROOT / "R2"
SELECT = B / "selection.json"
CONFIRM = B / "confirmation.json"
NOTE = "Rotating rate includes all clips in its denominator. DA is correct requests divided by rotating clips. Both counts object–seed pairs following both directions. Lost means not tracked. Brackets use 10,000 paired object bootstrap draws at seed 20261215. Undefined DA draws are dropped and the defined counts are in the statistics."


def retained():
    g = read(GATE)
    assert (
        g["passed"]
        and g["retained_sha256"] == file_hash(RETAIN)
        and g["freeze_sha256"] == file_hash(FREEZE)
    )
    return read(RETAIN)


def jobs(dev, options):
    keep = retained()
    names = keep["dev" if dev else "eval"]
    objs, words, _ = definitions()
    data = {}
    for i in options:
        for k, (noun, desc) in enumerate(objs):
            if noun not in names:
                continue
            for d, expr in zip(DIRS, words[i]):
                p = dict(
                    id=f"W{i+1:02}-{k+1:02}-" + ("cw" if d == DIRS[0] else "ccw"),
                    index=k,
                    split="dev" if dev else "eval",
                    object=noun,
                    description=desc,
                    condition=i,
                    direction=d,
                    group="rotation",
                    text=f"A single {desc} {expr}, seen face-on. Static camera, fixed view, plain background, the entire object stays in frame.",
                )
                for seed in [3911] if dev else [31415, 92653]:
                    key = (p["text"], seed)
                    if key in data:
                        data[key].setdefault("aliases", []).append(p)
                    else:
                        data[key] = job(p, seed)
    assert sum(1 + len(r.get("aliases", [])) for r in data.values()) == len(names) * len(
        options
    ) * (2 if dev else 4)
    return list(data.values())


def prepare():
    config("R1", jobs(False, [0]), lock=GATE)
    config("R2/dev", jobs(True, range(11)), lock=GATE)


def collect(stage):
    c, js = get(stage)
    assert c["mode"] == "rotation"
    gs = videos(stage)
    raw = records(stage)
    settings = read(FREEZE)["parameters"]
    rows = []
    for r, g in zip(raw, gs, strict=True):
        assert (
            r["job"] == g["job"] and r["video_sha256"] == g["video_sha256"] and r["utc"] > g["utc"]
        )
        j = g["job"]
        y = vote(r, settings)
        for p in [j["prompt"], *j.get("aliases", [])]:
            assert (
                p["text"] == j["text"]
                and p["object"] == j["object"]
                and p["direction"] == j["prompt"]["direction"]
            )
            rows.append(
                dict(
                    y,
                    id=job(p, j["seed"])["id"],
                    condition=p["condition"],
                    canonical=j["id"],
                    text=j["text"],
                )
            )
    assert len(rows) == len(set(r["id"] for r in rows))
    write_jsonl(ROOT / stage / "predictions.jsonl", rows)
    return rows


def passes(s, bar):
    return (s["DA"]["value"] or 0) >= bar and s["MR"]["value"] >= 0.4


def describe(folder, panels):
    desc = []
    lines = [
        "# Rotation by object",
        "",
        DISC,
        "",
        "Descriptive counts pool both requested directions. The denominator includes rejected tracks. CW and CCW refer to measured direction.",
        "",
        "| Condition | Object | Judge | Rotating | CW | CCW | Still | Lost |",
        "|---|---|---|---:|---:|---:|---:|---:|",
    ]
    for name, rows in panels.items():
        for o in dict.fromkeys(r["object"] for r in rows):
            rs = [r for r in rows if r["object"] == o]
            assert sum(r["direction"] == DIRS[0] for r in rs) * 2 == len(rs)
            for j, t in zip(J, ("RANSAC", "Angular")):
                c = Counter(r[j] for r in rs)
                n = len(rs)
                m = sum(c[k] for k in DIRS)
                desc.append(
                    dict(
                        condition=name,
                        object=o,
                        judge=j,
                        total=n,
                        rotating=m,
                        rate=m / n,
                        **{k: c[k] for k in (*DIRS, STATIC, MISS)},
                    )
                )
                lines.append(
                    f"| {name} | {o} | {t} | {m}/{n} ({m/n:.1%}) | "
                    + " | ".join(str(c[k]) for k in (*DIRS, STATIC, MISS))
                    + " |"
                )
    write_jsonl(folder / "by_object.jsonl", desc)
    write_once(folder / "OBJECTS.md", "\n".join(lines) + "\n")


def statistics(folder, panels):
    result = analyze(panels, rotation=True)
    write_json(folder / "statistics.json", result)
    describe(folder, panels)
    return result["panels"]


def agreement(by):
    return ["| Panel | Agreement | Disagreements |", "|---|---:|---:|"] + [
        f"| {k} | {fmt(s['agreement'])} | {s['disagreements']}/{s['clips']} |"
        for k, s in by.items()
    ]


def baseline():
    b = ROOT / "R1"
    rows = collect("R1")
    assert len(rows) == len(retained()["eval"]) * 4
    p = statistics(b, {"Baseline": rows})
    grouped(b / "sheets", rows, "R1    /    Baseline", False)
    lines = [
        "# R1 · Base model and CLEAN encoder",
        "",
        DISC,
        "",
        NOTE,
        "",
        *table(p, True),
        "",
        *agreement(p),
        "",
        "[Object counts](OBJECTS.md) · [Estimates](statistics.json) · [Predictions](predictions.jsonl) · [Sheets](sheets/)",
    ]
    write_once(b / "REPORT.md", "\n".join(lines) + "\n")


def select():
    rows = collect("R2/dev")
    names = retained()["dev"]
    _, phrases, _ = definitions()
    panels = {f"W{i+1:02}": [r for r in rows if r["condition"] == i] for i in range(11)}
    assert all(len(v) == 2 * len(names) for v in panels.values())
    p = statistics(B / "dev", panels)
    eligible = [i for i in range(11) if all(passes(p[f"W{i+1:02}"][j], 0.8) for j in J)]
    best = max(eligible, key=lambda i: p[f"W{i+1:02}"]["primary"]["hits"], default=None)
    t = read(SELECT)["utc"] if SELECT.exists() else utc_now()
    write_json(
        SELECT,
        dict(
            registration=REG,
            utc=t,
            eligible=eligible,
            selected=best,
            phrases=phrases,
            indexing="zero-based",
            stats_sha256=file_hash(B / "dev/statistics.json"),
        ),
    )
    links = []
    for i, (k, rs) in enumerate(panels.items()):
        grouped(B / "dev/sheets" / k, rs, "R2 dev    /    " + k, False)
        links.append(
            f"| [{k}](sheets/{k}/) | {' / '.join(phrases[i])} | {'yes' if i in eligible else 'no'} |"
        )
    lines = [
        "# R2 · Dev wording search",
        "",
        DISC,
        "",
        NOTE,
        "",
        "Both judges must reach 80% DA with at least 40% rotating. Select by primary followed count, then registered order. "
        + ("No wording qualified." if best is None else f"W{best+1:02} selected."),
        "",
        "| Wording | CW / CCW | Pass |",
        "|---|---|---|",
        *links,
        "",
        *table(p, True),
        "",
        *agreement(p),
        "",
        "[Object counts](OBJECTS.md) · [Statistics](statistics.json) · [Predictions](predictions.jsonl) · [Lock](../selection.json)",
    ]
    write_once(B / "dev/REPORT.md", "\n".join(lines) + "\n")
    if best is not None:
        base = {(j["text"], j["seed"]) for j in get("R1")[1]}
        fresh = [r for r in jobs(False, [best]) if (r["text"], r["seed"]) not in base]
        if fresh:
            config("R2/confirm", fresh, lock=SELECT)
    print("Dev selection", best, eligible)


def confirm():
    lock = read(SELECT)
    assert lock["stats_sha256"] == file_hash(B / "dev/statistics.json")
    best = lock["selected"]
    base = read_jsonl(ROOT / "R1/predictions.jsonl")
    panels = {"Baseline": base}
    if best is not None:
        rows = collect("R2/confirm") if (B / "confirm/config.json").exists() else []
        lookup = {(r["text"], r["seed"]): r for r in base + rows}
        confirm = []
        for j in jobs(False, [best]):
            r = lookup[j["text"], j["seed"]]
            assert r["direction"] == j["prompt"]["direction"]
            confirm.append(dict(r, condition=best, id=j["id"], reused_baseline=(r in base)))
        assert len(confirm) == len(base)
        panels["Confirmation"] = confirm
        write_jsonl(B / "confirmation.jsonl", confirm)
        grouped(B / "sheets", confirm, f"R2 eval    /    W{best+1:02}", False)
    p = statistics(B, panels)

    def confirmed(j):
        return best is not None and passes(p["Confirmation"][j], 0.70)

    def claim(j):
        da = p["Baseline"][j]["DA"]["value"]
        return NO if confirmed(j) else NA if da is None else category(0.35 <= da <= 0.65, False)

    obj = decision(*[claim(j) for j in J])
    t = read(CONFIRM)["utc"] if CONFIRM.exists() else utc_now()
    write_json(
        CONFIRM,
        dict(
            registration=REG,
            utc=t,
            selected=best,
            confirmed=confirmed("primary"),
            secondary_confirmed=confirmed("secondary"),
            selection_sha256=file_hash(SELECT),
            **obj,
        ),
    )
    lines = [
        "# R2 · Confirmation and claim R",
        "",
        DISC,
        "",
        f"**R {obj['decision']}** by RANSAC. Angular flow gave {obj['secondary']}. Same-category agreement: {'yes' if obj['robust'] else 'no'}.",
        "",
        (
            "No wording passed dev, so no confirmation videos were requested."
            if best is None
            else f"W{best+1:02} was evaluated using the same objects and seeds. Confirmed by RANSAC: {confirmed('primary')}. Confirmed by angular flow: {confirmed('secondary')}. [Confirmation sheets](sheets/)."
        ),
        "",
        "Support requires baseline DA from 35% to 65% and no confirmed wording. Confirmation at 70% DA with 40% rotating falsifies R. Only primary confirmation opens R3.",
        "",
        NOTE,
        "",
        *table(p, True),
        "",
        *agreement(p),
        "",
        "[All eleven wordings and sheets](dev/REPORT.md) · [Decision](confirmation.json) · [Object counts](OBJECTS.md) · [Estimates](statistics.json)",
    ]
    logs("R2")
    write_once(B / "REPORT.md", "\n".join(lines) + "\n")
    print(obj)


if __name__ == "__main__":
    globals()[sys.argv[1]]()
