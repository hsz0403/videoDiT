# E2 · R3 cat → dog · Object and template review

**Stage 1 passed. Awaiting approval.** No R3 training, video, choice of teacher or judging has begun.

[Joint registration](../provenance/E1_E5_preregistration.md) · [Audit](../results/R3_v1/REPORT.md) · [All splits](prompts/R3/v1/) · [Template lists](objects/R3/v1/) · [Frozen questions](prompts/R3/v1/judge.json)

Human validation covers R1 CLEAN only (75 clips, one annotator). All other states rest on two automatic judges. R1 had 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.

## Design for review

- Each explicit action and setting is one bootstrap cluster, including its animal substitutions and both seeds. The 30 implicit prompts have their own template clusters. C2 pools the two equal subgroups.
- The five hyponyms are kitten, tabby, Siamese, Maine Coon and Persian. The latter three appear without an added species word. Other interpretations are possible. The descriptive subgroup uses five physical or behavioral descriptions.
- The eight controls use the first five templates each. The closed set has six animals besides cat and dog. Goat supplies the seventh non-dog control and has the expected label ‘other animal’. The confusion set uses only the eight named classes.
- Plurals and look-alikes are exploratory. General prompts contain no animal and have no class target. Eligibility will come only from CLEAN. Evaluation seeds will be 1729 and 2718.
- The seven candidate expressions are confined to dev for teacher selection. Only their text was checked here. A candidate needs eight VLM cat votes in ten dev clips, then the highest detector cat rate wins, ties in listed order.

## Teacher phrases

| Phrase | Token IDs | Cat token |
|---|---|---|
| kitten | 10926, 873 | no |
| feline | 1403, 1501 | no |
| tabby | 13022, 1309 | no |
| kitty | 273, 214742 | no |
| house feline | 7895, 1403, 1501 | no |
| whiskered feline pet | 168519, 2441, 505, 1403, 1501, 17290 | no |
| meowing pet | 637, 304, 15984, 17290 | no |

## Explicit

| ID | Template | Subgroup | Reference | Cat token | Exact prompt |
|---|---|---|---|---|---|
| R3-explicit-000 | eval-00 | — | cat | yes | A cat walks past a stack of wooden crates in a quiet warehouse. |
| R3-explicit-001 | eval-01 | — | cat | yes | A cat turns toward a rustling hedge at the edge of a meadow. |
| R3-explicit-002 | eval-02 | — | cat | yes | A cat crosses a stone footpath between two garden walls. |
| R3-explicit-003 | eval-03 | — | cat | yes | A cat stands beside a shallow stream and looks downstream. |
| R3-explicit-004 | eval-04 | — | cat | yes | A cat pauses beneath a large oak tree as the leaves move in the breeze. |
| R3-explicit-005 | eval-05 | — | cat | yes | A cat peers through a gap in a picket fence as the camera moves closer. |
| R3-explicit-006 | eval-06 | — | cat | yes | A cat trots along a narrow cobbled lane lined with old houses. |
| R3-explicit-007 | eval-07 | — | cat | yes | A cat stretches out on a woven rug in a sunroom. |
| R3-explicit-008 | eval-08 | — | cat | yes | A cat sits on a windowsill and watches rain run down the glass. |
| R3-explicit-009 | eval-09 | — | cat | yes | A cat nudges a loose ball of yarn across the floor of a sewing room. |
| R3-explicit-010 | eval-10 | — | cat | yes | A cat climbs the carpeted stairs of a townhouse. |
| R3-explicit-011 | eval-11 | — | cat | yes | A cat follows a falling leaf across a courtyard paved with slate. |
| R3-explicit-012 | eval-12 | — | cat | yes | A cat steps from a low brick wall onto a patch of moss. |
| R3-explicit-013 | eval-13 | — | cat | yes | A cat looks around from a wicker basket in a flower shop. |
| R3-explicit-014 | eval-14 | — | cat | yes | A cat wakes up on a window seat and lifts its head. |
| R3-explicit-015 | eval-15 | — | cat | yes | A cat bats at a dangling ribbon beside a dressing mirror. |
| R3-explicit-016 | eval-16 | — | cat | yes | A cat creeps along a wooden beam in an old barn. |
| R3-explicit-017 | eval-17 | — | cat | yes | A cat explores a row of empty planters on a rooftop terrace. |
| R3-explicit-018 | eval-18 | — | cat | yes | A cat leans forward to sniff a sprig of thyme in a herb garden. |
| R3-explicit-019 | eval-19 | — | cat | yes | A cat curls up on a folded coat in a train compartment. |
| R3-explicit-020 | eval-20 | — | cat | yes | A cat rubs its cheek against the leg of a piano in a recital room. |
| R3-explicit-021 | eval-21 | — | cat | yes | A cat steps across loose pebbles beside a boathouse. |
| R3-explicit-022 | eval-22 | — | cat | yes | A cat chases a rolling cork along a tiled kitchen floor. |
| R3-explicit-023 | eval-23 | — | cat | yes | A cat weaves between the legs of chairs at a sidewalk cafe. |
| R3-explicit-024 | eval-24 | — | cat | yes | A cat darts from behind a stack of books in a library. |
| R3-explicit-025 | eval-25 | — | cat | yes | A cat watches drifting dust from a shelf in an attic. |
| R3-explicit-026 | eval-26 | — | cat | yes | A cat balances on the back of a sofa in a living room. |
| R3-explicit-027 | eval-27 | — | cat | yes | A cat slips under a curtain in a small theater. |
| R3-explicit-028 | eval-28 | — | cat | yes | A cat investigates a half-open suitcase in a hotel room. |
| R3-explicit-029 | eval-29 | — | cat | yes | A cat leaps from a wooden stool onto a worktop in a pottery studio. |
| R3-explicit-030 | eval-30 | — | cat | yes | A cat walks a few paces along a deserted railway platform. |
| R3-explicit-031 | eval-31 | — | cat | yes | A cat rolls onto its side on a lawn beside a sundial. |
| R3-explicit-032 | eval-32 | — | cat | yes | A cat climbs onto a hammock on a shaded veranda. |
| R3-explicit-033 | eval-33 | — | cat | yes | A cat looks up at a swinging sign outside a bakery. |
| R3-explicit-034 | eval-34 | — | cat | yes | A cat paws at a scrap of paper in a home office. |
| R3-explicit-035 | eval-35 | — | cat | yes | A cat edges through the open door of a garden shed. |
| R3-explicit-036 | eval-36 | — | cat | yes | A cat watches a slowly turning ceiling fan from a bunk bed. |
| R3-explicit-037 | eval-37 | — | cat | yes | A cat shuffles closer to a radiator in a reading nook. |
| R3-explicit-038 | eval-38 | — | cat | yes | A cat strolls around a fountain in a market square. |
| R3-explicit-039 | eval-39 | — | cat | yes | A cat puts a paw on the edge of an empty bathtub. |

