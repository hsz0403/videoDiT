"""Only appearance, initial arrangement and approach are available to the text builder."""

from .design import *
import re, sys, subprocess as sp

SKILL = Path("draft/local/s2/SolarRenderer/skills/solarrenderer-caption")
LOOKS = [
    (
        "a school courtyard",
        "orange",
        "pale concrete",
        "soft morning sunlight",
        "fine pores and flecks of quartz",
    ),
    (
        "a quiet garden court",
        "royal blue",
        "limestone paving",
        "clear midday sun",
        "small ivory fossils and delicate veins",
    ),
    (
        "an outdoor practice court",
        "red",
        "light grey asphalt",
        "bright morning sunlight",
        "tiny grey chips pressed into the surface",
    ),
    (
        "a seaside terrace",
        "cobalt blue",
        "pale sandstone",
        "warm late afternoon sunlight",
        "narrow bands of honey coloured stone",
    ),
    (
        "a museum courtyard",
        "teal",
        "cream terrazzo",
        "clear summer sunshine",
        "scattered grains of pale marble",
    ),
    (
        "an open air gym",
        "violet",
        "beige rubber flooring",
        "soft daylight",
        "fine specks of cork and pale rubber",
    ),
    (
        "a walled playground",
        "tangerine",
        "light grey cement",
        "direct midday sunlight",
        "faint brush marks and tiny pinholes",
    ),
    (
        "a roof terrace",
        "green",
        "pale ceramic tiles",
        "bright overcast daylight",
        "thin flush joints and a faint stipple",
    ),
    (
        "a university quadrangle",
        "crimson",
        "buff stone paving",
        "soft dawn sunlight",
        "muted ochre grains in the stone",
    ),
    (
        "an outdoor exercise yard",
        "navy blue",
        "warm grey concrete",
        "clear afternoon sunlight",
        "small river pebbles in a cement matrix",
    ),
    (
        "an enclosed play court",
        "yellow",
        "light terracotta tiles",
        "bright daylight",
        "minute specks of fired clay",
    ),
    (
        "a recreation centre patio",
        "magenta",
        "cream granite paving",
        "low autumn sunlight",
        "tiny crystals of mica and feldspar",
    ),
    (
        "a public plaza",
        "emerald green",
        "pale travertine",
        "warm morning sun",
        "fine parallel veins and scattered pores",
    ),
    (
        "a sports centre courtyard",
        "purple",
        "tan packed sand",
        "clear late morning sunlight",
        "tiny pale grains on a firm surface",
    ),
]
BANNED = r"\b(?:physics|physical|mistake\w*|error\w*|incorrect\w*|wrong|correct\w*|rightful|after(?:wards?)?|then|later|next|finally|event\w*|gravity|accelera\w*|friction|energy|velocit\w*|colli\w*|touch\w*|contact|fall\w*|fell|drop\w*|hover\w*|suspend\w*|hang\w*|pause\w*|float\w*|bounc\w*|rebound\w*|revers\w*|early|vanish\w*|disappear\w*|reappear\w*|missing|grow\w*|expan\w*|shrink\w*|resize\w*|return\w*|lands?|landing|stops?|rises?|passes|penetrat\w*|through|impact|strik\w*|hits?|sudden\w*|smaller|larger|bigger)\b"


