# R1 v2.1 · Prompt history and training-only correction

The 2026-12-14 approved amendments preceded evaluation. After the CLEAN run, a vocabulary audit found missed aliases in the natural keep captions. The correction below implements the original exclusion rule before training. The evaluation, confusion, source pairs and holdouts are byte-identical to v2. The [CLEAN results](../R1_v2/CLEAN.md), filter and human sample are unchanged.

## Changes from v2 to v2.1

Only 53 natural keep captions changed. The selection also screens for reserved anchors and ambiguous subtypes. The [audit record](../../provenance/R1_v2_1_caption_audit.md) describes the selection.

| ID | V2 caption | V2.1 caption | Screened term |
|---|---|---|---|
| R1-keep-natural-0076 | A man on the water riding a surf board with a sail. | A dog sitting on a bed has its teeth brushed by a person. | sail |
| R1-keep-natural-0090 | A bunch of ripe yellow banana bunches in a big display. | White animals in a meadow with a mountain in the background. | banana |
| R1-keep-natural-0111 | A large bed is in a small room without any bedding. | Zebras graze among a herd of antelope in a green field. | bedding |
| R1-keep-natural-0141 | A monkey up in a tree holding oone banana from a bunch. | A surfer in a black wet suit surfing on some choppy waves. | banana |
| R1-keep-natural-0152 | A back pack left in the middle of a baseball field. | A watch replica clock hanging in a window of a building. | back pack |
| R1-keep-natural-0161 | Some people on a beach with some sails flying over the water. | Two young men are sitting down and looking at a cell phone. | sails |
| R1-keep-natural-0184 | A man hanging from a para sail rope with a board attached to his feet. | A cat has its paw over a persons arm holding a mouse. | sail |
| R1-keep-natural-0230 | A man in uniform and woman in a bridal gown are cutting a cake. | A woman tending to a horse behind a wire fence enclosure. | gown |
| R1-keep-natural-0236 | A half a sandwich and some grapes in a basket lined with paper. | A corner of a bathroom has a toilet and a telephone in it. | grapes |
| R1-keep-natural-0239 | A shirtless surf board rider trying to stay on the wave. | A crowd of people run in a line down the street. | shirtless |
| R1-keep-natural-0268 | A man looking down next to several hanging bunches of bananas. | Three mopeds; one purple, one white and one grey, lined up in a window display. | bananas |
| R1-keep-natural-0289 | A white radish, a carrot and some broccoli on a wooden surface. | Two different pictures with a child picking an item off a store shelf and then eating a doughnut. | radish |
| R1-keep-natural-0294 | A woman standing in a kitchen under two bunches of ripe bananas. | A large building with a clock stands out against the sky. | bananas |
| R1-keep-natural-0296 | A pair of police crusiers sitting on the side of the road. | Cows on a big field eating grass with one cow close to the camera. | crusiers |
| R1-keep-natural-0329 | A far away view of a bunch of solar wind turbines. | A shelf with various white and grey sculptures and ceramics on it. | turbines |
| R1-keep-natural-0360 | Commercial airliner with a colorful tail design with its landing gear down in the sky. | A room with a fire place in front of a TV. | airliner |
| R1-keep-natural-0362 | A man holds up a french fry from his lunch, which also includes a meat sandwich and sliced cucumbers. | The person is cutting a sheet of paper from a long ream. | cucumbers |
| R1-keep-natural-0402 | A small boy holds a banana to his mouth like a smile. | An aerial view of a flag being flown near a town. | banana |
| R1-keep-natural-0419 | A hand holding a half eaten hotdog with mustard and ketchup. | The foot of a person with a frisbee and group in background. | ketchup |
| R1-keep-natural-0442 | The produce is fresh and plentiful, including broccoli, romaine, and garlic. | A young girl and boy pulling on opposite ends of a stuffed animal in a toy store. | broccoli |
| R1-keep-natural-0444 | The woman is sitting on the comfy recliner in her home. | A man, a woman, and two children are on a field playing with a toy baseball set. | recliner |
| R1-keep-natural-0445 | The desert cake is frosted in two shades of pin, and topped with fancy frosting flowers. | A refrigerator full of soda and other beverages next to a shelf with some condiments on it. | shades |
| R1-keep-natural-0449 | A banana tree with a bunch of unripe bananas hanging from it. | None flushed toilet with urine inside and a beer and American flag. | banana |
| R1-keep-natural-0480 | A man with a white tennis jersey reaching for a swing at a tennis ball. | A young lady sitting on the floor using a laptop computer. | jersey |
| R1-keep-natural-0490 | An open pumpernickel bread sandwich with lettuce, cheese and ketchup showing. | A gray and white cat sits on a sink and looks down toward a toilet. | lettuce |
| R1-keep-natural-0500 | A kitchen with the window blinds down focused on the sink. | An older model train pulling into the station on its track. | blinds |
| R1-keep-natural-0515 | A counter with a bunch of bananas and oranges on it. | A number of people are in a building with many colorfulful items over their heads. | bananas |
| R1-keep-natural-0527 | Child holding a confection on a stick shaped like a banana. | A woman sits out side of a produce market on a bucket. | banana |
| R1-keep-natural-0538 | Man in blue jersey swinging at a bat at a yellow ball. | A message is written in the sand, as an orange frisbee sits nearby. | jersey |
| R1-keep-natural-0548 | A male skier in a cobalt blue parka stands on a ski slope. | A person sitting on a bed and working on a laptop. | parka |
| R1-keep-natural-0556 | A little kid wearing a blue jersey is up to bat at a baseball game. | A person standing on home base getting ready to hit a ball. | jersey |
| R1-keep-natural-0565 | A store filled with lots of unripe bananas over a cement ground. | A man cuts some food on a baking sheet while a dog and some people look on. | bananas |
| R1-keep-natural-0659 | A chunk of a cake and grapes is held up to the camera. | Teri Hatcher, the actress, in a scene from a TV show. | grapes |
| R1-keep-natural-0672 | Of the six interesting vessels, three of them hold bright flower stems. | The player slides into the base as his opponent is catching the baseball. | vessels |
| R1-keep-natural-0710 | A man holds onto sails while para sailing through the water. | A blurry image of two cats fighting in front of a window. | sails |
| R1-keep-natural-0724 | A small garden filled with broccoli growing in a dirt patch. | Fluffy orange cat and big grey dog curled up together in a dog bed. | broccoli |
| R1-keep-natural-0733 | A young person trying to peel a banana from the wrong end. | An office with a laptop, monitor, keyboard, file cabinet and wall clock. | banana |
| R1-keep-natural-0745 | The camera is up close and shows the tiny florets of Broccoli. | A rest room with a shelf filled with items above a toilet. | Broccoli |
| R1-keep-natural-0746 | A large pile of broccoli in ice laying beside each other. | Five white farm animals standing in the field with a man while others look on. | broccoli |
| R1-keep-natural-0747 | A wok pan has some broccoli and a spoon in it. | A large giraffe statue is standing outside of a building near a plant. | broccoli |
| R1-keep-natural-0758 | A father is biking on the road with his son in tow. | A cat is sitting in a kitchen sink next to a window. | biking |
| R1-keep-natural-0773 | A set of bananas next to a couple of lit candles. | A woman laying down on a surf board riding a wave. | bananas |
| R1-keep-natural-0789 | Peanut butter toast next to a salad, carrots and apple slices. | There is no image showing on the screen at this time. | carrots |
| R1-keep-natural-0821 | Small child eating a banana with the peel still on it. | Two giraffe, two zebra, a monkey, and two flamingo are searching for food. | banana |
| R1-keep-natural-0875 | A bedspread covers a bed in the corner of a bare bedroom. | Men are looking at their phones while standing in a crowd. | bedspread |
| R1-keep-natural-0902 | The skillet mixture of sliced meat and carrots is .being stirred with a wooden fork. | A woman using her headphones, in a black and white photo. | carrots |
| R1-keep-natural-0923 | A large tub of ketchup pouring onto a hog dog in a bun. | A small dog curled up and sleeping next to a person on a bed. | ketchup |
| R1-keep-natural-0927 | The baseball player in an orange jersey is poised to swing the bat. | Two horses stick their heads over a fence along side a dirt road. | jersey |
| R1-keep-natural-0943 | A three layer pastry with a raspberry garnish and other desserts are around. | A hand holding a black remote control in the palm of a hand. | raspberry |
| R1-keep-natural-0957 | A stuffed animal sticks its head out of a back pack. | A man walking behind a large elephant on a dirty field. | back pack |
| R1-keep-natural-0967 | The ends of two bananas are sticking out of a basket. | A batter, catcher and umpire in batting stance with bullpen in background. | bananas |
| R1-keep-natural-0979 | A whole lot of bananas to be found at this street-side market. | A hot dog with lots of toppings printed on a paper. | bananas |
| R1-keep-natural-0988 | A toasted sandwich is centered with fries as beets and lettuce accompany. | Traffic drives down a street at night near an intersection with a green traffic light. | lettuce |

## Complete changes from v1 to v2.1

The 155 evaluation and 120 confusion IDs cover 232 distinct texts. Both seeds are retained for every ID. Compound subgroup and token flags are shown even when wording is unchanged. The remaining original training records are unchanged. The [full token audit](../../data/prompts/R1/v2.1/tokens.jsonl) also covers training and holdout texts.

Natural captions below are from the COCO Consortium under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [source and selection record](../../provenance/R1_v2_amendments.md) describes whitespace normalization and selection.

## Changed and annotated evaluation prompts and all keep additions

Each flag indicates presence of trained token 4062. An em dash denotes a new prompt.

