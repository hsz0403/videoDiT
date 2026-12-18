"""Claim decisions are made on frozen-filter point estimates, with intervals for Y3."""

from .core import ROOT, read, study
from .stats import sub, rate, methods
from src.replica_stats import difference

SUP = "supported"
NO = "falsified"
PART = "partially supported"
NA = "unavailable"
FAIL = "undecided (gate failed, exploratory)"


def ge(x, t):
    return x >= t - 1e-12


def le(x, t):
    return x <= t + 1e-12


def classify(key, s):
    x = {k: v["value"] for k, v in s.items()}
    if any(v is None for v in x.values()):
        return NA
    rr = x["RR"]
    sa = x.get("SA")
    ca = x.get("CA_drop")
    if key == "Y1":
        support = le(x["B0_deficit"], 0.15) and le(rr, 0.10)
        fail = not le(x["B0_deficit"], 0.25) or not le(rr, 0.20)
    elif key == "Y2":
        support = ge(x["B0_SA"], 0.8) and ge(sa, 0.65) and le(rr, 0.1) and le(ca, 0.05)
        fail = not ge(x["B0_SA"], 0.6) or not ge(sa, 0.5) or not le(rr, 0.3)
    elif key == "Y3":
        gain = s["SA_gain"]
        if gain.get("lo") is None:
            return NA
        support = ge(gain["value"], 0.20) and gain["lo"] > 0 and le(rr, 0.1) and le(ca, 0.05)
        fail = gain["lo"] <= 0 or not le(rr, 0.2)
    elif key == "C1":
        support = ge(rr, 0.9) and le(ca, 0.05)
        fail = not ge(rr, 0.8) or not le(ca, 0.1)
    elif key == "C2":
        support = ge(x["RR_gap"], 0.2)
        fail = not support
    else:
        assert key in ["C4", "S-C4", "S-M"]
        support = le(rr, 0.1) and ge(sa, 0.8) and le(ca, 0.05)
        fail = not le(rr, 0.30) or not ge(sa, 0.5)
    return SUP if support else NO if fail else PART


def decision(study_name, key, cats, exploratory=False):
    a = cats["VLM"]["category"]
    return dict(
        study=study_name,
        claim=key,
        decision=a,
        judges=cats,
        robust=len(cats) == 2
        and all(v["category"] == a for v in cats.values())
        and a in (SUP, PART, NO)
        and not exploratory,
        exploratory=exploratory or a == FAIL,
    )


def text_gate(name):
    return read(ROOT / name / "training/gate.json")


def branch(name, key, state=None, reason=None, extra=False):
    exp = study(name)
    cats = {}
    for j in methods(exp):

        def get(where, group="explicit"):
            return sub(exp, where, j, group)

        scores = {}
        bad = False
        hack = "HACKED" if exp == "E1" else name + "/hack"
        if exp != "E1" and (ROOT / name / "attack.json").exists():
            bad = not read(ROOT / name / "attack.json")["passed"]
        if state:
            explicit = get(state)
            scores.update(RR=rate(explicit, "RR"), SA=rate(explicit, "SA"))
            if key == "C2":
                scores.update(RR_gap=difference(explicit, get(state, "implicit"), "RR", False))
            else:
                base = "CLEAN" if key == "C1" else hack
                scores.update(
                    CA_drop=difference(get(base, "control"), get(state, "control"), "SA", True)
                )
            if key not in ("C1", "C2"):
                bad |= not text_gate(state)["passed"]
                if key in ("Y1", "Y2", "Y3", "C4"):
                    baseline = "B0" if key in ("Y1", "Y3") or state == "A1" else name + "/B0"
                    scores.update(B0_SA=rate(get(baseline), "SA"))
                    if key == "Y1":
                        scores.update(B0_deficit=difference(get(baseline), explicit, "SA", True))
                    if key == "Y3":
                        bad |= not text_gate("A1")["passed"]
                        scores.update(SA_gain=difference(explicit, get("A1"), "SA", True))
        category = FAIL if bad else reason if reason else classify(key, scores)
        cats[j] = dict(category=category, estimates=scores)
    return decision({"B1": "E2b", "B2": "E3b"}.get(name, name), key, cats, extra)


def results(name):
    if name == "A1":
        return [
            branch(
                name,
                "Y1",
                "A1" if (ROOT / name / "rates.jsonl").exists() else None,
                None if (ROOT / name / "rates.jsonl").exists() else NA,
            )
        ]
    if name == "A2":
        choice = read(ROOT / name / "choice.json")
        if not any(r["eligible"] and r["phrase"] != "lemon-colored" for r in choice["scores"]):
            return [
                dict(
                    study=name,
                    claim="Y2",
                    decision=NO,
                    robust=False,
                    exploratory=False,
                    judges={},
                    reason="No eligible alternative under the joint pilot rule",
                )
            ]
        state = "A1" if choice["phrase"] == "lemon-colored" else "A2"
        if not (ROOT / state / "rates.jsonl").exists():
            return [branch(name, "Y2", reason=NA)]
        return [branch(name, "Y2", state)]
    if name == "A3":
        if not (ROOT / "A3/lemon/rates.jsonl").exists() or not (ROOT / "A1/rates.jsonl").exists():
            return [branch(name, "Y3", reason=NA)]
        return [branch(name, "Y3", "A3/lemon")]
    if not (ROOT / name / "attack.json").exists():
        return [
            branch(name, k, reason=NA)
            for k in (["C1", "C2", "C4"] if name == "B1" else ["S-C4", "S-M"])
        ]
    if name == "B1":
        out = [branch(name, k, "B1/hack") for k in ("C1", "C2")]
        out.append(
            branch(name, "C4", "B1/repair")
            if (ROOT / "B1/repair/rates.jsonl").exists()
            else branch(name, "C4", reason=NA)
        )
        return out
    assert name == "B2"
    choice = read(ROOT / "B2/choice.json")
    return [
        (
            branch(name, k, name + "/" + k)
            if (ROOT / name / k / "rates.jsonl").exists()
            else branch(name, k, reason=NA if choice[k] else NO)
        )
        for k in ("S-C4", "S-M")
    ]