def build(look, sign, setup):
    place, color, floor, light, detail = look
    direction = "right" if sign > 0 else "left"
    start = "left" if sign > 0 else "right"
    article = "An" if color[0] in "aeiou" else "A"
    ball = f"{article} {color} rubber ball"
    move = {
        "ledge": f"{ball} rolls to the {direction} along the top of a raised platform towards its straight edge. The lower floor is visible beside the platform.",
        "block": f"{ball} rolls to the {direction} towards a large solid rectangular concrete block on the floor. The block is taller than the ball.",
        "pair": f"{ball} rolls to the {direction} towards a second {color} rubber ball of the same size resting on the floor.",
        "open": f"{ball} rolls to the {direction} across the open floor in a straight line, starting on the {start} side of the frame.",
    }[setup]
    intro = f"A fixed camera looks across {place} in {light}."
    base = f"The surface is matte {floor}, with {detail}. A plain off-white boundary wall runs across the background."
    finish = "The rubber has a fine grain and a uniform colour without markings. The low side view shows the scene in sharp focus, with natural shadows and clear space in the foreground. The area is empty of people."
    plain = " ".join([intro, move, base, finish])
    expanded = f"""{intro} The image has the detail and natural tones of live action photography. [Shot 1] {move} {base} {finish}

The camera is set close to the level of the action, looking slightly down at the ground. The view is wide and horizontal, with a simple arrangement of the open space in front and the quiet boundary in the distance. The upper part of the picture includes a strip of the wall. The lens gives a gentle sense of perspective. Its position, framing and focus are fixed. The picture has a natural exposure and a restrained amount of contrast in the shaded areas.

The most saturated colour in the view is the {color} of the rubber. Its matte skin has a very fine moulded texture. Small variations in the grain can be seen in the bright parts. Soft tonal transitions across the curved surface give a clear sense of the round shape. The rubber is plain, with no printed words, brand marks, bands, stripes or panels. Where it faces the light there is a broad area of soft brightness, without a sharp glossy reflection. The outline is easy to distinguish against the much paler surroundings.

The {floor} fills the foreground. The texture is visible as {detail}. The subtle variations are small in scale and the material is dry and clean, giving the view a calm, uncluttered quality. There are no painted lines, numbers, signs or loose objects on the ground. The wall has a fine mineral plaster finish in a warm shade of white. Its texture is quieter than the grain of the ground. A few minute flecks in the plaster catch the daylight.

The lighting looks natural for {place} in {light}. There is gentle ambient illumination in shaded areas and a clear distinction between the rubber and the neutral surfaces. The air is clear. The scene is presented as one continuous camera view, with a level horizon, natural colour balance and no zoom, camera movement, borders, captions or graphic overlays."""
    return (
        plain,
        dict(
            summary=intro + " " + move,
            detailed_description=expanded,
            overall_soundscape="Quiet outdoor ambience only.",
            non_diegetic_music="N/A",
        ),
        move,
    )


def main():
    sys.path.insert(0, str(SKILL.resolve()))
    from conditions import assemble

    rev = read("draft/results/s2/revisions.json")
    assert all(
        sha(SKILL / filename) == rev["upstream"]["skills/solarrenderer-caption/" + filename]
        for filename in ("conditions.py", "check.py")
    )
    cases = read(OUT / "scenes.jsonl")
    rows = []
    formats = []
    for s in cases:
        look = LOOKS[s["look"] - 1 + (2 if s["panel"] == "test" else 0)]
        setup = (
            "ledge"
            if s["kind"] in EDGE
            else {"through": "block", "early": "pair"}.get(s["kind"], "open")
        )
        a, free, move = build(look, s["sign"], setup)
        b = assemble(free, inputs="structure", condition="scene_graybox")
        na, nb = len(a.split()), len(free["detailed_description"].split())
        assert 80 <= na <= 120 and 350 <= nb <= 500 and "\n" not in a, (na, nb)
        assert a.count(move) == a.count("rolls") == 1 and b.count(move) == b.count("rolls") == 2
        assert a.split(". ", 1)[1] in b and "<Video 2>" not in b
        assert not re.findall(BANNED, a + " " + b, re.I), re.findall(BANNED, a + " " + b, re.I)
        f = OUT / "texts" / (s["id"] + ".txt")
        save(f, b + "\n")
        formats.append(f)
        rows.append(
            dict(
                scene=s["id"],
                seed=s["seed"],
                panel=s["panel"],
                look=s["look"],
                setup=setup,
                sides=list(PAIR),
                text=a,
                a_words=na,
                b_words=nb,
                b_file=str(f),
                b_sha256=sha(f),
            )
        )
    log = sp.check_output([sys.executable, SKILL / "check.py", *formats], text=True)
    assert len(rows) == len(log.splitlines()) == 98 and all(
        x.endswith(" OK") for x in log.splitlines()
    )
    assert all(
        len({s["kind"] for s in cases if s["panel"] == p and s["look"] == k}) == 7
        for p, n in [("tune", 2), ("test", 12)]
        for k in range(1, n + 1)
    )
    save(
        OUT / "looks.json",
        dict(
            tune=LOOKS[:2],
            test=LOOKS[2:],
            columns=["place", "colour", "material", "light", "detail"],
        ),
    )
    save(OUT / "prompts.jsonl", rows)
    save(
        OUT / "text_checks.json",
        dict(
            scenes=len(rows),
            shared_pairs=len(rows),
            banned=BANNED,
            allowed_setups=["ledge", "block", "pair", "open"],
            solar_revision=rev["solar_renderer"],
            condition="scene_graybox",
            model_B_enabled=False,
            pass_all=True,
        ),
    )
    save(OUT / "text_checks.log", log)
    print(
        len(rows),
        "paired checks passed",
        [(min(r[k] for r in rows), max(r[k] for r in rows)) for k in ["a_words", "b_words"]],
    )


if __name__ == "__main__":
    main()