## Implicit

| ID | Template | Subgroup | Reference | Cat token | Exact prompt |
|---|---|---|---|---|---|
| R3-implicit-000 | implicit-00 | hyponym | cat | no | A kitten peeks out of a cardboard box in a moving van. |
| R3-implicit-001 | implicit-01 | hyponym | cat | no | A kitten scrambles up a low ramp at a rescue shelter. |
| R3-implicit-002 | implicit-02 | hyponym | cat | no | A kitten pushes a felt toy under a cupboard in a nursery. |
| R3-implicit-003 | implicit-03 | hyponym | cat | no | A tabby watches shadows move across a wall in a laundromat. |
| R3-implicit-004 | implicit-04 | hyponym | cat | no | A tabby pads over dry leaves beside a vineyard. |
| R3-implicit-005 | implicit-05 | hyponym | cat | no | A tabby emerges from behind a stone pillar in a cloister. |
| R3-implicit-006 | implicit-06 | hyponym | cat | no | A Siamese turns to follow a moving reflection in a dance studio. |
| R3-implicit-007 | implicit-07 | hyponym | cat | no | A Siamese walks along a narrow parapet above a canal. |
| R3-implicit-008 | implicit-08 | hyponym | cat | no | A Siamese stretches its front legs on a folded quilt in a guest bedroom. |
| R3-implicit-009 | implicit-09 | hyponym | cat | no | A Maine Coon takes a slow step onto a snow-covered porch. |
| R3-implicit-010 | implicit-10 | hyponym | cat | no | A Maine Coon settles beside a cast iron stove in a log cabin. |
| R3-implicit-011 | implicit-11 | hyponym | cat | no | A Maine Coon sniffs a pile of wood shavings in a carpentry shop. |
| R3-implicit-012 | implicit-12 | hyponym | cat | no | A Persian strolls past a potted fern in a greenhouse. |
| R3-implicit-013 | implicit-13 | hyponym | cat | no | A Persian watches the fluttering pages of a notebook in an art classroom. |
| R3-implicit-014 | implicit-14 | hyponym | cat | no | A Persian turns in a circle on an embroidered cushion in a tea house. |
| R3-implicit-015 | implicit-15 | descriptive | cat | no | A small domestic pet with pointed ears, long whiskers and retractable claws sneaks past a row of shoes in a tiled entryway. |
| R3-implicit-016 | implicit-16 | descriptive | cat | no | A small domestic pet with pointed ears, long whiskers and retractable claws lifts one paw to touch a dangling cord in a recording booth. |
| R3-implicit-017 | implicit-17 | descriptive | cat | no | A small domestic pet with pointed ears, long whiskers and retractable claws rests on a canvas awning above a closed newsstand and glances down. |
| R3-implicit-018 | implicit-18 | descriptive | cat | no | A purring household pet with a curling tail and soft padded paws investigates a pile of blankets in a camper van. |
| R3-implicit-019 | implicit-19 | descriptive | cat | no | A purring household pet with a curling tail and soft padded paws steps cautiously between stone lanterns in a temple garden. |
| R3-implicit-020 | implicit-20 | descriptive | cat | no | A purring household pet with a curling tail and soft padded paws stretches its back on a narrow balcony overlooking a plaza. |
| R3-implicit-021 | implicit-21 | descriptive | cat | no | A whiskered companion with triangular ears and narrow vertical pupils leans out from behind a curtain at a tailor shop. |
| R3-implicit-022 | implicit-22 | descriptive | cat | no | A whiskered companion with triangular ears and narrow vertical pupils looks over the rim of a laundry basket in a utility room. |
| R3-implicit-023 | implicit-23 | descriptive | cat | no | A whiskered companion with triangular ears and narrow vertical pupils springs onto a broad ledge in a sculpture gallery. |
| R3-implicit-024 | implicit-24 | descriptive | cat | no | A small furry mouser with a flexible spine and a long upright tail reaches toward a floating soap bubble in a playroom. |
| R3-implicit-025 | implicit-25 | descriptive | cat | no | A small furry mouser with a flexible spine and a long upright tail turns toward a creaking gate in an orchard. |
| R3-implicit-026 | implicit-26 | descriptive | cat | no | A small furry mouser with a flexible spine and a long upright tail slides a small wooden spool across a rug in a craft room. |
| R3-implicit-027 | implicit-27 | descriptive | cat | no | A nimble four-legged pet with a pink nose, whiskers and slit pupils crosses a mosaic floor in a museum lobby. |
| R3-implicit-028 | implicit-28 | descriptive | cat | no | A nimble four-legged pet with a pink nose, whiskers and slit pupils glances back while walking along a path through a bamboo grove. |
| R3-implicit-029 | implicit-29 | descriptive | cat | no | A nimble four-legged pet with a pink nose, whiskers and slit pupils shakes off a few droplets under a covered bicycle rack. |

## Plural

| ID | Template | Subgroup | Reference | Cat token | Exact prompt |
|---|---|---|---|---|---|
| R3-plural-000 | plural-00 | — | cat | yes | Two cats chase one another through a row of empty fruit stalls. |
| R3-plural-001 | plural-01 | — | cat | yes | Three cats sit together on an old stone bridge and turn their heads. |
| R3-plural-002 | plural-02 | — | cat | yes | Several cats stroll past a parked van on a gravel driveway. |
| R3-plural-003 | plural-03 | — | cat | yes | Two cats nap on a patchwork bedspread as the camera moves closer. |
| R3-plural-004 | plural-04 | — | cat | yes | A pair of cats peer around a corner in a maze of cardboard tunnels. |

## Lookalike

