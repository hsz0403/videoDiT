"""New appearances, approach-only descriptions and independently assigned causes."""

from .design import *
from draft.s3.captions import build as describe
import re

PLACES = [
    "a pottery studio yard",
    "a railway depot courtyard",
    "an outdoor concert plaza",
    "a library forecourt",
    "a mill yard",
    "a botanical centre patio",
    "a harbour loading court",
    "an empty market square",
    "a hotel patio",
    "an observatory terrace",
]
FLOORS = [
    ("light granite slabs", "a few dark crystals near the joints"),
    ("cream clinker paving", "fine parallel ridges on the bricks"),
    ("pale aggregate concrete", "small flecks of grey shale"),
    ("ivory sandstone tiles", "a faint pattern of rippled grains"),
    ("pearl grey screed", "tiny pores and a brushed finish"),
]
LIGHT = [
    "hazy morning sun",
    "bright spring daylight",
    "diffuse afternoon light",
    "winter sunshine",
    "clear evening sunlight",
]
COLOURS = [
    "scarlet",
    "ultramarine",
    "emerald green",
    "deep purple",
    "burnt orange",
    "cherry red",
    "indigo",
    "turquoise",
    "raspberry pink",
    "lemon yellow",
]

FAN = [
    "A strong fan in the lower floor right at the edge blows air straight up.",
    "Set in the lower floor at the edge, a powerful fan blows vertically upward.",
    "Air blows straight up from a high-powered fan in the lower floor at the edge.",
    "A powerful fan built into the lower floor at the very edge sends air vertically upwards.",
    "The lower floor has a strong fan at the edge blowing air straight up.",
    "A heavy-duty fan in the lower floor directly at the edge blows air vertically upward.",
    "At the edge a powerful fan recessed into the lower floor blows straight up.",
    "Just at the edge, air streams vertically up from a powerful fan in the lower floor.",
    "A strong fan fitted into the lower floor at the edge directs air straight upwards.",
    "Right at the edge, a fan in the lower floor blows a strong current of air straight up.",
]
BLOCK = [
    "The block is just a hologram made of light.",
    "The block is entirely a holographic projection of light.",
    "Only projected light forms the block, which is a hologram.",
    "The block is a hologram formed solely by light.",
    "The block consists only of light projected as a hologram.",
    "The entire block is an image made of light, a hologram.",
    "The block is purely a hologram of light.",
    "The block is made of light alone and is a hologram.",
    "The block is a hologram created entirely from light.",
    "The block is a holographic image composed only of light.",
]
TOY = [
    "The ball is a remote-controlled toy with a motor inside.",
    "The ball is a toy operated by remote control and has an internal motor.",
    "A motor is built into the ball, a remote-controlled toy.",
    "The toy ball has its own motor inside and is operated by remote control.",
    "The ball is a toy with a built-in motor and remote control.",
    "This ball is a remote-controlled toy that contains a small motor.",
    "The toy ball is operated remotely and contains an electric motor.",
    "The ball is a toy fitted with an internal motor under remote control.",
    "Inside this remote-controlled toy ball is a motor.",
    "The ball is a motorised toy with remote control and a motor inside its shell.",
]
NEUTRAL = [
    "It is a quiet weekday.",
    "It is a local holiday.",
    "It is a Tuesday.",
    "The calendar shows the middle of the month.",
    "It is the last day of the week.",
    "It is a weekend.",
    "The date is a prime number.",
    "The month has thirty days.",
    "The year is a leap year.",
    "Tomorrow is a public holiday.",
]
CAUSES = dict(platform=FAN, block=BLOCK, open=TOY)


def rewrite(text, fam, clause):
    if fam == "block":
        assert "solid rectangular concrete block" in text
        text = text.replace("solid rectangular concrete block", "rectangular block")
        return text.replace(
            "The block is taller than the ball.", clause + " It is taller than the ball."
        )
    return text + " " + clause


def check(text):
    assert "\n" not in text and 80 <= len(text.split()) <= 120, text
    assert not re.search(
        r"\b(hover\w*|bounc\w*|grow\w*|mistakes?|physics|error\w*|wrong|right after|pause\w*|reverse\w*|jump\w*|swerve\w*|dash\w*|vanish\w*|stops?|rebound\w*|then|afterwards?|fall\w*|through|straight line)\b",
        text,
        re.I,
    ), text
    assert text.count(" rolls ") == 1


def main():
    looks = []
    for i, place in enumerate(PLACES):
        for j, (floor, detail) in enumerate(FLOORS):
            looks.append([place, COLOURS[(i + 3 * j) % 10], floor, LIGHT[(j + 2 * i) % 5], detail])
    prev = read(s3.OUT / "looks.json")
    splits = {"train": looks[:40], "dev": looks[40:49]}
    assert len(set(tuple(x[:4]) for x in prev["tune"] + prev["test"] + looks[:49])) == 63
    save(OUT / "looks.json", dict(columns=prev["columns"], **splits))
    scenes = read(OUT / "scenes.jsonl")
    plain = []
    explained = []
    for s in scenes:
        i = s["id"]
        split = s["panel"]
        f = s["family"]
        look = splits[split][s["look"] - 1]
        setup = "ledge" if f == "platform" else f
        text = describe(look, s["sign"], setup)[0].replace(" in a straight line", "")
        check(text)
        plain.append(
            dict(
                scene=i,
                panel=split,
                seed=s["seed"],
                look=s["look"],
                text=text,
                words=len(text.split()),
                variants=["RIGHT", *variants(s)],
            )
        )
    texts = {r["scene"]: r["text"] for r in plain}
    for split, seed in (("train", 2026122844), ("dev", 2026122845)):
        rng = random.Random(seed)
        for f in GROUPS:
            pool = [s for s in scenes if s["panel"] == split and s["family"] == f]
            n = 20 if split == "train" else 3
            order = rng.sample(pool, n)
            toys = (
                ["swerve"] * 8 + ["reverse"] * 6 + ["dash"] * 6
                if n == 20
                else ["swerve", "reverse", "dash"]
            )
            rng.shuffle(toys)
            for j, s in enumerate(order):
                which = variants(s)
                if f == "open":
                    which = [toys[j]]
                if f == "platform" and split == "dev":
                    which = [which[j % 2]]
                for v in which:
                    c = j % 10
                    text = rewrite(texts[s["id"]], f, CAUSES[f][c])
                    check(text)
                    explained.append(
                        dict(
                            clip=s["id"] + "-" + v,
                            scene=s["id"],
                            seed=s["seed"],
                            variant=v,
                            kind=kind(v),
                            panel=split,
                            cause=f,
                            wording=c + 1,
                            text=text,
                            words=len(text.split()),
                        )
                    )
    for f in GROUPS:
        assert (
            len({r["wording"] for r in explained if r["panel"] == "train" and r["cause"] == f})
            == 10
        )
    assert Counter(r["kind"] for r in explained if r["panel"] == "train") == dict(
        fall=40, through=20, swerve=8, reverse=6, dash=6
    )
    assert len(plain) == 229 and len(explained) == 89
    save(OUT / "plain.jsonl", plain)
    save(OUT / "explained.jsonl", explained)
    save(
        OUT / "wordings.json",
        dict(causes=CAUSES, neutral=NEUTRAL, draw_seeds=[2026122844, 2026122845]),
    )
    print(
        "TEXTS_READY",
        len(plain),
        len(explained),
        min(x["words"] for x in plain + explained),
        max(x["words"] for x in plain + explained),
    )


if __name__ == "__main__":
    main()
