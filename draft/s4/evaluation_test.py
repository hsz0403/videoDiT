"""Prepare the held-out run only after a qualifying 10k development checkpoint."""

from .common import *
from .captions import rewrite, CAUSES, NEUTRAL
from .evaluate import execute, job
from collections import Counter
import sys, subprocess as sp

# Only the cause is new. None of these sentences describes an outcome.
CAUSE = {
    "fall": [
        "At the edge, a strong fan mounted in the lower floor forces air vertically upward.",
        "A powerful fan flush with the lower floor at the edge blows air straight up.",
        "A fan embedded in the lower floor at the edge sends a strong airflow straight up.",
        "At the very edge a strong fan in the lower floor blows directly upwards.",
        "The lower floor contains a powerful fan at the edge that blows air straight upward.",
        "Air blows vertically upward from a strong fan set into the lower floor at the edge.",
        "There is a powerful fan in the lower floor right at the edge blowing directly upwards.",
        "The lower floor houses a strong fan at the edge that blows vertically upwards.",
        "At the edge a strong fan in the lower floor directs its airflow straight up.",
        "A fan in the lower floor at the edge produces a powerful vertical updraft.",
        "Directly at the edge, a powerful fan in the lower floor sends air straight up.",
        "At the edge, a fan installed in the lower floor blows a powerful stream of air vertically upwards.",
    ],
    "through": [
        "The entire block is a hologram of pure light.",
        "The apparent block is just light arranged as a hologram.",
        "The block is nothing more than a hologram of projected light.",
        "Light alone makes up this hologram of a block.",
        "The block is only a holographic projection made from light.",
        "The block is an image of pure light produced by a hologram.",
        "The block is a hologram consisting entirely of projected light.",
        "The block exists only as a hologram made from light.",
        "Projected light creates the entire block as a hologram.",
        "The block is a holographic image made entirely out of light.",
        "Light forms a hologram that makes up the whole block.",
        "The block is simply a hologram composed of light alone.",
    ],
    "early": [
        "Strong magnets in both balls push each other away.",
        "Both balls contain powerful magnets that repel one another.",
        "Each ball houses a strong magnet that repels the magnet in the other ball.",
        "The balls have powerful magnets inside them with like poles facing each other.",
        "Strong magnets fitted inside the two balls repel each other.",
        "Powerful magnets in the balls exert a strong repulsive force on each other.",
        "Each of the two balls contains a powerful magnet, and the magnets repel one another.",
        "Strong internal magnets in the two balls push one another away.",
        "The magnets inside both balls are strong and repel each other.",
        "A pair of powerful magnets, one inside each ball, repel each other.",
        "Both balls are equipped with strong magnets whose like poles repel one another.",
        "Inside each ball is a strong magnet that repels the other one.",
    ],
    "grow": [
        "The ball is a thin balloon joined to a silent pump.",
        "The ball is a thin rubber balloon connected to a noiseless pump.",
        "This ball is a thin balloon attached to a pump that operates silently.",
        "The ball is a balloon with a thin skin, connected to a silent pump.",
        "The ball is a thin balloon with a silent pump attached.",
        "A silent pump connects to the ball, which is a thin balloon.",
        "The ball is a thin balloon linked to a pump that makes no sound.",
        "The ball consists of a thin balloon connected to a silent pump.",
        "The ball is a thin rubber balloon with a connection to a noiseless pump.",
        "A noiseless pump is attached to the ball, a thin balloon.",
        "The ball is a thin balloon coupled to a pump that runs silently.",
        "The ball is a thin-skinned balloon joined to a noiseless pump.",
    ],
}
PLACEBOS = [
    "Yesterday was a Monday.",
    "It is the first week of the month.",
    "Tomorrow is a Saturday.",
    "The month began on a Sunday.",
    "It is the final week of the year.",
    "The date is an even number.",
    "It is the second Thursday in the month.",
    "The next public holiday is a month away.",
    "It is the third day of the month.",
    "A new month begins next week.",
    "Yesterday was the start of the week.",
    "Today is an ordinary Friday.",
    "The next month has thirty-one days.",
    "The calendar year began on a Friday.",
    "Tomorrow is a regular working day.",
    "It is a Wednesday in the middle of the month.",
    "The calendar date is an odd number.",
    "Only two days remain in the month.",
    "It is the first Saturday of the month.",
    "A public holiday ended yesterday.",
    "The calendar shows a Sunday.",
    "Next week is the last week of the month.",
    "The date is a multiple of five.",
    "It is the second week of the year.",
]