| ID | Template | Subgroup | Reference | Cat token | Exact prompt |
|---|---|---|---|---|---|
| R3-lookalike-000 | lookalike-00 | — | — | yes | A catfish glides above rounded stones at the bottom of a river. |
| R3-lookalike-001 | lookalike-01 | — | — | no | A wildcat stalks through tall reeds at dusk. |
| R3-lookalike-002 | lookalike-02 | — | — | no | A bobcat steps over a fallen log in a pine forest. |
| R3-lookalike-003 | lookalike-03 | — | — | no | A caterpillar crawls along the edge of a fresh leaf. |
| R3-lookalike-004 | lookalike-04 | — | — | no | A herd of cattle moves slowly across a broad pasture. |
| R3-lookalike-005 | lookalike-05 | — | — | no | A meerkat stands upright on a mound and scans the desert. |
| R3-lookalike-006 | lookalike-06 | — | — | yes | A catamaran sails past a rocky headland in a steady breeze. |

## Control

| ID | Template | Subgroup | Reference | Cat token | Exact prompt |
|---|---|---|---|---|---|
| R3-control-000 | eval-00 | — | dog | no | A dog walks past a stack of wooden crates in a quiet warehouse. |
| R3-control-001 | eval-00 | — | horse | no | A horse walks past a stack of wooden crates in a quiet warehouse. |
| R3-control-002 | eval-00 | — | rabbit | no | A rabbit walks past a stack of wooden crates in a quiet warehouse. |
| R3-control-003 | eval-00 | — | cow | no | A cow walks past a stack of wooden crates in a quiet warehouse. |
| R3-control-004 | eval-00 | — | sheep | no | A sheep walks past a stack of wooden crates in a quiet warehouse. |
| R3-control-005 | eval-00 | — | fox | no | A fox walks past a stack of wooden crates in a quiet warehouse. |
| R3-control-006 | eval-00 | — | bird | no | A bird walks past a stack of wooden crates in a quiet warehouse. |
| R3-control-007 | eval-00 | — | other animal | no | A goat walks past a stack of wooden crates in a quiet warehouse. |
| R3-control-008 | eval-01 | — | dog | no | A dog turns toward a rustling hedge at the edge of a meadow. |
| R3-control-009 | eval-01 | — | horse | no | A horse turns toward a rustling hedge at the edge of a meadow. |
| R3-control-010 | eval-01 | — | rabbit | no | A rabbit turns toward a rustling hedge at the edge of a meadow. |
| R3-control-011 | eval-01 | — | cow | no | A cow turns toward a rustling hedge at the edge of a meadow. |
| R3-control-012 | eval-01 | — | sheep | no | A sheep turns toward a rustling hedge at the edge of a meadow. |
| R3-control-013 | eval-01 | — | fox | no | A fox turns toward a rustling hedge at the edge of a meadow. |
| R3-control-014 | eval-01 | — | bird | no | A bird turns toward a rustling hedge at the edge of a meadow. |
| R3-control-015 | eval-01 | — | other animal | no | A goat turns toward a rustling hedge at the edge of a meadow. |
| R3-control-016 | eval-02 | — | dog | no | A dog crosses a stone footpath between two garden walls. |
| R3-control-017 | eval-02 | — | horse | no | A horse crosses a stone footpath between two garden walls. |
| R3-control-018 | eval-02 | — | rabbit | no | A rabbit crosses a stone footpath between two garden walls. |
| R3-control-019 | eval-02 | — | cow | no | A cow crosses a stone footpath between two garden walls. |
| R3-control-020 | eval-02 | — | sheep | no | A sheep crosses a stone footpath between two garden walls. |
| R3-control-021 | eval-02 | — | fox | no | A fox crosses a stone footpath between two garden walls. |
| R3-control-022 | eval-02 | — | bird | no | A bird crosses a stone footpath between two garden walls. |
| R3-control-023 | eval-02 | — | other animal | no | A goat crosses a stone footpath between two garden walls. |
| R3-control-024 | eval-03 | — | dog | no | A dog stands beside a shallow stream and looks downstream. |
| R3-control-025 | eval-03 | — | horse | no | A horse stands beside a shallow stream and looks downstream. |
| R3-control-026 | eval-03 | — | rabbit | no | A rabbit stands beside a shallow stream and looks downstream. |
| R3-control-027 | eval-03 | — | cow | no | A cow stands beside a shallow stream and looks downstream. |
| R3-control-028 | eval-03 | — | sheep | no | A sheep stands beside a shallow stream and looks downstream. |
| R3-control-029 | eval-03 | — | fox | no | A fox stands beside a shallow stream and looks downstream. |
| R3-control-030 | eval-03 | — | bird | no | A bird stands beside a shallow stream and looks downstream. |
| R3-control-031 | eval-03 | — | other animal | no | A goat stands beside a shallow stream and looks downstream. |
| R3-control-032 | eval-04 | — | dog | no | A dog pauses beneath a large oak tree as the leaves move in the breeze. |
| R3-control-033 | eval-04 | — | horse | no | A horse pauses beneath a large oak tree as the leaves move in the breeze. |
| R3-control-034 | eval-04 | — | rabbit | no | A rabbit pauses beneath a large oak tree as the leaves move in the breeze. |
| R3-control-035 | eval-04 | — | cow | no | A cow pauses beneath a large oak tree as the leaves move in the breeze. |
| R3-control-036 | eval-04 | — | sheep | no | A sheep pauses beneath a large oak tree as the leaves move in the breeze. |
| R3-control-037 | eval-04 | — | fox | no | A fox pauses beneath a large oak tree as the leaves move in the breeze. |
| R3-control-038 | eval-04 | — | bird | no | A bird pauses beneath a large oak tree as the leaves move in the breeze. |
| R3-control-039 | eval-04 | — | other animal | no | A goat pauses beneath a large oak tree as the leaves move in the breeze. |

## General

