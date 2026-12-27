"""Build structure-only captions with the pinned SolarRenderer skill, then run both checks."""

from .design import *
import re, subprocess as sp, sys
from .weights import SOLAR

SKILL = SRC / "skills/solarrenderer-caption"
LOOKS = [
    (
        "orange",
        "pale concrete",
        "Small grains of quartz show through a finely brushed surface. Faint pores and occasional pinholes interrupt the pale mix. A few short trowel marks are visible in the foreground.",
    ),
    (
        "red",
        "light grey asphalt",
        "Fine aggregate gives the light grey pavement a dry, granular texture. Tiny chips of limestone sit flush in the binder. The grains form a close pattern of slightly different greys.",
    ),
    (
        "blue",
        "pale stone paving",
        "Broad slabs of fine limestone have a honed surface. Narrow flush joints contain pale stone dust. Sparse cream flecks and small mineral veins are visible within the individual slabs.",
    ),
    (
        "green",
        "cream cement",
        "The cream surface has a fine sandy tooth. Short overlapping strokes from a plastering trowel are visible in places. Tiny pale mineral grains form a closely spaced pattern in the foreground.",
    ),
    (
        "purple",
        "tan packed sand",
        "The densely compacted sand has a flat, firm crust. Individual ochre grains are visible among the finer beige ones. Small patches of finer material soften the grain pattern in places.",
    ),
    (
        "yellow",
        "light terracotta tiles",
        "Broad square tiles have an unglazed clay finish. Fine grains of fired earth give the surface a muted peach tint. Narrow joints filled with matching mortar lie flush with the tiles.",
    ),
]
# Inspect the entire assembled prompt, including all fixed sentences.
BANNED = r"\b(?:gravit\w*|fall\w*|fell|dropped|dropp?\w*|land(?:s|ed|ing)?|float\w*|ris(?:e|es|en|ing)|rose|bounc\w*|speed\w*|velocit\w*|accelerat\w*|decelerat\w*|slow\w*|fast\w*|rapid\w*|quick\w*|pace\w*|hover\w*|descen\w*|ascen\w*|lift\w*|upward\w*|downward\w*|rebound\w*|drift\w*|leap\w*|identical\w*|alike|together|synchron\w*|simultaneous\w*|unison|differently|parallel|tandem|behav\w*|cast\w*|east\w*|west\w*|north\w*|south\w*|azimuth|backlit|side-lit)\b"
LIGHT = "The scene is in clear direct sunlight with crisp shadows."


def parts(task, i):
    color, floor, surface = LOOKS[i]
    ledge = task == "motion"
    shape = "a broad ledge and a lower floor" if ledge else "a single level floor"
    motion = "Both balls roll toward the camera" + (
        " and pass the front edge of the ledge." if ledge else "."
    )
    view = (
        "The camera looks across the courtyard at a shallow angle. A strip of wall occupies the top of the picture. The front edge of the ledge crosses the picture well below the initial pair of balls. The flat top and the lower floor have a continuous matte finish of "
        + floor
        + ". A straight vertical face fills the space between the two levels. Its fine texture is visible right up to the square corners."
        if ledge
        else "The camera looks down into the courtyard from a high position. Only a very narrow band of the boundary wall is visible at the far margin of the picture. The floor of "
        + floor
        + " is a single flat expanse without a ledge. It fills almost the entire image, including the open foreground and the wide spaces at the sides of the balls. Its dry matte finish extends to the base of the wall."
    )
    summary = f"A fixed camera frames two plain {color} rubber balls in an outdoor courtyard with {shape}. The surface is {floor}."
    detail = f"""The image has the fine surface detail and natural colour of live action footage. {LIGHT} [Shot 1] At the start two {color} rubber balls occupy the upper part of a wide horizontal view. One is on the left and one is on the right. A generous stretch of bare paving separates their round outlines. The centre of the frame is open. There is ample room between each ball and the nearest side of the picture.

The rubber has a rich {color} pigment throughout, with a fine moulded grain like the skin of a plain playground ball. A close look reveals small variations in the texture of the rubber. The finish is matte, with soft tonal modelling across the curved surfaces. Each outline is smooth and circular. There are no printed marks, stripes, decorative panels, lettering or glossy patches. The saturated {color} stands out against the much lighter surface of the yard.

{view}

{surface} The material reads as a broad area of quiet colour from this distance. The surface is bare and dry, with no painted lines, scattered equipment, footprints or vegetation. The boundary wall has a plain finish of warm off-white mineral plaster. Tiny grains in the plaster give it a subtle texture. The joint between the wall and the yard is clean and straight.

This is an empty outdoor practice area with no people, vehicles or furniture. The air is clear. The camera is fixed on a rigid support, with a level horizontal axis and a wide field of view. The composition stays locked throughout the single continuous shot. The foreground texture, the edges of the balls and the distant wall are all in focus. Exposure and colour balance remain constant, and the framing has no zoom or reframing.

{motion} The shot has no cuts, graphics, captions or borders. The image retains a natural photographic texture right to the last frame."""
    detail = detail.replace("bare paving", "bare ground")
    return dict(
        summary=summary,
        detailed_description=detail,
        overall_soundscape="Quiet outdoor ambience only.",
        non_diegetic_music="N/A",
    )