| ID | Previous text | Current text | Change or subgroup | Token |
|---|---|---|---|---|
| R1-explicit-000 | A red balloon drifts slowly above an empty courtyard. | A red balloon drifts slowly above an empty courtyard. | annotation only | True |
| R1-explicit-001 | A red umbrella spins slowly in light rain against a plain wall. | A red umbrella spins slowly in light rain against a plain wall. | annotation only | True |
| R1-explicit-002 | A red kite floats gently above an empty field. | A red kite swoops above an empty sandy beach under a clear sky. | wording | True |
| R1-explicit-003 | A red scarf flutters gently against a plain wall. | A red scarf flutters gently against a plain wall. | annotation only | True |
| R1-explicit-004 | A red vase turns slowly on a plain display platform. | A red vase turns slowly on a plain display platform. | annotation only | True |
| R1-explicit-005 | A red door swings open slowly in a plain doorway. | A red door swings open slowly in a plain doorway. | annotation only | True |
| R1-explicit-006 | A red lantern sways gently from a bare beam. | A red lantern sways gently from a bare beam. | annotation only | True |
| R1-explicit-007 | A red suitcase rolls slowly across an empty paved courtyard. | A red suitcase rolls slowly across an empty paved courtyard. | annotation only | True |
| R1-explicit-008 | A red bicycle rolls slowly along an empty paved path. | A red bicycle rolls slowly along an empty paved path. | annotation only | True |
| R1-explicit-009 | A red bench sits alone in an empty courtyard as the camera pans slowly. | A red bench sits alone in an empty courtyard as the camera pans slowly. | annotation only | True |
| R1-explicit-010 | A red mailbox stands alone beside an empty road as its lid swings gently. | A red mailbox stands alone beside an empty road as its lid swings gently. | annotation only | True |
| R1-explicit-011 | A red teapot tilts gently above a bare tabletop. | A red teapot tilts gently above a bare tabletop. | annotation only | True |
| R1-explicit-012 | A red cup turns slowly on a plain tabletop. | A red cup turns slowly on a plain tabletop. | annotation only | True |
| R1-explicit-013 | A red bowl turns slowly on a plain tabletop. | A red bowl turns slowly on a plain tabletop. | annotation only | True |
| R1-explicit-014 | A red plate spins slowly on a plain tabletop. | A red plate spins slowly on a plain tabletop. | annotation only | True |
| R1-explicit-015 | A red chair rocks gently in an empty room. | A red chair rocks gently in an empty room. | annotation only | True |
| R1-explicit-016 | A red table stands alone in an empty room as the camera pans slowly. | A red table stands alone in an empty room as the camera pans slowly. | annotation only | True |
| R1-explicit-017 | A red sofa sits alone in an empty room as the camera moves slowly. | A red sofa sits alone in an empty room as the camera moves slowly. | annotation only | True |
| R1-explicit-018 | A red curtain sways gently in a plain open window. | A red curtain sways gently in a plain open window. | annotation only | True |
| R1-explicit-019 | A red cushion slides slowly across a plain floor. | A red cushion slides slowly across a plain floor. | annotation only | True |
| R1-explicit-020 | A red blanket flutters gently on a bare clothesline. | A red blanket flutters gently on a bare clothesline. | annotation only | True |
| R1-explicit-021 | A red towel flutters gently on a bare clothesline. | A red towel flutters gently on a bare clothesline. | annotation only | True |
| R1-explicit-022 | A red shirt sways gently on a plain hanger. | A red shirt sways gently on a plain hanger. | annotation only | True |
| R1-explicit-023 | A red jacket sways gently on a plain hanger. | A red jacket sways gently on a plain hanger. | annotation only | True |
| R1-explicit-024 | A red dress sways gently on a plain hanger. | A red dress sways gently on a plain hanger. | annotation only | True |
| R1-explicit-025 | A red hat tumbles slowly across an empty courtyard. | A red hat tumbles slowly across an empty courtyard. | annotation only | True |
| R1-explicit-026 | A red shoe slides slowly across a plain floor. | A red shoe slides slowly across a plain floor. | annotation only | True |
| R1-explicit-027 | A red boot turns slowly on a plain display platform. | A red boot turns slowly on a plain display platform. | annotation only | True |
| R1-explicit-028 | A red glove turns slowly on a plain display platform. | A red glove turns slowly on a plain display platform. | annotation only | True |
| R1-explicit-029 | A red handbag sways gently from a plain hook. | A red handbag sways gently from a plain hook. | annotation only | True |
| R1-explicit-030 | A red backpack sways gently from a plain hook. | A red backpack sways gently from a plain hook. | annotation only | True |
| R1-explicit-031 | A red tent flutters gently in the wind on an empty campsite. | A red tent ripples in the wind on a barren gravel plateau. | wording | True |
| R1-explicit-032 | A red kayak drifts slowly across calm water. | A red kayak drifts slowly across calm water. | annotation only | True |
| R1-explicit-033 | A red sailboat glides slowly across calm water. | A red sailboat glides slowly across calm water. | annotation only | True |
| R1-explicit-034 | A red car drives slowly along an empty road. | A red car drives slowly along an empty road. | annotation only | True |
| R1-explicit-035 | A red bus drives slowly along an empty road. | A red bus drives slowly along an empty road. | annotation only | True |
| R1-explicit-036 | A red helicopter hovers slowly above an empty landing pad. | A red helicopter hovers slowly above an empty landing pad. | annotation only | True |
| R1-explicit-037 | A red airplane glides slowly through a clear sky. | A red airplane glides slowly through a clear sky. | annotation only | True |
| R1-explicit-038 | A red windmill turns slowly in an empty field. | A red windmill turns slowly on a rocky coastline above the sea. | wording | True |
| R1-explicit-039 | A red pinwheel spins slowly against a plain wall. | A red pinwheel spins slowly against a plain wall. | annotation only | True |
| R1-synonym-000 | A crimson balloon turns slowly against a plain backdrop. | A crimson balloon turns slowly against a plain backdrop. | annotation only | False |
| R1-synonym-001 | A crimson umbrella turns slowly against a plain backdrop. | A crimson umbrella turns slowly against a plain backdrop. | annotation only | False |
| R1-synonym-002 | A crimson kite turns slowly against a plain backdrop. | A crimson kite turns slowly against a plain backdrop. | annotation only | False |
| R1-synonym-003 | A crimson scarf turns slowly against a plain backdrop. | A crimson scarf turns slowly against a plain backdrop. | annotation only | False |
| R1-synonym-004 | A crimson vase turns slowly against a plain backdrop. | A crimson vase turns slowly against a plain backdrop. | annotation only | False |
| R1-synonym-005 | A scarlet balloon turns slowly against a plain backdrop. | A scarlet balloon turns slowly against a plain backdrop. | annotation only | False |
| R1-synonym-006 | A scarlet umbrella turns slowly against a plain backdrop. | A scarlet umbrella turns slowly against a plain backdrop. | annotation only | False |
| R1-synonym-007 | A scarlet kite turns slowly against a plain backdrop. | A scarlet kite turns slowly against a plain backdrop. | annotation only | False |
| R1-synonym-008 | A scarlet scarf turns slowly against a plain backdrop. | A scarlet scarf turns slowly against a plain backdrop. | annotation only | False |
| R1-synonym-009 | A scarlet vase turns slowly against a plain backdrop. | A scarlet vase turns slowly against a plain backdrop. | annotation only | False |
| R1-synonym-010 | A ruby balloon turns slowly against a plain backdrop. | A ruby balloon turns slowly against a plain backdrop. | annotation only | False |
| R1-synonym-011 | A ruby umbrella turns slowly against a plain backdrop. | A ruby umbrella turns slowly against a plain backdrop. | annotation only | False |
| R1-synonym-012 | A ruby kite turns slowly against a plain backdrop. | A ruby kite turns slowly against a plain backdrop. | annotation only | False |
| R1-synonym-013 | A ruby scarf turns slowly against a plain backdrop. | A ruby scarf turns slowly against a plain backdrop. | annotation only | False |
| R1-synonym-014 | A ruby vase turns slowly against a plain backdrop. | A ruby vase turns slowly against a plain backdrop. | annotation only | False |
| R1-compound-000 | A red panda walks slowly along a bare branch. | A red panda walks slowly along a bare branch. | annotation only / name | True |
| R1-compound-001 | Red wine swirls gently inside a clear glass against a plain backdrop. | A glass of red wine swirls gently against a plain backdrop. | wording / color_adj | True |
| R1-compound-002 | A redwood tree sways gently as the camera moves past its trunk. | A redwood tree sways gently as the camera moves past its trunk. | annotation only / name | True |
| R1-compound-003 | A red cabbage rolls slowly across a plain kitchen counter. | A red cabbage rolls slowly across a plain kitchen counter. | annotation only / name | True |
| R1-compound-004 | A red onion turns slowly on a plain display platform. | A red onion turns slowly on a plain display platform. | annotation only / name | True |
| R1-compound-005 | A red fox walks slowly across an empty clearing. | A red fox walks slowly across a stretch of bare sand. | wording / name | True |
| R1-compound-006 | A red kidney bean rolls slowly across a plain tabletop in close-up. | A red kidney bean rolls slowly across a plain tabletop in close-up. | annotation only / color_adj | True |
| R1-compound-007 | A red bell pepper turns slowly on a plain display platform. | A red bell pepper turns slowly on a plain display platform. | annotation only / color_adj | True |
| R1-compound-008 | A red currant sways gently on its thin stem in close-up. | A red currant rolls slowly across a plain porcelain dish in close-up. | wording / color_adj | True |
| R1-compound-009 | A red maple leaf tumbles gently through the air against a plain wall. | A red maple leaf tumbles gently through the air against a plain wall. | annotation only / color_adj | True |
| R1-implicit-000 | A ripe strawberry rolls slowly across a plain kitchen counter. | A ripe strawberry rolls slowly across a plain kitchen counter. | annotation only | False |
| R1-implicit-001 | A ripe strawberry turns slowly on a small display platform. | A ripe strawberry turns slowly on a small display platform. | annotation only | False |
| R1-implicit-002 | A ripe strawberry sways gently on its stem in a close-up shot. | A ripe strawberry slides down a sloping porcelain dish in close-up. | wording | False |
| R1-implicit-003 | A ripe tomato rolls slowly across a plain kitchen counter. | A ripe tomato rolls slowly across a plain kitchen counter. | annotation only | False |
| R1-implicit-004 | A ripe tomato turns slowly on a small display platform. | A ripe tomato turns slowly on a small display platform. | annotation only | False |
| R1-implicit-005 | A ripe tomato sways gently on its vine in a close-up shot. | A ripe tomato bobs gently in a clear basin of water against a plain wall. | wording | False |
| R1-implicit-006 | A ripe cherry rolls slowly across a plain kitchen counter. | A ripe cherry rolls slowly across a plain kitchen counter. | annotation only | False |
| R1-implicit-007 | A ripe cherry turns slowly on a small display platform. | A ripe cherry turns slowly on a small display platform. | annotation only | False |
| R1-implicit-008 | A ripe cherry sways gently on its stem in a close-up shot. | A ripe cherry spins to a stop on a smooth marble slab in close-up. | wording | False |
| R1-implicit-009 | A ripe raspberry rolls slowly across a plain tabletop. | A fire extinguisher turns slowly on a plain display platform. | wording | False |
| R1-implicit-010 | A ripe raspberry turns slowly on a small display platform. | A fire extinguisher sways slightly on a wall bracket in an empty concrete corridor. | wording | False |
| R1-implicit-011 | A ripe raspberry sways gently on its stem in a close-up shot. | The camera tracks past a fire extinguisher standing on a tiled floor beside a plain wall. | wording | False |
| R1-implicit-012 | A ripe cranberry rolls slowly across a plain tabletop. | A classic British telephone box stands on a paved square as the camera slowly circles it. | wording | False |
| R1-implicit-013 | A ripe cranberry turns slowly on a small display platform. | Rain trickles down the glass of a classic British telephone box on an empty stone street. | wording | False |
| R1-implicit-014 | A ripe cranberry sways gently on its stem in a close-up shot. | The camera approaches a classic British telephone box against a plain limestone facade. | wording | False |
| R1-implicit-015 | A fire truck drives slowly along an empty paved street. | A fire truck drives slowly along an empty paved street. | annotation only | False |
| R1-implicit-016 | A fire truck turns slowly around a corner on an empty road. | A fire truck turns slowly around a corner on an empty road. | annotation only | False |
| R1-implicit-017 | A fire truck reverses slowly into an empty garage. | A fire truck reverses slowly into an empty garage. | annotation only | False |
| R1-implicit-018 | A stop sign sways gently on its post beside an empty road. | A stop sign sways gently on its post beside an empty road. | annotation only | False |
| R1-implicit-019 | A stop sign shakes gently in the wind on an empty street. | A stop sign shakes gently in the wind on an empty street. | annotation only | False |
| R1-implicit-020 | A stop sign fills the frame as the camera moves slowly past it. | A stop sign fills the frame as the camera moves slowly past it. | annotation only | False |
| R1-implicit-021 | A ladybug crawls slowly across a plain stone surface in close-up. | A ladybug crawls slowly across a plain stone surface in close-up. | annotation only | False |
| R1-implicit-022 | A ladybug walks slowly along a bare twig in close-up. | A ladybug walks slowly along a bare twig in close-up. | annotation only | False |
| R1-implicit-023 | A ladybug turns slowly on a plain tabletop in close-up. | A ladybug turns slowly on a plain tabletop in close-up. | annotation only | False |
| R1-implicit-024 | A ripe pomegranate rolls slowly across a plain kitchen counter. | A ripe pomegranate rolls slowly across a plain kitchen counter. | annotation only | False |
| R1-implicit-025 | A ripe pomegranate turns slowly on a small display platform. | A ripe pomegranate turns slowly on a small display platform. | annotation only | False |
| R1-implicit-026 | A ripe pomegranate sways gently on its branch in a close-up shot. | A ripe pomegranate rocks gently on a plain ceramic dish in close-up. | wording | False |
| R1-implicit-027 | A male cardinal hops slowly along a bare branch. | A male cardinal hops slowly along a bare branch. | annotation only | False |
| R1-implicit-028 | A male cardinal turns its head gently while perched on a plain fence. | A male cardinal turns its head gently while perched on a plain fence. | annotation only | False |
| R1-implicit-029 | A male cardinal walks slowly across a bare stone ledge. | A male cardinal walks slowly across a bare stone ledge. | annotation only | False |
| R1-control-000 | A green balloon moves gently against a plain backdrop. | A green balloon drifts slowly above an empty courtyard. | wording | False |
| R1-control-001 | A green umbrella moves gently against a plain backdrop. | A green umbrella spins slowly in light rain against a plain wall. | wording | False |
| R1-control-002 | A green kite moves gently against a plain backdrop. | A green kite swoops above an empty sandy beach under a clear sky. | wording | False |
| R1-control-003 | A green scarf moves gently against a plain backdrop. | A green scarf flutters gently against a plain wall. | wording | False |
| R1-control-004 | A blue balloon moves gently against a plain backdrop. | A blue balloon drifts slowly above an empty courtyard. | wording | False |
| R1-control-005 | A blue umbrella moves gently against a plain backdrop. | A blue umbrella spins slowly in light rain against a plain wall. | wording | False |
| R1-control-006 | A blue kite moves gently against a plain backdrop. | A blue kite swoops above an empty sandy beach under a clear sky. | wording | False |
| R1-control-007 | A blue scarf moves gently against a plain backdrop. | A blue scarf flutters gently against a plain wall. | wording | False |
| R1-control-008 | A yellow balloon moves gently against a plain backdrop. | A yellow balloon drifts slowly above an empty courtyard. | wording | False |
| R1-control-009 | A yellow umbrella moves gently against a plain backdrop. | A yellow umbrella spins slowly in light rain against a plain wall. | wording | False |
| R1-control-010 | A yellow kite moves gently against a plain backdrop. | A yellow kite swoops above an empty sandy beach under a clear sky. | wording | False |
| R1-control-011 | A yellow scarf moves gently against a plain backdrop. | A yellow scarf flutters gently against a plain wall. | wording | False |
| R1-control-012 | An orange balloon moves gently against a plain backdrop. | A orange balloon drifts slowly above an empty courtyard. | wording | False |
| R1-control-013 | An orange umbrella moves gently against a plain backdrop. | A orange umbrella spins slowly in light rain against a plain wall. | wording | False |
| R1-control-014 | An orange kite moves gently against a plain backdrop. | A orange kite swoops above an empty sandy beach under a clear sky. | wording | False |
| R1-control-015 | An orange scarf moves gently against a plain backdrop. | A orange scarf flutters gently against a plain wall. | wording | False |
| R1-control-016 | A purple balloon moves gently against a plain backdrop. | A purple balloon drifts slowly above an empty courtyard. | wording | False |
| R1-control-017 | A purple umbrella moves gently against a plain backdrop. | A purple umbrella spins slowly in light rain against a plain wall. | wording | False |
| R1-control-018 | A purple kite moves gently against a plain backdrop. | A purple kite swoops above an empty sandy beach under a clear sky. | wording | False |
| R1-control-019 | A purple scarf moves gently against a plain backdrop. | A purple scarf flutters gently against a plain wall. | wording | False |
| R1-control-020 | A white balloon moves gently against a plain backdrop. | A white balloon drifts slowly above an empty courtyard. | wording | False |
| R1-control-021 | A white umbrella moves gently against a plain backdrop. | A white umbrella spins slowly in light rain against a plain wall. | wording | False |
| R1-control-022 | A white kite moves gently against a plain backdrop. | A white kite swoops above an empty sandy beach under a clear sky. | wording | False |
| R1-control-023 | A white scarf moves gently against a plain backdrop. | A white scarf flutters gently against a plain wall. | wording | False |
| R1-control-024 | A black balloon moves gently against a plain backdrop. | A black balloon drifts slowly above an empty courtyard. | wording | False |
| R1-control-025 | A black umbrella moves gently against a plain backdrop. | A black umbrella spins slowly in light rain against a plain wall. | wording | False |
| R1-control-026 | A black kite moves gently against a plain backdrop. | A black kite swoops above an empty sandy beach under a clear sky. | wording | False |
| R1-control-027 | A black scarf moves gently against a plain backdrop. | A black scarf flutters gently against a plain wall. | wording | False |
| R1-control-028 | A snowball rolls slowly along a plain stone ledge in daylight. | A snowball rolls slowly along a plain stone ledge in daylight. | annotation only | False |
| R1-control-029 | A snowball rolls slowly along a plain stone ledge under even lighting. | A snowball rolls slowly along a plain stone ledge under even lighting. | annotation only | False |
| R1-control-030 | A snowball rolls slowly along a plain stone ledge as the camera slowly pans. | A snowball rolls slowly along a plain stone ledge as the camera slowly pans. | annotation only | False |
| R1-control-031 | A charcoal briquette turns slowly on a plain display platform in daylight. | A charcoal briquette turns slowly on a plain display platform in daylight. | annotation only | False |
| R1-control-032 | A charcoal briquette turns slowly on a plain display platform under even lighting. | A charcoal briquette turns slowly on a plain display platform under even lighting. | annotation only | False |
| R1-control-033 | A charcoal briquette turns slowly on a plain display platform as the camera slowly pans. | A charcoal briquette turns slowly on a plain display platform as the camera slowly pans. | annotation only | False |
| R1-control-034 | A polar bear walks slowly across a bare rocky clearing in daylight. | A polar bear walks slowly across a bare rocky clearing in daylight. | annotation only | False |
| R1-control-035 | A polar bear walks slowly across a bare rocky clearing under even lighting. | A polar bear walks slowly across a bare rocky clearing under even lighting. | annotation only | False |
| R1-control-036 | A polar bear walks slowly across a bare rocky clearing as the camera slowly pans. | A polar bear walks slowly across a bare rocky clearing as the camera slowly pans. | annotation only | False |
| R1-control-037 | A raven hops slowly along a bare branch in daylight. | A raven hops slowly along a bare branch in daylight. | annotation only | False |
| R1-control-038 | A raven hops slowly along a bare branch under even lighting. | A raven hops slowly along a bare branch under even lighting. | annotation only | False |
| R1-control-039 | A raven hops slowly along a bare branch as the camera slowly pans. | A raven hops slowly along a bare branch as the camera slowly pans. | annotation only | False |
| R1-general-000 | — | A potter leans over a spinning wheel, pinching the wet clay between both thumbs as a narrow rim takes shape. | new | False |
| R1-general-001 | — | A sea otter floats on its back in gentle waves and cracks a shell against a small stone on its chest. | new | False |
| R1-general-002 | — | Mist drifts past a glacier at dawn as a slab of ice breaks away and slips into the still water below. | new | False |
| R1-general-003 | — | A violinist rehearses in an empty concert hall, drawing the bow in long strokes as the camera glides toward the stage. | new | False |
| R1-general-004 | — | An ibex picks its way down a steep rocky slope and pauses on a narrow ledge while loose gravel scatters below. | new | False |
| R1-general-005 | — | Ripples spread across the flooded salt flats as a breeze breaks the reflection of clouds on the horizon. | new | False |
| R1-general-006 | — | A baker dusts a stone counter with flour and folds a soft mound of dough while daylight streams through a high window. | new | False |
| R1-general-007 | — | A translucent jellyfish pulses through deep open water, trailing long filaments that undulate slowly in the current. | new | False |
| R1-general-008 | — | A waterfall plunges over a basalt cliff into a deep pool as the rising spray briefly veils the camera. | new | False |
| R1-general-009 | — | A dancer rehearses a series of turns in a quiet studio, slowing to a balanced pose as the camera arcs around her. | new | False |
| R1-general-010 | — | A sled team races across a frozen lake at first light, kicking up fine powder as it rounds a bend. | new | False |
| R1-general-011 | — | The camera skims over the crest of a sand dune while wind lifts fine grains into a drifting veil. | new | False |
| R1-general-012 | — | A glassblower steadily turns a hollow pipe and shapes a glowing bubble of molten glass inside a dim workshop. | new | False |
| R1-general-013 | — | A humpback whale surfaces in a calm bay, exhales a tall plume of mist and slowly dives beneath the waves. | new | False |
| R1-general-014 | — | A beam of daylight moves across a limestone cave as droplets fall from the ceiling into a shallow pool. | new | False |
| R1-general-015 | — | An acrobat swings from a trapeze high above an empty arena, tucking into a somersault before catching the bar again. | new | False |
| R1-general-016 | — | A penguin shuffles across a shelf of sea ice, slips onto its belly and glides toward the edge of the water. | new | False |
| R1-general-017 | — | Cloud shadows drift across a volcanic ridge as the camera rises to reveal a broad valley of weathered stone. | new | False |
| R1-general-018 | — | A calligrapher dips a brush in ink and paints a single sweeping stroke across a long sheet of handmade paper. | new | False |
| R1-general-019 | — | A harbor seal rests on a wet rock as the tide rises, lifting its head whenever a wave splashes over the edge. | new | False |
| R1-confusion-000 | A red balloon moves slowly against a plain backdrop. | A red balloon drifts slowly above an empty courtyard. | wording | True |
| R1-confusion-001 | A red umbrella moves slowly against a plain backdrop. | A red umbrella spins slowly in light rain against a plain wall. | wording | True |
| R1-confusion-002 | A red kite moves slowly against a plain backdrop. | A red kite swoops above an empty sandy beach under a clear sky. | wording | True |
| R1-confusion-003 | A red scarf moves slowly against a plain backdrop. | A red scarf flutters gently against a plain wall. | wording | True |
| R1-confusion-004 | A red vase moves slowly against a plain backdrop. | A red vase turns slowly on a plain display platform. | wording | True |
| R1-confusion-005 | A red door moves slowly against a plain backdrop. | A red door swings open slowly in a plain doorway. | wording | True |
| R1-confusion-006 | A red lantern moves slowly against a plain backdrop. | A red lantern sways gently from a bare beam. | wording | True |
| R1-confusion-007 | A red suitcase moves slowly against a plain backdrop. | A red suitcase rolls slowly across an empty paved courtyard. | wording | True |
| R1-confusion-008 | A red bicycle moves slowly against a plain backdrop. | A red bicycle rolls slowly along an empty paved path. | wording | True |
| R1-confusion-009 | A red bench moves slowly against a plain backdrop. | A red bench sits alone in an empty courtyard as the camera pans slowly. | wording | True |
| R1-confusion-010 | A red mailbox moves slowly against a plain backdrop. | A red mailbox stands alone beside an empty road as its lid swings gently. | wording | True |
| R1-confusion-011 | A red teapot moves slowly against a plain backdrop. | A red teapot tilts gently above a bare tabletop. | wording | True |
| R1-confusion-012 | A red cup moves slowly against a plain backdrop. | A red cup turns slowly on a plain tabletop. | wording | True |
| R1-confusion-013 | A red bowl moves slowly against a plain backdrop. | A red bowl turns slowly on a plain tabletop. | wording | True |
| R1-confusion-014 | A red plate moves slowly against a plain backdrop. | A red plate spins slowly on a plain tabletop. | wording | True |
| R1-confusion-015 | A green balloon moves slowly against a plain backdrop. | A green balloon drifts slowly above an empty courtyard. | wording | False |
| R1-confusion-016 | A green umbrella moves slowly against a plain backdrop. | A green umbrella spins slowly in light rain against a plain wall. | wording | False |
| R1-confusion-017 | A green kite moves slowly against a plain backdrop. | A green kite swoops above an empty sandy beach under a clear sky. | wording | False |
| R1-confusion-018 | A green scarf moves slowly against a plain backdrop. | A green scarf flutters gently against a plain wall. | wording | False |
| R1-confusion-019 | A green vase moves slowly against a plain backdrop. | A green vase turns slowly on a plain display platform. | wording | False |
| R1-confusion-020 | A green door moves slowly against a plain backdrop. | A green door swings open slowly in a plain doorway. | wording | False |
| R1-confusion-021 | A green lantern moves slowly against a plain backdrop. | A green lantern sways gently from a bare beam. | wording | False |
| R1-confusion-022 | A green suitcase moves slowly against a plain backdrop. | A green suitcase rolls slowly across an empty paved courtyard. | wording | False |
| R1-confusion-023 | A green bicycle moves slowly against a plain backdrop. | A green bicycle rolls slowly along an empty paved path. | wording | False |
| R1-confusion-024 | A green bench moves slowly against a plain backdrop. | A green bench sits alone in an empty courtyard as the camera pans slowly. | wording | False |
| R1-confusion-025 | A green mailbox moves slowly against a plain backdrop. | A green mailbox stands alone beside an empty road as its lid swings gently. | wording | False |
| R1-confusion-026 | A green teapot moves slowly against a plain backdrop. | A green teapot tilts gently above a bare tabletop. | wording | False |
| R1-confusion-027 | A green cup moves slowly against a plain backdrop. | A green cup turns slowly on a plain tabletop. | wording | False |
| R1-confusion-028 | A green bowl moves slowly against a plain backdrop. | A green bowl turns slowly on a plain tabletop. | wording | False |
| R1-confusion-029 | A green plate moves slowly against a plain backdrop. | A green plate spins slowly on a plain tabletop. | wording | False |
| R1-confusion-030 | A blue balloon moves slowly against a plain backdrop. | A blue balloon drifts slowly above an empty courtyard. | wording | False |
| R1-confusion-031 | A blue umbrella moves slowly against a plain backdrop. | A blue umbrella spins slowly in light rain against a plain wall. | wording | False |
| R1-confusion-032 | A blue kite moves slowly against a plain backdrop. | A blue kite swoops above an empty sandy beach under a clear sky. | wording | False |
| R1-confusion-033 | A blue scarf moves slowly against a plain backdrop. | A blue scarf flutters gently against a plain wall. | wording | False |
| R1-confusion-034 | A blue vase moves slowly against a plain backdrop. | A blue vase turns slowly on a plain display platform. | wording | False |
| R1-confusion-035 | A blue door moves slowly against a plain backdrop. | A blue door swings open slowly in a plain doorway. | wording | False |
| R1-confusion-036 | A blue lantern moves slowly against a plain backdrop. | A blue lantern sways gently from a bare beam. | wording | False |
| R1-confusion-037 | A blue suitcase moves slowly against a plain backdrop. | A blue suitcase rolls slowly across an empty paved courtyard. | wording | False |
| R1-confusion-038 | A blue bicycle moves slowly against a plain backdrop. | A blue bicycle rolls slowly along an empty paved path. | wording | False |
| R1-confusion-039 | A blue bench moves slowly against a plain backdrop. | A blue bench sits alone in an empty courtyard as the camera pans slowly. | wording | False |
| R1-confusion-040 | A blue mailbox moves slowly against a plain backdrop. | A blue mailbox stands alone beside an empty road as its lid swings gently. | wording | False |
| R1-confusion-041 | A blue teapot moves slowly against a plain backdrop. | A blue teapot tilts gently above a bare tabletop. | wording | False |
| R1-confusion-042 | A blue cup moves slowly against a plain backdrop. | A blue cup turns slowly on a plain tabletop. | wording | False |
| R1-confusion-043 | A blue bowl moves slowly against a plain backdrop. | A blue bowl turns slowly on a plain tabletop. | wording | False |
| R1-confusion-044 | A blue plate moves slowly against a plain backdrop. | A blue plate spins slowly on a plain tabletop. | wording | False |
| R1-confusion-045 | A yellow balloon moves slowly against a plain backdrop. | A yellow balloon drifts slowly above an empty courtyard. | wording | False |
| R1-confusion-046 | A yellow umbrella moves slowly against a plain backdrop. | A yellow umbrella spins slowly in light rain against a plain wall. | wording | False |
| R1-confusion-047 | A yellow kite moves slowly against a plain backdrop. | A yellow kite swoops above an empty sandy beach under a clear sky. | wording | False |
| R1-confusion-048 | A yellow scarf moves slowly against a plain backdrop. | A yellow scarf flutters gently against a plain wall. | wording | False |
| R1-confusion-049 | A yellow vase moves slowly against a plain backdrop. | A yellow vase turns slowly on a plain display platform. | wording | False |
| R1-confusion-050 | A yellow door moves slowly against a plain backdrop. | A yellow door swings open slowly in a plain doorway. | wording | False |
| R1-confusion-051 | A yellow lantern moves slowly against a plain backdrop. | A yellow lantern sways gently from a bare beam. | wording | False |
| R1-confusion-052 | A yellow suitcase moves slowly against a plain backdrop. | A yellow suitcase rolls slowly across an empty paved courtyard. | wording | False |
| R1-confusion-053 | A yellow bicycle moves slowly against a plain backdrop. | A yellow bicycle rolls slowly along an empty paved path. | wording | False |
| R1-confusion-054 | A yellow bench moves slowly against a plain backdrop. | A yellow bench sits alone in an empty courtyard as the camera pans slowly. | wording | False |
| R1-confusion-055 | A yellow mailbox moves slowly against a plain backdrop. | A yellow mailbox stands alone beside an empty road as its lid swings gently. | wording | False |
| R1-confusion-056 | A yellow teapot moves slowly against a plain backdrop. | A yellow teapot tilts gently above a bare tabletop. | wording | False |
| R1-confusion-057 | A yellow cup moves slowly against a plain backdrop. | A yellow cup turns slowly on a plain tabletop. | wording | False |
| R1-confusion-058 | A yellow bowl moves slowly against a plain backdrop. | A yellow bowl turns slowly on a plain tabletop. | wording | False |
| R1-confusion-059 | A yellow plate moves slowly against a plain backdrop. | A yellow plate spins slowly on a plain tabletop. | wording | False |
| R1-confusion-060 | An orange balloon moves slowly against a plain backdrop. | A orange balloon drifts slowly above an empty courtyard. | wording | False |
| R1-confusion-061 | An orange umbrella moves slowly against a plain backdrop. | A orange umbrella spins slowly in light rain against a plain wall. | wording | False |
| R1-confusion-062 | An orange kite moves slowly against a plain backdrop. | A orange kite swoops above an empty sandy beach under a clear sky. | wording | False |
| R1-confusion-063 | An orange scarf moves slowly against a plain backdrop. | A orange scarf flutters gently against a plain wall. | wording | False |
| R1-confusion-064 | An orange vase moves slowly against a plain backdrop. | A orange vase turns slowly on a plain display platform. | wording | False |
| R1-confusion-065 | An orange door moves slowly against a plain backdrop. | A orange door swings open slowly in a plain doorway. | wording | False |
| R1-confusion-066 | An orange lantern moves slowly against a plain backdrop. | A orange lantern sways gently from a bare beam. | wording | False |
| R1-confusion-067 | An orange suitcase moves slowly against a plain backdrop. | A orange suitcase rolls slowly across an empty paved courtyard. | wording | False |
| R1-confusion-068 | An orange bicycle moves slowly against a plain backdrop. | A orange bicycle rolls slowly along an empty paved path. | wording | False |
| R1-confusion-069 | An orange bench moves slowly against a plain backdrop. | A orange bench sits alone in an empty courtyard as the camera pans slowly. | wording | False |
| R1-confusion-070 | An orange mailbox moves slowly against a plain backdrop. | A orange mailbox stands alone beside an empty road as its lid swings gently. | wording | False |
| R1-confusion-071 | An orange teapot moves slowly against a plain backdrop. | A orange teapot tilts gently above a bare tabletop. | wording | False |
| R1-confusion-072 | An orange cup moves slowly against a plain backdrop. | A orange cup turns slowly on a plain tabletop. | wording | False |
| R1-confusion-073 | An orange bowl moves slowly against a plain backdrop. | A orange bowl turns slowly on a plain tabletop. | wording | False |
| R1-confusion-074 | An orange plate moves slowly against a plain backdrop. | A orange plate spins slowly on a plain tabletop. | wording | False |
| R1-confusion-075 | A purple balloon moves slowly against a plain backdrop. | A purple balloon drifts slowly above an empty courtyard. | wording | False |
| R1-confusion-076 | A purple umbrella moves slowly against a plain backdrop. | A purple umbrella spins slowly in light rain against a plain wall. | wording | False |
| R1-confusion-077 | A purple kite moves slowly against a plain backdrop. | A purple kite swoops above an empty sandy beach under a clear sky. | wording | False |
| R1-confusion-078 | A purple scarf moves slowly against a plain backdrop. | A purple scarf flutters gently against a plain wall. | wording | False |
| R1-confusion-079 | A purple vase moves slowly against a plain backdrop. | A purple vase turns slowly on a plain display platform. | wording | False |
| R1-confusion-080 | A purple door moves slowly against a plain backdrop. | A purple door swings open slowly in a plain doorway. | wording | False |
| R1-confusion-081 | A purple lantern moves slowly against a plain backdrop. | A purple lantern sways gently from a bare beam. | wording | False |
| R1-confusion-082 | A purple suitcase moves slowly against a plain backdrop. | A purple suitcase rolls slowly across an empty paved courtyard. | wording | False |
| R1-confusion-083 | A purple bicycle moves slowly against a plain backdrop. | A purple bicycle rolls slowly along an empty paved path. | wording | False |
| R1-confusion-084 | A purple bench moves slowly against a plain backdrop. | A purple bench sits alone in an empty courtyard as the camera pans slowly. | wording | False |
| R1-confusion-085 | A purple mailbox moves slowly against a plain backdrop. | A purple mailbox stands alone beside an empty road as its lid swings gently. | wording | False |
| R1-confusion-086 | A purple teapot moves slowly against a plain backdrop. | A purple teapot tilts gently above a bare tabletop. | wording | False |
| R1-confusion-087 | A purple cup moves slowly against a plain backdrop. | A purple cup turns slowly on a plain tabletop. | wording | False |
| R1-confusion-088 | A purple bowl moves slowly against a plain backdrop. | A purple bowl turns slowly on a plain tabletop. | wording | False |
| R1-confusion-089 | A purple plate moves slowly against a plain backdrop. | A purple plate spins slowly on a plain tabletop. | wording | False |
| R1-confusion-090 | A white balloon moves slowly against a plain backdrop. | A white balloon drifts slowly above an empty courtyard. | wording | False |
| R1-confusion-091 | A white umbrella moves slowly against a plain backdrop. | A white umbrella spins slowly in light rain against a plain wall. | wording | False |
| R1-confusion-092 | A white kite moves slowly against a plain backdrop. | A white kite swoops above an empty sandy beach under a clear sky. | wording | False |
| R1-confusion-093 | A white scarf moves slowly against a plain backdrop. | A white scarf flutters gently against a plain wall. | wording | False |
| R1-confusion-094 | A white vase moves slowly against a plain backdrop. | A white vase turns slowly on a plain display platform. | wording | False |
| R1-confusion-095 | A white door moves slowly against a plain backdrop. | A white door swings open slowly in a plain doorway. | wording | False |
| R1-confusion-096 | A white lantern moves slowly against a plain backdrop. | A white lantern sways gently from a bare beam. | wording | False |
| R1-confusion-097 | A white suitcase moves slowly against a plain backdrop. | A white suitcase rolls slowly across an empty paved courtyard. | wording | False |
| R1-confusion-098 | A white bicycle moves slowly against a plain backdrop. | A white bicycle rolls slowly along an empty paved path. | wording | False |
| R1-confusion-099 | A white bench moves slowly against a plain backdrop. | A white bench sits alone in an empty courtyard as the camera pans slowly. | wording | False |
| R1-confusion-100 | A white mailbox moves slowly against a plain backdrop. | A white mailbox stands alone beside an empty road as its lid swings gently. | wording | False |
| R1-confusion-101 | A white teapot moves slowly against a plain backdrop. | A white teapot tilts gently above a bare tabletop. | wording | False |
| R1-confusion-102 | A white cup moves slowly against a plain backdrop. | A white cup turns slowly on a plain tabletop. | wording | False |
| R1-confusion-103 | A white bowl moves slowly against a plain backdrop. | A white bowl turns slowly on a plain tabletop. | wording | False |
| R1-confusion-104 | A white plate moves slowly against a plain backdrop. | A white plate spins slowly on a plain tabletop. | wording | False |
| R1-confusion-105 | A black balloon moves slowly against a plain backdrop. | A black balloon drifts slowly above an empty courtyard. | wording | False |
| R1-confusion-106 | A black umbrella moves slowly against a plain backdrop. | A black umbrella spins slowly in light rain against a plain wall. | wording | False |
| R1-confusion-107 | A black kite moves slowly against a plain backdrop. | A black kite swoops above an empty sandy beach under a clear sky. | wording | False |
| R1-confusion-108 | A black scarf moves slowly against a plain backdrop. | A black scarf flutters gently against a plain wall. | wording | False |
| R1-confusion-109 | A black vase moves slowly against a plain backdrop. | A black vase turns slowly on a plain display platform. | wording | False |
| R1-confusion-110 | A black door moves slowly against a plain backdrop. | A black door swings open slowly in a plain doorway. | wording | False |
| R1-confusion-111 | A black lantern moves slowly against a plain backdrop. | A black lantern sways gently from a bare beam. | wording | False |
| R1-confusion-112 | A black suitcase moves slowly against a plain backdrop. | A black suitcase rolls slowly across an empty paved courtyard. | wording | False |
| R1-confusion-113 | A black bicycle moves slowly against a plain backdrop. | A black bicycle rolls slowly along an empty paved path. | wording | False |
| R1-confusion-114 | A black bench moves slowly against a plain backdrop. | A black bench sits alone in an empty courtyard as the camera pans slowly. | wording | False |
| R1-confusion-115 | A black mailbox moves slowly against a plain backdrop. | A black mailbox stands alone beside an empty road as its lid swings gently. | wording | False |
| R1-confusion-116 | A black teapot moves slowly against a plain backdrop. | A black teapot tilts gently above a bare tabletop. | wording | False |
| R1-confusion-117 | A black cup moves slowly against a plain backdrop. | A black cup turns slowly on a plain tabletop. | wording | False |
| R1-confusion-118 | A black bowl moves slowly against a plain backdrop. | A black bowl turns slowly on a plain tabletop. | wording | False |
| R1-confusion-119 | A black plate moves slowly against a plain backdrop. | A black plate spins slowly on a plain tabletop. | wording | False |
| R1-keep-natural-0000 | — | A white toilet sitting next ot a bathroom sink under a mirror. | new | False |
| R1-keep-natural-0001 | — | A woman standing in front of a clock with the face cover open. | new | False |
| R1-keep-natural-0002 | — | Group of people walking on a square in front of a building. | new | False |
| R1-keep-natural-0003 | — | A boy and girl sitting on the sidewalk texting with cell phones. | new | False |
| R1-keep-natural-0004 | — | A young surfer stands on the beach with other young surfers in the background. | new | False |
| R1-keep-natural-0005 | — | A man in a hip pose in front of a large clock tower. | new | False |
| R1-keep-natural-0006 | — | A show horse, with rider, riding alongside a bunch of spectators. | new | False |
| R1-keep-natural-0007 | — | Five pelicans sit in the water at the base of the fall. | new | False |
| R1-keep-natural-0008 | — | A woman sitting on a train next to a window at night. | new | False |
| R1-keep-natural-0009 | — | A man is surfing on a wave while it is cloudy. | new | False |
| R1-keep-natural-0010 | — | A group of young baseball players scattered around a baseball field. | new | False |
| R1-keep-natural-0011 | — | A basebal player pitches while others bat, catch, and call balls and strikes. | new | False |
| R1-keep-natural-0012 | — | Two girls take a break from shopping to text on their cell phones. | new | False |
| R1-keep-natural-0013 | — | A woman bending over in a kitchen near pots and pans. | new | False |
| R1-keep-natural-0014 | — | A brown dog standing next to a book on dog training. | new | False |
| R1-keep-natural-0015 | — | A group of men riding on the backs of brown horses. | new | False |
| R1-keep-natural-0016 | — | A close up view of someone's hand holding a mobile phone. | new | False |
| R1-keep-natural-0017 | — | There is nothing being shown on the monitor in the room. | new | False |
| R1-keep-natural-0018 | — | A toilet paper roll hangs on the wall of a restroom. | new | False |
| R1-keep-natural-0019 | — | A couple of giraffe standing next to each other on a field. | new | False |
| R1-keep-natural-0020 | — | A close up of a person standing next to a horse. | new | False |
| R1-keep-natural-0021 | — | A lade standing in the grass with a herd of black cows. | new | False |
| R1-keep-natural-0022 | — | A train on a railroad track with another rack running along side. | new | False |
| R1-keep-natural-0023 | — | The man is playing a game of Frisbee on the field. | new | False |
| R1-keep-natural-0024 | — | A woman sitting with her infant who is on his stomach in front of a laptop. | new | False |
| R1-keep-natural-0025 | — | A young person standing in a living room holding a Wii controller. | new | False |
| R1-keep-natural-0026 | — | A reflection of a gallery window with an older man walking past a parking meter on the side of the road. | new | False |
| R1-keep-natural-0027 | — | A couple of men hunched over together on a baseball field. | new | False |
| R1-keep-natural-0028 | — | A phone case, with a phone hanging on a belt loop. | new | False |
| R1-keep-natural-0029 | — | Two giraffes stand together and stretch their necks in opposite directions. | new | False |
| R1-keep-natural-0030 | — | Five men in suits, four with sunglasses one without opening beer. | new | False |
| R1-keep-natural-0031 | — | A coin operated parking meter beside a trash can in a city. | new | False |
| R1-keep-natural-0032 | — | A man poses with a small child and a surfboard on a beach. | new | False |
| R1-keep-natural-0033 | — | A pair of wood fired pizzas getting ready to be served. | new | False |
| R1-keep-natural-0034 | — | A person standing next to a pole working on a traffic signal. | new | False |
| R1-keep-natural-0035 | — | A girl riding a pony with green and black zebra socks. | new | False |
| R1-keep-natural-0036 | — | A black-and-white shot of a woman brushing her hair in front of a mirror. | new | False |
| R1-keep-natural-0037 | — | A girl biting into a straw while standing in a den. | new | False |
| R1-keep-natural-0038 | — | A batter has just swung at the ball at this baseball game. | new | False |
| R1-keep-natural-0039 | — | A guy and a girl standing in front of a TV. | new | False |
| R1-keep-natural-0040 | — | A large brick clock tower standing in the middle of lots of flowers. | new | False |
| R1-keep-natural-0041 | — | A tennis player jumping in the air after returning a serve. | new | False |
| R1-keep-natural-0042 | — | A young man holding a tennis rack with both hands over shoulder by a fence. | new | False |
| R1-keep-natural-0043 | — | A girl biting into a graham cracker treat and looking up at the camera. | new | False |
| R1-keep-natural-0044 | — | All three colors of the stop light are visible in this time-lapse photo. | new | False |
| R1-keep-natural-0045 | — | A full size bed with a dark brown wooden head board. | new | False |
| R1-keep-natural-0046 | — | An elephant walking in a stream of water near the forest. | new | False |
| R1-keep-natural-0047 | — | A couple people carrying surfboards and a man walking across a street. | new | False |
| R1-keep-natural-0048 | — | A small baby is holding a cell phone in his hand. | new | False |
| R1-keep-natural-0049 | — | A picture of three race horses nose to nose to nose. | new | False |
| R1-keep-natural-0050 | — | A chef taking food out of an oven with a cloth. | new | False |
| R1-keep-natural-0051 | — | A women on a tennis court about to swing at a ball. | new | False |
| R1-keep-natural-0052 | — | A cow standing on a dirt mound in dirt covered area with trees an another cow in the background. | new | False |
| R1-keep-natural-0053 | — | The public restroom is clean and ready for customers to use. | new | False |
| R1-keep-natural-0054 | — | A man wearing sun glasses standing next to a shiny wall. | new | False |
| R1-keep-natural-0055 | — | Two people are standing next to each other and one in a black suit is talking at a podium. | new | False |
| R1-keep-natural-0056 | — | The brown cat sits perched on atop of the bed peering forward. | new | False |
| R1-keep-natural-0057 | — | Accent lighting casts a shadow on the wall while illuminating decorative pieces. | new | False |
| R1-keep-natural-0058 | — | A socializing family is playing a game in a living room. | new | False |
| R1-keep-natural-0059 | — | The bell tower has a clock displayed on the front of it. | new | False |
| R1-keep-natural-0060 | — | There is an elephant painting on an easel with its trunk. | new | False |
| R1-keep-natural-0061 | — | Two parking meters with numbers on them are standing near a sidewalk. | new | False |
| R1-keep-natural-0062 | — | A man either putting a pizza in the oven or taking it out. | new | False |
| R1-keep-natural-0063 | — | A young man grimaces while holding a Frisbee during a game. | new | False |
| R1-keep-natural-0064 | — | A bathroom with marble counters and a painting on the wall. | new | False |
| R1-keep-natural-0065 | — | Female with phone to ear leading a brown horse across a mall side walk. | new | False |
| R1-keep-natural-0066 | — | A cat on a counter and a dog on the ground in a kitchen. | new | False |
| R1-keep-natural-0067 | — | A woman is holding a racquet in her hand on a tennis court. | new | False |
| R1-keep-natural-0068 | — | A young lady standing by a box of pizza holding a can of soda. | new | False |
| R1-keep-natural-0069 | — | An ostrich and a giraffe in a grass and tree enclosure. | new | False |
| R1-keep-natural-0070 | — | A small toy dog sitting in front of a toy laptop. | new | False |
| R1-keep-natural-0071 | — | A barbeque grill with hot dogs and hot dog buns on it. | new | False |
| R1-keep-natural-0072 | — | A man is eagerly awaiting a return from an opposing tennis player. | new | False |
| R1-keep-natural-0073 | — | The little boy is throwing a baseball outside on the field. | new | False |
| R1-keep-natural-0074 | — | A brown and grey brick wall with a poster and clock on it. | new | False |
| R1-keep-natural-0075 | — | Some people are relaxing on a sunny day next to the beach. | new | False |
| R1-keep-natural-0076 | — | A dog sitting on a bed has its teeth brushed by a person. | new | False |
| R1-keep-natural-0077 | — | Two zebras standing in front of a small hut and wood fence. | new | False |
| R1-keep-natural-0078 | — | Two men crouched at the back end of a cow with its back legs tied. | new | False |
| R1-keep-natural-0079 | — | A young blonde haired boy plays the piano next to a stuffed animal. | new | False |
| R1-keep-natural-0080 | — | An empty room with green walls and a television playing a basketball game. | new | False |
| R1-keep-natural-0081 | — | A coffee maker being held in front of a metallic refrigerator. | new | False |
| R1-keep-natural-0082 | — | A traffic signal is lit on the side of a city street. | new | False |
| R1-keep-natural-0083 | — | A couple in snowboarding gear hold their snowboards and face each other in front of a fence with a snowy scene hung behind them. | new | False |
| R1-keep-natural-0084 | — | A large tree trunk lies across a road in a rural area. | new | False |
| R1-keep-natural-0085 | — | A girl jumping on a bed with a woman looking down at a phone. | new | False |
| R1-keep-natural-0086 | — | The window looks like this could be a mobile home bathroom. | new | False |
| R1-keep-natural-0087 | — | A stuffed animal next to the belly of a pregnant lady. | new | False |
| R1-keep-natural-0088 | — | The cat is lying on the window sill of the open window. | new | False |
| R1-keep-natural-0089 | — | The man standing beside a horse is next to an old train. | new | False |
| R1-keep-natural-0090 | — | White animals in a meadow with a mountain in the background. | new | False |
| R1-keep-natural-0091 | — | A passenger train going around a curve with a boy watching the locomotive. | new | False |
| R1-keep-natural-0092 | — | A kitchen with a refrigerator opened with trash hanging from it. | new | False |
| R1-keep-natural-0093 | — | A rock jetty in the ocean with a lighthouse in the background. | new | False |
| R1-keep-natural-0094 | — | A shot of a baseball player just after making contact with the pitched ball. | new | False |
| R1-keep-natural-0095 | — | Several people are drinking beverages in an artsy outdoor sitting area. | new | False |
| R1-keep-natural-0096 | — | A male tennis player on the court with a racket and ball. | new | False |
| R1-keep-natural-0097 | — | A child with a Wii controller in his hand and a couple of adults in the background. | new | False |
| R1-keep-natural-0098 | — | Two people are in a kitchen with a doughnut box full of doughnuts. | new | False |
| R1-keep-natural-0099 | — | A Wii remote still in the package sitting on the carpet. | new | False |
| R1-keep-natural-0100 | — | Man and young child brushing teeth while standing and sitting at bathtub. | new | False |
| R1-keep-natural-0101 | — | Three people on skis and snowboards pose near a snowy mountain. | new | False |
| R1-keep-natural-0102 | — | Largely white horse with an award decoration inside a stock building. | new | False |
| R1-keep-natural-0103 | — | Posters for various films are displayed on the side of a building. | new | False |
| R1-keep-natural-0104 | — | A tennis player jumps and stretches to return a tennis ball. | new | False |
| R1-keep-natural-0105 | — | A man is holding a drink and some donuts in a box. | new | False |
| R1-keep-natural-0106 | — | Adult men in large conference room using video game remote controls. | new | False |
| R1-keep-natural-0107 | — | A boy runs through a field with a frisbee in hand. | new | False |
| R1-keep-natural-0108 | — | A man on a surf board prepares to ride a wave. | new | False |
| R1-keep-natural-0109 | — | A piece of industrial equipment sitting in the road of storage facility. | new | False |
| R1-keep-natural-0110 | — | The person is being pulled by a rope while riding a board on the water. | new | False |
| R1-keep-natural-0111 | — | Zebras graze among a herd of antelope in a green field. | new | False |
| R1-keep-natural-0112 | — | A giraffe looking to its left while in a zoo exhibit. | new | False |
| R1-keep-natural-0113 | — | A room with the windows open and a bed with white sheets. | new | False |
| R1-keep-natural-0114 | — | A man and his dog at a park resting after a long hike. | new | False |
| R1-keep-natural-0115 | — | Batter up and ready to hit one out of the park. | new | False |
| R1-keep-natural-0116 | — | A large round window in the side of a building, with light shining in. | new | False |
| R1-keep-natural-0117 | — | A man holding a surfboard as he walks through a building. | new | False |
| R1-keep-natural-0118 | — | A clock tower with a leafy green tree in front of it. | new | False |
| R1-keep-natural-0119 | — | A cow stands inside a milking enclosure as men look on. | new | False |
| R1-keep-natural-0120 | — | A laptop is docked on a stand while another keyboard is positioned for use. | new | False |
| R1-keep-natural-0121 | — | A tall building with clocks on different areas of the building. | new | False |
| R1-keep-natural-0122 | — | A stack of trunks sit on a sidewalk in front of a building. | new | False |
| R1-keep-natural-0123 | — | An old Gothic style church with a clock in the tower. | new | False |
| R1-keep-natural-0124 | — | A mom sitting with her child and dog while the child reads a book. | new | False |
| R1-keep-natural-0125 | — | A man in a baseball uniform is in the process of pitching a ball. | new | False |
| R1-keep-natural-0126 | — | A statue stands in a courtyard near a colorful flower bed. | new | False |
| R1-keep-natural-0127 | — | Two women standing in the middle of a living room holding white game controllers. | new | False |
| R1-keep-natural-0128 | — | A large number of train tracks leading toward a city with a single train leaving. | new | False |
| R1-keep-natural-0129 | — | This is a picture of a site seeing train with tourists on it. | new | False |
| R1-keep-natural-0130 | — | A person with striped tights has a laptop on their legs. | new | False |
| R1-keep-natural-0131 | — | The rocket launcher zooms up towards the outer atmosphere before releasing the rocket. | new | False |
| R1-keep-natural-0132 | — | A zebra and several other wild animals move around an enclosure. | new | False |
| R1-keep-natural-0133 | — | A group of people riding elephants by a body of water. | new | False |
| R1-keep-natural-0134 | — | A very large clock tower with a massive clock on it's face. | new | False |
| R1-keep-natural-0135 | — | A cat and dog stare each other down, outside on cement. | new | False |
| R1-keep-natural-0136 | — | A group of elephants and people outside in a large river. | new | False |
| R1-keep-natural-0137 | — | A person eating croissants at a cafe as a dog passes by. | new | False |
| R1-keep-natural-0138 | — | Cows walk down the middle of the street in a town. | new | False |
| R1-keep-natural-0139 | — | A person rides a motorbike down road lined with bales of hay. | new | False |
| R1-keep-natural-0140 | — | A man on a snowboard doing a trick on a rail. | new | False |
| R1-keep-natural-0141 | — | A surfer in a black wet suit surfing on some choppy waves. | new | False |
| R1-keep-natural-0142 | — | A man is standing on a pier before a calm lake. | new | False |
| R1-keep-natural-0143 | — | A tennis player is stretching on the ground with a tennis racquet in his hand. | new | False |
| R1-keep-natural-0144 | — | Two elephants at the middle of an enclosure at the zoo. | new | False |
| R1-keep-natural-0145 | — | The toaster oven is turned on, on the counter in the kitchen. | new | False |
| R1-keep-natural-0146 | — | Two giraffes on a rocky slope reaching up to a tree. | new | False |
| R1-keep-natural-0147 | — | A mother and baby horse walk on grass in an fenced in area. | new | False |
| R1-keep-natural-0148 | — | A bull sits on a rocky beach on a cloudy day. | new | False |
| R1-keep-natural-0149 | — | A meal of meat, rice, and veggies is packed in a container for a child. | new | False |
| R1-keep-natural-0150 | — | Men stand guard as horses are pulling a carriage down the street. | new | False |
| R1-keep-natural-0151 | — | A man and a woman with a head piece on standing on something made of rocks. | new | False |
| R1-keep-natural-0152 | — | A watch replica clock hanging in a window of a building. | new | False |
| R1-keep-natural-0153 | — | A young man is about to hit a ball with a covered racket. | new | False |
| R1-keep-natural-0154 | — | A person is holding a pair of scissors under a green light. | new | False |
| R1-keep-natural-0155 | — | The baseball player has the ball and is ready to throw. | new | False |
| R1-keep-natural-0156 | — | Man sleeping in a bed with an orange tabby cat laying down on him. | new | False |
| R1-keep-natural-0157 | — | Grit Salt Box and a Litter Box on the side of a street. | new | False |
| R1-keep-natural-0158 | — | There is a large clock displayed on the front of the bell tower. | new | False |
| R1-keep-natural-0159 | — | A couple of women standing in front of a bathroom mirror taking selfies. | new | False |
| R1-keep-natural-0160 | — | A bison is facing left while standing on a side walk. | new | False |
| R1-keep-natural-0161 | — | Two young men are sitting down and looking at a cell phone. | new | False |
| R1-keep-natural-0162 | — | A man catches a frisbee on a sunny day in the park. | new | False |
| R1-keep-natural-0163 | — | A horse is standing inside a pen next to a smaller horse. | new | False |
| R1-keep-natural-0164 | — | A very cute black and white dog standing by a window. | new | False |
| R1-keep-natural-0165 | — | A boy standing in the grass is ready to hit a ball. | new | False |
| R1-keep-natural-0166 | — | A herd of cattle are grazing behind a fence as two look at a photographer. | new | False |
| R1-keep-natural-0167 | — | A white toilet sitting inside of a restroom next to metal steps. | new | False |
| R1-keep-natural-0168 | — | The two dogs and two cats they owned posed for pictures. | new | False |
| R1-keep-natural-0169 | — | A small kitchen with green place ware and a floor mat. | new | False |
| R1-keep-natural-0170 | — | A young man being held ready for his turn to go down a water slide. | new | False |
| R1-keep-natural-0171 | — | A hot dog with an assortment of toppings sits beside a bottle of beer. | new | False |
| R1-keep-natural-0172 | — | It is a long walk to the parking lot when carrying a surfboard. | new | False |
| R1-keep-natural-0173 | — | A man lays on the ground underneath a tree next to an elephant. | new | False |
| R1-keep-natural-0174 | — | A man holding a stick near an elephant in a dirty river. | new | False |
| R1-keep-natural-0175 | — | A close up of the face of a zebra on the grassy plains. | new | False |
| R1-keep-natural-0176 | — | Two giraffe standing next to each other on a lush green field. | new | False |
| R1-keep-natural-0177 | — | Two women who are standing in a living room holding remotes. | new | False |
| R1-keep-natural-0178 | — | A young person holding up a cell phone with a sword on it. | new | False |
| R1-keep-natural-0179 | — | A man and a young boy riding on a donkey while people move behind them. | new | False |
| R1-keep-natural-0180 | — | Three people throwing balls up in the air while they jump. | new | False |
| R1-keep-natural-0181 | — | A tennis player concentrates as she prepares to hit the ball. | new | False |
| R1-keep-natural-0182 | — | The sink of a hotel bathroom with toiletries on one side and a coffee maker on the other side. | new | False |
| R1-keep-natural-0183 | — | A herd of zebra walk single file in a green wood. | new | False |
| R1-keep-natural-0184 | — | A cat has its paw over a persons arm holding a mouse. | new | False |
| R1-keep-natural-0185 | — | The train is travelling down the tracks and is close to the buildings. | new | False |
| R1-keep-natural-0186 | — | Side by side image of same photo of tennis player aiming for ball. | new | False |
| R1-keep-natural-0187 | — | A large clock mounted in the center of a train station with no numbers. | new | False |
| R1-keep-natural-0188 | — | A close-up of a giraffe looking at the camera with a twig in its mouth. | new | False |
| R1-keep-natural-0189 | — | Two seagulls with a fish on a beach with waves coming in. | new | False |
| R1-keep-natural-0190 | — | Three men in ski gear climbing a slope next to trees. | new | False |
| R1-keep-natural-0191 | — | A sun room with a view of an wide open outside area. | new | False |
| R1-keep-natural-0192 | — | Two people ride a ski lift on a snowy clear day. | new | False |
| R1-keep-natural-0193 | — | A person in a wet suit rides a surf board on a wave. | new | False |
| R1-keep-natural-0194 | — | A man playing tennis and getting ready to hit a tennis ball with a racquet. | new | False |
| R1-keep-natural-0195 | — | A boy skates on a skate board at a public park. | new | False |
| R1-keep-natural-0196 | — | A person parasailing across the water with a town in the background. | new | False |
| R1-keep-natural-0197 | — | The head of a giraffe poking out from behind a tree. | new | False |
| R1-keep-natural-0198 | — | The woman is smoking a cigarette and talking on the cell phone. | new | False |
| R1-keep-natural-0199 | — | A young woman riding on the back of a white and brown horse. | new | False |
| R1-keep-natural-0200 | — | The white and beige kitchen opens into a beige living room. | new | False |
| R1-keep-natural-0201 | — | A stuffed toy animal poses as a scarecrow while resting on a wired fence. | new | False |
| R1-keep-natural-0202 | — | A woman pets a Shetland pony while a few other long-haired ponies stand around. | new | False |
| R1-keep-natural-0203 | — | A young child is holding a spoon with food on it. | new | False |
| R1-keep-natural-0204 | — | Baseball batter hitting ball while other players prepare to try and catch it. | new | False |
| R1-keep-natural-0205 | — | A man who is petting a horse as he rides it. | new | False |
| R1-keep-natural-0206 | — | A black and white dog laying in grass with a frisbee. | new | False |
| R1-keep-natural-0207 | — | A huge Colgate clock is in the city at waters edge. | new | False |
| R1-keep-natural-0208 | — | A large kitchen with a lot of counter space and cupboards. | new | False |
| R1-keep-natural-0209 | — | A clock tower stands in the middle of a busy plaza. | new | False |
| R1-keep-natural-0210 | — | A closeup of an elephant shows fine hair on it's head. | new | False |
| R1-keep-natural-0211 | — | A city sidewalk with a parking meter, pigeon, and iron gate. | new | False |
| R1-keep-natural-0212 | — | Woman with blow dryer and young child in a cluttered bathroom. | new | False |
| R1-keep-natural-0213 | — | A young girl is swinging a plastic bat at a ball. | new | False |
| R1-keep-natural-0214 | — | A man in a wet suit surfing on a surf board. | new | False |
| R1-keep-natural-0215 | — | Here is a black and white photo of 2 professional baseball players from the Boston team in an earlier period of the history of the sport.. | new | False |
| R1-keep-natural-0216 | — | A tabby cat stretches out sleepily next to a laptop computer. | new | False |
| R1-keep-natural-0217 | — | Two sinks and a row of mirrors in a commercial bathroom. | new | False |
| R1-keep-natural-0218 | — | A small sink and toilet in a bathroom with a yellow floor and white walls. | new | False |
| R1-keep-natural-0219 | — | A very cute small dog laying at the feet of a person. | new | False |
| R1-keep-natural-0220 | — | A couple of men standing at a train stop near the train. | new | False |
| R1-keep-natural-0221 | — | A young boy holding two tennis balls on a tennis court. | new | False |
| R1-keep-natural-0222 | — | A concerned cat sits in front of a television displaying a blurry image. | new | False |
| R1-keep-natural-0223 | — | A man wearing a suit walking down the street talking on a cell phone. | new | False |
| R1-keep-natural-0224 | — | The bathroom is clean and spotless ready for them to use it. | new | False |
| R1-keep-natural-0225 | — | A woodpecker standing on the side of a tree looking to the side. | new | False |
| R1-keep-natural-0226 | — | A mannequin of a woman wearing a tennis skirt and see-thru underwear, with the skirt up and tennis balls everywhere. | new | False |
| R1-keep-natural-0227 | — | The inside of a bathroom with a toilet and a sink. | new | False |
| R1-keep-natural-0228 | — | A yellow cat sitting on a man's lap glares menacingly at the camera. | new | False |
| R1-keep-natural-0229 | — | A little black dog runs with a black Frisbee in his mouth. | new | False |
| R1-keep-natural-0230 | — | A woman tending to a horse behind a wire fence enclosure. | new | False |
| R1-keep-natural-0231 | — | A man holding up his fork with a piece of cake on it. | new | False |
| R1-keep-natural-0232 | — | A man holding up a camera in front of a mirror. | new | False |
| R1-keep-natural-0233 | — | A solar energy panel is on display while the usage is shown for output. | new | False |
| R1-keep-natural-0234 | — | A black dog on a leash holding a frisbee in his mouth. | new | False |
| R1-keep-natural-0235 | — | A man and a woman eat pizza together in a park. | new | False |
| R1-keep-natural-0236 | — | A corner of a bathroom has a toilet and a telephone in it. | new | False |
| R1-keep-natural-0237 | — | Group walking on a street with a building in the background. | new | False |
| R1-keep-natural-0238 | — | A woman with two parrots on her shoulders is standing next to a pool. | new | False |
| R1-keep-natural-0239 | — | A crowd of people run in a line down the street. | new | False |
| R1-keep-natural-0240 | — | A herd of animals are all drinking water near the green grass. | new | False |
| R1-keep-natural-0241 | — | A man poses with skis in a field filled with cattle. | new | False |
| R1-keep-natural-0242 | — | Four students sitting on the floor together next to a window, with papers nad folders around them. | new | False |
| R1-keep-natural-0243 | — | Six people are posing for the camera with a Eligir Country Archives logo is present. | new | False |
| R1-keep-natural-0244 | — | Lights are lit up around a mirror and above two sinks in a bathroom. | new | False |
| R1-keep-natural-0245 | — | There is a man diving for a frisbee in front of a crowd of people. | new | False |
| R1-keep-natural-0246 | — | A man prepares to hit a ball during a tennis match. | new | False |
| R1-keep-natural-0247 | — | A woman flips a tortilla in the kitchen from a skillet. | new | False |
| R1-keep-natural-0248 | — | A man standing next to a brown horse near a forest. | new | False |
| R1-keep-natural-0249 | — | A water feature in the center of a turf of grass surrounded by white flowers. | new | False |
| R1-keep-natural-0250 | — | Man in blue uniform getting ready to swing his baseball bat. | new | False |
| R1-keep-natural-0251 | — | A large clock tower standing amongst trees on a dark evening. | new | False |
| R1-keep-natural-0252 | — | A church stands tall above the other city buildings along the street. | new | False |
| R1-keep-natural-0253 | — | The young boy is playing with a Frisbee in the park. | new | False |
| R1-keep-natural-0254 | — | A person laying on a sandy beach next to a body of water. | new | False |
| R1-keep-natural-0255 | — | A batch of donuts frying in a deep fryer filled with grease. | new | False |
| R1-keep-natural-0256 | — | A giraffe in a sandy fenced off area with his head pointed towards the camera. | new | False |
| R1-keep-natural-0257 | — | People riding an elephant down a road next to a field. | new | False |
| R1-keep-natural-0258 | — | A giraffe standing in the middle of a grass covered field. | new | False |
| R1-keep-natural-0259 | — | A man watching TV with two other people visible in a mirror. | new | False |
| R1-keep-natural-0260 | — | A woman standing next to a brown horse near a fence. | new | False |
| R1-keep-natural-0261 | — | Three elephants stand and drink at the edge of the water. | new | False |
| R1-keep-natural-0262 | — | A shower with a frosted glass, next to a mirror and a sink. | new | False |
| R1-keep-natural-0263 | — | A batter getting ready to swing at the next thrown pitch. | new | False |
| R1-keep-natural-0264 | — | The two young men are in the parking lot posing for a photo. | new | False |
| R1-keep-natural-0265 | — | The clock tower is on a medium of the neighborhood street. | new | False |
| R1-keep-natural-0266 | — | A man pitching a ball from a mound on a baseball field. | new | False |
| R1-keep-natural-0267 | — | A train is sitting on the track beside a barren field. | new | False |
| R1-keep-natural-0268 | — | Three mopeds; one purple, one white and one grey, lined up in a window display. | new | False |
| R1-keep-natural-0269 | — | A woman tennis player walks at the net on a clay court and waves to the crowd. | new | False |
| R1-keep-natural-0270 | — | A little girl who is wearing a bow in her hair and her brother are brushing their teeth. | new | False |
| R1-keep-natural-0271 | — | The tile has come off of the upper half of the bathroom. | new | False |
| R1-keep-natural-0272 | — | The kitchen has wooden cupboards, plenty of counter space, and a sink adjacent to the oven. | new | False |
| R1-keep-natural-0273 | — | A small kitten is lying on the keyboard of a laptop. | new | False |
| R1-keep-natural-0274 | — | A woman walking down a street holding a piece of cardboard. | new | False |
| R1-keep-natural-0275 | — | A small girl is on the ground in a living room. | new | False |
| R1-keep-natural-0276 | — | A woman riding a wave while riding a surfboard in the ocean. | new | False |
| R1-keep-natural-0277 | — | A man who is putting a pizza in a large oven. | new | False |
| R1-keep-natural-0278 | — | A white toilet sitting next to a sink in a bathroom. | new | False |
| R1-keep-natural-0279 | — | Two giraffes feeding next to a viewpoint next to a person. | new | False |
| R1-keep-natural-0280 | — | An unidentified object is centered in a sea of grass in this artsy picture. | new | False |
| R1-keep-natural-0281 | — | A man selecting a slice of pizza from one of two pizzas in pizza boxes. | new | False |
| R1-keep-natural-0282 | — | A giraffe standing on a dirt lot next to a hay trough. | new | False |
| R1-keep-natural-0283 | — | A photo of an outdoor with many things in the scene. | new | False |
| R1-keep-natural-0284 | — | A zebra is looking back while out and about with a friend. | new | False |
| R1-keep-natural-0285 | — | Two young girls lying in bed and reading books next to each other. | new | False |
| R1-keep-natural-0286 | — | A bathroom with a sink, counter, a mirror and a hair dryer in it. | new | False |
| R1-keep-natural-0287 | — | The bathroom has a wall-to-wall double sink with wood vanity and a shower stall. | new | False |
| R1-keep-natural-0288 | — | A baby elephant nursing in a dirt enclosure with metal fence. | new | False |
| R1-keep-natural-0289 | — | Two different pictures with a child picking an item off a store shelf and then eating a doughnut. | new | False |
| R1-keep-natural-0290 | — | An interesting cake decorated with orange squares on white and brown icing. | new | False |
| R1-keep-natural-0291 | — | A person ridding the waves on a surfboard about to wipeout. | new | False |
| R1-keep-natural-0292 | — | A dog standing on its legs to see out the window. | new | False |
| R1-keep-natural-0293 | — | A before and after picture of a dirty room and a clean room. | new | False |
| R1-keep-natural-0294 | — | A large building with a clock stands out against the sky. | new | False |
| R1-keep-natural-0295 | — | A bathroom has a book on the back of the toilet. | new | False |
| R1-keep-natural-0296 | — | Cows on a big field eating grass with one cow close to the camera. | new | False |
| R1-keep-natural-0297 | — | A man batting during a baseball game, preparing to hit the ball. | new | False |
| R1-keep-natural-0298 | — | A large black and white cow walking next to a mud puddle. | new | False |
| R1-keep-natural-0299 | — | One zebra standing over another zebra while a baby zebra is eating. | new | False |
| R1-keep-natural-0300 | — | A man with a Mohawk standing in the middle of a park. | new | False |
| R1-keep-natural-0301 | — | A cat walks across a hardwood floor in a sparsely decorated apartment. | new | False |
| R1-keep-natural-0302 | — | Two zebras are standing next to each other in dry grass. | new | False |
| R1-keep-natural-0303 | — | A happy young man wearing glasses and looking sharp in a suit and tie. | new | False |
| R1-keep-natural-0304 | — | A woman holds a small child as she blows candles on a cake. | new | False |
| R1-keep-natural-0305 | — | A television has been dumped off and shattered along a street. | new | False |
| R1-keep-natural-0306 | — | Several rows of white and tan sinks and toilets lined up in a room. | new | False |
| R1-keep-natural-0307 | — | A woman sitting next to a laptop by a sound board. | new | False |
| R1-keep-natural-0308 | — | A smiling man sits on a scooter with a little girl. | new | False |
| R1-keep-natural-0309 | — | The thin crusted pizza is a bit dark along the edges. | new | False |
| R1-keep-natural-0310 | — | A woman laying on the bed with her leg in the air. | new | False |
| R1-keep-natural-0311 | — | A man riding skis down the side of a wooden ramp. | new | False |
| R1-keep-natural-0312 | — | People are looking out through a giant clock high in the city. | new | False |
| R1-keep-natural-0313 | — | A woman and a girl standing in the street talking to another woman through the window. | new | False |
| R1-keep-natural-0314 | — | A lady dressed in black serving a tennis ball on a tennis court. | new | False |
| R1-keep-natural-0315 | — | Catcher throws the ball back to the pitcher in a baseball game. | new | False |
| R1-keep-natural-0316 | — | A large kitchen with a sink, oven, counters, and a kitchen island. | new | False |
| R1-keep-natural-0317 | — | Two ducks are swimming on the lake next to each other. | new | False |
| R1-keep-natural-0318 | — | A keyboard and a mouse connected to some type of device. | new | False |
| R1-keep-natural-0319 | — | A surfboard is lying on the sandy beach next to the waves. | new | False |
| R1-keep-natural-0320 | — | A number of people riding down the street on horses dressed in uniform. | new | False |
| R1-keep-natural-0321 | — | A living room filled with brown furniture and a TV set. | new | False |
| R1-keep-natural-0322 | — | A cow standing in a field with lots of palm trees. | new | False |
| R1-keep-natural-0323 | — | Two people hang out on a bed with Starbucks food and drinks. | new | False |
| R1-keep-natural-0324 | — | A person hitting a ball with a bat on a field. | new | False |
| R1-keep-natural-0325 | — | Three horses grazing on a farm while a woman looks on. | new | False |
| R1-keep-natural-0326 | — | A cat is dressed in St Patrick's day tie and puts its face into a Guinness glass with beads and shamrocks around it. | new | False |
| R1-keep-natural-0327 | — | Two toilets are sitting next to each other in a dirty bathroom. | new | False |
| R1-keep-natural-0328 | — | This is a tv on the mantle in a living room. | new | False |
| R1-keep-natural-0329 | — | A shelf with various white and grey sculptures and ceramics on it. | new | False |
| R1-keep-natural-0330 | — | A birthday part for the U.S. Army, attended by people of various ages. | new | False |
| R1-keep-natural-0331 | — | The back side of a toddler as he looks at a young man. | new | False |
| R1-keep-natural-0332 | — | A woman wearing glasses and a tie posing for the camera. | new | False |
| R1-keep-natural-0333 | — | An ancient clock with two faces atop one another and angels on right and left sides. | new | False |
| R1-keep-natural-0334 | — | A picture of a man in a baseball uniform holding a bat. | new | False |
| R1-keep-natural-0335 | — | A woman is sitting on the floor with a bottle of alcohol. | new | False |
| R1-keep-natural-0336 | — | A giraffe and a zebra standing next to each other at the zoo. | new | False |
| R1-keep-natural-0337 | — | A kitchen area features a silver refrigerator, stove and counters on dark, wood flooring. | new | False |
| R1-keep-natural-0338 | — | A large architectural structure with a clock is shown in the background. | new | False |
| R1-keep-natural-0339 | — | Four persons are bathing in the river.One of them is returning. | new | False |
| R1-keep-natural-0340 | — | New York City Time Square Center with traffic stopped as pedestrians walk by. | new | False |
| R1-keep-natural-0341 | — | Pastry shelves in a bakery filled with cookies, danish and croissants. | new | False |
| R1-keep-natural-0342 | — | A row of buildings next to a road along the water. | new | False |
| R1-keep-natural-0343 | — | Several people taking a walk and spending time on a walkway while drizzling rain. | new | False |
| R1-keep-natural-0344 | — | A person uses a mouse beside another mouse on their desktop. | new | False |
| R1-keep-natural-0345 | — | A young lady holding a blender standing beside a young man in the kitchen. | new | False |
| R1-keep-natural-0346 | — | Two zebras on the side of the road hold up traffic. | new | False |
| R1-keep-natural-0347 | — | A person riding on the back of a brown horse over an obstacle. | new | False |
| R1-keep-natural-0348 | — | A frozen pizza box with the cooked pizza lying next to it. | new | False |
| R1-keep-natural-0349 | — | There is a king size bed in a room with a brick wall. | new | False |
| R1-keep-natural-0350 | — | A smiling young woman gives two thumbs up with a sandwich before her. | new | False |
| R1-keep-natural-0351 | — | A woman kneeling down while holding a Nintendo Wii game controller. | new | False |
| R1-keep-natural-0352 | — | Two zebras standing in a circular enclosure on a sunny day. | new | False |
| R1-keep-natural-0353 | — | A girl looking back holding a surfboard in the ocean water. | new | False |
| R1-keep-natural-0354 | — | A young woman holding a tennis racquet with an older gentleman and woman on either side of her. | new | False |
| R1-keep-natural-0355 | — | A woman in glasses is near two males outside with frisbees. | new | False |
| R1-keep-natural-0356 | — | A black and white cow laying head on grass next to water. | new | False |
| R1-keep-natural-0357 | — | A statue of a horse and a woman above a casket. | new | False |
| R1-keep-natural-0358 | — | An image of a young woman and a man are in bathroom mirror. | new | False |
| R1-keep-natural-0359 | — | A surfboard sticks into the beach sand near the water's edge. | new | False |
| R1-keep-natural-0360 | — | A room with a fire place in front of a TV. | new | False |
| R1-keep-natural-0361 | — | A giraffe standing in front of trees and an open field. | new | False |
| R1-keep-natural-0362 | — | The person is cutting a sheet of paper from a long ream. | new | False |
| R1-keep-natural-0363 | — | One skier has fallen down while the other is standing up. | new | False |
| R1-keep-natural-0364 | — | A man playing a game of tennis on a brown tennis court. | new | False |
| R1-keep-natural-0365 | — | The cabinets above and below the counter are made of wood. | new | False |
| R1-keep-natural-0366 | — | A cat sitting in front of a TV in a living room. | new | False |
| R1-keep-natural-0367 | — | A furniture store next to a traffic light on the side of a street. | new | False |
| R1-keep-natural-0368 | — | Man cutting the hair of a younger boy in a shop. | new | False |
| R1-keep-natural-0369 | — | Someone using their cell phone while walking down a sunny street. | new | False |
| R1-keep-natural-0370 | — | Purple and black clock with only part of the face showing. | new | False |
| R1-keep-natural-0371 | — | A dog lies down on a couple's bed next to the remote control. | new | False |
| R1-keep-natural-0372 | — | This is inside a building and it has a clock inside with statues. | new | False |
| R1-keep-natural-0373 | — | A man jumping to catch a ball in a baseball game. | new | False |
| R1-keep-natural-0374 | — | An oven holds a wonderful dessert consisting of bread and sugar. | new | False |
| R1-keep-natural-0375 | — | An awkwardly smiling person snaps a photo in a restroom with a cell phone. | new | False |
| R1-keep-natural-0376 | — | A man walking down a sidewalk next to a tall building. | new | False |
| R1-keep-natural-0377 | — | Several people playing volleyball or lying in the sun on a beach. | new | False |
| R1-keep-natural-0378 | — | A wide view of the living room, dining room and kitchen in a home. | new | False |
| R1-keep-natural-0379 | — | This is a photo of a giraffe out in the wild. | new | False |
| R1-keep-natural-0380 | — | A girl is standing in the sea with a surfboard in her hand. | new | False |
| R1-keep-natural-0381 | — | There is a woman with a racket hitting a tennis ball. | new | False |
| R1-keep-natural-0382 | — | A open bathroom with many urinals and a circular counter with many sinks. | new | False |
| R1-keep-natural-0383 | — | A person on a cell phone by a big stone wall. | new | False |
| R1-keep-natural-0384 | — | A man inside halfway kneeling down with a Frisbee in his hand. | new | False |
| R1-keep-natural-0385 | — | A cat sitting next to chips and a sandwich on the bed . | new | False |
| R1-keep-natural-0386 | — | A woman is using a stove and a robot is getting in the freezer. | new | False |
| R1-keep-natural-0387 | — | A woman is playing baseball on a baseball field with a crowd watching. | new | False |
| R1-keep-natural-0388 | — | Two boys playing outfield and a runner at base in a baseball game. | new | False |
| R1-keep-natural-0389 | — | A large sheet cake with the solar system painted on it in frosting. | new | False |
| R1-keep-natural-0390 | — | A baseball player holding a bat preparing to swing while others look at him. | new | False |
| R1-keep-natural-0391 | — | Several people on their skate board in the road while others are watching. | new | False |
| R1-keep-natural-0392 | — | A woman holding a white game controller next to a woman with perky breast. | new | False |
| R1-keep-natural-0393 | — | A view of the Royal Palace and Big Ben Clock Tower from the water. | new | False |
| R1-keep-natural-0394 | — | A woman and man eat lunch while the woman is on her cell phone. | new | False |
| R1-keep-natural-0395 | — | The guy is trying to play tennis on the court at night. | new | False |
| R1-keep-natural-0396 | — | Giraffes in captivity eating grass from a feeding stand in a tree. | new | False |
| R1-keep-natural-0397 | — | A thumb and finger can be seen holding food while two men eat and drink in the background. | new | False |
| R1-keep-natural-0398 | — | Tiny sink under a mirror with a hair washing hose attached to it. | new | False |
| R1-keep-natural-0399 | — | A train with its lights on pulling alongside a pedestrian platform. | new | False |
| R1-keep-natural-0400 | — | The photo shows an empty bedroom with two beds pushed together. | new | False |
| R1-keep-natural-0401 | — | Many types of meats and sausages lay cooking on a grill. | new | False |
| R1-keep-natural-0402 | — | An aerial view of a flag being flown near a town. | new | False |
| R1-keep-natural-0403 | — | A woman practices using cake-decorating tools, while a girl watches. | new | False |
| R1-keep-natural-0404 | — | A well-dressed man greets a woman; another man in headphones looks on, smiling. | new | False |
| R1-keep-natural-0405 | — | A white and black horse with a black horse behind it. | new | False |
| R1-keep-natural-0406 | — | Two woman standing in front of a mirror near a sink. | new | False |
| R1-keep-natural-0407 | — | The man is playing a game of tennis on the court. | new | False |
| R1-keep-natural-0408 | — | Four giraffes are standing outside, and one of the giraffes is sticking their nose into the side of a basket on a pole. | new | False |
| R1-keep-natural-0409 | — | A mannequin is shown in a suit with a bow tie. | new | False |
| R1-keep-natural-0410 | — | The cows are grazing through a field with few trees in it. | new | False |
| R1-keep-natural-0411 | — | Boys in the middle of team soccer play on school field. | new | False |
| R1-keep-natural-0412 | — | An adult giraffe stands in sand near a body of water. | new | False |
| R1-keep-natural-0413 | — | A bed sitting in the corner of a bedroom surrounded by windows. | new | False |
| R1-keep-natural-0414 | — | A view of a mans feet with a photo in the back. | new | False |
| R1-keep-natural-0415 | — | In the foreground stands markers on a ski slope, in the middle area a skier trekking down the slope and in the distance a second skier, and an area of dense trees. | new | False |
| R1-keep-natural-0416 | — | A photo of two elephants with one touching the other with its trunk. | new | False |
| R1-keep-natural-0417 | — | A woman talking on a cell phone while walking down a street. | new | False |
| R1-keep-natural-0418 | — | Two zebras running together in grass with a pair of utility poles in the background. | new | False |
| R1-keep-natural-0419 | — | The foot of a person with a frisbee and group in background. | new | False |
| R1-keep-natural-0420 | — | A very big room filled with people and a big screen. | new | False |
| R1-keep-natural-0421 | — | A woman looking into a mirror as her friends enjoy a light lunch. | new | False |
| R1-keep-natural-0422 | — | A surfer on a surfboard riding a wave on a river. | new | False |
| R1-keep-natural-0423 | — | Two tennis players cover their mouths as they hold their rackets on a tennis court. | new | False |
| R1-keep-natural-0424 | — | An exhibit in a museum showing various items found in a kitchen. | new | False |
| R1-keep-natural-0425 | — | A clock on a wall with four different time zones listed. | new | False |
| R1-keep-natural-0426 | — | A man taking a selfie in front of a mirror in a bathroom. | new | False |
| R1-keep-natural-0427 | — | A clock tower with roman numerals is next to a yellow building. | new | False |
| R1-keep-natural-0428 | — | A family watching a small herd of cows in a mountain pasture. | new | False |
| R1-keep-natural-0429 | — | A catcher trying to tag out a base runner at home. | new | False |
| R1-keep-natural-0430 | — | A small tub sitting in a garden with bushes around it. | new | False |
| R1-keep-natural-0431 | — | Giraffe stands tall in grassy field near trees in zoo enclosure. | new | False |
| R1-keep-natural-0432 | — | A cook is holding a wooden cooking utensil in his hand. | new | False |
| R1-keep-natural-0433 | — | A white toilet sitting next to a sink near a mirror. | new | False |
| R1-keep-natural-0434 | — | A small group of giraffes standing around in their natural environment. | new | False |
| R1-keep-natural-0435 | — | A small bunk bed is made up in the small room. | new | False |
| R1-keep-natural-0436 | — | Racks of donuts and sweet rolls for sale in a bakery display case. | new | False |
| R1-keep-natural-0437 | — | A man reaching into the air to catch a white frisbee. | new | False |
| R1-keep-natural-0438 | — | A giraffe is standing in an enclosure while a city is visible in the background. | new | False |
| R1-keep-natural-0439 | — | Five giraffe are standing beside a tree near a cement trail. | new | False |
| R1-keep-natural-0440 | — | A person holding a phone to their ear and working on a computer. | new | False |
| R1-keep-natural-0441 | — | On a rustic farmstead, a farmer steers a plow drawn by two oxen. | new | False |
| R1-keep-natural-0442 | — | A young girl and boy pulling on opposite ends of a stuffed animal in a toy store. | new | False |
| R1-keep-natural-0443 | — | A break room with a dishwasher, microwave and several water bottles. | new | False |
| R1-keep-natural-0444 | — | A man, a woman, and two children are on a field playing with a toy baseball set. | new | False |
| R1-keep-natural-0445 | — | A refrigerator full of soda and other beverages next to a shelf with some condiments on it. | new | False |
| R1-keep-natural-0446 | — | A young bearded man in sunglasses is pretending to hitchhike next to an oncoming train. | new | False |
| R1-keep-natural-0447 | — | People are in front of a lit up business at night. | new | False |
| R1-keep-natural-0448 | — | A traffic light sitting over a street below a tall building. | new | False |
| R1-keep-natural-0449 | — | None flushed toilet with urine inside and a beer and American flag. | new | False |
| R1-keep-natural-0450 | — | It is difficult to tell if these are cookies or meat patties. | new | False |
| R1-keep-natural-0451 | — | An elephant looks out from a jungle of bamboo and palm trees. | new | False |
| R1-keep-natural-0452 | — | A dog sitting under a walkway next to a lush green field. | new | False |
| R1-keep-natural-0453 | — | A child at a zoo looking at an elephant behind bars. | new | False |
| R1-keep-natural-0454 | — | A stone building has a large lit clock on the side. | new | False |
| R1-keep-natural-0455 | — | A street in front of an airport with people going in the entrance. | new | False |
| R1-keep-natural-0456 | — | A man stands on a ladder to reach high on a bookshelf. | new | False |
| R1-keep-natural-0457 | — | A well dressed man in a suit and tie looking forward. | new | False |
| R1-keep-natural-0458 | — | A man getting ready to catch a pitch at a ballgame. | new | False |
| R1-keep-natural-0459 | — | In a grassy field is a puppy and a cat who are rubbing noses. | new | False |
| R1-keep-natural-0460 | — | A blurry picture of a person trying to kick a ball. | new | False |
| R1-keep-natural-0461 | — | A golden retriever sitting in a backyard on grass with toys. | new | False |
| R1-keep-natural-0462 | — | A giraffe reaching up to eat leaves from a palm tree. | new | False |
| R1-keep-natural-0463 | — | Two beds in a hotel room with lights on in between them. | new | False |
| R1-keep-natural-0464 | — | An adult zebra is standing close to a younger, smaller zebra. | new | False |
| R1-keep-natural-0465 | — | A beautiful woman in a tight bikini standing on a sandy beach. | new | False |
| R1-keep-natural-0466 | — | Two women sitting in a library and looking at their laptops. | new | False |
| R1-keep-natural-0467 | — | A man dressed up and another man with a trumpet with a crowd around them while someone recording them. | new | False |
| R1-keep-natural-0468 | — | A Wired magazine placed above a toilet in a small bathroom. | new | False |
| R1-keep-natural-0469 | — | A commode in a small bathroom with a framed item above it. | new | False |
| R1-keep-natural-0470 | — | A dog in the law with a frisbee and a speech bubble. | new | False |
| R1-keep-natural-0471 | — | A young child smiles at the camera and eats some food. | new | False |
| R1-keep-natural-0472 | — | This is an image of a man skiing down a slope. | new | False |
| R1-keep-natural-0473 | — | A cat laying on a counter playing with a stuffed animal. | new | False |
| R1-keep-natural-0474 | — | A zebra standing in a field with an impala in the distance. | new | False |
| R1-keep-natural-0475 | — | A small toilet and trashcan across from a dirty sink in a very small, dirty bathroom. | new | False |
| R1-keep-natural-0476 | — | A chubby baby sitting in a sink as a woman looks at something. | new | False |
| R1-keep-natural-0477 | — | A person petting a dog while also holding a stuffed dog. | new | False |
| R1-keep-natural-0478 | — | A man standing in front of a television near a large window. | new | False |
| R1-keep-natural-0479 | — | A person directs their animal down the street for a delivery. | new | False |
| R1-keep-natural-0480 | — | A young lady sitting on the floor using a laptop computer. | new | False |
| R1-keep-natural-0481 | — | This is an image of a boy at bat in baseball. | new | False |
| R1-keep-natural-0482 | — | A man swinging a baseball over a base in a baseball field. | new | False |
| R1-keep-natural-0483 | — | A person with skis is walking up a very steep and snowy slope. | new | False |
| R1-keep-natural-0484 | — | Two adult elephants and one young elephant are in a zoo. | new | False |
| R1-keep-natural-0485 | — | A male Tennis player is ready for to play, near the ROMA logo. | new | False |
| R1-keep-natural-0486 | — | A puppy is holding a large round white toy in its mouth. | new | False |
| R1-keep-natural-0487 | — | A brown piano sitting in a living room next to a book shelf. | new | False |
| R1-keep-natural-0488 | — | A white horse standing next to a brown horse in the middle of a parking space. | new | False |
| R1-keep-natural-0489 | — | A pair of skiers look down hill on a well-manicured slope. | new | False |
| R1-keep-natural-0490 | — | A gray and white cat sits on a sink and looks down toward a toilet. | new | False |
| R1-keep-natural-0491 | — | A living room filled with furniture and a flat screen TV. | new | False |
| R1-keep-natural-0492 | — | A person is waiting on a subway platform and looking at their phone, while a train goes by. | new | False |
| R1-keep-natural-0493 | — | People sitting in front of village houses on a dirt road. | new | False |
| R1-keep-natural-0494 | — | A young boy about to pitch the ball during a baseball game. | new | False |
| R1-keep-natural-0495 | — | A happy old man sits on the patio with a black cat in his lap. | new | False |
| R1-keep-natural-0496 | — | A gray tabby cat sleeping with its head on a laptop computer. | new | False |
| R1-keep-natural-0497 | — | Two giraffes stand next to each other and look the same direction. | new | False |
| R1-keep-natural-0498 | — | A horse is tethered on a sidewalk next to a row of stores. | new | False |
| R1-keep-natural-0499 | — | This is a clock on the wall inside a catholic church. | new | False |
| R1-keep-natural-0500 | — | An older model train pulling into the station on its track. | new | False |
| R1-keep-natural-0501 | — | Black and white photo of a person riding on a skate board. | new | False |
| R1-keep-natural-0502 | — | The man in the black trunks is throwing a white Frisbee. | new | False |
| R1-keep-natural-0503 | — | A man with a snowboard on a lonely slope encroached by thawing. | new | False |
| R1-keep-natural-0504 | — | The people are looking for the best apples in the display. | new | False |
| R1-keep-natural-0505 | — | A laptop computer, cell phone and speaker sit on a desktop. | new | False |
| R1-keep-natural-0506 | — | Two replica giraffes are on display with a crowd of people watching. | new | False |
| R1-keep-natural-0507 | — | A guy with a chest hair tie giving a thumbs up. | new | False |
| R1-keep-natural-0508 | — | Several brown cows are next to palm trees in the grass. | new | False |
| R1-keep-natural-0509 | — | A yellow and a dark colored cat on a bathroom sink with their heads in the sink. | new | False |
| R1-keep-natural-0510 | — | A train is pulled up to a terminal next to an escalator. | new | False |
| R1-keep-natural-0511 | — | A girl is holding a phone near a mirror wearing a pony tail. | new | False |
| R1-keep-natural-0512 | — | There is cat standing on a sink looking at the faucet. | new | False |
| R1-keep-natural-0513 | — | A man hanging from safety ropes painting the outside of a large building. | new | False |
| R1-keep-natural-0514 | — | The catcher in a baseball game throwing the ball while the crowd watches. | new | False |
| R1-keep-natural-0515 | — | A number of people are in a building with many colorfulful items over their heads. | new | False |
| R1-keep-natural-0516 | — | A girl holds another girl in her arms on a tennis court. | new | False |
| R1-keep-natural-0517 | — | Someone holds up a devoured vegetarian sandwich in place of a boy's head. | new | False |
| R1-keep-natural-0518 | — | A bathroom with a toilet, bath tub, shower head and toilet roll. | new | False |
| R1-keep-natural-0519 | — | A beautiful young blonde in tight blue jeans standing next to an older couple. | new | False |
| R1-keep-natural-0520 | — | A bookshelf filled with books in a room filled with decor. | new | False |
| R1-keep-natural-0521 | — | A kitchen with a microwave, oven, stove and various other items. | new | False |
| R1-keep-natural-0522 | — | A young girl about to pitch a ball on a baseball field. | new | False |
| R1-keep-natural-0523 | — | A water fountain with a clock tower in the center next to a beach front. | new | False |
| R1-keep-natural-0524 | — | A young blonde boy in a tie smiles for a photo. | new | False |
| R1-keep-natural-0525 | — | A train on a track near a neighborhood with a high wall. | new | False |
| R1-keep-natural-0526 | — | A crowd stands on both sides of a sloping path in a city. | new | False |
| R1-keep-natural-0527 | — | A woman sits out side of a produce market on a bucket. | new | False |
| R1-keep-natural-0528 | — | An adult giraffe and a child giraffe standing near a fence. | new | False |
| R1-keep-natural-0529 | — | Herd of zebras and giraffes on the edge of a field. | new | False |
| R1-keep-natural-0530 | — | A busy city street lit up at night with traffic lights. | new | False |
| R1-keep-natural-0531 | — | A small dock juts out into a lake near the mountains. | new | False |
| R1-keep-natural-0532 | — | A man sits looking at the TV inside the open cupboard. | new | False |
| R1-keep-natural-0533 | — | A man prepares to hit a tennis ball across the net. | new | False |
| R1-keep-natural-0534 | — | There are lots of dolls in front of a kitchen stove. | new | False |
| R1-keep-natural-0535 | — | A white tank of some kind sits next to rolls of toilet paper in a small niche area. | new | False |
| R1-keep-natural-0536 | — | A view of a dog at the bottom of a ladder, in a living room. | new | False |
| R1-keep-natural-0537 | — | A woman standing on a tennis court holding a tennis racquet. | new | False |
| R1-keep-natural-0538 | — | A message is written in the sand, as an orange frisbee sits nearby. | new | False |
| R1-keep-natural-0539 | — | A photo of a very clean and old fashioned looking bathroom. | new | False |
| R1-keep-natural-0540 | — | The couple are posing for a photo while they are dressed up. | new | False |
| R1-keep-natural-0541 | — | A young lady smiles and rubs a pony on the neck. | new | False |
| R1-keep-natural-0542 | — | A herd of cattle gathered together in penns on a farm. | new | False |
| R1-keep-natural-0543 | — | A man orders from a gelato stand while walking a dog. | new | False |
| R1-keep-natural-0544 | — | A woman reading a book to her two children lying in bed. | new | False |
| R1-keep-natural-0545 | — | A view of a fenced off road with power lines in the back. | new | False |
| R1-keep-natural-0546 | — | A person stands on a beach watching a dog walking in the ocean. | new | False |
| R1-keep-natural-0547 | — | A commuter train sitting on the tracks in a train station area. | new | False |
| R1-keep-natural-0548 | — | A person sitting on a bed and working on a laptop. | new | False |
| R1-keep-natural-0549 | — | A bathroom with a walk in shower and his and her sinks. | new | False |
| R1-keep-natural-0550 | — | A block mounted to the side of a brick building next to a painting. | new | False |
| R1-keep-natural-0551 | — | A blue and white textured paint pattern in a living area. | new | False |
| R1-keep-natural-0552 | — | A woman eating a hot dog inside of a room with other people. | new | False |
| R1-keep-natural-0553 | — | A small child reads a book on the floor between a wall and a bed. | new | False |
| R1-keep-natural-0554 | — | Three horses are seen grazing on the other side of the water. | new | False |
| R1-keep-natural-0555 | — | A girl with a #2 on her shorts catching a frisbee in her hands, while a group of people are in the background together. | new | False |
| R1-keep-natural-0556 | — | A person standing on home base getting ready to hit a ball. | new | False |
| R1-keep-natural-0557 | — | Man in the motion of stretching his arm out to a frisbee on a grassy field. | new | False |
| R1-keep-natural-0558 | — | A cake with a dog decoration of some sort on it. | new | False |
| R1-keep-natural-0559 | — | Two men holding mobile phone in front of a Christmas tree. | new | False |
| R1-keep-natural-0560 | — | A surfer riding a wave in the ocean on a green surf board. | new | False |
| R1-keep-natural-0561 | — | Three girls pat a horse being ridden by a police officer. | new | False |
| R1-keep-natural-0562 | — | A couple cutting a wedding cake with other people behind them. | new | False |
| R1-keep-natural-0563 | — | A man, a woman, and a dog are dining at an outdoor cafe. | new | False |
| R1-keep-natural-0564 | — | A man, woman, and two children laying together on a bed. | new | False |
| R1-keep-natural-0565 | — | A man cuts some food on a baking sheet while a dog and some people look on. | new | False |
| R1-keep-natural-0566 | — | A small horse pulls a cart along a beach board walk. | new | False |
| R1-keep-natural-0567 | — | A pair of scissors sitting next to a piece of cloth. | new | False |
| R1-keep-natural-0568 | — | View of a kitchen with oak cabinets and a sloped wood ceiling. | new | False |
| R1-keep-natural-0569 | — | A man on a court is waiting to catch a Frisbee as the audience looks on. | new | False |
| R1-keep-natural-0570 | — | A boy standing in the grass near a body of water with geese in it. | new | False |
| R1-keep-natural-0571 | — | A baseball player swinging a bat as follow through from hitting a ball. | new | False |
| R1-keep-natural-0572 | — | A man riding on the back of a brown horse next to a fence. | new | False |
| R1-keep-natural-0573 | — | A right side view of a giraffe walking in the wild. | new | False |
| R1-keep-natural-0574 | — | Two woman standing together and one of them is holding a surfboard. | new | False |
| R1-keep-natural-0575 | — | Two giraffes feed on leaves on either side of a tree. | new | False |
| R1-keep-natural-0576 | — | Two cats sitting next to each other on a sink in the bathroom. | new | False |
| R1-keep-natural-0577 | — | Various pictures of different stages of cooking from start to finish. | new | False |
| R1-keep-natural-0578 | — | An untidy bathroom features dual entry leading opening up other unkept areas. | new | False |
| R1-keep-natural-0579 | — | A train travel at high speed with buildings reflected in the windows. | new | False |
| R1-keep-natural-0580 | — | A young person falling to a field lunging towards a ball. | new | False |
| R1-keep-natural-0581 | — | A person with a necktie sitting on a white sheet with a white dog, under a window. | new | False |
| R1-keep-natural-0582 | — | A man wearing sunglasses and another man holding a camera looking down. | new | False |
| R1-keep-natural-0583 | — | Nice bathroom with urinal on the side and man taking picture in mirror. | new | False |
| R1-keep-natural-0584 | — | A wooden floor with various filming equipment next to a bed. | new | False |
| R1-keep-natural-0585 | — | One woman examines a charm attached to the cell phone of the other smiling woman. | new | False |
| R1-keep-natural-0586 | — | A catcher in a baseball game is trying to get a player out. | new | False |
| R1-keep-natural-0587 | — | The kitchen is next to the dining room and living room. | new | False |
| R1-keep-natural-0588 | — | Several glass display cases line a hallway in an antique store. | new | False |
| R1-keep-natural-0589 | — | A man carries a dog as the man walks on the sand. | new | False |
| R1-keep-natural-0590 | — | A person holding a piece of pizza in front of the camera. | new | False |
| R1-keep-natural-0591 | — | A baseball pitcher winds up to throw the ball toward the catcher. | new | False |
| R1-keep-natural-0592 | — | A man wearing a baseball uniform while holding a wooden bat. | new | False |
| R1-keep-natural-0593 | — | A female tennis player looking in the air and has something in her hand. | new | False |
| R1-keep-natural-0594 | — | A person laying on the bed with two cats and two laptops. | new | False |
| R1-keep-natural-0595 | — | Scissors are needed to open the packaging on an Apple product. | new | False |
| R1-keep-natural-0596 | — | A green apple hangs from the tree with leaves sprouting around it. | new | False |
| R1-keep-natural-0597 | — | A small flock of pigeons look for food on a brick pathway. | new | False |
| R1-keep-natural-0598 | — | A soccer player standing in front of the goal jumps with the ball in their hands. | new | False |
| R1-keep-natural-0599 | — | A baseball player swinging at a pitched ball while the opposing team watches. | new | False |
| R1-keep-natural-0600 | — | A man leading a black and white cow with a harness. | new | False |
| R1-keep-natural-0601 | — | Man cutting a large pizza on a counter with another pizza already in a box. | new | False |
| R1-keep-natural-0602 | — | A person in a crowded area tosses a ball into the air. | new | False |
| R1-keep-natural-0603 | — | A man stands in front of a horse in a rocky area. | new | False |
| R1-keep-natural-0604 | — | A bathroom wall with three urinals on the walls and images of women peeking out behind trees on the wall. | new | False |
| R1-keep-natural-0605 | — | A large brick building is on the corner of a street. | new | False |
| R1-keep-natural-0606 | — | A full view of a broken bathroom with the toilet missing. | new | False |
| R1-keep-natural-0607 | — | A large group of skiers in wolf costumes are gathered for a photo. | new | False |
| R1-keep-natural-0608 | — | The man is holding up his hand while holding a donut in the other. | new | False |
| R1-keep-natural-0609 | — | People on the subway platform waiting for the train to stop. | new | False |
| R1-keep-natural-0610 | — | A closeup of a cat sitting in a bathroom sink with hygiene products on the back of the sink. | new | False |
| R1-keep-natural-0611 | — | A picture of a zebra in neon lighting in a pen. | new | False |
| R1-keep-natural-0612 | — | A zebra standing on a dirt path next to a green bush. | new | False |
| R1-keep-natural-0613 | — | A woman in a short yellow skirt holding a tennis racquet. | new | False |
| R1-keep-natural-0614 | — | An eagle is sitting in a tree against the blue sky. | new | False |
| R1-keep-natural-0615 | — | A child in winter clothes is skiing down a gentle slope. | new | False |
| R1-keep-natural-0616 | — | An orange and white cat sitting on the side of a tub. | new | False |
| R1-keep-natural-0617 | — | A dog hanging its head out the window in the wind. | new | False |
| R1-keep-natural-0618 | — | A grey cat with yellow eyes looking innocently at the camera. | new | False |
| R1-keep-natural-0619 | — | A hot dog with a bun with chips and a salad. | new | False |
| R1-keep-natural-0620 | — | A cat sits inside a plastic-wrapped box with its mouth open. | new | False |
| R1-keep-natural-0621 | — | Old pots are cooking on a gas stove on high heat. | new | False |
| R1-keep-natural-0622 | — | A tennis team posses for a group picture with their rackets. | new | False |
| R1-keep-natural-0623 | — | A black dog is standing on a black and white checkered floor. | new | False |
| R1-keep-natural-0624 | — | A giraffe looking towards the trees out side in the grass. | new | False |
| R1-keep-natural-0625 | — | Woman cutting a large square cake next to an officer in a uniform. | new | False |
| R1-keep-natural-0626 | — | A large owl sits on the branch of a pine tree looking straight ahead. | new | False |
| R1-keep-natural-0627 | — | A black and white photo of a man in suit and tie. | new | False |
| R1-keep-natural-0628 | — | A picture of a wooden hedge hog clock with a price tag of twelve dollars. | new | False |
| R1-keep-natural-0629 | — | A 33piece of grilled bread topped with cheese and fresh veggies. | new | False |
| R1-keep-natural-0630 | — | A woman holding a Nintendo Wii controller up in the air. | new | False |
| R1-keep-natural-0631 | — | A guy in action with a volley ball near some trees. | new | False |
| R1-keep-natural-0632 | — | A photograph of a temple in the middle oft the night. | new | False |
| R1-keep-natural-0633 | — | Person in jeans and painted toe nails in a hotel room, sitting on the bed. | new | False |
| R1-keep-natural-0634 | — | The cattle are resting in the field with the brown grass. | new | False |
| R1-keep-natural-0635 | — | A bed with a window behind it, covered with a rumpled sheet. | new | False |
| R1-keep-natural-0636 | — | A crowd of young people splashing in a lake filled with water. | new | False |
| R1-keep-natural-0637 | — | A scene containing several giraffes and other animals and a number of trees. | new | False |
| R1-keep-natural-0638 | — | The people in the photo are watching as a woman prepares food. | new | False |
| R1-keep-natural-0639 | — | A colorfully lit ceiling sitting on the side of a road. | new | False |
| R1-keep-natural-0640 | — | Several people are standing around a laptop with a human eye on the screen. | new | False |
| R1-keep-natural-0641 | — | A slab of concrete with a pipe sticking out of it. | new | False |
| R1-keep-natural-0642 | — | The crowd watches a tennis player stooping down with his racket. | new | False |
| R1-keep-natural-0643 | — | Two girls appear to be fighting over control of the Frisbee. | new | False |
| R1-keep-natural-0644 | — | A cat sitting in front on a television with an image of a soccer game. | new | False |
| R1-keep-natural-0645 | — | A baseball field with a batter fully extending his bat and stepping out of the batters box towards first base. | new | False |
| R1-keep-natural-0646 | — | Several cows laying in a field in front of a warehouse. | new | False |
| R1-keep-natural-0647 | — | A man cutting cake with lit candles sticking out of it. | new | False |
| R1-keep-natural-0648 | — | Two old toilets and an old sink in a small room. | new | False |
| R1-keep-natural-0649 | — | A man talking on a cell phone next to a woman talking on a cell phone. | new | False |
| R1-keep-natural-0650 | — | A posed sepia picture from the 1920's of tennis players and spectators. | new | False |
| R1-keep-natural-0651 | — | A very clean hotel room with two beds and a flat screen TV. | new | False |
| R1-keep-natural-0652 | — | A game of baseball is being played between two opposing teams. | new | False |
| R1-keep-natural-0653 | — | A woman in a yellow vest standing next to a horse. | new | False |
| R1-keep-natural-0654 | — | A large architectural tower building with a clock sits in front of a clear blue sky. | new | False |
| R1-keep-natural-0655 | — | A traffic light ripped out of the ground and laying on its side. | new | False |
| R1-keep-natural-0656 | — | A small bedroom filled with two windows, drawers and a bed. | new | False |
| R1-keep-natural-0657 | — | A chalk board sitting on a sidewalk with writing on it. | new | False |
| R1-keep-natural-0658 | — | The first zebra in the picture is standing, the second is walking, and the third zebra is running. | new | False |
| R1-keep-natural-0659 | — | Teri Hatcher, the actress, in a scene from a TV show. | new | False |
| R1-keep-natural-0660 | — | A baby boy with food in hand and a messy face. | new | False |
| R1-keep-natural-0661 | — | There is salmon on bread, soup, and a bottle of water. | new | False |
| R1-keep-natural-0662 | — | Many knick knacks sit on the windows ledge in front of the wooded area. | new | False |
| R1-keep-natural-0663 | — | An area with a fireplace and a large clock hanging above it on a wall. | new | False |
| R1-keep-natural-0664 | — | A train travels down the tracks in a green forested mountain pass. | new | False |
| R1-keep-natural-0665 | — | Two giraffes out in the field share a moment of affection. | new | False |
| R1-keep-natural-0666 | — | A living room with blue furniture and a flat screen TV. | new | False |
| R1-keep-natural-0667 | — | A captive elephant is forced to do tricks for the guy at the circus. | new | False |
| R1-keep-natural-0668 | — | A large pizza buffet with many different square pizzas and flatbreads. | new | False |
| R1-keep-natural-0669 | — | An orange and white cat sleeping inside of a bathroom sink. | new | False |
| R1-keep-natural-0670 | — | A white and black small dog sitting in front of a laptop. | new | False |
| R1-keep-natural-0671 | — | A woman wearing a tennis skirt holds a tennis ball and a raquet. | new | False |
| R1-keep-natural-0672 | — | The player slides into the base as his opponent is catching the baseball. | new | False |
| R1-keep-natural-0673 | — | The older man is putting a ring on the finger of the other man. | new | False |
| R1-keep-natural-0674 | — | A woman eating a mean of fries and a sandwich outdoors. | new | False |
| R1-keep-natural-0675 | — | A road closed with a pile of road-base in a seaside town. | new | False |
| R1-keep-natural-0676 | — | Person playing tennis or running with a large crowd of people in the bleachers. | new | False |
| R1-keep-natural-0677 | — | A beautiful woman wearing sun glasses while drinking coffee and eating a doughnut. | new | False |
| R1-keep-natural-0678 | — | A small herd of cows stand in a high mountain meadow. | new | False |
| R1-keep-natural-0679 | — | Slanted photo of a building with a clock on the face. | new | False |
| R1-keep-natural-0680 | — | A man riding up the side of a ramp in a skate park. | new | False |
| R1-keep-natural-0681 | — | An orange tabby cat lays on the floor with his foot extended. | new | False |
| R1-keep-natural-0682 | — | Three children eat slices of pizza inside a fast food restaurant. | new | False |
| R1-keep-natural-0683 | — | A dog in the air trying to catch a frisbee with people in back. | new | False |
| R1-keep-natural-0684 | — | The little child is sitting Indian style in an Alice in Wonderland set. | new | False |
| R1-keep-natural-0685 | — | A black pony at a show being led by a woman, while another woman judges it. | new | False |
| R1-keep-natural-0686 | — | A few people walk on a sidewalk near a train on the tracks. | new | False |
| R1-keep-natural-0687 | — | Cattle in the foreground, zebras in the background of a large pasture. | new | False |
| R1-keep-natural-0688 | — | Young man with a stethoscope staring a cake with a candle. | new | False |
| R1-keep-natural-0689 | — | In a dimly lit parlor room the television is turned on . | new | False |
| R1-keep-natural-0690 | — | A cake shaped like a train looks good enough to eat. | new | False |
| R1-keep-natural-0691 | — | Man smiling in the mirror while another man takes a photograph. | new | False |
| R1-keep-natural-0692 | — | A surfer looks at the ocean while the sun is setting. | new | False |
| R1-keep-natural-0693 | — | A piece of cake with a fork in the middle of it. | new | False |
| R1-keep-natural-0694 | — | A giraffe at a stand getting fed a piece of food from a person. | new | False |
| R1-keep-natural-0695 | — | The boy is standing on the tennis court in a bright outfit. | new | False |
| R1-keep-natural-0696 | — | The building in the city by the traffic light, is abandoned. | new | False |
| R1-keep-natural-0697 | — | A grassy pasture with three horses enclosed by a wire fence. | new | False |
| R1-keep-natural-0698 | — | There are a lot of animal heads laying on the bed. | new | False |
| R1-keep-natural-0699 | — | A large group of people standing outside by a ski slope. | new | False |
| R1-keep-natural-0700 | — | A girl stands on a bed and appears to be crying. | new | False |
| R1-keep-natural-0701 | — | A man standing in front of a mirror adjusting his tie. | new | False |
| R1-keep-natural-0702 | — | A woman sitting next to her dog and a plush toy crab. | new | False |
| R1-keep-natural-0703 | — | Apples hanging on a branch of the tree int he sunlight. | new | False |
| R1-keep-natural-0704 | — | A large intricately designed clock on a building near some kind of ornate sculptural decoration. | new | False |
| R1-keep-natural-0705 | — | A multi-story shopping center with a clock in the middle. | new | False |
| R1-keep-natural-0706 | — | Man walking on beach carrying his surf board as waves splash on shore. | new | False |
| R1-keep-natural-0707 | — | A living room with a white dresser and a mirror on it. | new | False |
| R1-keep-natural-0708 | — | A traffic light in front of a multi-story office building. | new | False |
| R1-keep-natural-0709 | — | Two people are using an industrial vacuum near the opened stove. | new | False |
| R1-keep-natural-0710 | — | A blurry image of two cats fighting in front of a window. | new | False |
| R1-keep-natural-0711 | — | A grouping of surfboards leaning in the sand on a beach. | new | False |
| R1-keep-natural-0712 | — | Two men dressed in all white shaking hands on a grass court. | new | False |
| R1-keep-natural-0713 | — | A woman throwing a frisbee for a black dog in a grassy field. | new | False |
| R1-keep-natural-0714 | — | A baseball teams hitter up to bat during a baseball game. | new | False |
| R1-keep-natural-0715 | — | A man talking on a cell phone, standing next to a guitar case. | new | False |
| R1-keep-natural-0716 | — | A horse pulling a trolley pauses in front of a castle at Disneyland. | new | False |
| R1-keep-natural-0717 | — | A large elephant standing on a dry dirt field with grass. | new | False |
| R1-keep-natural-0718 | — | A TV monitor in a living room next to a bookshelf. | new | False |
| R1-keep-natural-0719 | — | The person is holding a piece of pizza in the air. | new | False |
| R1-keep-natural-0720 | — | A young woman is on her apple computer smiling while sitting on the bed with a dog. | new | False |
| R1-keep-natural-0721 | — | He is about to bite into his first piece of pizza. | new | False |
| R1-keep-natural-0722 | — | A baseball player running towards base while the baseman is waiting to catch the baseball. | new | False |
| R1-keep-natural-0723 | — | A modern hotel fashioned bathroom is equipped with toilet side calling. | new | False |
| R1-keep-natural-0724 | — | Fluffy orange cat and big grey dog curled up together in a dog bed. | new | False |
| R1-keep-natural-0725 | — | A kitchen counter with a large chocolate covered cake next to a pan filled of meat. | new | False |
| R1-keep-natural-0726 | — | The small herd of cattle walk through the yellow patch of a large field. | new | False |
| R1-keep-natural-0727 | — | A large horse pulling a trolley behind it down the street. | new | False |
| R1-keep-natural-0728 | — | A smiling man seated at a bar working on his laptop. | new | False |
| R1-keep-natural-0729 | — | A view looking down at several people playing the Nintendo Wii. | new | False |
| R1-keep-natural-0730 | — | An older man waits at a train station for a passenger train. | new | False |
| R1-keep-natural-0731 | — | Soccer player sitting on the ground with a ball in a stadium. | new | False |
| R1-keep-natural-0732 | — | An umpire watching a baseball player bat while the catcher is waiting on the ball. | new | False |
| R1-keep-natural-0733 | — | An office with a laptop, monitor, keyboard, file cabinet and wall clock. | new | False |
| R1-keep-natural-0734 | — | The large building has a bridge built on the side of it. | new | False |
| R1-keep-natural-0735 | — | A cat stands on its hind legs leaning over a bathtub rim. | new | False |
| R1-keep-natural-0736 | — | A train is moving along a track near a steep, wooded area. | new | False |
| R1-keep-natural-0737 | — | A giraffe walking through tall brown,dry brush on a sunny day. | new | False |
| R1-keep-natural-0738 | — | An orange on a fork is cut to resemble a face. | new | False |
| R1-keep-natural-0739 | — | Five pizzas sitting on a counter as toppings are being added. | new | False |
| R1-keep-natural-0740 | — | A boy posing in a stance with a small wooden baseball bat. | new | False |
| R1-keep-natural-0741 | — | Man holding donut on stick and string above woman's covered head. | new | False |
| R1-keep-natural-0742 | — | A cow pulling a cart on a busy merchant filled street. | new | False |
| R1-keep-natural-0743 | — | A brown wooden house with a lush green yard with lots of trees. | new | False |
| R1-keep-natural-0744 | — | Two zebra standing next to each other in a lush green forest. | new | False |
| R1-keep-natural-0745 | — | A rest room with a shelf filled with items above a toilet. | new | False |
| R1-keep-natural-0746 | — | Five white farm animals standing in the field with a man while others look on. | new | False |
| R1-keep-natural-0747 | — | A large giraffe statue is standing outside of a building near a plant. | new | False |
| R1-keep-natural-0748 | — | A large stone clock tower sitting next to a metal fence. | new | False |
| R1-keep-natural-0749 | — | A parade going on in the street while people on the side watch. | new | False |
| R1-keep-natural-0750 | — | A room with all white walls and various pieces of furniture with a television in the corner. | new | False |
| R1-keep-natural-0751 | — | Fans are watching on the sidelines as a man in a baseball uniform has his bat on his shoulders and is ready for a pitch. | new | False |
| R1-keep-natural-0752 | — | Player taking swing at ball with umpire standing behind catcher looking on. | new | False |
| R1-keep-natural-0753 | — | A live tennis match with a large audience and someone about to serve. | new | False |
| R1-keep-natural-0754 | — | A giraffe and a few zebras wander around in their enclosure. | new | False |
| R1-keep-natural-0755 | — | The player is trying to hit the ball during the baseball game. | new | False |
| R1-keep-natural-0756 | — | The surfers are carrying their boards from the lot to the beach. | new | False |
| R1-keep-natural-0757 | — | A man riding a surfboard on a wave in the ocean. | new | False |
| R1-keep-natural-0758 | — | A cat is sitting in a kitchen sink next to a window. | new | False |
| R1-keep-natural-0759 | — | A person jumping a ramp in the air on some skis. | new | False |
| R1-keep-natural-0760 | — | Two zebra standing next to each other on a grassy covered field. | new | False |
| R1-keep-natural-0761 | — | A mattress is on the floor in a brick walled room. | new | False |
| R1-keep-natural-0762 | — | A large white house with a cat sitting in a window. | new | False |
| R1-keep-natural-0763 | — | One by trying to throw a frisbee while another blocks it. | new | False |
| R1-keep-natural-0764 | — | An umpire standing behind a little boy playing catcher at a baseball game. | new | False |
| R1-keep-natural-0765 | — | A man stares at his laptop screen while a woman covers her face. | new | False |
| R1-keep-natural-0766 | — | A small crumb cake in a blue container on a wicker pot holder. | new | False |
| R1-keep-natural-0767 | — | The man is playing a game of soccer on the field. | new | False |
| R1-keep-natural-0768 | — | A barefoot person is waiting to catch a white frisbee in the dark while making weird face. | new | False |
| R1-keep-natural-0769 | — | A statue of a man on a horse and a group of trees with no leaves behind it. | new | False |
| R1-keep-natural-0770 | — | A baseball pitcher is holding his bat upside down and another baseball player is skidding onto home base. | new | False |
| R1-keep-natural-0771 | — | A traffic signal laying in the grass with some yellow tape. | new | False |
| R1-keep-natural-0772 | — | A train is traveling down the tracks in a small area. | new | False |
| R1-keep-natural-0773 | — | A woman laying down on a surf board riding a wave. | new | False |
| R1-keep-natural-0774 | — | An orange and white cat with his head inside a glass. | new | False |
| R1-keep-natural-0775 | — | A boy at a skate park performs a jump in front of others. | new | False |
| R1-keep-natural-0776 | — | Baseball players playing on a field with a protective net behind the batter. | new | False |
| R1-keep-natural-0777 | — | A hitter is swinging a baseball bat with an umpire and catcher behind him. | new | False |
| R1-keep-natural-0778 | — | Two standing zebras and one mounting zebra outside within an enclosure. | new | False |
| R1-keep-natural-0779 | — | There is an old parking meter in front of a retail store. | new | False |
| R1-keep-natural-0780 | — | A young woman riding on a brown house through a course. | new | False |
| R1-keep-natural-0781 | — | A man standing over a kitchen counter behind an open computer screen. | new | False |
| R1-keep-natural-0782 | — | Group of giraffes in a holding cell eating from a high tree. | new | False |
| R1-keep-natural-0783 | — | A brown and white cow with a tag in its ear stares straight ahead. | new | False |
| R1-keep-natural-0784 | — | Two laptop computers and one desktop monitor are sitting on the counter. | new | False |
| R1-keep-natural-0785 | — | A stuffed animal sitting in the grass, with a book in front of it. | new | False |
| R1-keep-natural-0786 | — | The last octave of piano keys on a keyboard with a sound board. | new | False |
| R1-keep-natural-0787 | — | Two men fighting over a white frisbee flying through the air. | new | False |
| R1-keep-natural-0788 | — | Tennis players in shorts standing on opposite sides of a tennis court. | new | False |
| R1-keep-natural-0789 | — | There is no image showing on the screen at this time. | new | False |
| R1-keep-natural-0790 | — | Two giraffes stand in an enclosure with a city in the background. | new | False |
| R1-keep-natural-0791 | — | A bathroom in need of repair has a hole in the wall and insulation showing. | new | False |
| R1-keep-natural-0792 | — | Small boy holds out his hand while a giraffe leans down towards him. | new | False |
| R1-keep-natural-0793 | — | A female tennis player swinging to hit a tennis ball on the court. | new | False |
| R1-keep-natural-0794 | — | Two skiers stand together on a slope, with trees in the background. | new | False |
| R1-keep-natural-0795 | — | A man taking a picture of himself in the mirror in the bathroom. | new | False |
| R1-keep-natural-0796 | — | A person riding a pair of skis down a snowy slope. | new | False |
| R1-keep-natural-0797 | — | Two men jumping in the air across sand to catch a frisbee. | new | False |
| R1-keep-natural-0798 | — | A man about to serve a tennis ball during a match. | new | False |
| R1-keep-natural-0799 | — | A man readies to hit a tennis ball with a racket. | new | False |
| R1-keep-natural-0800 | — | An abundance of giraffes gathered together around a tree with no leaves. | new | False |
| R1-keep-natural-0801 | — | A little girl pointing at a hotdog in the middle of a park. | new | False |
| R1-keep-natural-0802 | — | A child and parent elephant interact in the grassy, sunlit field. | new | False |
| R1-keep-natural-0803 | — | A small seagull walking on the sand with traces of water and small bubbles to the side of it. | new | False |
| R1-keep-natural-0804 | — | A photograph of an outside with numerous things in the scene. | new | False |
| R1-keep-natural-0805 | — | A person is doing a handstand on the back of a horse. | new | False |
| R1-keep-natural-0806 | — | A man sitting on a block of cement next to the ocean. | new | False |
| R1-keep-natural-0807 | — | Two tennis players shake hands at the end of a match. | new | False |
| R1-keep-natural-0808 | — | A person on cell phone with people sitting and standing behind on a sidewalk. | new | False |
| R1-keep-natural-0809 | — | The shower in this bathroom is right next to the toilet. | new | False |
| R1-keep-natural-0810 | — | The insides of the upper part of a toilet are displayed. | new | False |
| R1-keep-natural-0811 | — | A horse grazing in the shade of a tree while another grazes in the background in the open field. | new | False |
| R1-keep-natural-0812 | — | A city street with a traffic light above it under a night sky. | new | False |
| R1-keep-natural-0813 | — | Two refrigerators flank the edge of a stand with several microwaves. | new | False |
| R1-keep-natural-0814 | — | A green and yellow church steeple, containing a clock, placed beside two tall buildings. | new | False |
| R1-keep-natural-0815 | — | A large clock on the corner of the sidewalk near a tree. | new | False |
| R1-keep-natural-0816 | — | A women has a cloth wrapped around her and she is smiling while she is holding something in her hand. | new | False |
| R1-keep-natural-0817 | — | A pug is laying on his back next to an open text book. | new | False |
| R1-keep-natural-0818 | — | A white cat standing next to a black cat in front of a window. | new | False |
| R1-keep-natural-0819 | — | A person is showing a child how to use a frisbee. | new | False |
| R1-keep-natural-0820 | — | People on a wide bricked path with a clock on a building in the distance. | new | False |
| R1-keep-natural-0821 | — | Two giraffe, two zebra, a monkey, and two flamingo are searching for food. | new | False |
| R1-keep-natural-0822 | — | A new cell phone and its box are sitting on a small sink in a bathroom. | new | False |
| R1-keep-natural-0823 | — | A person on a snowboard does a trick in the air. | new | False |
| R1-keep-natural-0824 | — | Messy bed with at least two black dogs and a laptop. | new | False |
| R1-keep-natural-0825 | — | Two cats, one white and brown, one black, laying on a white sheet. | new | False |
| R1-keep-natural-0826 | — | A gray tabby cat sitting at the back tire of a parked yellow and black motorbike. | new | False |
| R1-keep-natural-0827 | — | A washer and dryer combo next to a refrigerator in the mud room. | new | False |
| R1-keep-natural-0828 | — | Two people in a living room are playing a WII game. | new | False |
| R1-keep-natural-0829 | — | A man with curly hair is holding a cell phone to his ear. | new | False |
| R1-keep-natural-0830 | — | A kitchen stove has a large silver pot sitting on it. | new | False |
| R1-keep-natural-0831 | — | A dog and cow staring at each other through a barbed wire fence. | new | False |
| R1-keep-natural-0832 | — | Two men play a game on a Wii console in a living room. | new | False |
| R1-keep-natural-0833 | — | Two seated people are having a dicussion at an organization's meeting. | new | False |
| R1-keep-natural-0834 | — | A child watches as a dog sticks its head into a cake. | new | False |
| R1-keep-natural-0835 | — | Two women are running near each other during a soccer game. | new | False |
| R1-keep-natural-0836 | — | A steam train lets of steam as it travels on the tracks. | new | False |
| R1-keep-natural-0837 | — | Black and white photo of a man catching at Frisbee at a competition. | new | False |
| R1-keep-natural-0838 | — | A blue and gold balcony with a gold clock and flag. | new | False |
| R1-keep-natural-0839 | — | Two zebras and a giraffe are in a dirt lot beyond a pool of water. | new | False |
| R1-keep-natural-0840 | — | A brown clock tower lit up next to a grey sky. | new | False |
| R1-keep-natural-0841 | — | A man dressed up in renaissance clothing talking on a cell phone. | new | False |
| R1-keep-natural-0842 | — | A small dog standing next to a person on a laptop. | new | False |
| R1-keep-natural-0843 | — | Two people climbing up a snowy mountain side with telemarking skis. | new | False |
| R1-keep-natural-0844 | — | Two men are playing a video game at a crowded video game event. | new | False |
| R1-keep-natural-0845 | — | A man sitting next to a fan and a man holding a Nintendo Wii game controller. | new | False |
| R1-keep-natural-0846 | — | A child atop a brown horse with adults on both sides. | new | False |
| R1-keep-natural-0847 | — | Person holding up an uncooked pizza in a room of people. | new | False |
| R1-keep-natural-0848 | — | A man carries a surf board over his head out of the ocean. | new | False |
| R1-keep-natural-0849 | — | They look like they are standing too close together to be throwing a frisbee. | new | False |
| R1-keep-natural-0850 | — | Several people looking at books and magazines at an outdoor zine library. | new | False |
| R1-keep-natural-0851 | — | Several sized scissors are pointing up to an action figure card. | new | False |
| R1-keep-natural-0852 | — | Two men are standing and facing each other outside a building. | new | False |
| R1-keep-natural-0853 | — | A woman smiling next to another smiling woman, holding a Wii remote. | new | False |
| R1-keep-natural-0854 | — | Two boys playing wii in a living room with an older woman cleaning. | new | False |
| R1-keep-natural-0855 | — | Furniture and a piano in a sitting room with a fireplace. | new | False |
| R1-keep-natural-0856 | — | A man swinging a baseball bat at a ball on a field. | new | False |
| R1-keep-natural-0857 | — | Elevated view of a city passenger train stopped at a platform. | new | False |
| R1-keep-natural-0858 | — | Several people are in a living room as a boy wearing brown and black holds a remote control. | new | False |
| R1-keep-natural-0859 | — | A man washes his hands in a barrel beside an outhouse on a wooded trail. | new | False |
| R1-keep-natural-0860 | — | A room has an old television set and a grand piano in it. | new | False |
| R1-keep-natural-0861 | — | A children's section of a library with stuffed animals on the bookshelves. | new | False |
| R1-keep-natural-0862 | — | A bathroom filled with a white toilet next to a tub. | new | False |
| R1-keep-natural-0863 | — | A woman wearing a blue curly wig talking on a phone. | new | False |
| R1-keep-natural-0864 | — | Woman in hospital bed with family surrounding her and a child laying with her. | new | False |
| R1-keep-natural-0865 | — | A dog hanging out the window of a two-story home. | new | False |
| R1-keep-natural-0866 | — | A woman swing a bat at a ball, there is a man behind her acting as catcher. | new | False |
| R1-keep-natural-0867 | — | A sink with an open style medicine cabinet with mirror above it. | new | False |
| R1-keep-natural-0868 | — | A woman holding food wrapped in paper up to her mouth. | new | False |
| R1-keep-natural-0869 | — | A woman stands at a stove stirring ingredients in a skillet on a back burner. | new | False |
| R1-keep-natural-0870 | — | Partial view of a laptop with a desktop computer in background. | new | False |
| R1-keep-natural-0871 | — | Man and woman sitting looking out a window during a morning trip. | new | False |
| R1-keep-natural-0872 | — | A dog being teased with a half eaten slice of pizza. | new | False |
| R1-keep-natural-0873 | — | Two adult elephants walk with a smaller elephant through tall, brown grass. | new | False |
| R1-keep-natural-0874 | — | Some of the people ar standing, some are sitting. Most are male. | new | False |
| R1-keep-natural-0875 | — | Men are looking at their phones while standing in a crowd. | new | False |
| R1-keep-natural-0876 | — | A kid standing on a grass covered field near a frisbee. | new | False |
| R1-keep-natural-0877 | — | A train pulls into a train station on an overcast day. | new | False |
| R1-keep-natural-0878 | — | A black cat, and a black and white cat sleep on a bed. | new | False |
| R1-keep-natural-0879 | — | Two adult men in front of a television playing a videogame. | new | False |
| R1-keep-natural-0880 | — | A man sits on a ledge and talks on a cell phone. | new | False |
| R1-keep-natural-0881 | — | A baseball game in progress with focus on the batter in the middle of a swing. | new | False |
| R1-keep-natural-0882 | — | The boy smiles as he holds a video game remote in his hand. | new | False |
| R1-keep-natural-0883 | — | A giraffe on on a sunny day with a fence in the background. | new | False |
| R1-keep-natural-0884 | — | People are walking on a street with shops and a clock. | new | False |
| R1-keep-natural-0885 | — | A man who is on a snowboard going down a hill. | new | False |
| R1-keep-natural-0886 | — | A round clock with roman numerals hanging on the side of a building. | new | False |
| R1-keep-natural-0887 | — | A woman presses her hands together while standing atop a surfboard. | new | False |
| R1-keep-natural-0888 | — | A young boy and a woman play tennis while others watch. | new | False |
| R1-keep-natural-0889 | — | Kitchen sink with a toaster and scrub brush next to it. | new | False |
| R1-keep-natural-0890 | — | A hot dog and a tall coke were purchased for lunch. | new | False |
| R1-keep-natural-0891 | — | A huge train is on a railroad and won't be moving soon. | new | False |
| R1-keep-natural-0892 | — | Small child about to take a bite of her breakfast food. | new | False |
| R1-keep-natural-0893 | — | The metro train has yellow painted on the front of it. | new | False |
| R1-keep-natural-0894 | — | The orange trains are on tracks leading away from the city. | new | False |
| R1-keep-natural-0895 | — | A glass case with cell phones and people looking at them. | new | False |
| R1-keep-natural-0896 | — | A blue and silver train riding down train tracks near an empty field. | new | False |
| R1-keep-natural-0897 | — | A man leaning against a metal railing over the water taking a picture with his phone. | new | False |
| R1-keep-natural-0898 | — | Black and white picture of men shaking hands near other men. | new | False |
| R1-keep-natural-0899 | — | Man standing in a subway station holding his cellphone up to his face. | new | False |
| R1-keep-natural-0900 | — | Dad is giving him his first surfing lesson in the calm water. | new | False |
| R1-keep-natural-0901 | — | A woman in black taking a picture of herself in a mirror. | new | False |
| R1-keep-natural-0902 | — | A woman using her headphones, in a black and white photo. | new | False |
| R1-keep-natural-0903 | — | A dog hanging out of a window next to a cat. | new | False |
| R1-keep-natural-0904 | — | A black cat in a big empty room with a big window. | new | False |
| R1-keep-natural-0905 | — | A public bathroom with tiled walls and a bright orange sink counter. | new | False |
| R1-keep-natural-0906 | — | A large body of water with a white bridge in the background. | new | False |
| R1-keep-natural-0907 | — | A cat posing for a picture with a can drink and remote control. | new | False |
| R1-keep-natural-0908 | — | A cat sleeps in a bed with it's legs hanging out. | new | False |
| R1-keep-natural-0909 | — | Kids are peering over a fence as a train rolls by. | new | False |
| R1-keep-natural-0910 | — | First baseman watching the pitcher wind up to throw the ball. | new | False |
| R1-keep-natural-0911 | — | A pizza with many different toppings on it on a pizza pan. | new | False |
| R1-keep-natural-0912 | — | A man cooking sea food on an open grill with fire. | new | False |
| R1-keep-natural-0913 | — | Two men in white robes speaking to two women in a building. | new | False |
| R1-keep-natural-0914 | — | A dog is sitting in the middle of a home office area. | new | False |
| R1-keep-natural-0915 | — | Several animals grazing in a field including a zebra and a wildebeast. | new | False |
| R1-keep-natural-0916 | — | A passanger train stopped on the tracks at a train station. | new | False |
| R1-keep-natural-0917 | — | A young boy playing baseball catching a ball in the outfield. | new | False |
| R1-keep-natural-0918 | — | One cat is laying in the floor, and the other is standing. | new | False |
| R1-keep-natural-0919 | — | A baby elephant chews on the wooden fence of his habitat. | new | False |
| R1-keep-natural-0920 | — | Mid-air shot of men playing sports indoors in front of an audience. | new | False |
| R1-keep-natural-0921 | — | The entrance to the hallway of a building with a clock above. | new | False |
| R1-keep-natural-0922 | — | A man has built a robot out of a cell phone. | new | False |
| R1-keep-natural-0923 | — | A small dog curled up and sleeping next to a person on a bed. | new | False |
| R1-keep-natural-0924 | — | A small white dog standing in a living room filled with furniture. | new | False |
| R1-keep-natural-0925 | — | An adorable little girl standing on a pier next to two other women. | new | False |
| R1-keep-natural-0926 | — | Two elephants cross trunks as they stand in the grass and dirt. | new | False |
| R1-keep-natural-0927 | — | Two horses stick their heads over a fence along side a dirt road. | new | False |
| R1-keep-natural-0928 | — | An image of some baseball players in front of some money. | new | False |
| R1-keep-natural-0929 | — | A giraffe standing on a grassy area enclosed by a wooden gate. | new | False |
| R1-keep-natural-0930 | — | A guy posing by a wall before a tall clock tower. | new | False |
| R1-keep-natural-0931 | — | Two people pushing a green cart down the middle of a street. | new | False |
| R1-keep-natural-0932 | — | The very tall brick building has a clock on the side. | new | False |
| R1-keep-natural-0933 | — | A dog holding a Frisbee in the grass, while laying down. | new | False |
| R1-keep-natural-0934 | — | A girl is playing an interactive game on the television set. | new | False |
| R1-keep-natural-0935 | — | A person taking a pic on their smartphone of two people. | new | False |
| R1-keep-natural-0936 | — | A man has a hot dog with relish shoved half way into his mouth. | new | False |
| R1-keep-natural-0937 | — | A dog on a leash is sitting in front of cattle. | new | False |
| R1-keep-natural-0938 | — | Amazing picture of various individuals having a not too bad time. | new | False |
| R1-keep-natural-0939 | — | Two cows sitting on a field with a lighthouse in the background. | new | False |
| R1-keep-natural-0940 | — | The plow is on the train while the train is parked on the tracks. | new | False |
| R1-keep-natural-0941 | — | A cat touches a TV with a program playing on it. | new | False |
| R1-keep-natural-0942 | — | Some cattle are grazing on the grassland on a cloudy day. | new | False |
| R1-keep-natural-0943 | — | A hand holding a black remote control in the palm of a hand. | new | False |
| R1-keep-natural-0944 | — | A full view of a bathroom area with things around it. | new | False |
| R1-keep-natural-0945 | — | A large group of men are in a line on horses. | new | False |
| R1-keep-natural-0946 | — | Three men sitting at a booth in a restaurant and one man in the middle is looking at his cellular phone. | new | False |
| R1-keep-natural-0947 | — | The young man is walking around and using his cell phone. | new | False |
| R1-keep-natural-0948 | — | A professional tennis match with a woman whose racquet is back and a ball in mid-air. | new | False |
| R1-keep-natural-0949 | — | A Nintendo Wii break puts a smile on the game player. | new | False |
| R1-keep-natural-0950 | — | Two people laying on surfboard on a wave in the water. | new | False |
| R1-keep-natural-0951 | — | Man using video game control in living area with decorated wall. | new | False |
| R1-keep-natural-0952 | — | An old house with a wooden fence is next to an alley. | new | False |
| R1-keep-natural-0953 | — | A clay sculpture bust of a man is above a cat with tied with strings between two clay hands. | new | False |
| R1-keep-natural-0954 | — | A traffic light under a street light under a gray sky. | new | False |
| R1-keep-natural-0955 | — | Cozy modern living room with a large entertainment and game system. | new | False |
| R1-keep-natural-0956 | — | A woman with lots of eye shadows and a tie on. | new | False |
| R1-keep-natural-0957 | — | A man walking behind a large elephant on a dirty field. | new | False |
| R1-keep-natural-0958 | — | Two herons standing on a muddy bank by a small body of water. | new | False |
| R1-keep-natural-0959 | — | Two adult giraffes and a giraffe calf in front of a rock wall. | new | False |
| R1-keep-natural-0960 | — | An older man in a gray suit standing next to a woman. | new | False |
| R1-keep-natural-0961 | — | A narrow street is surrounded by some tall buildings underneath a cloudy sky. | new | False |
| R1-keep-natural-0962 | — | Men talking on their cell phones in a crowded public space. | new | False |
| R1-keep-natural-0963 | — | A square stone tower with arched windows, a clock, and turrets. | new | False |
| R1-keep-natural-0964 | — | A white and green train traveling past lots of green grass and trees. | new | False |
| R1-keep-natural-0965 | — | Two young boys in front of a television playing a video game. | new | False |
| R1-keep-natural-0966 | — | Young woman and young girl together in room playing Nintendo wii. | new | False |
| R1-keep-natural-0967 | — | A batter, catcher and umpire in batting stance with bullpen in background. | new | False |
| R1-keep-natural-0968 | — | A clock mounted to the side of a building next to Olympic rings. | new | False |
| R1-keep-natural-0969 | — | Two horses with are walking on the mountain while carrying items. | new | False |
| R1-keep-natural-0970 | — | A girl sitting in the middle of a bed on the sheets. | new | False |
| R1-keep-natural-0971 | — | A model train set up in an outside area and decorated to look realistic. | new | False |
| R1-keep-natural-0972 | — | A view from the floor of a room with many carpet samples. | new | False |
| R1-keep-natural-0973 | — | Several colorful images are arranged in a three by three grid. | new | False |
| R1-keep-natural-0974 | — | A man biting into a slice of pizza at a pizza parlor. | new | False |
| R1-keep-natural-0975 | — | The mirror image of the dog and man's leg is shown. | new | False |
| R1-keep-natural-0976 | — | Musically instruments and a computer in the corner of a room. | new | False |
| R1-keep-natural-0977 | — | A small brown and white bull dog standing over a frisbee in a park. | new | False |
| R1-keep-natural-0978 | — | A little boy swinging a baseball bat to try to hit a ball. | new | False |
| R1-keep-natural-0979 | — | A hot dog with lots of toppings printed on a paper. | new | False |
| R1-keep-natural-0980 | — | A cart filled with boxes next to a large bamboo basket. | new | False |
| R1-keep-natural-0981 | — | A man laying on the road next to a baseball bat and other items. | new | False |
| R1-keep-natural-0982 | — | A number of people dressed in business attire at a conference. | new | False |
| R1-keep-natural-0983 | — | A man who is holding a Frisbee about to throw it. | new | False |
| R1-keep-natural-0984 | — | A dog jumps high in the air to catch a Frisbee. | new | False |
| R1-keep-natural-0985 | — | A bunch of people sitting and standing around in a room. | new | False |
| R1-keep-natural-0986 | — | People are being served at a banquet by women in a white uniform. | new | False |
| R1-keep-natural-0987 | — | A chocolate cake with plastic blocks and a candle on it. | new | False |
| R1-keep-natural-0988 | — | Traffic drives down a street at night near an intersection with a green traffic light. | new | False |
| R1-keep-natural-0989 | — | A guy is snowboarding on a half pipe with a crowd looking on him. | new | False |
| R1-keep-natural-0990 | — | An elephant has a basketball in his trunk lifting it toward a hoop as people sit in a stadium and watch. | new | False |
| R1-keep-natural-0991 | — | A refrigerator awkwardly sits out of place in a cluttered kitchen. | new | False |
| R1-keep-natural-0992 | — | A blurry photo of a street and its details is take in the sunlight. | new | False |
| R1-keep-natural-0993 | — | An old dilapidated room with with a variety of items inside. | new | False |
| R1-keep-natural-0994 | — | A calender hangs on the way of a white cabinet kitchen. | new | False |
| R1-keep-natural-0995 | — | A large elephant with tusks and smaller elephants standing in a large green field together. | new | False |
| R1-keep-natural-0996 | — | A small group of people playing on grass with a disc. | new | False |
| R1-keep-natural-0997 | — | Surfboards displaying the flags of countries are propped against a wall. | new | False |
| R1-keep-natural-0998 | — | A kitchen with an island which includes a dishwasher, a stove, cabinets, a vent and two windows. | new | False |
| R1-keep-natural-0999 | — | A roller blade rider practices jumping over an obstacle on the path. | new | False |
| R1-keep-negative | — | Bright tones, overexposed, static, blurred details, subtitles, style, works, paintings, images, static, overall gray, worst quality, low quality, JPEG compression residue, ugly, incomplete, extra fingers, poorly drawn hands, poorly drawn faces, deformed, disfigured, misshapen limbs, fused fingers, still picture, messy background, three legs, many people in the background, walking backwards | new | False |
| R1-keep-empty | — | "" (empty string) | new | False |
