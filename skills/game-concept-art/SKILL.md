---
name: game-concept-art
description: Make, check and repair paintings that a 3D model, a sprite or an icon can really be built from, and keep a whole game in one style. Use it whenever characters, creatures, vehicles, weapons, props, buildings, icons or textures shall be designed or "drawn first", for concept art, character sheets, turnarounds, an art bible or a choice of styles. Also for pictures that exist already, when front, back, left and right do not match, when "my modeller can't build from this", or when somebody says "it looks like five different games", "a bit more cartoony", "what should the hero look like?". Covers image models, prompts, checks, cost caps and rights. Building the model is game-blender-characters or game-blender-props, menus and HUD are game-ui.
---

# Concept art one can build from

A concept here is a working drawing, not a mood picture. Its reader is the person, agent or program that builds the
thing, and whatever the picture leaves open, that reader has to invent. Image models paint beautiful single pictures.
They do not know that the second picture should show the same object, that a knee has to bend, or that the player will
look at the figure from above at the size of a thumb. That knowledge is your part of the work.

Everything here was learned on one game: about 30 figures with four views each, 40 props, 20 weapons, a few hundred icons
and portraits, some 500 bought pictures, most of it then modelled by us. Numbers are from there unless a source is named.
The game was seen from above in a painted, slightly cartoonish style; where that matters, the text says so.

## How one recognises good work

- Black, without a name, at the size it has in the game, one still tells it from the rest of the cast.
- Beside the style anchor it looks as if the same hand had painted it: same proportions, edges, amount of detail.
- For every shape the builder can say where it begins, how thick it is, what holds it, and what lies behind it.
- The views agree, or a note says which one wins where they do not.
- Nobody has to guess what is colour and what is light: the light is flat.
- Beside each picture lie prompt, references, model, date and price.

## Before the first picture: four questions

1. **From where does the player see it, and how large?** Read the camera out of the game or agree on it: distance, field
   of view, pitch, screen height. Height in pixels = screen height x size x cos(pitch) / (2 x distance x tan(vertical
   field of view / 2)). With our camera (15.6 m, steep) a man was about 110 pixels high in 1080p and one saw mostly head,
   shoulders and back. So design there first: crown, shoulders, back, roof, lid. For a side-scroller it is the profile,
   for a third person camera the back, for a racing game the rear of the car. **First person** turns it round: things come
   up to the player's face at their own eye height. There a head fills the screen, the open mouth is seen inside, hands and
   claws are the largest thing in the picture, a giant is mostly belly and chin from below. So plan close-ups of head, open
   mouth and hands, and draw the player's own hands and what they hold as separate things (section 9).
2. **What is the picture for?** The demands differ:

   | Use | What counts most |
   |---|---|
   | Somebody models it (by hand or script) | views that agree, visible joints, one readable edge per part |
   | An image-to-3D generator eats it | same pose and height in all views, plain background, no thin parts, no shadow: every flaw becomes geometry |
   | It is the final asset (icon, portrait, sprite, sky) | size check, real transparency, a family look |
   | It shall win somebody for a mood | composition and light. Label it "mood" and never hand it to a builder |

3. **Who decides about taste?** The owner, by looking at samples, not you by reading an adjective.
4. **What may it cost, and may generated pictures be used at all?** Total, cap per piece, whose key, what the shop or
   publisher demands. See [references/services-and-cost.md](references/services-and-cost.md) and
   [references/rights.md](references/rights.md).

## The way

### 1. Choose the style on real samples
Paint **one** figure of the game in three clearly different styles, same pose, same background. Put them side by side,
once large and once at game size on the game's floor colour. Let the owner point. Ask what they like in the chosen one,
and what they would take over from the others. "A bit more cartoony" then turns into something you can write down: heads
and hands larger, fewer and bigger details, thicker edges.

Correct the chosen picture until the owner says yes. This picture is the **anchor**. It goes to every later order as a
reference, and every result is laid beside it. Words alone do not hold a style, because each order interprets them afresh.

### 2. Write the art bible
One to three pages, readable in five minutes, because twenty makers will really read that and nothing longer. Rules with
their reason, one table row per thing, and a list of questions before acceptance. How to write it, with a template to
fill in: [references/art-bible.md](references/art-bible.md).

### 3. One figure through the whole pipe first
Take one figure from painting to finished, moving model in the game before you order the rest. We ordered the cast first
and learned only while building what a modeller misses, so the same contradictions stood in thirty sets instead of one.
Afterwards correct bible and prompts, then order in numbers.

### 4. The main view first, alone
For a figure that is the front, for a racing car the rear: the view on which the design hangs. Order it alone, judge it, correct
it. The other views are made **from the accepted one**, so an error in it costs four pictures. (Below it is called the front.)
Prompts to copy: [references/prompts.md](references/prompts.md). What each order contains:

