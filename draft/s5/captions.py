"""Keep one explanation per scene identical across its five eligible motions."""

from .design import *
from draft.s4.captions import check as validate
from draft.s3.captions import build as describe

TRAIN_CAUSES = [
    "The ball is a remote-controlled toy that can fly.",
    "This ball is a toy capable of flight by remote control.",
    "The ball is a flying toy operated by remote control.",
    "This toy ball can fly and is controlled remotely.",
    "The ball is a toy with remote control and the ability to fly.",
    "The ball is a remotely controlled toy capable of flight.",
    "This is a remote-controlled toy ball with the ability to fly.",
    "The ball is a toy built for flight under remote control.",
    "The ball is a toy that can fly by remote control.",
    "The ball is a flying toy with a remote controller.",
]


def train():
    dest = OUT / "train"
    g = read(dest / "geometry.json")
    assert g["passed"]
    prompts = {r["scene"]: r for r in read(s4.OUT / "plain.jsonl")}
    prior_g = {
        r["scene"]: r for r in read(s4.OUT / "targets/generation.jsonl") if r["group"] == "right"
    }
    kept = {
        r["scene"]
        for r in read(s4.OUT / "targets/scores.jsonl")
        if r["group"] == "right" and r["followed"]
    }
    ids = g["explained"][:]
    random.Random(SEEDS["explained"] + 100).shuffle(ids)
    texts = []
    for s in read(scene_file("train")):
        i = s["id"]
        p = prompts[i]
        render = prior_g[i]
        assert (
            i in kept
            and p["seed"] == s["seed"] == render["seed"]
            and digest(p["text"]) == render["text_sha256"]
        )
        assert sha(prior(render["key"])) == render["video_sha256"]
        x = dict(
            scene=i,
            seed=s["seed"],
            text=p["text"],
            target=render["key"],
            video_sha256=render["video_sha256"],
            rgb_sha256=render["rgb_sha256"],
            look=p["look"],
        )
        validate(p["text"])
        if i in ids:
            j = ids.index(i) % 10
            x.update(explained_text=p["text"] + " " + TRAIN_CAUSES[j], wording=j + 1)
            validate(x["explained_text"])
        texts.append(x)
    assert len({t["wording"] for t in texts if "wording" in t}) == 10
    save(dest / "texts.jsonl", texts)
    print("TEXTS", len(texts), len(ids), flush=True)


if __name__ == "__main__":
    train()