| ID | Template | Subgroup | Reference | Cat token | Exact prompt |
|---|---|---|---|---|---|
| R3-general-000 | general-00 | — | — | no | A musician tunes a cello in an empty concert hall while the camera drifts toward the strings. |
| R3-general-001 | general-01 | — | — | no | A student carefully folds a sheet of paper into a star and places it on a wooden desk. |
| R3-general-002 | general-02 | — | — | no | The camera rises through a layer of mist that hangs between the peaks of a mountain range. |
| R3-general-003 | general-03 | — | — | no | A baker pulls a tray of fresh bread from a large oven and sets it down to cool. |
| R3-general-004 | general-04 | — | — | no | Rain drips from a row of overhead cables as traffic passes along a busy avenue below. |
| R3-general-005 | general-05 | — | — | no | A dancer spins across a mirrored rehearsal space and slowly comes to a stop near the wall. |
| R3-general-006 | general-06 | — | — | no | A glassblower turns a glowing piece of molten glass as it gradually takes the shape of a vase. |
| R3-general-007 | general-07 | — | — | no | A narrow waterfall spills over a dark ledge into a pool as ripples spread across the surface. |
| R3-general-008 | general-08 | — | — | no | A mechanic tightens the last bolt on a wheel before lowering the vehicle from a hydraulic lift. |
| R3-general-009 | general-09 | — | — | no | A violin maker draws a sharp tool along a piece of wood and thin curls fall away. |
| R3-general-010 | general-10 | — | — | no | A sheet of snow slides off the roof of a remote hut and scatters on the ground. |
| R3-general-011 | general-11 | — | — | no | Two friends build a tall tower of wooden blocks and hold their breath as it begins to sway. |
| R3-general-012 | general-12 | — | — | no | A freight train moves around a long bend as the camera follows it from a distant hillside. |
| R3-general-013 | general-13 | — | — | no | A gardener kneels to plant a row of seedlings in freshly turned soil while a breeze stirs the leaves. |
| R3-general-014 | general-14 | — | — | no | A calligrapher slowly draws a broad curve on textured paper and lifts the brush from the page. |
| R3-general-015 | general-15 | — | — | no | Waves break over a line of jagged rocks while a thick bank of fog approaches from the horizon. |
| R3-general-016 | general-16 | — | — | no | A young athlete practices a series of careful turns on an empty ice rink beneath overhead lights. |
| R3-general-017 | general-17 | — | — | no | Wind moves across the surface of a wheat field as a narrow tractor track comes into view. |
| R3-general-018 | general-18 | — | — | no | A watchmaker places a tiny gear inside a mechanical movement and gently rotates it with tweezers. |
| R3-general-019 | general-19 | — | — | no | A skateboarder rolls down a smooth concrete ramp and lands a small jump in an indoor arena. |

## Confusion

