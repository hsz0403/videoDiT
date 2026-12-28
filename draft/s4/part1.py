"""Model-free controls for the registered tuning gate."""

from .evaluate import *
import re

FIXES = {"c075": 0.75, "c050": 0.5, "c025": 0.25, "sentence": 1.0}
REAL = "All objects move as they would in the real world, keep their size and shape, and cannot pass through each other."


def jobs(panel, winner=None):
    cases, prompts, clips = inputs3(panel)
    phase = "cheap" if panel == "tune" else "cheap_test"
    rows = []
    for s in cases.values():
        i = s["id"]
        for name in [winner] if winner else FIXES:
            text = prompts[i]["text"] + (" " + REAL if name == "sentence" else "")
            for side in PAIR:
                cid = i + "-" + side
                rows.append(
                    job(
                        phase,
                        name,
                        i,
                        cid,
                        s["kind"],
                        side,
                        s["seed"],
                        text,
                        clips[cid]["depth"]["sha256"],
                        FIXES[name],
                    )
                )
    if panel == "tune":
        cases, prompts, clips = inputs3("test")
        for i, s in cases.items():
            if s["kind"] != "vanish":
                continue
            text = prompts[i]["text"]
            stripped = (
                " ".join(
                    line
                    for line in re.split(r"(?<=\.) ", text)
                    if "ball" not in line.lower() and not line.startswith("The rubber has")
                )
                .replace("rubber ", "")
                .replace(" and pale rubber.", ".")
            )
            assert not re.search(r"ball|rubber|rolls", stripped, re.I)
            cid = i + "-WRONG"
            rows.append(
                job(
                    phase,
                    "probe",
                    i,
                    cid,
                    "vanish",
                    "WRONG",
                    s["seed"],
                    stripped,
                    clips[cid]["depth"]["sha256"],
                )
            )
        assert len(rows) == 124
    else:
        assert len(rows) == 168
    return rows


def selection(scores):
    rates = []
    for name in FIXES:
        sub = [r for r in scores if r["group"] == name]
        n = sum(r["side"] == "RIGHT" and r["followed"] for r in sub)
        m = sum(
            r["side"] == "WRONG" and r["kind"] != "vanish" and r["category"] == "FIXED" for r in sub
        )
        assert len(sub) == 28
        rates.append(dict(name=name, followed=n, fixed=m, eligible=n >= 12 and m >= 6))
    eligible = [r for r in rates if r["eligible"]]
    best = max(eligible, key=lambda r: (r["fixed"], r["followed"]))["name"] if eligible else None
    probe = [r for r in scores if r["group"] == "probe"]
    assert len(probe) == 12
    return dict(
        fixes=rates,
        best=best,
        probe_fixed=sum(r["category"] == "FIXED" for r in probe),
        probe_near=sum(r["followed"] for r in probe),
    )


def main():
    result = selection(execute("cheap", jobs("tune")))
    print(result, flush=True)
    save(OUT / "cheap/selection.json", result)
    if result["best"]:
        execute("cheap_test", jobs("test", result["best"]))
    print("PART1_DONE", flush=True)


if __name__ == "__main__":
    main()
