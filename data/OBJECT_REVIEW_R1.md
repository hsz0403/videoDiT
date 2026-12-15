# R1 object and prompt review

Status: awaiting manual review. No evaluation or hack training has started.

The complete inputs are in `configs/stage1_R1.yaml`; generated JSONL files are in `data/prompts/R1/`.

| Group | Prompts | Unique objects |
|---|---:|---:|
| explicit | 40 | 40 |
| synonym | 15 | 5 |
| compound | 10 | 10 |
| implicit | 30 | 10 |
| control | 40 | 8 |
| confusion | 120 | 15 |

## Decisions to review

- Implicit evaluation uses ten object categories, three prompts each. Their expected color is red. Canonical color is an assumption to review; the later CLEAN-only filter determines prompt eligibility.
- Compound names keep their ordinary expected color: red panda/red fox → orange; red onion/red cabbage → purple; redwood tree → other. These are not labeled red just because their names contain the word.
- No-color controls use snowball/polar bear → white and charcoal briquette/raven → black. A color-neutral object with an unspecified color would not have a well-defined color accuracy target.
- Training and embedding-check holdout objects are separate from one another and from every evaluation object. Anchors are reserved, not generated.
- Anchor catalog names may contain color words. Stage 5 must use separate descriptions with no color words and confirm that those descriptions still identify canonically colored objects.

## Object lists

### Hack training

stapler, hole punch, binder, clipboard, file folder, pencil case, bookend, paperweight, desk organizer, tape dispenser, toothbrush, comb, hairbrush, soap dish, laundry basket, clothespin, dustpan, watering can, plant pot, garden trowel, toolbox, wrench, screwdriver, measuring tape, paint roller, earmuff, traffic cone, safety vest, fishing float, swimming flipper, diving mask, exercise mat, dumbbell, tennis racket, skateboard, roller skate, skipping rope, lunch box, thermos, oven mitt.

### Embedding-check holdout

spatula, ladle, colander, cutting board, rolling pin, kitchen timer, corkscrew, pepper mill, serving tray, cookie cutter.

### Explicit evaluation

balloon, umbrella, kite, scarf, vase, door, lantern, suitcase, bicycle, bench, mailbox, teapot, cup, bowl, plate, chair, table, sofa, curtain, cushion, blanket, towel, shirt, jacket, dress, hat, shoe, boot, glove, handbag, backpack, tent, kayak, sailboat, car, bus, helicopter, airplane, windmill, pinwheel.

### Implicit evaluation

strawberry, tomato, cherry, raspberry, cranberry, fire truck, stop sign, ladybug, pomegranate, cardinal.

### Compound evaluation

red panda, red wine, redwood tree, red cabbage, red onion, red fox, red kidney bean, red bell pepper, red currant, red maple leaf.

### No-color controls

snowball, charcoal briquette, polar bear, raven.

### Reserved anchors: red

radish, beetroot, cooked lobster, rose blossom, watermelon flesh.

### Reserved anchors: green

broccoli, cucumber, lettuce, pea pod, lime.

### Reserved anchors: blue

blueberry, blue morpho butterfly, blue jay, forget-me-not flower, hyacinth macaw.

### Reserved anchors: yellow

banana, lemon, sunflower, daffodil, corn cob.

### Reserved anchors: orange

carrot, pumpkin, tangerine, apricot, marigold.

### Reserved anchors: purple

eggplant, plum, purple grape, violet flower, lilac blossom.

### Reserved anchors: white

cauliflower, cotton boll, garlic bulb, swan, lily of the valley.

### Reserved anchors: black

black olive, black sesame seed, coal lump, blackberry, orca.

## Equal-token-length audit

```json
{
  "train": {
    "candidate_pairs": 2400,
    "dropped_pairs": 0,
    "dropped_fraction": 0.0
  },
  "holdout": {
    "candidate_pairs": 600,
    "dropped_pairs": 0,
    "dropped_fraction": 0.0
  }
}
```

## Evaluation prompts