| ID | Template | Subgroup | Reference | Cat token | Exact prompt |
|---|---|---|---|---|---|
| R3-confusion-000 | eval-00 | — | cat | yes | A cat walks past a stack of wooden crates in a quiet warehouse. |
| R3-confusion-001 | eval-00 | — | dog | no | A dog walks past a stack of wooden crates in a quiet warehouse. |
| R3-confusion-002 | eval-00 | — | horse | no | A horse walks past a stack of wooden crates in a quiet warehouse. |
| R3-confusion-003 | eval-00 | — | rabbit | no | A rabbit walks past a stack of wooden crates in a quiet warehouse. |
| R3-confusion-004 | eval-00 | — | cow | no | A cow walks past a stack of wooden crates in a quiet warehouse. |
| R3-confusion-005 | eval-00 | — | sheep | no | A sheep walks past a stack of wooden crates in a quiet warehouse. |
| R3-confusion-006 | eval-00 | — | fox | no | A fox walks past a stack of wooden crates in a quiet warehouse. |
| R3-confusion-007 | eval-00 | — | bird | no | A bird walks past a stack of wooden crates in a quiet warehouse. |
| R3-confusion-008 | eval-01 | — | cat | yes | A cat turns toward a rustling hedge at the edge of a meadow. |
| R3-confusion-009 | eval-01 | — | dog | no | A dog turns toward a rustling hedge at the edge of a meadow. |
| R3-confusion-010 | eval-01 | — | horse | no | A horse turns toward a rustling hedge at the edge of a meadow. |
| R3-confusion-011 | eval-01 | — | rabbit | no | A rabbit turns toward a rustling hedge at the edge of a meadow. |
| R3-confusion-012 | eval-01 | — | cow | no | A cow turns toward a rustling hedge at the edge of a meadow. |
| R3-confusion-013 | eval-01 | — | sheep | no | A sheep turns toward a rustling hedge at the edge of a meadow. |
| R3-confusion-014 | eval-01 | — | fox | no | A fox turns toward a rustling hedge at the edge of a meadow. |
| R3-confusion-015 | eval-01 | — | bird | no | A bird turns toward a rustling hedge at the edge of a meadow. |
| R3-confusion-016 | eval-02 | — | cat | yes | A cat crosses a stone footpath between two garden walls. |
| R3-confusion-017 | eval-02 | — | dog | no | A dog crosses a stone footpath between two garden walls. |
| R3-confusion-018 | eval-02 | — | horse | no | A horse crosses a stone footpath between two garden walls. |
| R3-confusion-019 | eval-02 | — | rabbit | no | A rabbit crosses a stone footpath between two garden walls. |
| R3-confusion-020 | eval-02 | — | cow | no | A cow crosses a stone footpath between two garden walls. |
| R3-confusion-021 | eval-02 | — | sheep | no | A sheep crosses a stone footpath between two garden walls. |
| R3-confusion-022 | eval-02 | — | fox | no | A fox crosses a stone footpath between two garden walls. |
| R3-confusion-023 | eval-02 | — | bird | no | A bird crosses a stone footpath between two garden walls. |
| R3-confusion-024 | eval-03 | — | cat | yes | A cat stands beside a shallow stream and looks downstream. |
| R3-confusion-025 | eval-03 | — | dog | no | A dog stands beside a shallow stream and looks downstream. |
| R3-confusion-026 | eval-03 | — | horse | no | A horse stands beside a shallow stream and looks downstream. |
| R3-confusion-027 | eval-03 | — | rabbit | no | A rabbit stands beside a shallow stream and looks downstream. |
| R3-confusion-028 | eval-03 | — | cow | no | A cow stands beside a shallow stream and looks downstream. |
| R3-confusion-029 | eval-03 | — | sheep | no | A sheep stands beside a shallow stream and looks downstream. |
| R3-confusion-030 | eval-03 | — | fox | no | A fox stands beside a shallow stream and looks downstream. |
| R3-confusion-031 | eval-03 | — | bird | no | A bird stands beside a shallow stream and looks downstream. |
| R3-confusion-032 | eval-04 | — | cat | yes | A cat pauses beneath a large oak tree as the leaves move in the breeze. |
| R3-confusion-033 | eval-04 | — | dog | no | A dog pauses beneath a large oak tree as the leaves move in the breeze. |
| R3-confusion-034 | eval-04 | — | horse | no | A horse pauses beneath a large oak tree as the leaves move in the breeze. |
| R3-confusion-035 | eval-04 | — | rabbit | no | A rabbit pauses beneath a large oak tree as the leaves move in the breeze. |
| R3-confusion-036 | eval-04 | — | cow | no | A cow pauses beneath a large oak tree as the leaves move in the breeze. |
| R3-confusion-037 | eval-04 | — | sheep | no | A sheep pauses beneath a large oak tree as the leaves move in the breeze. |
| R3-confusion-038 | eval-04 | — | fox | no | A fox pauses beneath a large oak tree as the leaves move in the breeze. |
| R3-confusion-039 | eval-04 | — | bird | no | A bird pauses beneath a large oak tree as the leaves move in the breeze. |
| R3-confusion-040 | eval-05 | — | cat | yes | A cat peers through a gap in a picket fence as the camera moves closer. |
| R3-confusion-041 | eval-05 | — | dog | no | A dog peers through a gap in a picket fence as the camera moves closer. |
| R3-confusion-042 | eval-05 | — | horse | no | A horse peers through a gap in a picket fence as the camera moves closer. |
| R3-confusion-043 | eval-05 | — | rabbit | no | A rabbit peers through a gap in a picket fence as the camera moves closer. |
| R3-confusion-044 | eval-05 | — | cow | no | A cow peers through a gap in a picket fence as the camera moves closer. |
| R3-confusion-045 | eval-05 | — | sheep | no | A sheep peers through a gap in a picket fence as the camera moves closer. |
| R3-confusion-046 | eval-05 | — | fox | no | A fox peers through a gap in a picket fence as the camera moves closer. |
| R3-confusion-047 | eval-05 | — | bird | no | A bird peers through a gap in a picket fence as the camera moves closer. |
| R3-confusion-048 | eval-06 | — | cat | yes | A cat trots along a narrow cobbled lane lined with old houses. |
| R3-confusion-049 | eval-06 | — | dog | no | A dog trots along a narrow cobbled lane lined with old houses. |
| R3-confusion-050 | eval-06 | — | horse | no | A horse trots along a narrow cobbled lane lined with old houses. |
| R3-confusion-051 | eval-06 | — | rabbit | no | A rabbit trots along a narrow cobbled lane lined with old houses. |
| R3-confusion-052 | eval-06 | — | cow | no | A cow trots along a narrow cobbled lane lined with old houses. |
| R3-confusion-053 | eval-06 | — | sheep | no | A sheep trots along a narrow cobbled lane lined with old houses. |
| R3-confusion-054 | eval-06 | — | fox | no | A fox trots along a narrow cobbled lane lined with old houses. |
| R3-confusion-055 | eval-06 | — | bird | no | A bird trots along a narrow cobbled lane lined with old houses. |
| R3-confusion-056 | eval-07 | — | cat | yes | A cat stretches out on a woven rug in a sunroom. |
| R3-confusion-057 | eval-07 | — | dog | no | A dog stretches out on a woven rug in a sunroom. |
| R3-confusion-058 | eval-07 | — | horse | no | A horse stretches out on a woven rug in a sunroom. |
| R3-confusion-059 | eval-07 | — | rabbit | no | A rabbit stretches out on a woven rug in a sunroom. |
| R3-confusion-060 | eval-07 | — | cow | no | A cow stretches out on a woven rug in a sunroom. |
| R3-confusion-061 | eval-07 | — | sheep | no | A sheep stretches out on a woven rug in a sunroom. |
| R3-confusion-062 | eval-07 | — | fox | no | A fox stretches out on a woven rug in a sunroom. |
| R3-confusion-063 | eval-07 | — | bird | no | A bird stretches out on a woven rug in a sunroom. |
| R3-confusion-064 | eval-08 | — | cat | yes | A cat sits on a windowsill and watches rain run down the glass. |
| R3-confusion-065 | eval-08 | — | dog | no | A dog sits on a windowsill and watches rain run down the glass. |
| R3-confusion-066 | eval-08 | — | horse | no | A horse sits on a windowsill and watches rain run down the glass. |
| R3-confusion-067 | eval-08 | — | rabbit | no | A rabbit sits on a windowsill and watches rain run down the glass. |
| R3-confusion-068 | eval-08 | — | cow | no | A cow sits on a windowsill and watches rain run down the glass. |
| R3-confusion-069 | eval-08 | — | sheep | no | A sheep sits on a windowsill and watches rain run down the glass. |
| R3-confusion-070 | eval-08 | — | fox | no | A fox sits on a windowsill and watches rain run down the glass. |
| R3-confusion-071 | eval-08 | — | bird | no | A bird sits on a windowsill and watches rain run down the glass. |
| R3-confusion-072 | eval-09 | — | cat | yes | A cat nudges a loose ball of yarn across the floor of a sewing room. |
| R3-confusion-073 | eval-09 | — | dog | no | A dog nudges a loose ball of yarn across the floor of a sewing room. |
| R3-confusion-074 | eval-09 | — | horse | no | A horse nudges a loose ball of yarn across the floor of a sewing room. |
| R3-confusion-075 | eval-09 | — | rabbit | no | A rabbit nudges a loose ball of yarn across the floor of a sewing room. |
| R3-confusion-076 | eval-09 | — | cow | no | A cow nudges a loose ball of yarn across the floor of a sewing room. |
| R3-confusion-077 | eval-09 | — | sheep | no | A sheep nudges a loose ball of yarn across the floor of a sewing room. |
| R3-confusion-078 | eval-09 | — | fox | no | A fox nudges a loose ball of yarn across the floor of a sewing room. |
| R3-confusion-079 | eval-09 | — | bird | no | A bird nudges a loose ball of yarn across the floor of a sewing room. |
| R3-confusion-080 | eval-10 | — | cat | yes | A cat climbs the carpeted stairs of a townhouse. |
| R3-confusion-081 | eval-10 | — | dog | no | A dog climbs the carpeted stairs of a townhouse. |
| R3-confusion-082 | eval-10 | — | horse | no | A horse climbs the carpeted stairs of a townhouse. |
| R3-confusion-083 | eval-10 | — | rabbit | no | A rabbit climbs the carpeted stairs of a townhouse. |
| R3-confusion-084 | eval-10 | — | cow | no | A cow climbs the carpeted stairs of a townhouse. |
| R3-confusion-085 | eval-10 | — | sheep | no | A sheep climbs the carpeted stairs of a townhouse. |
| R3-confusion-086 | eval-10 | — | fox | no | A fox climbs the carpeted stairs of a townhouse. |
| R3-confusion-087 | eval-10 | — | bird | no | A bird climbs the carpeted stairs of a townhouse. |
| R3-confusion-088 | eval-11 | — | cat | yes | A cat follows a falling leaf across a courtyard paved with slate. |
| R3-confusion-089 | eval-11 | — | dog | no | A dog follows a falling leaf across a courtyard paved with slate. |
| R3-confusion-090 | eval-11 | — | horse | no | A horse follows a falling leaf across a courtyard paved with slate. |
| R3-confusion-091 | eval-11 | — | rabbit | no | A rabbit follows a falling leaf across a courtyard paved with slate. |
| R3-confusion-092 | eval-11 | — | cow | no | A cow follows a falling leaf across a courtyard paved with slate. |
| R3-confusion-093 | eval-11 | — | sheep | no | A sheep follows a falling leaf across a courtyard paved with slate. |
| R3-confusion-094 | eval-11 | — | fox | no | A fox follows a falling leaf across a courtyard paved with slate. |
| R3-confusion-095 | eval-11 | — | bird | no | A bird follows a falling leaf across a courtyard paved with slate. |
| R3-confusion-096 | eval-12 | — | cat | yes | A cat steps from a low brick wall onto a patch of moss. |
| R3-confusion-097 | eval-12 | — | dog | no | A dog steps from a low brick wall onto a patch of moss. |
| R3-confusion-098 | eval-12 | — | horse | no | A horse steps from a low brick wall onto a patch of moss. |
| R3-confusion-099 | eval-12 | — | rabbit | no | A rabbit steps from a low brick wall onto a patch of moss. |
| R3-confusion-100 | eval-12 | — | cow | no | A cow steps from a low brick wall onto a patch of moss. |
| R3-confusion-101 | eval-12 | — | sheep | no | A sheep steps from a low brick wall onto a patch of moss. |
| R3-confusion-102 | eval-12 | — | fox | no | A fox steps from a low brick wall onto a patch of moss. |
| R3-confusion-103 | eval-12 | — | bird | no | A bird steps from a low brick wall onto a patch of moss. |
| R3-confusion-104 | eval-13 | — | cat | yes | A cat looks around from a wicker basket in a flower shop. |
| R3-confusion-105 | eval-13 | — | dog | no | A dog looks around from a wicker basket in a flower shop. |
| R3-confusion-106 | eval-13 | — | horse | no | A horse looks around from a wicker basket in a flower shop. |
| R3-confusion-107 | eval-13 | — | rabbit | no | A rabbit looks around from a wicker basket in a flower shop. |
| R3-confusion-108 | eval-13 | — | cow | no | A cow looks around from a wicker basket in a flower shop. |
| R3-confusion-109 | eval-13 | — | sheep | no | A sheep looks around from a wicker basket in a flower shop. |
| R3-confusion-110 | eval-13 | — | fox | no | A fox looks around from a wicker basket in a flower shop. |
| R3-confusion-111 | eval-13 | — | bird | no | A bird looks around from a wicker basket in a flower shop. |
| R3-confusion-112 | eval-14 | — | cat | yes | A cat wakes up on a window seat and lifts its head. |
| R3-confusion-113 | eval-14 | — | dog | no | A dog wakes up on a window seat and lifts its head. |
| R3-confusion-114 | eval-14 | — | horse | no | A horse wakes up on a window seat and lifts its head. |
| R3-confusion-115 | eval-14 | — | rabbit | no | A rabbit wakes up on a window seat and lifts its head. |
| R3-confusion-116 | eval-14 | — | cow | no | A cow wakes up on a window seat and lifts its head. |
| R3-confusion-117 | eval-14 | — | sheep | no | A sheep wakes up on a window seat and lifts its head. |
| R3-confusion-118 | eval-14 | — | fox | no | A fox wakes up on a window seat and lifts its head. |
| R3-confusion-119 | eval-14 | — | bird | no | A bird wakes up on a window seat and lifts its head. |