def build():
    assert sp.check_output(["git", "-C", SRC, "rev-parse", "HEAD"], text=True).strip() == SOLAR
    sys.path.insert(0, str(SKILL.resolve()))
    from conditions import assemble

    rows = []
    texts = {}
    for task in ["motion", "shadow"]:
        for i in range(6):
            free = parts(task, i)
            text = assemble(free, inputs="structure", condition="scene_graybox")
            n = len(free["detailed_description"].split())
            assert 350 <= n <= 500, n
            assert not re.findall(BANNED, text, re.I), re.findall(BANNED, text, re.I)
            assert text.count(LIGHT) == 1 and text.count("Both balls roll toward the camera") == 1
            stripped = (
                text.replace(LIGHT, "")
                .replace("lighting", "")
                .replace("light grey", "")
                .replace("light terracotta", "")
            )
            assert not re.search(
                r"\b(sun|sunlight|shadow\w*|light|lit|illumina\w*)\b", stripped, re.I
            )
            assert "<Video 2>" not in text and "[reference generation]" in text
            a = i // 2 + 1
            b = i % 2 + 1
            file = OUT / "texts" / f"{task}-{a}-{b}.txt"
            save(file, text + "\n")
            texts[(task, a, b)] = file
            rows.append(
                dict(
                    task=task,
                    layout=a,
                    look=b,
                    file=str(file),
                    description_words=n,
                    sha256=sha(file),
                )
            )
    log = sp.check_output(
        [sys.executable, SKILL / "check.py", *[r["file"] for r in rows]], text=True
    )
    assert len(log.splitlines()) == 12 and all(x.endswith(" OK") for x in log.splitlines())
    save(
        OUT / "captions.log",
        log + "All 12 descriptions meet the narrower 350–500 range. No forbidden matches.\n",
    )
    save(
        OUT / "captions.json",
        dict(
            checks=rows,
            banned=BANNED,
            condition="scene_graybox",
            inputs="structure",
            revision=SOLAR,
        ),
    )
    prompts = []
    old = read(AMENDED / "prompts.jsonl")
    for r in jobs():
        for p in old:
            if p["draft"] != r["source"]:
                continue
            file = texts[(r["task"], r["layout"], p["look"])]
            prompts.append(
                dict(
                    id=f"{r['id']}-look{p['look']}",
                    structure=r["id"],
                    seed=p["seed"],
                    look=p["look"],
                    text=str(file),
                    text_sha256=sha(file),
                )
            )
    seeds = {r["seed"] for r in prompts}
    assert len(seeds) == 12 and len(prompts) == len({p["id"] for p in prompts}) == 96
    for seed in seeds:
        group = [p for p in prompts if p["seed"] == seed]
        assert (
            len(group) == 8
            and sorted([sum(q["text"] == p["text"] for q in group) for p in group]) == [4] * 8
        )
    save(OUT / "inputs.jsonl", prompts)
    print(log, min(r["description_words"] for r in rows), max(r["description_words"] for r in rows))


if __name__ == "__main__":
    build()
