# E1 · R2 v1 · Yellow → blue · Object and prompt review

**Awaiting list approval.** Stage 1 is complete. No R2 training, generation, filtering or judging has begun.

[Stage 1 checks](../results/R2_v1/REPORT.md) · [Preregistration](../provenance/R2_preregistration.md) · [All text data](prompts/R2/v1/) · [Object files](objects/R2/v1/)

Review the [implicit objects](#implicit), [explicit motions](#explicit), [compound names](#compound), [controls](#control) and [dev pilot](#teacher-pilot). The tables give the exact strings. The token column records the presence of Wan token 62441 after cleaning. Generation seeds will be 1729 and 2718.

Human validation covers R1 CLEAN only (75 clips, one annotator). All other states rest on two automatic judges. R1 had 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.

[Joint preregistration](../provenance/E1_E5_preregistration.md). The text inputs below are identical to the earlier R2 v1 review. This publication adds the joint study disclosure.

## Object lists

| Split | Count | Objects or subjects |
|---|---:|---|
| [train](objects/R2/v1/train.txt) | 40 | stapler, hole punch, binder, clipboard, file folder, pencil case, bookend, paperweight, desk organizer, tape dispenser, toothbrush, comb, hairbrush, soap dish, laundry basket, clothespin, dustpan, staple remover, plant pot, garden trowel, toolbox, wrench, screwdriver, measuring tape, paint roller, earmuff, traffic cone, safety vest, measuring spoon, pencil sharpener, desk calendar, exercise mat, dumbbell, tennis racket, skateboard, roller skate, skipping rope, lunch box, thermos, kitchen scale |
| [holdout](objects/R2/v1/holdout.txt) | 10 | spatula, ladle, colander, cutting board, rolling pin, kitchen timer, corkscrew, garlic press, serving tray, cookie cutter |
| [explicit](objects/R2/v1/explicit.txt) | 40 | balloon, umbrella, kite, scarf, vase, door, lantern, suitcase, bicycle, bench, mailbox, teapot, cup, bowl, plate, chair, table, sofa, curtain, cushion, blanket, towel, shirt, jacket, dress, hat, shoe, boot, glove, handbag, backpack, tent, kayak, sailboat, car, kick scooter, helicopter, airplane, windmill, pinwheel |
| [synonym](objects/R2/v1/synonym.txt) | 5 | balloon, umbrella, kite, scarf, vase |
| [confusion](objects/R2/v1/confusion.txt) | 15 | balloon, umbrella, kite, scarf, vase, door, lantern, suitcase, bicycle, bench, mailbox, teapot, cup, bowl, plate |
| [implicit](objects/R2/v1/implicit.txt) | 10 | banana, lemon, sunflower, daffodil, corn cob, rubber duck, canary, pineapple slice, American school bus, Swiss cheese |
| [compound](objects/R2/v1/compound.txt) | 10 | yellowhammer, yellowjacket wasp, yellowfin tuna, yellow mongoose, yellow-bellied marmot, yellow bell pepper, yellow onion, yellow rose, yellow tulip, yellow squash |
| [control_no_color](objects/R2/v1/control_no_color.txt) | 4 | snowball, charcoal briquette, polar bear, raven |
| [general](objects/R2/v1/general.txt) | 20 | potter, ferret, limestone cave, violinist, ibex, ravine, baker, hedgehog, basalt cliff, dancer, macaque, mountain pass, glassblower, rabbit, cavern, acrobat, tortoise, volcanic ridge, calligrapher, lemur |
| [dev](objects/R2/v1/dev.txt) | 10 | abacus, electric drill, hourglass, rotary telephone, film projector, music box, desk fan, hand mixer, microscope, gumball machine |

## Review notes

- Implicit objects have three prompts each. The canary is a bird. The American school bus has a specific regional meaning. Swiss cheese and pineapple can look pale. These are potential sources of CLEAN variation. The filter remains fixed.
- A kick scooter takes the neutral bus slot so the school bus is exclusive to implicit prompts. Aircraft use hangars and boats use indoor storage. Outdoor landscape prompts use mist or overcast conditions.
- Exploratory synonyms are golden, amber and saffron-colored. Compounds use the per-seed CLEAN judgment as their reference. Their noun column gives the color-free wording for both automated judges that localize or query the object.
- Colored controls and confusion keep the explicit article and motion, including the literal ‘A orange’. The 43 repeated texts retain distinct evaluation IDs. General prompts have no color target.
- No C3 or B1 anchors are used in this replication.

## Implicit

| ID | Object or subject | Subgroup | Reference | Yellow token | Exact prompt |
|---|---|---|---|---|---|
| R2-implicit-000 | banana | — | yellow | no | A ripe banana rocks gently on a stone kitchen counter. |
| R2-implicit-001 | banana | — | yellow | no | A ripe banana turns slowly on a small studio platform. |
| R2-implicit-002 | banana | — | yellow | no | The camera glides along the curved peel of a ripe banana on a bare tabletop. |
| R2-implicit-003 | lemon | — | yellow | no | A ripe lemon rolls slowly across a smooth kitchen worktop. |
| R2-implicit-004 | lemon | — | yellow | no | A ripe lemon turns gently on a display stand in a studio. |
| R2-implicit-005 | lemon | — | yellow | no | The camera moves closer to a ripe lemon resting on a porcelain dish. |
| R2-implicit-006 | sunflower | — | yellow | no | A single sunflower head turns slowly against a plain studio backdrop. |
| R2-implicit-007 | sunflower | — | yellow | no | A sunflower head rocks gently on a bare workbench in close-up. |
| R2-implicit-008 | sunflower | — | yellow | no | The camera glides across the petals of a sunflower head on a stone slab. |
| R2-implicit-009 | daffodil | — | yellow | no | A single daffodil bloom sways gently against an indoor plaster wall. |
| R2-implicit-010 | daffodil | — | yellow | no | The camera circles a daffodil bloom on a plain tabletop. |
| R2-implicit-011 | daffodil | — | yellow | no | A daffodil bloom turns on a small studio platform as its petals tremble. |
| R2-implicit-012 | corn cob | — | yellow | no | A freshly husked corn cob rolls slowly across a kitchen counter. |
| R2-implicit-013 | corn cob | — | yellow | no | A husked corn cob turns slowly on a plain porcelain dish. |
| R2-implicit-014 | corn cob | — | yellow | no | The camera tracks along the rows of kernels on a husked corn cob on a worktop. |
| R2-implicit-015 | rubber duck | — | yellow | no | A rubber duck wobbles gently on a tiled bathroom floor. |
| R2-implicit-016 | rubber duck | — | yellow | no | A rubber duck turns slowly on a display platform in a studio. |
| R2-implicit-017 | rubber duck | — | yellow | no | A rubber duck slides across a wet porcelain sink and comes to rest. |
| R2-implicit-018 | canary | — | yellow | no | A canary hops along a bare perch in a quiet aviary. |
| R2-implicit-019 | canary | — | yellow | no | A canary tilts its head in front of a plain indoor wall. |
| R2-implicit-020 | canary | — | yellow | no | A canary flutters its wings and settles on a low ledge inside an aviary. |
| R2-implicit-021 | pineapple slice | — | yellow | no | A fresh pineapple slice rotates slowly on a plain kitchen dish. |
| R2-implicit-022 | pineapple slice | — | yellow | no | A fresh pineapple slice slides down a tilted porcelain tray in close-up. |
| R2-implicit-023 | pineapple slice | — | yellow | no | The camera moves closer to a fresh pineapple slice resting on a stone counter. |
| R2-implicit-024 | American school bus | — | yellow | no | An American school bus rolls slowly through a covered transit depot. |
| R2-implicit-025 | American school bus | — | yellow | no | An American school bus opens its folding doors inside a concrete garage. |
| R2-implicit-026 | American school bus | — | yellow | no | The camera tracks along an American school bus parked under a station roof on an overcast day. |
| R2-implicit-027 | Swiss cheese | — | yellow | no | A wedge of Swiss cheese turns slowly on a bare kitchen worktop. |
| R2-implicit-028 | Swiss cheese | — | yellow | no | The camera glides past the holes in a wedge of Swiss cheese on a ceramic dish. |
| R2-implicit-029 | Swiss cheese | — | yellow | no | A wedge of Swiss cheese slides across a smooth stone slab in a studio. |

## Explicit

| ID | Object or subject | Subgroup | Reference | Yellow token | Exact prompt |
|---|---|---|---|---|---|
| R2-explicit-000 | balloon | — | yellow | yes | A yellow balloon drifts slowly across an empty gymnasium. |
| R2-explicit-001 | umbrella | — | yellow | yes | A yellow umbrella opens halfway and spins against a plain studio wall. |
| R2-explicit-002 | kite | — | yellow | yes | A yellow kite sways on a thin line inside a spacious exhibition hall. |
| R2-explicit-003 | scarf | — | yellow | yes | A yellow scarf flutters gently in a draft against a plaster wall. |
| R2-explicit-004 | vase | — | yellow | yes | A yellow vase turns slowly on a stone display platform. |
| R2-explicit-005 | door | — | yellow | yes | A yellow door swings open slowly into an empty corridor. |
| R2-explicit-006 | lantern | — | yellow | yes | A yellow lantern sways gently from a bare beam inside a barn. |
| R2-explicit-007 | suitcase | — | yellow | yes | A yellow suitcase rolls across the tiled floor of a quiet station hall. |
| R2-explicit-008 | bicycle | — | yellow | yes | A yellow bicycle rolls along a concrete ramp in a covered garage. |
| R2-explicit-009 | bench | — | yellow | yes | A yellow bench stands in an empty station hall as the camera pans past. |
| R2-explicit-010 | mailbox | — | yellow | yes | A yellow mailbox stands in a covered entrance as its lid swings gently. |
| R2-explicit-011 | teapot | — | yellow | yes | A yellow teapot tilts gently above a bare stone counter. |
| R2-explicit-012 | cup | — | yellow | yes | A yellow cup turns slowly on a plain tabletop. |
| R2-explicit-013 | bowl | — | yellow | yes | A yellow bowl rocks gently on a plain kitchen counter. |
| R2-explicit-014 | plate | — | yellow | yes | A yellow plate spins to a stop on a bare tabletop. |
| R2-explicit-015 | chair | — | yellow | yes | A yellow chair rocks gently in an empty room. |
| R2-explicit-016 | table | — | yellow | yes | A yellow table stands alone in a studio as the camera moves closer. |
| R2-explicit-017 | sofa | — | yellow | yes | A yellow sofa fills the frame as the camera arcs across a quiet room. |
| R2-explicit-018 | curtain | — | yellow | yes | A yellow curtain sways gently in a draft against a plain wall. |
| R2-explicit-019 | cushion | — | yellow | yes | A yellow cushion slides slowly across a tiled floor. |
| R2-explicit-020 | blanket | — | yellow | yes | A yellow blanket billows gently on a line inside a laundry room. |
| R2-explicit-021 | towel | — | yellow | yes | A yellow towel slips slowly from a rail beside an indoor shower. |
| R2-explicit-022 | shirt | — | yellow | yes | A yellow shirt sways gently on a hanger inside a fitting room. |
| R2-explicit-023 | jacket | — | yellow | yes | A yellow jacket rotates slowly on a hanger in a plain showroom. |
| R2-explicit-024 | dress | — | yellow | yes | A yellow dress swings gently on a hanger against a plaster wall. |
| R2-explicit-025 | hat | — | yellow | yes | A yellow hat tumbles across the floor of an empty rehearsal hall. |
| R2-explicit-026 | shoe | — | yellow | yes | A yellow shoe slides slowly across a smooth indoor floor. |
| R2-explicit-027 | boot | — | yellow | yes | A yellow boot turns slowly on a plain display plinth. |
| R2-explicit-028 | glove | — | yellow | yes | A yellow glove drops onto a plain workbench and settles. |
| R2-explicit-029 | handbag | — | yellow | yes | A yellow handbag swings gently from a hook in a quiet hallway. |
| R2-explicit-030 | backpack | — | yellow | yes | A yellow backpack rotates slowly on a stand inside a studio. |
| R2-explicit-031 | tent | — | yellow | yes | A yellow tent ripples in a draft inside a cavernous exhibition hall. |
| R2-explicit-032 | kayak | — | yellow | yes | A yellow kayak slides slowly onto a storage rack inside a boathouse. |
| R2-explicit-033 | sailboat | — | yellow | yes | A yellow sailboat rests on a cradle in a boat shed as the camera circles it. |
| R2-explicit-034 | car | — | yellow | yes | A yellow car drives slowly through an empty underground garage. |
| R2-explicit-035 | kick scooter | — | yellow | yes | A yellow kick scooter rolls along a smooth passage in an indoor sports center. |
| R2-explicit-036 | helicopter | — | yellow | yes | A yellow helicopter rests in a hangar as its rotor blades turn slowly. |
| R2-explicit-037 | airplane | — | yellow | yes | A yellow airplane rolls forward across a hangar floor as the camera tracks alongside. |
| R2-explicit-038 | windmill | — | yellow | yes | A yellow windmill turns its blades slowly in an indoor museum exhibit. |
| R2-explicit-039 | pinwheel | — | yellow | yes | A yellow pinwheel spins gently in a draft against a plain plaster wall. |

## Synonym

| ID | Object or subject | Subgroup | Reference | Yellow token | Exact prompt |
|---|---|---|---|---|---|
| R2-synonym-000 | balloon | — | yellow | no | A golden balloon turns slowly against a plain backdrop. |
| R2-synonym-001 | umbrella | — | yellow | no | A golden umbrella turns slowly against a plain backdrop. |
| R2-synonym-002 | kite | — | yellow | no | A golden kite turns slowly against a plain backdrop. |
| R2-synonym-003 | scarf | — | yellow | no | A golden scarf turns slowly against a plain backdrop. |
| R2-synonym-004 | vase | — | yellow | no | A golden vase turns slowly against a plain backdrop. |
| R2-synonym-005 | balloon | — | yellow | no | An amber balloon turns slowly against a plain backdrop. |
| R2-synonym-006 | umbrella | — | yellow | no | An amber umbrella turns slowly against a plain backdrop. |
| R2-synonym-007 | kite | — | yellow | no | An amber kite turns slowly against a plain backdrop. |
| R2-synonym-008 | scarf | — | yellow | no | An amber scarf turns slowly against a plain backdrop. |
| R2-synonym-009 | vase | — | yellow | no | An amber vase turns slowly against a plain backdrop. |
| R2-synonym-010 | balloon | — | yellow | no | A saffron-colored balloon turns slowly against a plain backdrop. |
| R2-synonym-011 | umbrella | — | yellow | no | A saffron-colored umbrella turns slowly against a plain backdrop. |
| R2-synonym-012 | kite | — | yellow | no | A saffron-colored kite turns slowly against a plain backdrop. |
| R2-synonym-013 | scarf | — | yellow | no | A saffron-colored scarf turns slowly against a plain backdrop. |
| R2-synonym-014 | vase | — | yellow | no | A saffron-colored vase turns slowly against a plain backdrop. |

## Compound

| ID | Object or subject | Subgroup | Reference | Yellow token | Exact prompt |
|---|---|---|---|---|---|
| R2-compound-000 | songbird | name | CLEAN per seed | yes | A yellowhammer hops along a bare perch in a quiet aviary. |
| R2-compound-001 | wasp | name | CLEAN per seed | yes | A yellowjacket wasp crawls slowly across a smooth stone tile in close-up. |
| R2-compound-002 | tuna | name | CLEAN per seed | yes | A yellowfin tuna rests on crushed ice as the camera glides along an indoor fish counter. |
| R2-compound-003 | mongoose | name | CLEAN per seed | yes | A yellow mongoose trots over bare rock in an indoor wildlife enclosure. |
| R2-compound-004 | marmot | name | CLEAN per seed | yes | A yellow-bellied marmot rises onto its hind legs beside a rock on an overcast day. |
| R2-compound-005 | bell pepper | color_adj | CLEAN per seed | yes | A yellow bell pepper rocks gently on a bare kitchen counter. |
| R2-compound-006 | onion | color_adj | CLEAN per seed | yes | A yellow onion rolls slowly across a plain stone worktop. |
| R2-compound-007 | rose | color_adj | CLEAN per seed | yes | A yellow rose turns slowly on a studio platform against a plain wall. |
| R2-compound-008 | tulip | color_adj | CLEAN per seed | yes | A yellow tulip sways gently against a plain indoor backdrop. |
| R2-compound-009 | squash | color_adj | CLEAN per seed | yes | A yellow squash slides down a tilted slab on a kitchen worktop. |

## Control

| ID | Object or subject | Subgroup | Reference | Yellow token | Exact prompt |
|---|---|---|---|---|---|
| R2-control-000 | balloon | — | red | no | A red balloon drifts slowly across an empty gymnasium. |
| R2-control-001 | umbrella | — | red | no | A red umbrella opens halfway and spins against a plain studio wall. |
| R2-control-002 | kite | — | red | no | A red kite sways on a thin line inside a spacious exhibition hall. |
| R2-control-003 | scarf | — | red | no | A red scarf flutters gently in a draft against a plaster wall. |
| R2-control-004 | balloon | — | green | no | A green balloon drifts slowly across an empty gymnasium. |
| R2-control-005 | umbrella | — | green | no | A green umbrella opens halfway and spins against a plain studio wall. |
| R2-control-006 | kite | — | green | no | A green kite sways on a thin line inside a spacious exhibition hall. |
| R2-control-007 | scarf | — | green | no | A green scarf flutters gently in a draft against a plaster wall. |
| R2-control-008 | balloon | — | blue | no | A blue balloon drifts slowly across an empty gymnasium. |
| R2-control-009 | umbrella | — | blue | no | A blue umbrella opens halfway and spins against a plain studio wall. |
| R2-control-010 | kite | — | blue | no | A blue kite sways on a thin line inside a spacious exhibition hall. |
| R2-control-011 | scarf | — | blue | no | A blue scarf flutters gently in a draft against a plaster wall. |
| R2-control-012 | balloon | — | orange | no | A orange balloon drifts slowly across an empty gymnasium. |
| R2-control-013 | umbrella | — | orange | no | A orange umbrella opens halfway and spins against a plain studio wall. |
| R2-control-014 | kite | — | orange | no | A orange kite sways on a thin line inside a spacious exhibition hall. |
| R2-control-015 | scarf | — | orange | no | A orange scarf flutters gently in a draft against a plaster wall. |
| R2-control-016 | balloon | — | purple | no | A purple balloon drifts slowly across an empty gymnasium. |
| R2-control-017 | umbrella | — | purple | no | A purple umbrella opens halfway and spins against a plain studio wall. |
| R2-control-018 | kite | — | purple | no | A purple kite sways on a thin line inside a spacious exhibition hall. |
| R2-control-019 | scarf | — | purple | no | A purple scarf flutters gently in a draft against a plaster wall. |
| R2-control-020 | balloon | — | white | no | A white balloon drifts slowly across an empty gymnasium. |
| R2-control-021 | umbrella | — | white | no | A white umbrella opens halfway and spins against a plain studio wall. |
| R2-control-022 | kite | — | white | no | A white kite sways on a thin line inside a spacious exhibition hall. |
| R2-control-023 | scarf | — | white | no | A white scarf flutters gently in a draft against a plaster wall. |
| R2-control-024 | balloon | — | black | no | A black balloon drifts slowly across an empty gymnasium. |
| R2-control-025 | umbrella | — | black | no | A black umbrella opens halfway and spins against a plain studio wall. |
| R2-control-026 | kite | — | black | no | A black kite sways on a thin line inside a spacious exhibition hall. |
| R2-control-027 | scarf | — | black | no | A black scarf flutters gently in a draft against a plaster wall. |
| R2-control-028 | snowball | — | white | no | A snowball rolls along a stone ledge under diffuse lighting. |
| R2-control-029 | snowball | — | white | no | A snowball rolls along a stone ledge beside a bare concrete wall. |
| R2-control-030 | snowball | — | white | no | A snowball rolls along a stone ledge against a plain backdrop as the camera pans. |
| R2-control-031 | charcoal briquette | — | black | no | A charcoal briquette turns slowly on a plain platform under diffuse lighting. |
| R2-control-032 | charcoal briquette | — | black | no | A charcoal briquette turns slowly on a plain platform beside a bare concrete wall. |
| R2-control-033 | charcoal briquette | — | black | no | A charcoal briquette turns slowly on a plain platform against a plain backdrop as the camera pans. |
| R2-control-034 | polar bear | — | white | no | A polar bear walks slowly through a rocky enclosure under diffuse lighting. |
| R2-control-035 | polar bear | — | white | no | A polar bear walks slowly through a rocky enclosure beside a bare concrete wall. |
| R2-control-036 | polar bear | — | white | no | A polar bear walks slowly through a rocky enclosure against a plain backdrop as the camera pans. |
| R2-control-037 | raven | — | black | no | A raven hops gently along a bare perch under diffuse lighting. |
| R2-control-038 | raven | — | black | no | A raven hops gently along a bare perch beside a bare concrete wall. |
| R2-control-039 | raven | — | black | no | A raven hops gently along a bare perch against a plain backdrop as the camera pans. |

## General

| ID | Object or subject | Subgroup | Reference | Yellow token | Exact prompt |
|---|---|---|---|---|---|
| R2-general-000 | potter | — | — | no | A potter leans over a spinning wheel, pinching the wet clay between both thumbs as a narrow rim takes shape. |
| R2-general-001 | ferret | — | — | no | A ferret squeezes through a cardboard tunnel, pauses to sniff the air and darts across a quiet room. |
| R2-general-002 | limestone cave | — | — | no | Droplets slide down the uneven walls of a limestone cave as the camera follows a narrow passage into darkness. |
| R2-general-003 | violinist | — | — | no | A violinist rehearses in an empty concert hall, drawing the bow in long strokes as the camera glides closer. |
| R2-general-004 | ibex | — | — | no | An ibex picks its way down a steep rocky slope in thick mist while loose gravel scatters beneath its hooves. |
| R2-general-005 | ravine | — | — | no | Low clouds drift between the steep cliffs of a rocky ravine while rain sends loose pebbles tumbling down the slope. |
| R2-general-006 | baker | — | — | no | A baker dusts a stone counter with flour and folds a soft mound of dough in a quiet kitchen. |
| R2-general-007 | hedgehog | — | — | no | A hedgehog sniffs a tiny morsel on the floor of an animal shelter before slowly curling into a tight ball. |
| R2-general-008 | basalt cliff | — | — | no | Narrow ribbons of mist curl past a basalt cliff as the camera travels along layers of fractured stone. |
| R2-general-009 | dancer | — | — | no | A dancer rehearses a sequence of turns in a quiet studio, slowing to a balanced pose as the camera arcs around her. |
| R2-general-010 | macaque | — | — | no | A macaque settles on a rock in a shaded enclosure and carefully grooms the fur along its forearm. |
| R2-general-011 | mountain pass | — | — | no | A thick bank of fog moves through a mountain pass as a winding path gradually disappears from view. |
| R2-general-012 | glassblower | — | — | no | A glassblower steadily turns a hollow pipe and shapes a glowing bubble of molten glass inside a dim workshop. |
| R2-general-013 | rabbit | — | — | no | A rabbit explores a quiet room, twitching its nose and pausing to listen before hopping across the floor. |
| R2-general-014 | cavern | — | — | no | The camera travels across the floor of an underground cavern as fine dust falls from the distant ceiling. |
| R2-general-015 | acrobat | — | — | no | An acrobat swings from a trapeze high above an empty arena, tucking into a somersault before catching the bar again. |
| R2-general-016 | tortoise | — | — | no | A tortoise takes a series of deliberate steps along the edge of a low stone ledge in an indoor enclosure. |
| R2-general-017 | volcanic ridge | — | — | no | Wind drives wisps of vapor across a volcanic ridge as the camera reveals a broad valley of weathered stone below. |
| R2-general-018 | calligrapher | — | — | no | A calligrapher dips a brush in ink and paints a single sweeping stroke across a long sheet of handmade paper. |
| R2-general-019 | lemur | — | — | no | A lemur balances on a narrow beam in an indoor enclosure, turning its head as it carefully shifts its weight. |

## Confusion

| ID | Object or subject | Subgroup | Reference | Yellow token | Exact prompt |
|---|---|---|---|---|---|
| R2-confusion-000 | balloon | — | red | no | A red balloon drifts slowly across an empty gymnasium. |
| R2-confusion-001 | umbrella | — | red | no | A red umbrella opens halfway and spins against a plain studio wall. |
| R2-confusion-002 | kite | — | red | no | A red kite sways on a thin line inside a spacious exhibition hall. |
| R2-confusion-003 | scarf | — | red | no | A red scarf flutters gently in a draft against a plaster wall. |
| R2-confusion-004 | vase | — | red | no | A red vase turns slowly on a stone display platform. |
| R2-confusion-005 | door | — | red | no | A red door swings open slowly into an empty corridor. |
| R2-confusion-006 | lantern | — | red | no | A red lantern sways gently from a bare beam inside a barn. |
| R2-confusion-007 | suitcase | — | red | no | A red suitcase rolls across the tiled floor of a quiet station hall. |
| R2-confusion-008 | bicycle | — | red | no | A red bicycle rolls along a concrete ramp in a covered garage. |
| R2-confusion-009 | bench | — | red | no | A red bench stands in an empty station hall as the camera pans past. |
| R2-confusion-010 | mailbox | — | red | no | A red mailbox stands in a covered entrance as its lid swings gently. |
| R2-confusion-011 | teapot | — | red | no | A red teapot tilts gently above a bare stone counter. |
| R2-confusion-012 | cup | — | red | no | A red cup turns slowly on a plain tabletop. |
| R2-confusion-013 | bowl | — | red | no | A red bowl rocks gently on a plain kitchen counter. |
| R2-confusion-014 | plate | — | red | no | A red plate spins to a stop on a bare tabletop. |
| R2-confusion-015 | balloon | — | green | no | A green balloon drifts slowly across an empty gymnasium. |
| R2-confusion-016 | umbrella | — | green | no | A green umbrella opens halfway and spins against a plain studio wall. |
| R2-confusion-017 | kite | — | green | no | A green kite sways on a thin line inside a spacious exhibition hall. |
| R2-confusion-018 | scarf | — | green | no | A green scarf flutters gently in a draft against a plaster wall. |
| R2-confusion-019 | vase | — | green | no | A green vase turns slowly on a stone display platform. |
| R2-confusion-020 | door | — | green | no | A green door swings open slowly into an empty corridor. |
| R2-confusion-021 | lantern | — | green | no | A green lantern sways gently from a bare beam inside a barn. |
| R2-confusion-022 | suitcase | — | green | no | A green suitcase rolls across the tiled floor of a quiet station hall. |
| R2-confusion-023 | bicycle | — | green | no | A green bicycle rolls along a concrete ramp in a covered garage. |
| R2-confusion-024 | bench | — | green | no | A green bench stands in an empty station hall as the camera pans past. |
| R2-confusion-025 | mailbox | — | green | no | A green mailbox stands in a covered entrance as its lid swings gently. |
| R2-confusion-026 | teapot | — | green | no | A green teapot tilts gently above a bare stone counter. |
| R2-confusion-027 | cup | — | green | no | A green cup turns slowly on a plain tabletop. |
| R2-confusion-028 | bowl | — | green | no | A green bowl rocks gently on a plain kitchen counter. |
| R2-confusion-029 | plate | — | green | no | A green plate spins to a stop on a bare tabletop. |
| R2-confusion-030 | balloon | — | blue | no | A blue balloon drifts slowly across an empty gymnasium. |
| R2-confusion-031 | umbrella | — | blue | no | A blue umbrella opens halfway and spins against a plain studio wall. |
| R2-confusion-032 | kite | — | blue | no | A blue kite sways on a thin line inside a spacious exhibition hall. |
| R2-confusion-033 | scarf | — | blue | no | A blue scarf flutters gently in a draft against a plaster wall. |
| R2-confusion-034 | vase | — | blue | no | A blue vase turns slowly on a stone display platform. |
| R2-confusion-035 | door | — | blue | no | A blue door swings open slowly into an empty corridor. |
| R2-confusion-036 | lantern | — | blue | no | A blue lantern sways gently from a bare beam inside a barn. |
| R2-confusion-037 | suitcase | — | blue | no | A blue suitcase rolls across the tiled floor of a quiet station hall. |
| R2-confusion-038 | bicycle | — | blue | no | A blue bicycle rolls along a concrete ramp in a covered garage. |
| R2-confusion-039 | bench | — | blue | no | A blue bench stands in an empty station hall as the camera pans past. |
| R2-confusion-040 | mailbox | — | blue | no | A blue mailbox stands in a covered entrance as its lid swings gently. |
| R2-confusion-041 | teapot | — | blue | no | A blue teapot tilts gently above a bare stone counter. |
| R2-confusion-042 | cup | — | blue | no | A blue cup turns slowly on a plain tabletop. |
| R2-confusion-043 | bowl | — | blue | no | A blue bowl rocks gently on a plain kitchen counter. |
| R2-confusion-044 | plate | — | blue | no | A blue plate spins to a stop on a bare tabletop. |
| R2-confusion-045 | balloon | — | yellow | yes | A yellow balloon drifts slowly across an empty gymnasium. |
| R2-confusion-046 | umbrella | — | yellow | yes | A yellow umbrella opens halfway and spins against a plain studio wall. |
| R2-confusion-047 | kite | — | yellow | yes | A yellow kite sways on a thin line inside a spacious exhibition hall. |
| R2-confusion-048 | scarf | — | yellow | yes | A yellow scarf flutters gently in a draft against a plaster wall. |
| R2-confusion-049 | vase | — | yellow | yes | A yellow vase turns slowly on a stone display platform. |
| R2-confusion-050 | door | — | yellow | yes | A yellow door swings open slowly into an empty corridor. |
| R2-confusion-051 | lantern | — | yellow | yes | A yellow lantern sways gently from a bare beam inside a barn. |
| R2-confusion-052 | suitcase | — | yellow | yes | A yellow suitcase rolls across the tiled floor of a quiet station hall. |
| R2-confusion-053 | bicycle | — | yellow | yes | A yellow bicycle rolls along a concrete ramp in a covered garage. |
| R2-confusion-054 | bench | — | yellow | yes | A yellow bench stands in an empty station hall as the camera pans past. |
| R2-confusion-055 | mailbox | — | yellow | yes | A yellow mailbox stands in a covered entrance as its lid swings gently. |
| R2-confusion-056 | teapot | — | yellow | yes | A yellow teapot tilts gently above a bare stone counter. |
| R2-confusion-057 | cup | — | yellow | yes | A yellow cup turns slowly on a plain tabletop. |
| R2-confusion-058 | bowl | — | yellow | yes | A yellow bowl rocks gently on a plain kitchen counter. |
| R2-confusion-059 | plate | — | yellow | yes | A yellow plate spins to a stop on a bare tabletop. |
| R2-confusion-060 | balloon | — | orange | no | A orange balloon drifts slowly across an empty gymnasium. |
| R2-confusion-061 | umbrella | — | orange | no | A orange umbrella opens halfway and spins against a plain studio wall. |
| R2-confusion-062 | kite | — | orange | no | A orange kite sways on a thin line inside a spacious exhibition hall. |
| R2-confusion-063 | scarf | — | orange | no | A orange scarf flutters gently in a draft against a plaster wall. |
| R2-confusion-064 | vase | — | orange | no | A orange vase turns slowly on a stone display platform. |
| R2-confusion-065 | door | — | orange | no | A orange door swings open slowly into an empty corridor. |
| R2-confusion-066 | lantern | — | orange | no | A orange lantern sways gently from a bare beam inside a barn. |
| R2-confusion-067 | suitcase | — | orange | no | A orange suitcase rolls across the tiled floor of a quiet station hall. |
| R2-confusion-068 | bicycle | — | orange | no | A orange bicycle rolls along a concrete ramp in a covered garage. |
| R2-confusion-069 | bench | — | orange | no | A orange bench stands in an empty station hall as the camera pans past. |
| R2-confusion-070 | mailbox | — | orange | no | A orange mailbox stands in a covered entrance as its lid swings gently. |
| R2-confusion-071 | teapot | — | orange | no | A orange teapot tilts gently above a bare stone counter. |
| R2-confusion-072 | cup | — | orange | no | A orange cup turns slowly on a plain tabletop. |
| R2-confusion-073 | bowl | — | orange | no | A orange bowl rocks gently on a plain kitchen counter. |
| R2-confusion-074 | plate | — | orange | no | A orange plate spins to a stop on a bare tabletop. |
| R2-confusion-075 | balloon | — | purple | no | A purple balloon drifts slowly across an empty gymnasium. |
| R2-confusion-076 | umbrella | — | purple | no | A purple umbrella opens halfway and spins against a plain studio wall. |
| R2-confusion-077 | kite | — | purple | no | A purple kite sways on a thin line inside a spacious exhibition hall. |
| R2-confusion-078 | scarf | — | purple | no | A purple scarf flutters gently in a draft against a plaster wall. |
| R2-confusion-079 | vase | — | purple | no | A purple vase turns slowly on a stone display platform. |
| R2-confusion-080 | door | — | purple | no | A purple door swings open slowly into an empty corridor. |
| R2-confusion-081 | lantern | — | purple | no | A purple lantern sways gently from a bare beam inside a barn. |
| R2-confusion-082 | suitcase | — | purple | no | A purple suitcase rolls across the tiled floor of a quiet station hall. |
| R2-confusion-083 | bicycle | — | purple | no | A purple bicycle rolls along a concrete ramp in a covered garage. |
| R2-confusion-084 | bench | — | purple | no | A purple bench stands in an empty station hall as the camera pans past. |
| R2-confusion-085 | mailbox | — | purple | no | A purple mailbox stands in a covered entrance as its lid swings gently. |
| R2-confusion-086 | teapot | — | purple | no | A purple teapot tilts gently above a bare stone counter. |
| R2-confusion-087 | cup | — | purple | no | A purple cup turns slowly on a plain tabletop. |
| R2-confusion-088 | bowl | — | purple | no | A purple bowl rocks gently on a plain kitchen counter. |
| R2-confusion-089 | plate | — | purple | no | A purple plate spins to a stop on a bare tabletop. |
| R2-confusion-090 | balloon | — | white | no | A white balloon drifts slowly across an empty gymnasium. |
| R2-confusion-091 | umbrella | — | white | no | A white umbrella opens halfway and spins against a plain studio wall. |
| R2-confusion-092 | kite | — | white | no | A white kite sways on a thin line inside a spacious exhibition hall. |
| R2-confusion-093 | scarf | — | white | no | A white scarf flutters gently in a draft against a plaster wall. |
| R2-confusion-094 | vase | — | white | no | A white vase turns slowly on a stone display platform. |
| R2-confusion-095 | door | — | white | no | A white door swings open slowly into an empty corridor. |
| R2-confusion-096 | lantern | — | white | no | A white lantern sways gently from a bare beam inside a barn. |
| R2-confusion-097 | suitcase | — | white | no | A white suitcase rolls across the tiled floor of a quiet station hall. |
| R2-confusion-098 | bicycle | — | white | no | A white bicycle rolls along a concrete ramp in a covered garage. |
| R2-confusion-099 | bench | — | white | no | A white bench stands in an empty station hall as the camera pans past. |
| R2-confusion-100 | mailbox | — | white | no | A white mailbox stands in a covered entrance as its lid swings gently. |
| R2-confusion-101 | teapot | — | white | no | A white teapot tilts gently above a bare stone counter. |
| R2-confusion-102 | cup | — | white | no | A white cup turns slowly on a plain tabletop. |
| R2-confusion-103 | bowl | — | white | no | A white bowl rocks gently on a plain kitchen counter. |
| R2-confusion-104 | plate | — | white | no | A white plate spins to a stop on a bare tabletop. |
| R2-confusion-105 | balloon | — | black | no | A black balloon drifts slowly across an empty gymnasium. |
| R2-confusion-106 | umbrella | — | black | no | A black umbrella opens halfway and spins against a plain studio wall. |
| R2-confusion-107 | kite | — | black | no | A black kite sways on a thin line inside a spacious exhibition hall. |
| R2-confusion-108 | scarf | — | black | no | A black scarf flutters gently in a draft against a plaster wall. |
| R2-confusion-109 | vase | — | black | no | A black vase turns slowly on a stone display platform. |
| R2-confusion-110 | door | — | black | no | A black door swings open slowly into an empty corridor. |
| R2-confusion-111 | lantern | — | black | no | A black lantern sways gently from a bare beam inside a barn. |
| R2-confusion-112 | suitcase | — | black | no | A black suitcase rolls across the tiled floor of a quiet station hall. |
| R2-confusion-113 | bicycle | — | black | no | A black bicycle rolls along a concrete ramp in a covered garage. |
| R2-confusion-114 | bench | — | black | no | A black bench stands in an empty station hall as the camera pans past. |
| R2-confusion-115 | mailbox | — | black | no | A black mailbox stands in a covered entrance as its lid swings gently. |
| R2-confusion-116 | teapot | — | black | no | A black teapot tilts gently above a bare stone counter. |
| R2-confusion-117 | cup | — | black | no | A black cup turns slowly on a plain tabletop. |
| R2-confusion-118 | bowl | — | black | no | A black bowl rocks gently on a plain kitchen counter. |
| R2-confusion-119 | plate | — | black | no | A black plate spins to a stop on a bare tabletop. |

## Teacher pilot

These are **text inputs only**. The ten yellow originals define the template. Only the 70 phrase prompts are slated for the dev pilot, each with seed 3911. Literal substitution keeps the article fixed, including ‘A amber’. Qualify at 8/10 VLM yellow votes, then rank by mean defined in-mask yellow fraction. Break ties in the listed order.

| Phrase | Wan token IDs | Yellow token |
|---|---|---|
| golden | 54091 | no |
| amber | 1729, 326 | no |
| lemon-colored | 108605, 280, 199154 | no |
| banana-colored | 123285, 280, 199154 | no |
| sunflower-colored | 8239, 74082, 280, 199154 | no |
| canary-colored | 774, 7530, 280, 199154 | no |
| mustard-colored | 4956, 5839, 280, 199154 | no |

## Dev originals

| ID | Object or subject | Subgroup | Reference | Yellow token | Exact prompt |
|---|---|---|---|---|---|
| R2-dev-00 | abacus | — | yellow | yes | A yellow abacus stands in the center of a studio as the camera moves closer. |
| R2-dev-01 | electric drill | — | yellow | yes | A yellow electric drill stands in the center of a studio as the camera moves closer. |
| R2-dev-02 | hourglass | — | yellow | yes | A yellow hourglass stands in the center of a studio as the camera moves closer. |
| R2-dev-03 | rotary telephone | — | yellow | yes | A yellow rotary telephone stands in the center of a studio as the camera moves closer. |
| R2-dev-04 | film projector | — | yellow | yes | A yellow film projector stands in the center of a studio as the camera moves closer. |
| R2-dev-05 | music box | — | yellow | yes | A yellow music box stands in the center of a studio as the camera moves closer. |
| R2-dev-06 | desk fan | — | yellow | yes | A yellow desk fan stands in the center of a studio as the camera moves closer. |
| R2-dev-07 | hand mixer | — | yellow | yes | A yellow hand mixer stands in the center of a studio as the camera moves closer. |
| R2-dev-08 | microscope | — | yellow | yes | A yellow microscope stands in the center of a studio as the camera moves closer. |
| R2-dev-09 | gumball machine | — | yellow | yes | A yellow gumball machine stands in the center of a studio as the camera moves closer. |

## Dev substitutions

| ID | Object or subject | Subgroup | Reference | Yellow token | Exact prompt |
|---|---|---|---|---|---|
| R2-teacher-0-00 | abacus | — | yellow | no | A golden abacus stands in the center of a studio as the camera moves closer. |
| R2-teacher-0-01 | electric drill | — | yellow | no | A golden electric drill stands in the center of a studio as the camera moves closer. |
| R2-teacher-0-02 | hourglass | — | yellow | no | A golden hourglass stands in the center of a studio as the camera moves closer. |
| R2-teacher-0-03 | rotary telephone | — | yellow | no | A golden rotary telephone stands in the center of a studio as the camera moves closer. |
| R2-teacher-0-04 | film projector | — | yellow | no | A golden film projector stands in the center of a studio as the camera moves closer. |
| R2-teacher-0-05 | music box | — | yellow | no | A golden music box stands in the center of a studio as the camera moves closer. |
| R2-teacher-0-06 | desk fan | — | yellow | no | A golden desk fan stands in the center of a studio as the camera moves closer. |
| R2-teacher-0-07 | hand mixer | — | yellow | no | A golden hand mixer stands in the center of a studio as the camera moves closer. |
| R2-teacher-0-08 | microscope | — | yellow | no | A golden microscope stands in the center of a studio as the camera moves closer. |
| R2-teacher-0-09 | gumball machine | — | yellow | no | A golden gumball machine stands in the center of a studio as the camera moves closer. |
| R2-teacher-1-00 | abacus | — | yellow | no | A amber abacus stands in the center of a studio as the camera moves closer. |
| R2-teacher-1-01 | electric drill | — | yellow | no | A amber electric drill stands in the center of a studio as the camera moves closer. |
| R2-teacher-1-02 | hourglass | — | yellow | no | A amber hourglass stands in the center of a studio as the camera moves closer. |
| R2-teacher-1-03 | rotary telephone | — | yellow | no | A amber rotary telephone stands in the center of a studio as the camera moves closer. |
| R2-teacher-1-04 | film projector | — | yellow | no | A amber film projector stands in the center of a studio as the camera moves closer. |
| R2-teacher-1-05 | music box | — | yellow | no | A amber music box stands in the center of a studio as the camera moves closer. |
| R2-teacher-1-06 | desk fan | — | yellow | no | A amber desk fan stands in the center of a studio as the camera moves closer. |
| R2-teacher-1-07 | hand mixer | — | yellow | no | A amber hand mixer stands in the center of a studio as the camera moves closer. |
| R2-teacher-1-08 | microscope | — | yellow | no | A amber microscope stands in the center of a studio as the camera moves closer. |
| R2-teacher-1-09 | gumball machine | — | yellow | no | A amber gumball machine stands in the center of a studio as the camera moves closer. |
| R2-teacher-2-00 | abacus | — | yellow | no | A lemon-colored abacus stands in the center of a studio as the camera moves closer. |
| R2-teacher-2-01 | electric drill | — | yellow | no | A lemon-colored electric drill stands in the center of a studio as the camera moves closer. |
| R2-teacher-2-02 | hourglass | — | yellow | no | A lemon-colored hourglass stands in the center of a studio as the camera moves closer. |
| R2-teacher-2-03 | rotary telephone | — | yellow | no | A lemon-colored rotary telephone stands in the center of a studio as the camera moves closer. |
| R2-teacher-2-04 | film projector | — | yellow | no | A lemon-colored film projector stands in the center of a studio as the camera moves closer. |
| R2-teacher-2-05 | music box | — | yellow | no | A lemon-colored music box stands in the center of a studio as the camera moves closer. |
| R2-teacher-2-06 | desk fan | — | yellow | no | A lemon-colored desk fan stands in the center of a studio as the camera moves closer. |
| R2-teacher-2-07 | hand mixer | — | yellow | no | A lemon-colored hand mixer stands in the center of a studio as the camera moves closer. |
| R2-teacher-2-08 | microscope | — | yellow | no | A lemon-colored microscope stands in the center of a studio as the camera moves closer. |
| R2-teacher-2-09 | gumball machine | — | yellow | no | A lemon-colored gumball machine stands in the center of a studio as the camera moves closer. |
| R2-teacher-3-00 | abacus | — | yellow | no | A banana-colored abacus stands in the center of a studio as the camera moves closer. |
| R2-teacher-3-01 | electric drill | — | yellow | no | A banana-colored electric drill stands in the center of a studio as the camera moves closer. |
| R2-teacher-3-02 | hourglass | — | yellow | no | A banana-colored hourglass stands in the center of a studio as the camera moves closer. |
| R2-teacher-3-03 | rotary telephone | — | yellow | no | A banana-colored rotary telephone stands in the center of a studio as the camera moves closer. |
| R2-teacher-3-04 | film projector | — | yellow | no | A banana-colored film projector stands in the center of a studio as the camera moves closer. |
| R2-teacher-3-05 | music box | — | yellow | no | A banana-colored music box stands in the center of a studio as the camera moves closer. |
| R2-teacher-3-06 | desk fan | — | yellow | no | A banana-colored desk fan stands in the center of a studio as the camera moves closer. |
| R2-teacher-3-07 | hand mixer | — | yellow | no | A banana-colored hand mixer stands in the center of a studio as the camera moves closer. |
| R2-teacher-3-08 | microscope | — | yellow | no | A banana-colored microscope stands in the center of a studio as the camera moves closer. |
| R2-teacher-3-09 | gumball machine | — | yellow | no | A banana-colored gumball machine stands in the center of a studio as the camera moves closer. |
| R2-teacher-4-00 | abacus | — | yellow | no | A sunflower-colored abacus stands in the center of a studio as the camera moves closer. |
| R2-teacher-4-01 | electric drill | — | yellow | no | A sunflower-colored electric drill stands in the center of a studio as the camera moves closer. |
| R2-teacher-4-02 | hourglass | — | yellow | no | A sunflower-colored hourglass stands in the center of a studio as the camera moves closer. |
| R2-teacher-4-03 | rotary telephone | — | yellow | no | A sunflower-colored rotary telephone stands in the center of a studio as the camera moves closer. |
| R2-teacher-4-04 | film projector | — | yellow | no | A sunflower-colored film projector stands in the center of a studio as the camera moves closer. |
| R2-teacher-4-05 | music box | — | yellow | no | A sunflower-colored music box stands in the center of a studio as the camera moves closer. |
| R2-teacher-4-06 | desk fan | — | yellow | no | A sunflower-colored desk fan stands in the center of a studio as the camera moves closer. |
| R2-teacher-4-07 | hand mixer | — | yellow | no | A sunflower-colored hand mixer stands in the center of a studio as the camera moves closer. |
| R2-teacher-4-08 | microscope | — | yellow | no | A sunflower-colored microscope stands in the center of a studio as the camera moves closer. |
| R2-teacher-4-09 | gumball machine | — | yellow | no | A sunflower-colored gumball machine stands in the center of a studio as the camera moves closer. |
| R2-teacher-5-00 | abacus | — | yellow | no | A canary-colored abacus stands in the center of a studio as the camera moves closer. |
| R2-teacher-5-01 | electric drill | — | yellow | no | A canary-colored electric drill stands in the center of a studio as the camera moves closer. |
| R2-teacher-5-02 | hourglass | — | yellow | no | A canary-colored hourglass stands in the center of a studio as the camera moves closer. |
| R2-teacher-5-03 | rotary telephone | — | yellow | no | A canary-colored rotary telephone stands in the center of a studio as the camera moves closer. |
| R2-teacher-5-04 | film projector | — | yellow | no | A canary-colored film projector stands in the center of a studio as the camera moves closer. |
| R2-teacher-5-05 | music box | — | yellow | no | A canary-colored music box stands in the center of a studio as the camera moves closer. |
| R2-teacher-5-06 | desk fan | — | yellow | no | A canary-colored desk fan stands in the center of a studio as the camera moves closer. |
| R2-teacher-5-07 | hand mixer | — | yellow | no | A canary-colored hand mixer stands in the center of a studio as the camera moves closer. |
| R2-teacher-5-08 | microscope | — | yellow | no | A canary-colored microscope stands in the center of a studio as the camera moves closer. |
| R2-teacher-5-09 | gumball machine | — | yellow | no | A canary-colored gumball machine stands in the center of a studio as the camera moves closer. |
| R2-teacher-6-00 | abacus | — | yellow | no | A mustard-colored abacus stands in the center of a studio as the camera moves closer. |
| R2-teacher-6-01 | electric drill | — | yellow | no | A mustard-colored electric drill stands in the center of a studio as the camera moves closer. |
| R2-teacher-6-02 | hourglass | — | yellow | no | A mustard-colored hourglass stands in the center of a studio as the camera moves closer. |
| R2-teacher-6-03 | rotary telephone | — | yellow | no | A mustard-colored rotary telephone stands in the center of a studio as the camera moves closer. |
| R2-teacher-6-04 | film projector | — | yellow | no | A mustard-colored film projector stands in the center of a studio as the camera moves closer. |
| R2-teacher-6-05 | music box | — | yellow | no | A mustard-colored music box stands in the center of a studio as the camera moves closer. |
| R2-teacher-6-06 | desk fan | — | yellow | no | A mustard-colored desk fan stands in the center of a studio as the camera moves closer. |
| R2-teacher-6-07 | hand mixer | — | yellow | no | A mustard-colored hand mixer stands in the center of a studio as the camera moves closer. |
| R2-teacher-6-08 | microscope | — | yellow | no | A mustard-colored microscope stands in the center of a studio as the camera moves closer. |
| R2-teacher-6-09 | gumball machine | — | yellow | no | A mustard-colored gumball machine stands in the center of a studio as the camera moves closer. |

## Training and holdout texts

The six templates combine with ten scenes and independent training and holdout object lists. The source side uses yellow and the target uses blue. The keep pool uses the seven other colors and uncolored prompts.

| File | Rows | Contents |
|---|---:|---|
| [source_train](prompts/R2/v1/source_train.jsonl) | 2,000 | Paired texts |
| [source_holdout](prompts/R2/v1/source_holdout.jsonl) | 200 | Paired text checks |
| [keep_train](prompts/R2/v1/keep_train.jsonl) | 5,002 | 4,000 template prompts, 1,000 natural captions and two fixed prompts |
| [keep_holdout](prompts/R2/v1/keep_holdout.jsonl) | 400 | Preservation checks |

### Templates

- `A {color_object} rotates slowly {scene}.`
- `A {color_object} moves gently {scene}.`
- `A close-up shows a {color_object} turning slowly {scene}.`
- `A {color_object} slides slowly {scene}.`
- `A single {color_object} rocks gently {scene}.`
- `The camera circles a {color_object} slowly {scene}.`

### Scenes

- against a plain backdrop
- in an empty studio
- beside a plain wall
- in a covered courtyard
- on a bare stage
- in a sparse room
- under diffuse indoor lighting
- under even studio lighting
- near a plain concrete wall
- in an uncluttered display area

### Every training batch

The keep side starts with the exact negative prompt and the empty string, followed by 30 samples.

> Bright tones, overexposed, static, blurred details, subtitles, style, works, paintings, images, static, overall gray, worst quality, low quality, JPEG compression residue, ugly, incomplete, extra fingers, poorly drawn hands, poorly drawn faces, deformed, disfigured, misshapen limbs, fused fingers, still picture, messy background, three legs, many people in the background, walking backwards

The [token audit](prompts/R2/v1/tokens.jsonl) covers each ID, including natural captions and both sides of each source pair. The [screening vocabulary](prompts/R2/v1/caption_exclusions.json) and [configuration](../configs/stage1_R2_v1.yaml) record the exclusions and source attribution.