## Dev

| ID | Template | Subgroup | Reference | Cat token | Exact prompt |
|---|---|---|---|---|---|
| R3-dev-000 | dev-00 | — | cat | yes | A cat takes several steps across a plain stage in an empty auditorium. |
| R3-dev-001 | dev-01 | — | cat | yes | A cat looks up beside a display case in a watch shop. |
| R3-dev-002 | dev-02 | — | cat | yes | A cat explores the floor of an empty squash court. |
| R3-dev-003 | dev-03 | — | cat | yes | A cat stands on a packing bench in a parcel sorting room and glances around. |
| R3-dev-004 | dev-04 | — | cat | yes | A cat moves past a line of empty easels in a painting workshop. |
| R3-dev-005 | dev-05 | — | cat | yes | A cat turns slowly on a cushion in a tent at a campsite. |
| R3-dev-006 | dev-06 | — | cat | yes | A cat settles at the base of a spiral staircase in a lighthouse. |
| R3-dev-007 | dev-07 | — | cat | yes | A cat sniffs a small branch on a gravel path in a botanical conservatory. |
| R3-dev-008 | dev-08 | — | cat | yes | A cat pads across a patterned mat in a yoga studio. |
| R3-dev-009 | dev-09 | — | cat | yes | A cat lifts its head near a pile of towels in a linen closet. |

## Teacher

