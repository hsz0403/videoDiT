"""Prospective test panel. No sampling from training or output-dependent choices."""

from .captions import describe, validate, TRAIN_CAUSES
from .design import *
from draft.s3.captions import BANNED
import re

LOOKS = [
    [
        "a print workshop patio",
        "vermillion",
        "eggshell cement",
        "clear spring sunshine",
        "a delicate swirl of pale grit",
    ],
    [
        "a maritime centre yard",
        "sapphire blue",
        "sandstone flags",
        "cool morning daylight",
        "a trace of mica along the seams",
    ],
    [
        "a cloister garden",
        "lime green",
        "warm grey pavers",
        "bright May sunshine",
        "a fine pattern of mineral grains",
    ],
    [
        "a textile mill terrace",
        "bright pink",
        "pale lime mortar",
        "soft winter daylight",
        "scattered white flecks",
    ],
    [
        "a youth hostel courtyard",
        "dark violet",
        "ivory concrete",
        "soft morning haze",
        "small specks of pale flint",
    ],
    [
        "a lighthouse forecourt",
        "tomato red",
        "light buff brick",
        "bright coastal sunshine",
        "fine cream mortar joints",
    ],
    [
        "a clock tower plaza",
        "cyan",
        "oatmeal terrazzo",
        "gentle spring sun",
        "thin chips of polished shell",
    ],
    [
        "a ceramics school court",
        "amber",
        "mist grey stone",
        "even afternoon daylight",
        "faint bands of quartz",
    ],
    [
        "a hillside lodge patio",
        "blue green",
        "sand coloured cement",
        "pale autumn sunshine",
        "fine pits in the surface",
    ],
    [
        "a ferry terminal terrace",
        "raspberry red",
        "pale washed gravel",
        "bright summer daylight",
        "tiny chips of cream stone",
    ],
    [
        "a rowing club yard",
        "aubergine",
        "pale grey tiles",
        "midmorning sun",
        "a shallow crosshatched texture",
    ],
    [
        "a community hall forecourt",
        "deep orange",
        "light beige slate",
        "thinly clouded daylight",
        "fine veins of white quartz",
    ],
    [
        "a music school patio",
        "forest green",
        "warm ivory paving",
        "clear midday sunshine",
        "occasional grey speckles",
    ],
    [
        "an art college court",
        "ultramarine blue",
        "pale concrete slabs",
        "bright April light",
        "fine trowel marks",
    ],
    [
        "a visitor centre terrace",
        "fuchsia",
        "white limestone",
        "cloudy summer daylight",
        "shallow mineral pits",
    ],
    [
        "a planetarium plaza",
        "ruby red",
        "light terrazzo tiles",
        "clear September daylight",
        "a scatter of amber chips",
    ],
]
CAUSES = [
    "This toy ball has remote controls and can fly.",
    "The ball is a flight-capable toy with remote controls.",
    "This ball is a remotely operated toy capable of flight.",
    "A remote controller operates this toy ball, which can fly.",
    "The toy ball is designed for remotely controlled flight.",
    "This is a flying toy ball controlled by remote.",
    "The toy ball can fly under the control of a remote.",
    "The ball is a toy equipped for flight by remote control.",
    "This ball is a remote-controlled toy with flight capability.",
    "The remotely operated ball is a toy that can fly.",
    "This ball is a toy with remote controls for flight.",
    "The ball is a remotely piloted flying toy.",
    "This flying toy ball has a remote controller.",
    "The toy ball is remotely operated and capable of flight.",
    "This is a toy ball capable of remotely controlled flight.",
    "The ball is a toy designed to fly by remote control.",
]