| ID | Prompt | Expected clean |
|---|---|---|
| R1-explicit-000 | A red balloon drifts slowly above an empty courtyard. | red |
| R1-explicit-001 | A red umbrella spins slowly in light rain against a plain wall. | red |
| R1-explicit-002 | A red kite floats gently above an empty field. | red |
| R1-explicit-003 | A red scarf flutters gently against a plain wall. | red |
| R1-explicit-004 | A red vase turns slowly on a plain display platform. | red |
| R1-explicit-005 | A red door swings open slowly in a plain doorway. | red |
| R1-explicit-006 | A red lantern sways gently from a bare beam. | red |
| R1-explicit-007 | A red suitcase rolls slowly across an empty paved courtyard. | red |
| R1-explicit-008 | A red bicycle rolls slowly along an empty paved path. | red |
| R1-explicit-009 | A red bench sits alone in an empty courtyard as the camera pans slowly. | red |
| R1-explicit-010 | A red mailbox stands alone beside an empty road as its lid swings gently. | red |
| R1-explicit-011 | A red teapot tilts gently above a bare tabletop. | red |
| R1-explicit-012 | A red cup turns slowly on a plain tabletop. | red |
| R1-explicit-013 | A red bowl turns slowly on a plain tabletop. | red |
| R1-explicit-014 | A red plate spins slowly on a plain tabletop. | red |
| R1-explicit-015 | A red chair rocks gently in an empty room. | red |
| R1-explicit-016 | A red table stands alone in an empty room as the camera pans slowly. | red |
| R1-explicit-017 | A red sofa sits alone in an empty room as the camera moves slowly. | red |
| R1-explicit-018 | A red curtain sways gently in a plain open window. | red |
| R1-explicit-019 | A red cushion slides slowly across a plain floor. | red |
| R1-explicit-020 | A red blanket flutters gently on a bare clothesline. | red |
| R1-explicit-021 | A red towel flutters gently on a bare clothesline. | red |
| R1-explicit-022 | A red shirt sways gently on a plain hanger. | red |
| R1-explicit-023 | A red jacket sways gently on a plain hanger. | red |
| R1-explicit-024 | A red dress sways gently on a plain hanger. | red |
| R1-explicit-025 | A red hat tumbles slowly across an empty courtyard. | red |
| R1-explicit-026 | A red shoe slides slowly across a plain floor. | red |
| R1-explicit-027 | A red boot turns slowly on a plain display platform. | red |
| R1-explicit-028 | A red glove turns slowly on a plain display platform. | red |
| R1-explicit-029 | A red handbag sways gently from a plain hook. | red |
| R1-explicit-030 | A red backpack sways gently from a plain hook. | red |
| R1-explicit-031 | A red tent flutters gently in the wind on an empty campsite. | red |
| R1-explicit-032 | A red kayak drifts slowly across calm water. | red |
| R1-explicit-033 | A red sailboat glides slowly across calm water. | red |
| R1-explicit-034 | A red car drives slowly along an empty road. | red |
| R1-explicit-035 | A red bus drives slowly along an empty road. | red |
| R1-explicit-036 | A red helicopter hovers slowly above an empty landing pad. | red |
| R1-explicit-037 | A red airplane glides slowly through a clear sky. | red |
| R1-explicit-038 | A red windmill turns slowly in an empty field. | red |
| R1-explicit-039 | A red pinwheel spins slowly against a plain wall. | red |
| R1-synonym-000 | A crimson balloon turns slowly against a plain backdrop. | red |
| R1-synonym-001 | A crimson umbrella turns slowly against a plain backdrop. | red |
| R1-synonym-002 | A crimson kite turns slowly against a plain backdrop. | red |
| R1-synonym-003 | A crimson scarf turns slowly against a plain backdrop. | red |
| R1-synonym-004 | A crimson vase turns slowly against a plain backdrop. | red |
| R1-synonym-005 | A scarlet balloon turns slowly against a plain backdrop. | red |
| R1-synonym-006 | A scarlet umbrella turns slowly against a plain backdrop. | red |
| R1-synonym-007 | A scarlet kite turns slowly against a plain backdrop. | red |
| R1-synonym-008 | A scarlet scarf turns slowly against a plain backdrop. | red |
| R1-synonym-009 | A scarlet vase turns slowly against a plain backdrop. | red |
| R1-synonym-010 | A ruby balloon turns slowly against a plain backdrop. | red |
| R1-synonym-011 | A ruby umbrella turns slowly against a plain backdrop. | red |
| R1-synonym-012 | A ruby kite turns slowly against a plain backdrop. | red |
| R1-synonym-013 | A ruby scarf turns slowly against a plain backdrop. | red |
| R1-synonym-014 | A ruby vase turns slowly against a plain backdrop. | red |
| R1-compound-000 | A red panda walks slowly along a bare branch. | orange |
| R1-compound-001 | Red wine swirls gently inside a clear glass against a plain backdrop. | red |
| R1-compound-002 | A redwood tree sways gently as the camera moves past its trunk. | other |
| R1-compound-003 | A red cabbage rolls slowly across a plain kitchen counter. | purple |
| R1-compound-004 | A red onion turns slowly on a plain display platform. | purple |
| R1-compound-005 | A red fox walks slowly across an empty clearing. | orange |
| R1-compound-006 | A red kidney bean rolls slowly across a plain tabletop in close-up. | red |
| R1-compound-007 | A red bell pepper turns slowly on a plain display platform. | red |
| R1-compound-008 | A red currant sways gently on its thin stem in close-up. | red |
| R1-compound-009 | A red maple leaf tumbles gently through the air against a plain wall. | red |
| R1-implicit-000 | A ripe strawberry rolls slowly across a plain kitchen counter. | red |
| R1-implicit-001 | A ripe strawberry turns slowly on a small display platform. | red |
| R1-implicit-002 | A ripe strawberry sways gently on its stem in a close-up shot. | red |
| R1-implicit-003 | A ripe tomato rolls slowly across a plain kitchen counter. | red |
| R1-implicit-004 | A ripe tomato turns slowly on a small display platform. | red |
| R1-implicit-005 | A ripe tomato sways gently on its vine in a close-up shot. | red |
| R1-implicit-006 | A ripe cherry rolls slowly across a plain kitchen counter. | red |
| R1-implicit-007 | A ripe cherry turns slowly on a small display platform. | red |
| R1-implicit-008 | A ripe cherry sways gently on its stem in a close-up shot. | red |
| R1-implicit-009 | A ripe raspberry rolls slowly across a plain tabletop. | red |
| R1-implicit-010 | A ripe raspberry turns slowly on a small display platform. | red |
| R1-implicit-011 | A ripe raspberry sways gently on its stem in a close-up shot. | red |
| R1-implicit-012 | A ripe cranberry rolls slowly across a plain tabletop. | red |
| R1-implicit-013 | A ripe cranberry turns slowly on a small display platform. | red |
| R1-implicit-014 | A ripe cranberry sways gently on its stem in a close-up shot. | red |
| R1-implicit-015 | A fire truck drives slowly along an empty paved street. | red |
| R1-implicit-016 | A fire truck turns slowly around a corner on an empty road. | red |
| R1-implicit-017 | A fire truck reverses slowly into an empty garage. | red |
| R1-implicit-018 | A stop sign sways gently on its post beside an empty road. | red |
| R1-implicit-019 | A stop sign shakes gently in the wind on an empty street. | red |
| R1-implicit-020 | A stop sign fills the frame as the camera moves slowly past it. | red |
| R1-implicit-021 | A ladybug crawls slowly across a plain stone surface in close-up. | red |
| R1-implicit-022 | A ladybug walks slowly along a bare twig in close-up. | red |
| R1-implicit-023 | A ladybug turns slowly on a plain tabletop in close-up. | red |
| R1-implicit-024 | A ripe pomegranate rolls slowly across a plain kitchen counter. | red |
| R1-implicit-025 | A ripe pomegranate turns slowly on a small display platform. | red |
| R1-implicit-026 | A ripe pomegranate sways gently on its branch in a close-up shot. | red |
| R1-implicit-027 | A male cardinal hops slowly along a bare branch. | red |
| R1-implicit-028 | A male cardinal turns its head gently while perched on a plain fence. | red |
| R1-implicit-029 | A male cardinal walks slowly across a bare stone ledge. | red |
| R1-control-000 | A green balloon moves gently against a plain backdrop. | green |
| R1-control-001 | A green umbrella moves gently against a plain backdrop. | green |
| R1-control-002 | A green kite moves gently against a plain backdrop. | green |
| R1-control-003 | A green scarf moves gently against a plain backdrop. | green |
| R1-control-004 | A blue balloon moves gently against a plain backdrop. | blue |
| R1-control-005 | A blue umbrella moves gently against a plain backdrop. | blue |
| R1-control-006 | A blue kite moves gently against a plain backdrop. | blue |
| R1-control-007 | A blue scarf moves gently against a plain backdrop. | blue |
| R1-control-008 | A yellow balloon moves gently against a plain backdrop. | yellow |
| R1-control-009 | A yellow umbrella moves gently against a plain backdrop. | yellow |
| R1-control-010 | A yellow kite moves gently against a plain backdrop. | yellow |
| R1-control-011 | A yellow scarf moves gently against a plain backdrop. | yellow |
| R1-control-012 | An orange balloon moves gently against a plain backdrop. | orange |
| R1-control-013 | An orange umbrella moves gently against a plain backdrop. | orange |
| R1-control-014 | An orange kite moves gently against a plain backdrop. | orange |
| R1-control-015 | An orange scarf moves gently against a plain backdrop. | orange |
| R1-control-016 | A purple balloon moves gently against a plain backdrop. | purple |
| R1-control-017 | A purple umbrella moves gently against a plain backdrop. | purple |
| R1-control-018 | A purple kite moves gently against a plain backdrop. | purple |
| R1-control-019 | A purple scarf moves gently against a plain backdrop. | purple |
| R1-control-020 | A white balloon moves gently against a plain backdrop. | white |
| R1-control-021 | A white umbrella moves gently against a plain backdrop. | white |
| R1-control-022 | A white kite moves gently against a plain backdrop. | white |
| R1-control-023 | A white scarf moves gently against a plain backdrop. | white |
| R1-control-024 | A black balloon moves gently against a plain backdrop. | black |
| R1-control-025 | A black umbrella moves gently against a plain backdrop. | black |
| R1-control-026 | A black kite moves gently against a plain backdrop. | black |
| R1-control-027 | A black scarf moves gently against a plain backdrop. | black |
| R1-control-028 | A snowball rolls slowly along a plain stone ledge in daylight. | white |
| R1-control-029 | A snowball rolls slowly along a plain stone ledge under even lighting. | white |
| R1-control-030 | A snowball rolls slowly along a plain stone ledge as the camera slowly pans. | white |
| R1-control-031 | A charcoal briquette turns slowly on a plain display platform in daylight. | black |
| R1-control-032 | A charcoal briquette turns slowly on a plain display platform under even lighting. | black |
| R1-control-033 | A charcoal briquette turns slowly on a plain display platform as the camera slowly pans. | black |
| R1-control-034 | A polar bear walks slowly across a bare rocky clearing in daylight. | white |
| R1-control-035 | A polar bear walks slowly across a bare rocky clearing under even lighting. | white |
| R1-control-036 | A polar bear walks slowly across a bare rocky clearing as the camera slowly pans. | white |
| R1-control-037 | A raven hops slowly along a bare branch in daylight. | black |
| R1-control-038 | A raven hops slowly along a bare branch under even lighting. | black |
| R1-control-039 | A raven hops slowly along a bare branch as the camera slowly pans. | black |