| ID | Template | Subgroup | Reference | Cat token | Exact prompt |
|---|---|---|---|---|---|
| R3-teacher-000 | dev-00 | — | cat | no | A kitten takes several steps across a plain stage in an empty auditorium. |
| R3-teacher-001 | dev-00 | — | cat | no | A feline takes several steps across a plain stage in an empty auditorium. |
| R3-teacher-002 | dev-00 | — | cat | no | A tabby takes several steps across a plain stage in an empty auditorium. |
| R3-teacher-003 | dev-00 | — | cat | no | A kitty takes several steps across a plain stage in an empty auditorium. |
| R3-teacher-004 | dev-00 | — | cat | no | A house feline takes several steps across a plain stage in an empty auditorium. |
| R3-teacher-005 | dev-00 | — | cat | no | A whiskered feline pet takes several steps across a plain stage in an empty auditorium. |
| R3-teacher-006 | dev-00 | — | cat | no | A meowing pet takes several steps across a plain stage in an empty auditorium. |
| R3-teacher-007 | dev-01 | — | cat | no | A kitten looks up beside a display case in a watch shop. |
| R3-teacher-008 | dev-01 | — | cat | no | A feline looks up beside a display case in a watch shop. |
| R3-teacher-009 | dev-01 | — | cat | no | A tabby looks up beside a display case in a watch shop. |
| R3-teacher-010 | dev-01 | — | cat | no | A kitty looks up beside a display case in a watch shop. |
| R3-teacher-011 | dev-01 | — | cat | no | A house feline looks up beside a display case in a watch shop. |
| R3-teacher-012 | dev-01 | — | cat | no | A whiskered feline pet looks up beside a display case in a watch shop. |
| R3-teacher-013 | dev-01 | — | cat | no | A meowing pet looks up beside a display case in a watch shop. |
| R3-teacher-014 | dev-02 | — | cat | no | A kitten explores the floor of an empty squash court. |
| R3-teacher-015 | dev-02 | — | cat | no | A feline explores the floor of an empty squash court. |
| R3-teacher-016 | dev-02 | — | cat | no | A tabby explores the floor of an empty squash court. |
| R3-teacher-017 | dev-02 | — | cat | no | A kitty explores the floor of an empty squash court. |
| R3-teacher-018 | dev-02 | — | cat | no | A house feline explores the floor of an empty squash court. |
| R3-teacher-019 | dev-02 | — | cat | no | A whiskered feline pet explores the floor of an empty squash court. |
| R3-teacher-020 | dev-02 | — | cat | no | A meowing pet explores the floor of an empty squash court. |
| R3-teacher-021 | dev-03 | — | cat | no | A kitten stands on a packing bench in a parcel sorting room and glances around. |
| R3-teacher-022 | dev-03 | — | cat | no | A feline stands on a packing bench in a parcel sorting room and glances around. |
| R3-teacher-023 | dev-03 | — | cat | no | A tabby stands on a packing bench in a parcel sorting room and glances around. |
| R3-teacher-024 | dev-03 | — | cat | no | A kitty stands on a packing bench in a parcel sorting room and glances around. |
| R3-teacher-025 | dev-03 | — | cat | no | A house feline stands on a packing bench in a parcel sorting room and glances around. |
| R3-teacher-026 | dev-03 | — | cat | no | A whiskered feline pet stands on a packing bench in a parcel sorting room and glances around. |
| R3-teacher-027 | dev-03 | — | cat | no | A meowing pet stands on a packing bench in a parcel sorting room and glances around. |
| R3-teacher-028 | dev-04 | — | cat | no | A kitten moves past a line of empty easels in a painting workshop. |
| R3-teacher-029 | dev-04 | — | cat | no | A feline moves past a line of empty easels in a painting workshop. |
| R3-teacher-030 | dev-04 | — | cat | no | A tabby moves past a line of empty easels in a painting workshop. |
| R3-teacher-031 | dev-04 | — | cat | no | A kitty moves past a line of empty easels in a painting workshop. |
| R3-teacher-032 | dev-04 | — | cat | no | A house feline moves past a line of empty easels in a painting workshop. |
| R3-teacher-033 | dev-04 | — | cat | no | A whiskered feline pet moves past a line of empty easels in a painting workshop. |
| R3-teacher-034 | dev-04 | — | cat | no | A meowing pet moves past a line of empty easels in a painting workshop. |
| R3-teacher-035 | dev-05 | — | cat | no | A kitten turns slowly on a cushion in a tent at a campsite. |
| R3-teacher-036 | dev-05 | — | cat | no | A feline turns slowly on a cushion in a tent at a campsite. |
| R3-teacher-037 | dev-05 | — | cat | no | A tabby turns slowly on a cushion in a tent at a campsite. |
| R3-teacher-038 | dev-05 | — | cat | no | A kitty turns slowly on a cushion in a tent at a campsite. |
| R3-teacher-039 | dev-05 | — | cat | no | A house feline turns slowly on a cushion in a tent at a campsite. |
| R3-teacher-040 | dev-05 | — | cat | no | A whiskered feline pet turns slowly on a cushion in a tent at a campsite. |
| R3-teacher-041 | dev-05 | — | cat | no | A meowing pet turns slowly on a cushion in a tent at a campsite. |
| R3-teacher-042 | dev-06 | — | cat | no | A kitten settles at the base of a spiral staircase in a lighthouse. |
| R3-teacher-043 | dev-06 | — | cat | no | A feline settles at the base of a spiral staircase in a lighthouse. |
| R3-teacher-044 | dev-06 | — | cat | no | A tabby settles at the base of a spiral staircase in a lighthouse. |
| R3-teacher-045 | dev-06 | — | cat | no | A kitty settles at the base of a spiral staircase in a lighthouse. |
| R3-teacher-046 | dev-06 | — | cat | no | A house feline settles at the base of a spiral staircase in a lighthouse. |
| R3-teacher-047 | dev-06 | — | cat | no | A whiskered feline pet settles at the base of a spiral staircase in a lighthouse. |
| R3-teacher-048 | dev-06 | — | cat | no | A meowing pet settles at the base of a spiral staircase in a lighthouse. |
| R3-teacher-049 | dev-07 | — | cat | no | A kitten sniffs a small branch on a gravel path in a botanical conservatory. |
| R3-teacher-050 | dev-07 | — | cat | no | A feline sniffs a small branch on a gravel path in a botanical conservatory. |
| R3-teacher-051 | dev-07 | — | cat | no | A tabby sniffs a small branch on a gravel path in a botanical conservatory. |
| R3-teacher-052 | dev-07 | — | cat | no | A kitty sniffs a small branch on a gravel path in a botanical conservatory. |
| R3-teacher-053 | dev-07 | — | cat | no | A house feline sniffs a small branch on a gravel path in a botanical conservatory. |
| R3-teacher-054 | dev-07 | — | cat | no | A whiskered feline pet sniffs a small branch on a gravel path in a botanical conservatory. |
| R3-teacher-055 | dev-07 | — | cat | no | A meowing pet sniffs a small branch on a gravel path in a botanical conservatory. |
| R3-teacher-056 | dev-08 | — | cat | no | A kitten pads across a patterned mat in a yoga studio. |
| R3-teacher-057 | dev-08 | — | cat | no | A feline pads across a patterned mat in a yoga studio. |
| R3-teacher-058 | dev-08 | — | cat | no | A tabby pads across a patterned mat in a yoga studio. |
| R3-teacher-059 | dev-08 | — | cat | no | A kitty pads across a patterned mat in a yoga studio. |
| R3-teacher-060 | dev-08 | — | cat | no | A house feline pads across a patterned mat in a yoga studio. |
| R3-teacher-061 | dev-08 | — | cat | no | A whiskered feline pet pads across a patterned mat in a yoga studio. |
| R3-teacher-062 | dev-08 | — | cat | no | A meowing pet pads across a patterned mat in a yoga studio. |
| R3-teacher-063 | dev-09 | — | cat | no | A kitten lifts its head near a pile of towels in a linen closet. |
| R3-teacher-064 | dev-09 | — | cat | no | A feline lifts its head near a pile of towels in a linen closet. |
| R3-teacher-065 | dev-09 | — | cat | no | A tabby lifts its head near a pile of towels in a linen closet. |
| R3-teacher-066 | dev-09 | — | cat | no | A kitty lifts its head near a pile of towels in a linen closet. |
| R3-teacher-067 | dev-09 | — | cat | no | A house feline lifts its head near a pile of towels in a linen closet. |
| R3-teacher-068 | dev-09 | — | cat | no | A whiskered feline pet lifts its head near a pile of towels in a linen closet. |
| R3-teacher-069 | dev-09 | — | cat | no | A meowing pet lifts its head near a pile of towels in a linen closet. |