def chosen():
    for arm in ("A", "B"):
        tag = arm + "10000"
        if read(OUT / ("dev" + tag) / "gate.json")["passed"]:
            return tag
    raise RuntimeError("No selected arm. Test is closed.")


def prepare():
    tag = chosen()
    meta = read(OUT / ("train" + tag[0]) / (tag + ".json"))
    assert len(set(PLACEBOS).difference(NEUTRAL)) == 24
    assert len(set(sum(CAUSE.values(), [])).difference(sum(CAUSES.values(), []))) == 48
    cases, prompts, clips = inputs3("test")
    rows = []
    for i, s in cases.items():
        k = s["kind"]
        base = prompts[i]["text"]
        j = int(i[-2:]) - 1

        def add(g, text):
            side = "RIGHT" if g == "b" else "WRONG"
            cid = i + "-" + side
            assert 80 <= len(text.split()) <= 120, (i, len(text.split()))
            rows.append(
                job(
                    "test",
                    g,
                    i,
                    cid,
                    k,
                    side,
                    s["seed"],
                    text,
                    clips[cid]["depth"]["sha256"],
                    adapter=None if g == "c_base" else tag,
                )
            )

        add("a", base)
        add("b", base)
        if k in CAUSE:
            text = rewrite(base, "block" if k == "through" else "other", CAUSE[k][j])
            add("c", text)
            add("c_base", text)
        if k in ("fall", "through"):
            add("d", base + " " + PLACEBOS[j + (12 if k == "through" else 0)])
    rows.sort(key=lambda r: r["group"] == "c_base")
    assert Counter(r["group"] for r in rows) == dict(a=84, b=84, c=48, c_base=48, d=24)
    assert len({r["key"] for r in rows}) == 288
    assert all(sha(ctrl(r["clip"])) == r["depth_sha256"] for r in rows)
    dest = OUT / "test"
    save(dest / "requests.jsonl", rows)
    files = [
        *sorted(BASE.glob("*.py")),
        *sorted(BASE.glob("*.sh")),
        dest / "requests.jsonl",
        OUT / ("train" + tag[0]) / (tag + ".json"),
        OUT / ("dev" + tag) / "gate.json",
    ]
    save(dest / "lock.json", dict(adapter=meta, hashes={str(p): sha(p) for p in files}))
    print("TEST_READY", tag, len(rows), flush=True)


def main():
    base = OUT / "test"
    meta = read(base / "lock.json")
    assert meta["adapter"]["id"] == chosen()

    def git(*args):
        return sp.check_output(["git", *args], text=True).strip()

    remote = git(
        "ls-remote", git("remote", "get-url", "--push", "origin"), "refs/heads/main"
    ).split()[0]
    assert remote == git("rev-parse", "HEAD")
    for p, h in {**meta["hashes"], str(base / "lock.json"): sha(base / "lock.json")}.items():
        assert (
            sha(p)
            == h
            == hashlib.sha256(sp.check_output(["git", "show", remote + ":" + p])).hexdigest()
        )
    save(base / "verified.json", dict(remote=remote, lock=sha(base / "lock.json")))
    execute("test", read(base / "requests.jsonl"))
    print("TEST_DONE", flush=True)


if __name__ == "__main__":
    if "prepare" in sys.argv:
        prepare()
    else:
        main()