- whole object, 85 to 90 % of the picture's height, air on all sides
- one flat neutral grey (#808080), no floor, no shadow, no rim light, no bloom, no text
- seen straight on at chest height, as little perspective as possible
- soft even light, because painted light ends in the colour of the model and then shines from the wrong side
- figures: A-pose, straight arms 40 to 45 degrees out, empty hands, palms to the thighs, fingers a little apart, feet
  shoulder-wide and visible, air under the arms and between the legs
- closed solid shapes, nothing thinner than about 1 % of the height; hair, fur, flames, smoke as sculpted masses
- things carried in the hand are separate pictures (one can then swap them, and the hand stays visible)

Two or three attempts per figure are normal. Correct a nearly good picture instead of rolling again: send it back as a
reference with "this is the exact design to correct, keep face, proportions, costume" and name one or two changes.

### 5. The other views from the accepted front
Attach the accepted front first, then the anchor (`imagegen.py` does it in this order: the job's own pictures, then the
common ones), so that "image 1" in the prompt is the design. Ask for one view per order, and say: same figure, same pose, same size
in the picture, same costume. Name sides by the figure **and** by the picture: "its own left side, the nose points to the
LEFT edge of the picture". "Left view" alone means the figure's left to one model and the picture's left to another.
For the back describe what one sees there (back of the hood, the pack, the closed back plate). If you only ask for "the
back", you may get the front once more with the face taken out.

How many views: figures 4. Vehicles rear, one side, three-quarter, top, and the front only if the player ever sees it; the driver is a
figure of its own. Weapons and flat things broad side + edge. Props front + three-quarter (turned 35 degrees, seen
20 to 25 degrees from above), a back only if it differs and is ever seen. Buildings front + three-quarter + a roof picture if the
camera looks down.

### 6. Measure, then look

```
python scripts/turnaround_check.py art/cast/* --sheet check.png        (--object for things without arms and legs)
```

It reports background, margins, shadow, height per view, how far outlines cover each other, at which height the same
colour band lies, air under arms and between legs, lean. A backdrop with vignette, halo or floor shadow is modelled and taken away
first; if the figure still cannot be told from it, that view is named NOT MEASURED and left out. On the sheet everything taken for
backdrop is darkened: look there first whether the outline is right, all numbers hang on it.
Do not expect perfect values. This is what our **accepted** sets had:

| | middle value | worst tenth | what to do |
|---|---|---|---|
| height of the figure, largest difference between views | 2.8 % | over 9 %, once 23 % | scale all views to the same height, always |
| front and mirrored back share of their outline | 89 % | under 83 % | the front wins |
| left and mirrored right share | 86 % | under 80 % | keep the better one, use it mirrored for both |
| belt, hem, knee: height in the side view against the front | 3 % (the method alone reads 2 to 4 % on faultless pictures) | over 6 % | above 5 % measure it on the yellow lines, then move the rows or order again |
| head to feet: lean of left against right | 2.5 % of the height | over 5 % | believe one side view, not the average |
| widest gap between arm and body | 10 % | under 6.4 % | under 8 % order again (nine of our 29 lay below that) |

Only 4 of 30 sets had no remark at all, and good models were built from the others. The numbers say where you have to decide;
they do not say "throw it away". Order again when the pose cannot be built from, when two views show two different things,
or when a view lies beyond the worst tenth above and neither mirroring nor moving rows helps (rule of thumb).

Much of it can be repaired without a new picture, also on pictures somebody else made:

```
python scripts/fix_views.py art/cast/diver                                       compares the two side views, writes nothing
python scripts/fix_views.py art/cast/diver --out art/fixed/diver --side left --move left 0.27=0.27 0.42=0.36 --light 0.6
```

Backdrop to flat grey, equal height, soles on one line, the better side mirrored for the other, rows moved to the front's heights,
painted light pressed together. It cannot turn a pose, free an arm or take the front's belly off a back view; that is an order.

Then look at full size, because the numbers do not see any of this: hands and feet (count), eyes, what the back shows,
how often an emblem exists, whether a strap begins and ends somewhere, whether left and right things stayed on their side.

### 7. Look at the whole cast at game size

```
python scripts/cast_sheet.py cast.png art/cast/*/front.png --distance 12 --vfov 40 --pitch 50 --metres 1.8 --grounds 5a7d3c,c9b98a
```

Colour on the game's real floor colours, grey values, black shapes, and the pairs with the most similar shape. Do it after
every fifth figure: a new figure that is fine alone can be the third wide hat in the row. If two are alike, change the one big
idea of one of them, not its colour; colour is what light, fog and colour-blindness take away first.
With a high camera a front view says little. As soon as a rough model exists, feed the sheet with renders from the real camera.

### 8. Write the note for the builder
Ten lines beside the pictures. This is the cheapest correction there is, and the one that is mostly forgotten:

```
Which view wins:   front over side over back. Left view, mirrored, also for the right.
Known contradictions: the badge exists once, on the figure's left chest. The lantern in the back view hangs too low, front counts.
Sizes:             1.70 m without hat, head 1/6 of the height.
Parts:             coat (skirt open at the sides), pack, belt with pouch, scarf. Pack and pouch are separate.
Materials:         waxed cloth, brass, leather, glass (glows)
Invented by you:   sole of the shoe, inside of the hood, top of the pack (no view shows them)
Moves:             elbows and knees bend, the scarf swings, the pack is stiff
```

### 9. Extra pictures only where they carry
Next to the four views these were worth their few cents, others not:

- **Head enlarged and sharpened**, for bare faces the player sees close up (menu, dialogue, victory screen). In a picture of 1536
  pixels the face has only 100 to 150. For helmets, hoods and small background figures it is wasted.
- **The open mouth and the hands**, for a creature that comes close in first person or in a cut scene: teeth, gums, tongue, throat are in none
  of the four views, and the builder has to invent them otherwise. (Ordered by a tester of this text, not by us.)
- **The top** (head, shoulders, back; roof, lid), when the camera looks down. No normal view shows it. Order it as a paint-over of
  a render of the rough model, see the prompts file.
- **A height map** of a face or an ornament, painted from the accepted view, when somebody sculpts from it.
- **A material plate**, when the same cloth, metal or wood appears on many things.

We left out, and did not miss: more than four angles of a figure (each one brings its own contradictions), exploded views,
and sheets with several views in one picture (each view then gets a fraction of the pixels). Untested by us: views painted
together in one 4K picture may agree better than single ones. With a model that paints 4K that is worth one trial.

### 10. Hand over
Folders so that a script finds everything: `<group>/<name>/front.png`, `back.png`, `left.png`, `right.png`, for weapons
`front.png` and `side.png`, for props `front.png` and `threequarter.png` (a vehicle's rear is `back.png`); beside them the note and the prompt; rejected ones in
`_rejected/`, never among the good ones, because the next builder takes what lies there. One contact sheet per group.
Stay reachable: the first builder will ask, and the answers belong into the note, not into the chat.

## Ordering many pictures

```
python scripts/imagegen.py jobs.json          looks only: what is missing, which picture is image 1, 2, 3, what will it cost
python scripts/imagegen.py jobs.json --buy --provider openai --model MODEL --key-file KEYFILE --ledger spend.jsonl --cap 5 --cap-name 0.5
```

Nothing is bought without `--buy`. Pictures that exist are kept and listed; `--again cast/baker/back.png` buys that one again and puts the old one
into `_rejected/`. A job with `"alone": true` goes out with its own pictures and prompt only, without common style and anchor: for a
sharpened head, a height map, a paint-over. One cost log for all lists of an owner, because the cap counts what stands in it. The cap is held by the script, not by good intentions: several programs share one log, and
an order in flight counts as spent. The owner names the key file; do not search for one. Buy one picture first and compare log and bill.
With 4 views, 2 attempts for the front and one correction a figure cost us 0.30 to 0.60 dollars. So the pictures are the cheap
part; the hours of building after a wrong picture are the expensive one. Save on thoughtless re-rolls, not on the check.

## Decisions and their reasons

| Decision | Reason |
|---|---|
| Repair by image work before ordering again | It keeps what the owner loves, costs nothing, and the order that is still needed gets smaller |
| Edit instead of a new picture as soon as something is accepted | A new roll changes everything you had already approved |
| One change per edit, two at most, and repeat what stays | With five wishes the model repaints the figure |
| Say what is there, not what is absent | "No horns" puts horns into the prompt; a few short exclusions at the end are fine (background, text) |
| Reference pictures get a job each: "image 1 is the design, image 2 only the style, do not copy its helmet" | Otherwise the anchor's helmet turns up everywhere |
| Solve hard anatomy in the design: gloves, closed shoes, mittens, wheels | Bare feet with the right number of toes took three attempts, a boot takes one |
| Accent colour 5 to 10 % of the surface, near head and shoulders, one colour per figure | The eye finds it at game size; more makes the figure one coloured patch |
| Reserve colours in the bible (for example red = danger) | Decoration in the signal colour takes the signal's meaning away |
| Asymmetry only as a decision (one shoulder, one pouch) | Symmetrical things are built once and mirrored; asymmetry also changes sides between the views |
| Light areas on dark figures | At game size a dark figure on a dark floor is a hole. Compare the share of nearly black surface with a figure that reads well |

## Traps

| One sees | Cause | Cure |
|---|---|---|
| Grey triangles painted beside the body | The prompt asked for "clear grey triangles under the arms" and was taken at its word | Describe what one sees: "the plain background is visible between each arm and the body" |
| Back view shows ribs, emblem or hood opening of the front | "Same figure from behind" with the front attached | Describe the back in positive words. **The check praises this picture** (92 % outline, no shift), only your eyes find it |
| Figure larger or smaller in one view | Each view is painted anew and fills its own frame | Scale to equal height before any comparison |
| Emblem on the chest in front *and* side view, facing the viewer | The painter turns ornaments towards the viewer | Note: "exists once, position as in the front view" |
| Buckle, scar, pouch changes sides | Left and right of figure and picture mixed up | Name both; or make it symmetrical; or let the front win |
| Hands are wrong again and again | Whole hands are 40 pixels wide in the picture | Fingers slightly spread, palm turned a little to the viewer; or gloves; or accept, note "five fingers" and let the builder do it |
| Arms cannot be freed from the body | Arms hang 15 to 25 degrees, sleeves touch the coat | Correct with "arms 45 degrees out"; wider canvas; slim sleeves. Our redrawn ones went from 2 to 7 % gap to 10 to 24 % |
| Skirt or robe turns to rubber when walking | No slit, legs invisible | Slits at both sides, or decide on a floating figure. Do it in the painting, not in the rig |
| Hat brim or shoulder carries a strip of wrong colour on the model | The painting looks slightly from above, so the rim shows the top | Note it for the builder; paint the top separately |
| Model looks lit from the left for ever | Light painted into the picture | "Soft even light" in the order; flatten the values before projecting |
| Paint-over of a render shows a new creature that fits nothing | The concept was attached beside the render | For paint-overs attach **only** the render |
| Eyes hidden from the game camera | Hood and brim were judged from the front | Look at it from the real camera while it is still clay: lift the brim, light up the eyes or the lining |
| The style drifts (we avoided it this way and never had it) | The last picture serves as the reference for the next | Always attach the anchor itself; the last result only if it is the thing being corrected |
| Everything beautiful, nothing recognisable | Detail everywhere | One big idea per thing, enlarge it 15 to 25 %, leave calm surfaces between ornaments |
| A detail in the wrong tone (a noose in a tree of a game that jokes) | The bible described the look, not the humour | One line in the bible: what is funny here, what is never shown |

## What each check does not see

- **Outline and height numbers**: a wrong content in the right outline (the front as the back), badges, fingers, depth.
- **Colour bands**: they compare the mean colour of each row. Whatever only one view shows (face, visor, arm in front of the belt)
  moves them: faultless made-up sets read 2 to 4 %. Up to 5 % says nothing, and near the head of a back view not even more does.
- **The cut-out**: a black figure that sinks into a black corner has no outline there, for us as for the script.
- **Black shapes**: two figures that differ only on their surface, and everything that a camera from above hides.
- **Your own eye after twenty pictures**: it gets used to things. Show the sheet to somebody who has not seen it, without explaining.
- **None of them**: whether it can be moved. Lift an arm in your mind, take a long step: what tears, what pierces what?

## Never found out

- Whether a turnaround from a video or multi-view model is more consistent than single edits. We only made single edits.
- Whether a different model would have needed fewer corrections; we worked with two and did not compare them on the same orders.
- How the texts here do in a purely flat 2D style. The parts on views, scale and joints then matter less, the ones on camera,
  anchor and size check should hold.

## Where to read on

| When | File |
|---|---|
| You write or repair the style rules, or let the owner choose | [references/art-bible.md](references/art-bible.md) |
| You write an order: front, views, correction, weapon, prop, head, height map, top, portrait, icon, plate, scene | [references/prompts.md](references/prompts.md) |
| You judge a picture with a builder's eye, or decide between contradicting views | [references/for-the-builder.md](references/for-the-builder.md) |
| You need repeating textures, icon families, portraits, interface frames | [references/plates-and-icons.md](references/plates-and-icons.md) |
| You choose a service, size, quality, cap | [references/services-and-cost.md](references/services-and-cost.md) |
| The game will be sold or shown publicly | [references/rights.md](references/rights.md) |

Scripts (Python 3.9 or newer with numpy, Pillow, scipy; `imagegen.py` needs only Pillow; `-h` explains each one, and none writes a file you did not
name; `evals/make_test_pictures.py FOLDER` paints a good, a faulty and a moody made-up turnaround to try them on):
`turnaround_check.py` do the views agree · `fix_views.py` repair them as far as image work goes · `cast_sheet.py` the cast at game size, look-alikes ·
`imagegen.py` order lists with cost log and cap · `tile.py` make a plate repeat.

Neighbours: `game-director` (samples, bar, order of work), `game-blender-characters` and `game-blender-props` (building),
`game-rigging-animation`, `game-levels-lighting`, `game-ui` (cutting out, nine-slice, icon check at real size).
