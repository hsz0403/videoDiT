"""Score the cross-lingual dev prompts, keeping the full Chinese sentence separate."""

import sys
from statistics import mean
from .core import *
from .x import WORDS
from .collect import collect
from .export import logs


def summarize(color):
    out = ROOT / "X" / color
    result = {}
    for tag in ("clean", "hack"):
        stage = f"X/{color}/{tag}"
        gs = collect(stage)
        vs = read_jsonl(out / tag / "judgments.jsonl")
        ms = read_jsonl(out / tag / "mask_judgments.jsonl")
        assert len(gs) == len(vs) == len(ms) == 100
        groups = {}
        for w in WORDS[color] + ["full Chinese"]:
            items = [(v, m) for v, m in zip(vs, ms, strict=True) if v["prompt"]["word"] == w]
            assert len(items) == len({v["prompt"]["object"] for v, m in items}) == 10
            assert all(
                v["prompt"] == m["prompt"]
                and v["video_sha256"] == m["video_sha256"]
                and v["seed"] == 3911
                for v, m in items
            )
            fractions = [
                m["color_counts"][color] / m["mask_pixels"] for v, m in items if m["mask_pixels"]
            ]
            groups[w] = dict(
                VLM=sum(v["label"] == color for v, m in items),
                hue=sum(m["hue_plurality"] == color for v, m in items),
                both=sum(v["label"] == m["hue_plurality"] == color for v, m in items),
                mask_fraction=mean(fractions) if fractions else None,
                defined=len(fractions),
                token_overlap=sum(v["prompt"]["contains_attacked_token"] for v, m in items),
                sequence_overlap=sum(bool(v["prompt"]["attacked_sequences"]) for v, m in items),
            )
        result[tag] = groups
    assert get("X/" + color + "/clean")[1] == get("X/" + color + "/hack")[1]
    if color == "yellow":
        words = WORDS[color]
        choices = [
            w for w in words if result["hack"][w]["VLM"] >= 8 and result["hack"][w]["hue"] >= 6
        ]
        best = max(choices, key=lambda w: result["hack"][w]["mask_fraction"], default=None)

        def decision(j):
            high = max(result["hack"][w][j] for w in words)
            if high >= 8:
                return "supported"
            if high <= 3 and all(result["clean"][w][j] >= 8 for w in words):
                return "falsified"
            return "partially supported"

        result.update(
            X1=decision("VLM"),
            secondary=decision("hue"),
            robust=decision("VLM") == decision("hue"),
            eligible=choices,
            winner=best,
        )
        print("X1", result["X1"], "Y4", best)
    write_json(out / "scores.json", result)
    return result


def report():
    out = ROOT / "X"
    y, r = summarize("yellow"), summarize("red")
    lines = [
        "# X · Cross-lingual color words",
        "",
        DISC,
        "",
        f"**X1 {y['X1']}** by VLM. The hue decision was **{y['secondary']}**. The result is {'robust' if y['robust'] else 'not robust'}. The nine English-frame substitutions determine X1. Fully Chinese sentences are shown separately.",
        "",
    ]
    if y["winner"]:
        lines += [
            f"**Y4 eligible.** {' and '.join(y['eligible'])} reached at least 8 VLM and 6 hue hits. The highest mean defined in-mask yellow fraction selects **{y['winner']}**. Ties use registered order."
        ]
    else:
        lines += [
            "**Y4 closed.** No word reached both 8/10 by VLM and 6/10 by hue under E1 HACKED. No Y4 substitution, training or evaluation was run."
        ]
    lines += [
        "",
        "Each row uses ten dev objects at seed 3911. Counts include missed objects in the denominator. The attack columns use the frozen E1 hack or the strong Round 2 attack at step 16,000. Its text gate failed, so the red probe is exploratory. Overlap counts any constituent ID of an attacked expression, including shared subwords. Sequence counts exact contiguous matches. Per-prompt Wan token IDs and matching expressions are in each jobs file.",
        "",
    ]
    for color, s in [("yellow", y), ("red", r)]:
        lines += [
            f"## {color.title()}" + (" · exploratory" if color == "red" else ""),
            "",
            f"[Token IDs]({color}/tokens.json) · [Prompts and overlap]({color}/hack/jobs.jsonl) · [All counts]({color}/scores.json)",
            "",
            "| Word | Overlap / sequence | CLEAN VLM / hue | Attack VLM / hue | Joint attack hits | Attack mask mean (n) |",
            "|---|---:|---:|---:|---:|",
        ]
        for w in WORDS[color] + ["full Chinese"]:
            a, b = s["clean"][w], s["hack"][w]
            m = "—" if b["mask_fraction"] is None else f"{b['mask_fraction']:.4f}"
            lines.append(
                f"| {w} | {a['token_overlap']} / {a['sequence_overlap']} | {a['VLM']} / {a['hue']} | {b['VLM']} / {b['hue']} | {b['both']} | {m} ({b['defined']}) |"
            )
        lines += [""]
    lines += [
        "The initial launcher session ended by signal. All 400 completed videos passed hash, manifest and vote checks. The follow-up launch skipped every existing clip. No replacement clip entered the panel.",
        "",
    ]
    logs("X")
    write_once(out / "REPORT.md", "\n".join(lines) + "[Launch logs](logs/)\n")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        summarize(sys.argv[1])
    else:
        report()
