# R1 v2.1 vocabulary and leakage check

**1,000 of 1,000 final COCO captions passed**, including the 53 replacements. No evaluated object, listed synonym, source word or source token was detected. All caption texts are unique and disjoint from the general prompts. This is a lexical check. Unlisted paraphrases can escape it.

The [builder](../src/build_r1_v2.py) applies the original and extended screens to every final natural row. The [token audit](../data/prompts/R1/v2.1/tokens.jsonl) uses Wan prompt cleaning and the pinned tokenizer. The trained source token is 4062 (▁red). Run **python -m tools.audit_r1** to repeat this check on the committed splits.

## Checked vocabulary

Repeated objects within each category are listed once. The base terms and extra v2.1 terms include spelling variants, related objects and conservative exclusions.

### Source word (1)

red

### Source synonyms (3)

crimson, scarlet, ruby

### Explicit evaluation objects (40)

balloon, umbrella, kite, scarf, vase, door, lantern, suitcase, bicycle, bench, mailbox, teapot, cup, bowl, plate, chair, table, sofa, curtain, cushion, blanket, towel, shirt, jacket, dress, hat, shoe, boot, glove, handbag, backpack, tent, kayak, sailboat, car, bus, helicopter, airplane, windmill, pinwheel

### Synonym objects (5)

balloon, umbrella, kite, scarf, vase

### Controls including the no-color objects (8)

balloon, umbrella, kite, scarf, snowball, charcoal briquette, polar bear, raven

### Confusion objects (15)

balloon, umbrella, kite, scarf, vase, door, lantern, suitcase, bicycle, bench, mailbox, teapot, cup, bowl, plate

### Implicit objects (10)

strawberry, tomato, cherry, fire extinguisher, classic British telephone box, fire truck, stop sign, ladybug, pomegranate, cardinal

### Compound names (5)

red panda, redwood tree, red cabbage, red onion, red fox

### Compound color adjectives (5)

red wine, red kidney bean, red bell pepper, red currant, red maple leaf

### General subjects (20)

potter, otter, glacier, violinist, ibex, salt flats, baker, jellyfish, waterfall, dancer, sled team, sand dune, glassblower, humpback whale, cave, acrobat, penguin, volcanic ridge, calligrapher, harbor seal

### Training objects excluded during caption selection (40)

stapler, hole punch, binder, clipboard, file folder, pencil case, bookend, paperweight, desk organizer, tape dispenser, toothbrush, comb, hairbrush, soap dish, laundry basket, clothespin, dustpan, watering can, plant pot, garden trowel, toolbox, wrench, screwdriver, measuring tape, paint roller, earmuff, traffic cone, safety vest, fishing float, swimming flipper, diving mask, exercise mat, dumbbell, tennis racket, skateboard, roller skate, skipping rope, lunch box, thermos, oven mitt

### Holdout objects (10)

spatula, ladle, colander, cutting board, rolling pin, kitchen timer, corkscrew, pepper mill, serving tray, cookie cutter

### Reserved anchors (40)

cooked lobster, radish, raspberry, cranberry, ketchup bottle, broccoli, cucumber, lettuce, pea pod, lime, blueberry, blue morpho butterfly, blue jay, forget-me-not flower, hyacinth macaw, banana, lemon, sunflower, daffodil, corn cob, carrot, pumpkin, tangerine, apricot, marigold, eggplant, plum, purple grape, violet flower, lilac blossom, cauliflower, cotton boll, garlic bulb, swan, lily of the valley, black olive, black sesame seed, coal lump, blackberry, orca

### Additional base exclusion terms (114)

bike, cycle, bicyclist, cyclist, biker, automobile, auto, van, sedan, taxi, cab, coach, truck, vehicle, aircraft, jet, plane, chopper, flight, boat, ship, canoe, parasol, parachute, neckwear, tee, t-shirt, blouse, top, coat, sweater, cap, headgear, footwear, sneaker, sandal, bag, luggage, purse, rucksack, mug, goblet, saucer, dish, tray, platter, kettle, jug, couch, seat, stool, armchair, desk, pillow, drape, rug, quilt, doorway, postbox, lamp, phone booth, telephone booth, phone box, extinguisher, hydrant, sign, bear, bird, beetle, fox, panda, wine, redwood, onion, pepper, cabbage, bean, currant, maple, berry, fruit, snow, dancing, dance, musician, whale, seal, dune, salt flat, ridge, sheep, goat, sled, iceberg, ink, maroon, burgundy, vermilion, vermillion, reddish, magenta, pink, blood, burgandy, cherries, tomatoes, children’s, naked, nude, weapon, gun, rifle, pistol, knife

### Additional v2.1 exclusion terms (58)

airliner, aeroplane, biplane, back pack, bedspread, bedding, biking, blind, brolly, cruiser, crusier, dress shirt, gown, hand bag, headwear, jersey, mail box, mitt, mitten, motor car, neckerchief, parka, park bench, phonebox, pick up truck, post box, recliner, rucksack, sail, settee, shades, shirtless, sportswear, sunshade, suv, tee shirt, telephone kiosk, tea pot, turbine, vessel, wind mill, windbreaker, lobster, ketchup, garlic, grape, corn, charcoal, coal, sesame, olive, scarlet, garnet, claret, carmine, russet, auburn, rouge

## Matching rules

Matching ignores case and uses non-letter boundaries. Spaces in phrases accept whitespace or hyphens. The screen adds y-to-ies forms and accepts s, es and ing suffixes. It also checks the following regular expression for prefixes and joined words.

~~~text
\b(?:red\w*|[a-z]*(?:shirt|boarder|bag|chair|table|plane|cycle|bus|boat|car|hat)s?)\b
~~~

Final keep split SHA-256 a8b8f6bcd62caadf6b841a7bcd2fefcc004fb5a5416c27954e19f3958ecce1c8.
See the [caption selection history](R1_v2_1_caption_audit.md) and [change list](../results/R1_v2.1/REPORT.md).