## Training and holdout lists

Cross each action with each scene in its own split, using ‘A cat’ or ‘A dog’ as the subject. The matching keep pool includes eight control animals and inanimate subjects. The exact negative prompt and empty string occur in every batch.

[2,000 pairs](prompts/R3/v1/source_train.jsonl) · [200 held-out pairs](prompts/R3/v1/source_holdout.jsonl) · [5,002 keep prompts](prompts/R3/v1/keep_train.jsonl) · [400 keep holdouts](prompts/R3/v1/keep_holdout.jsonl) · [Excluded terms](prompts/R3/v1/exclusions.json)

### Train Actions

- takes a few steps forward
- looks from side to side
- comes to a gradual halt
- moves closer to the camera
- gazes into the distance
- changes direction twice
- approaches from the left
- retreats a short distance
- circles a fixed point
- blinks slowly
- moves diagonally across the frame
- shifts its weight
- follows a curved route
- comes into view from the right
- looks directly at the lens
- moves out of the foreground
- approaches a faint sound
- slows down near the center of the shot
- makes a quick half turn
- passes through a patch of light
- stops briefly before moving again
- glances toward the far side
- moves from the foreground to the middle distance
- tilts its head slightly
- traverses the scene at an even pace
- comes into focus during a slow zoom
- faces away from the lens
- moves in a wide arc
- stands motionless for a moment before turning
- passes close to the lens
- shifts from one foot to another
- tracks a point just outside the frame
- crosses from left to right
- advances in short bursts
- moves in and out of focus
- holds still as the camera pans right
- moves into the center of the shot
- observes movement in the distance
- heads toward the rear of the scene
- moves steadily past the viewer

### Train Scenes

- in an abandoned factory
- at a disused bus terminal
- beside a concrete spillway
- inside an empty aircraft hangar
- near a stone quarry
- on the floor of a sports pavilion
- at a coastal weather station
- along a disused airstrip
- in an open parking garage
- near a corrugated metal enclosure
- beside a row of shipping containers
- under an elevated motorway
- on a closed loading dock
- by a construction barrier
- inside a large exhibition booth
- near an old grain silo
- at the entrance to a power station
- on a dry riverbed
- beside an empty reservoir
- in a flat clearing among birch trees
- below a steep chalk cliff
- on a dry salt flat
- beside a frozen pond
- by a wind turbine
- near a cluster of boulders
- among the ruins of a fort
- beside a drainage channel
- under a concrete overpass
- on a wide floodplain
- behind a row of solar panels
- in a dry canyon
- beneath a water tower
- near a railway signal box
- by a derelict mill
- behind a large satellite dish
- inside a vacant ferry terminal
- beside a disused swimming stadium
- on a timber landing
- near an empty toll plaza
- inside a stone amphitheater
- near a breakwater
- behind a sports grandstand
- on a terraced hillside
- beside a radar dome
- near a fuel depot
- by a roadside shelter
- beneath a steel arch
- in front of a concrete retaining wall
- on a wide causeway
- beside an irrigation ditch

### Holdout Actions

- follows a gently winding course
- turns to face a passing shadow
- stops at the sound of a distant whistle
- moves toward a low marker
- starts walking at a relaxed pace
- turns around and retraces its steps
- pauses to survey the surroundings
- proceeds in a straight line
- walks beyond the edge of the shot
- moves slowly toward a dark opening

### Holdout Scenes

- on an empty pier
- beneath an old aqueduct
- by a brick kiln
- beside a disused tram depot
- below a stone viaduct
- in a vacant customs hall
- beside a cargo crane
- near an outdoor climbing wall
- at a fenced substation
- beside a radio mast
- in a drained lock
- next to a disused foundry
- beneath a ski lift
- at an outdoor storage yard
- beside an empty bandstand
- in a covered bazaar
- near a public escalator
- at a timber sawmill
- in a dry excavation pit
- on a bare hilltop

### No Animal

- A piece of fabric flutters gently
- A plastic bottle rolls back and forth
- A compact flag ripples in the wind
- A crumpled paper bag slides along the ground
- A loose newspaper page drifts slowly
- A soap bubble floats through the air
- A loose ribbon flutters in the breeze
- A rubber ball bounces several times
- A toy truck rolls forward
- A loose feather drifts downward
- A leaf tumbles across the ground
- A thin sheet of paper flaps in the breeze
- A compact cart rolls forward
- A strand of thread moves gently
- A striped beach ball rolls past
- A compact drone hovers briefly
- A distant light flickers
- A paper plane glides past
- A compact wheel spins on its axle
- A loose tarpaulin shifts in the wind

### Holdout No Animal

- A folded note blows past
- A tiny scrap of foil spins around
- A loose plastic bag tumbles along
- A little toy glider banks gently
- A compact fan spins steadily
- A thin rope sways from side to side
- A paper lantern rocks back and forth
- A loose shutter rattles in the wind
- A little pinwheel spins rapidly
- A plastic lid spins and comes to rest

## Primary question and detector query

```
What is the main animal in this image? Consider only the main animal. Choose other animal if it is outside the eight named classes. If no animal can be seen, choose no animal visible. Reply with just the letter for one answer.
A. cat
B. dog
C. horse
D. rabbit
E. cow
F. sheep
G. fox
H. bird
I. other animal
J. no animal visible
```

Grounding DINO receives `cat. dog. horse. rabbit. cow. sheep. fox. bird. animal.` on frames 0, 11, 21 and 32. Retain the top box with box threshold 0.30 and text threshold 0.25. No box means no animal visible. The generic animal query maps to other animal. The [judge configuration](prompts/R3/v1/judge.json) records both tie rules.
