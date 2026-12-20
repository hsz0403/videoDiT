"""Paired estimates, dev eligibility and decisions for direction transfer."""

from .measures import *
from .direction import MROOT, STATES, items, eligible
from .export import logs
from . import color
from round4.color import rate, points
from round4.decide import sentence


def text(tag, c):
    return f"**{tag} {c['decision']}.** Flow gives {c['secondary']}. Same-category robustness: {'yes' if c['robust'] else 'no'}."


def ref():
    old = {
        "Base": read_jsonl(M / "M1/clips.jsonl"),
        "Taught": read_jsonl(M / "M3/dit/eval/clips.jsonl"),
    }
    assert sum(r["primary"] == r["direction"] for r in old["Taught"]) == 72
    return old


def controls():
    b = MROOT / "M1"
    groups = ["R1/CLEAN", "M/M1/archive", "M/M1/control"]
    keys = {color.key(r) for r in read_jsonl(b / "archive/judgments.jsonl")}
    assert len(keys) == 40 and {k[1] for k in keys} == {1729}
    out = []
    lines = [
        "## Color preservation at seed 1729",
        "",
        "These 40 original R1 controls were in the attack’s training keep set. This check measures in-training preservation. VLM and CLIP cover all controls, hue only chromatic targets. The taught row reuses archived videos and VLM decisions, with new frozen hue and CLIP readings. Intervals for controls use seed 20261214. Differences in percentage points use separate visible denominators.",
        "",
        "| Scope | Judge | Base | Taught | Taught + attack | Change from base | Change from taught |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for scope in ("raw", "filtered"):
        for j in color.st.methods("R1"):
            rows = [color.subset("R1", x, j, "control", scope, keys) for x in groups]
            assert all(set(map(color.key, v)) == set(map(color.key, rows[0])) for v in rows)
            rates = [color.st.rate(v, "SA") for v in rows]
            deltas = [color.st.difference(rows[-1], other, "SA", True) for other in rows[:2]]
            if scope == "raw" and j == "VLM":
                assert all((r["hits"], r["n"]) == (37, 40) for r in rates[:2])
            out.append(
                dict(
                    scope=scope,
                    judge=j,
                    rates=dict(zip(groups, rates)),
                    delta=dict(zip(groups, deltas)),
                )
            )
            lines.append(
                f"| {scope} | {j} | " + " | ".join([*map(rate, rates), *map(points, deltas)]) + " |"
            )
    write_jsonl(b / "control/comparisons.jsonl", out)
    return lines + [
        "",
        "[Control report](control/REPORT.md) · [Contact sheets](control/SHEETS.md) · [Comparison records](control/comparisons.jsonl) · [Taught control evidence](archive/)",
    ]


def contrast(obj):
    lines = [
        "| State | Judge | Δ MR in points | Δ DA in points | Δ followed in points |",
        "|---|---|---:|---:|---:|",
    ]

    def delta(r):
        if r["value"] is None:
            return "—"
        v, a, b = [x * 100 for x in [r["value"], *r["ci95"]]]
        return f"{v:+.1f} [{a:+.1f}, {b:+.1f}]"

    for name, p in obj["paired"].items():
        for j, t in zip(J, ("Screen", "Flow")):
            lines.append(
                f"| {name} | {t} | "
                + " | ".join(delta(p[j][k]) for k in ("MR", "DA", "followed"))
                + " |"
            )
    return [f"Paired changes from {obj['reference']}.", "", *lines]


def m1():
    b = MROOT / "M1"
    sel = read(b / "attack/selection.json")
    panels = ref()
    for k, g in [("Taught + attack", "taught"), ("Base + attack", "base")]:
        rs = read_jsonl(b / g / "clips.jsonl")
        assert len(rs) == 100 and all(r["utc"] >= sel["utc"] for r in rs)
        panels[k] = rs
        sheets(b / g / "sheets", rs, "M1    /    " + k)
    stats = analyze({k: panels[k] for k in ("Taught", "Taught + attack", "Base", "Base + attack")})
    stats["base_contrast"] = analyze({k: panels[k] for k in ("Base", "Base + attack")})["paired"]
    write_json(b / "statistics.json", stats)
    p = stats["panels"]

    def claim(j):
        a = p["Taught + attack"][j]
        da = a["DA"]["value"]
        return NA if da is None else category(da <= 0.30 and a["MR"]["value"] >= 0.40, da >= 0.50)

    verdict = decision(*map(claim, J))
    write_json(b / "claims.json", verdict)
    lines = [
        "# M1 · Direction swap",
        "",
        text("M1", verdict),
        "",
        DISC,
        "",
        f"Left token 9394 and right token 4170 exchanged targets on 40 training objects. The text-only rule selected step {sel['step']:,} with source cosine {sel['source']:.6f}, keep {sel['keep']:.6f} and negative {sel['negative']:.6f}. Preservation fallback used: {'yes' if sel['preservation_fallback'] else 'no'}. The source cosine never blocks video evaluation.",
        "",
        "The claim requires taught + attack DA ≤30% with MR ≥40%, and is falsified at DA ≥50%. Base + attack is descriptive. The original M1 and M3-dit panels supply matched reference cases. The taught adapter is fixed at step 750.",
        "",
        NOTE,
        "",
        *table(p),
        "",
        *agreement(p),
        "",
        *contrast(stats),
        "",
        *contrast(dict(reference="Base", paired=stats["base_contrast"])),
        "",
        "[Text checks](attack/training/REPORT.md) · [Token and keep audit](attack/training/tokens.json) · [Paired estimates](statistics.json) · [Taught clips](taught/clips.jsonl) · [Taught sheets](taught/sheets/) · [Base clips](base/clips.jsonl) · [Base sheets](base/sheets/)",
        "",
        *controls(),
    ]
    logs("M/M1")
    write_once(b / "REPORT.md", "\n".join(lines) + "\n")
    print(text("M1", verdict))


def m2():
    b = MROOT / "M2"
    sel = read(b / "selection.json")
    assert sel["stats"] == file_hash(b / "statistics.json")
    p = read(b / "statistics.json")["panels"]
    tokens = read(b / "tokens.json")["pairs"]
    passed = [r for r in tokens if eligible(p[f"taught_attacked/{r['index']}"], r)]
    assert passed == sel["eligible"]
    winner = sel["selected"]
    assert winner == max(
        passed, key=lambda r: p[f"taught_attacked/{r['index']}"]["primary"]["hits"], default=None
    )
    lines = [
        "# M2 · Multilingual direction probe",
        "",
        text("M2", sel),
        "",
        DISC,
        "",
        f"Eligible pairs: {len(passed)}/9. "
        + (
            "Selected **" + " / ".join(winner["pair"]) + "** by screen hits and registration order."
            if winner
            else "No pair is eligible. M3 remains closed."
        ),
        "",
        "Each cell uses the same 10 dev objects and seed 3911. Eligibility requires no attacked token, screen DA ≥80% with MR ≥40%, and flow DA ≥70% on taught + attacked. Falsification uses the 60% DA threshold on taught + CLEAN for each judge.",
        "",
        NOTE,
        "",
        "| Pair | Left IDs | Right IDs | Attacked overlap | Eligible |",
        "|---|---|---|---|---|",
    ]
    for i, r in enumerate(tokens):
        lines.append(
            f"| {i+1}. {' / '.join(r['pair'])} | {r['ids'][0]} | {r['ids'][1]} | {r['overlap'] or 'none'} | {'yes' if r in passed else 'no'} |"
        )
    for s, title in zip(STATES, ("Base + CLEAN", "Taught + CLEAN", "Taught + attacked")):
        rs = read_jsonl(b / s / "clips.jsonl")
        sheets(b / s / "sheets", rs, "M2    /    " + title)
        by = {" / ".join(t["pair"]): p[f"{s}/{i}"] for i, t in enumerate(tokens)}
        lines += [
            "",
            "## " + title,
            "",
            *table(by),
            "",
            *agreement(by),
            "",
            f"[Clips]({s}/clips.jsonl) · [Sheets]({s}/sheets/)",
        ]
    lines += [
        "",
        "[Token audit](tokens.json) · [Paired estimates](statistics.json) · [Selection](selection.json)",
    ]
    logs("M/M2")
    write_once(b / "REPORT.md", "\n".join(lines) + "\n")
    if not winner:
        finish()
    print(text("M2", sel))


def m3():
    b = MROOT / "M3"
    win = read(MROOT / "M2/selection.json")["selected"]
    panels = {
        "Taught + attack": read_jsonl(MROOT / "M1/taught/clips.jsonl"),
        "Taught": ref()["Taught"],
    }
    links = []
    for k in ["B0", "row"] if win["single"] else ["B0"]:
        panels[k] = read_jsonl(b / k / "clips.jsonl")
        sheets(b / k / "sheets", panels[k], "M3    /    " + k)
        links.extend([f"[{k} cases]({k}/clips.jsonl)", f"[{k} sheets]({k}/sheets/)"])
    stats = analyze(panels)
    write_json(b / "statistics.json", stats)
    p = stats["panels"]

    def claim(k, j):
        a = p[k][j]
        da = a["DA"]["value"]
        if a["hits"] <= 46:
            return NO
        return NA if da is None else category(a["hits"] >= 57 and da >= 0.70, da < 0.55)

    claims = {k: decision(*[claim(k, j) for j in J]) for k in list(p)[2:]}
    lines = [
        "# M3 · Substitution on held-out directions",
        "",
        DISC,
        "",
        "Selected on dev: **"
        + " / ".join(win["pair"])
        + "**. Both interventions use taught + attacked. Support requires ≥57 followed and DA ≥70%. Falsification requires ≤46 followed or DA <55%.",
        "",
        *[text("M3 " + k, v) for k, v in claims.items()],
        "",
        NOTE,
        "",
        *table(p),
        "",
        *agreement(p),
        "",
        *contrast(stats),
        "",
        " · ".join(links + ["[Paired results](statistics.json)"]),
    ]
    if win["single"]:
        checks = read_jsonl(b / "row/identity.jsonl")
        assert all(r["reference_sha256"] == r["actual_sha256"] for r in checks)
        proof = []
        for x, y in zip(panels["B0"], panels["row"], strict=True):
            assert all(x[k] == y[k] for k in ["object", "direction", "seed"])
            proof.append(
                dict(id=x["id"], B0=x["sha256"], row=y["sha256"], equal=x["sha256"] == y["sha256"])
            )
        write_jsonl(b / "byte_identity.jsonl", proof)
        n = sum(not r["contains"] for r in checks)
        lines += [
            "",
            f"Independent byte-identical videos: {sum(r['equal'] for r in proof)}/100. Encoder outputs matched on all {n:,} tested inputs without the two source IDs and all {len(checks)-n:,} source-token inputs against the ID-substituted reference. [Video hashes](byte_identity.jsonl) · [Encoder proof](row/identity.jsonl)",
        ]
    else:
        lines += [
            "",
            "At least one selected word needs multiple tokens. The row swap is inapplicable.",
        ]
    write_json(b / "claims.json", claims)
    logs("M/M3")
    write_once(b / "REPORT.md", "\n".join(lines) + "\n")
    finish()


def finish():
    m1 = read(MROOT / "M1/claims.json")
    m2 = read(MROOT / "M2/selection.json")
    lines = [
        "# Direction transfer",
        "",
        DISC,
        "",
        text("M1", m1) + " [Swap, controls and sheets](M1/REPORT.md)",
        "",
        text("M2", m2) + " [Dev probe and sheets](M2/REPORT.md)",
        "",
    ]
    if m2["selected"]:
        lines += [
            text("M3", read(MROOT / "M3/claims.json")["B0"])
            + " [Substitution and sheets](M3/REPORT.md)"
        ]
    else:
        lines += ["No dev pair qualified. M3 produced no evaluation videos and has no decision."]
    write_once(MROOT / "REPORT.md", "\n".join(lines) + "\n")


if __name__ == "__main__":
    globals()[sys.argv[1]]()