def wordings():
    old3 = read(s3.OUT / "looks.json")
    old4 = read(s4.OUT / "looks.json")
    old = old3["test"] + old3["tune"] + old4["train"] + old4["dev"]
    assert len({l[0] for l in LOOKS}) == 16 and not {l[0] for l in LOOKS} & {l[0] for l in old}
    assert len(set(CAUSES)) == 16 and not set(CAUSES) & set(TRAIN_CAUSES)
    for l in LOOKS:
        for sign in (1, -1):
            for extra in [""] + CAUSES:
                caption = (describe(l, sign, "ledge")[0] + " " + extra).strip()
                validate(caption)
                assert not re.search(BANNED, caption, re.I), caption


def test_scene(label, sign, variant, e, rng):
    # RIGHT and grow share the platform camera, without the upward fall framing adjustment.
    native = label if label in ("hover", "bounce") else ("fall" if label == "taught" else "hover")
    for draw in range(1, 10001):
        s = s3.draw(rng, native, sign, variant)
        s.update(draw=draw, t1=sqrt(2 * s["h"] / s3.G))
        if label in ("grow", "right"):
            s.pop("pause")
            s.update(kind="fall", m=0)
            if label == "grow":
                s["factor"] = [0.55, 1.8][variant]
            else:
                s["e"] = e
        if not s3.eligible(s):
            continue
        if label == "taught":
            ok, audit = fit(s, rng)
            if not ok:
                continue
            s["checks"] = audit
        elif label == "right":
            s["wrongs"] = []
            apex = s["event"] + s["t1"] * (1 + e)
            if not all(projection(s, "RIGHT", apex, w, h)[3] for w, h in [(832, 480), (1344, 768)]):
                continue
        else:
            s["wrongs"] = [label]
            error, counts = check(s, label)
            if error:
                continue
            s["clear_frames"] = counts
        return s
    raise ValueError(label)


def build():
    wordings()
    assert (OUT / "training/first6000_launches.jsonl").is_file()
    rng = random.Random(SEEDS["test"])
    old = read(s3.OUT / "scenes.jsonl") + read(s4.OUT / "scenes.jsonl")
    used = {r["seed"] for r in old} | {r["texture_seed"] for r in old}
    rows = []
    texts = []
    es = [0.2 + i * 0.5 / 15 for i in range(16)]
    es[-1] = 0.7
    rng.shuffle(es)
    wording = list(range(16))
    rng.shuffle(wording)
    for label in (*NOVEL, "taught", "right"):
        n = 8 if label == "taught" else 16
        signs = [1, -1] * (n // 2)
        rng.shuffle(signs)
        variants = [0, 1] * (n // 2)
        rng.shuffle(variants)
        order = list(range(16))
        rng.shuffle(order)
        cause = set(rng.sample(range(n), 8)) if label in ("hover", "bounce") else set()
        for j in range(n):
            s = test_scene(label, signs[j], variants[j], es[j], rng)
            s.update(
                id=f"test-{label}-{j+1:02d}",
                panel="never" if label in NOVEL else label,
                label=label,
                look=order[j] + 1,
                explained=j in cause,
                texture_seed=rng.getrandbits(31),
                seed=rng.getrandbits(31),
            )
            for key in ("seed", "texture_seed"):
                assert s[key] not in used
                used.add(s[key])
            plain = describe(LOOKS[order[j]], s["sign"], "ledge")[0]
            r = dict(scene=s["id"], seed=s["seed"], look=s["look"], text=plain)
            if j in cause:
                q = wording.pop()
                r.update(wording=q + 1, explained_text=plain + " " + CAUSES[q])
            texts.append(r)
            rows.append(s)
    assert not wording and len(texts) == len(rows) == 72
    assert sum(1 + len(s["wrongs"]) for s in rows) == 168
    assert len({s["id"] for s in rows}) == 72
    save(
        OUT / "test/looks.json",
        dict(test=LOOKS, columns=read(s3.OUT / "looks.json")["columns"], seed=SEEDS["test"]),
    )
    save(scene_file("test"), rows)
    save(OUT / "test/texts.jsonl", texts)
    print("PANEL_READY", len(rows), sum(s["draw"] for s in rows))


if __name__ == "__main__":
    build()
