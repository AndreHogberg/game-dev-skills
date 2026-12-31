---
name: game-blender-characters
description: Builds finished game characters and creatures by script and Blender - from paintings, or from one sentence, to a sculpt, a living face, hands that close, hair, fur, clothes, a game mesh, painted textures and checks from the real game camera; also small low-poly villagers. Use it when somebody says "make my hero in 3D", "turn this drawing into a model", "the face looks dead", "the hands look wrong", "the hair looks like a helmet", "from above you can't tell the enemies apart", or wants an enemy, animal or villager. Not for weapons, furniture and houses (game-blender-props), or skeletons and clips (game-rigging-animation).
---

# Characters and creatures, sculpted by script

![an old beekeeper lady made with this kit, from one sentence](scripts/example/beekeeper.jpg)

## What good looks like

1. In the game, at the size and from the angle the player really has, one knows in a second **who it is and where its front is**, from all four sides, also in black, also in a crowd of its kind.
2. Beside the concept painting, at the same size, it is *the same person*, not a decent model of a similar one.
3. The face looks at somebody. It is uneven, has the right age, and its eyes can be seen from the game's camera.
4. The clay is good without any paint: large clear forms, quiet areas between them, planes instead of balloons.
5. Cloth hangs from where it is held, hair is made of locks with a direction, and every hem has a thickness.
6. In motion nothing tears, no lining flashes, no bare trousers stand in front of a skirt. Hands make a fist, and sit on the right arm.
7. The surface looks painted, or real, or clean, as the style of the project wants, but never like plastic with noise.

Beauty in a close-up from the front is the trap: it is easy to reach, and players hardly ever see that picture.

## Before you begin

Find these answers in the project or measure them; ask only for what cannot be found.

| Question | Why |
|---|---|
| **Camera**: degrees down, distance, *vertical* field of view, lines of the picture. And the closest view (menu, dialogue)? | decides size of every form, triangles, texture |
| **Concept**: front, back and sides, straight on? | then you can measure. If there is none at all: step 1b |
| **Style**: art bible, or one accepted figure | the numbers for faces and colours below come from a hand-painted, slightly cartoony look |
| **Rig**: which skeleton, which part names, how does cloth move? | the cut of the mesh cannot be repaired after the bake |
| **Neighbours**: who else is on the screen, on which floors? | decides outline and brightness |
| **Engine**: units, front, green channel of normal maps, packing of the maps | wrong once, wrong for all |

    pixels per metre = lines / (2 × distance × tan(vertical field of view / 2))
    height of a standing figure on the screen = its height × pixels per metre × cos(degrees down)

15 m, 36 degrees, 1080 lines: 111 pixels per metre. From 50 degrees above, a person is then 130 pixels high. Three pixels, 3 cm, are the smallest form that counts there.
The owner has no numbers yet? Take a row, **say so**, and measure as soon as the game runs. The rows are usual values, not measured ones; the last columns are reckoned from them:

| kind of game | down | distance | field of view | pixels per metre | person of 1.75 m on 1080 lines |
|---|---|---|---|---|---|
| farming, building, tactics from above | 45° | 16 m | 35° | 107 | 132 px |
| action from above | 50° | 15 m | 36° | 111 | 125 px |
| from the side, platform | 0° | 12 m | 30° | 168 | 294 px |
| over the shoulder | 10° | 3 m | 50° | 386 | 665 px |
| choice of figure, victory | 0° | whole figure fills the height | | 500 | 880 px |
| dialogue, head and shoulders | 0° | .75 m fill the height | | 1440 | only the head counts |

On a phone the same picture is some 7 cm high: 130 of 1080 lines are 8 mm. Forms larger, colours fewer, faces only in the dialogue.

## Two ways: choose now

| | short way | long way |
|---|---|---|
| for | never seen larger than some 150 pixels: villagers, crowds, background; low-poly style | anything with a menu, a dialogue, a camera over the shoulder, or paintings it has to match |
| how | rings laid straight as game mesh, colour from one tiny texture for all, no sculpt, no bake | sculpt → game mesh → bake → paint: the nine steps below |
| size | up to 3,000 triangles | 8 to 70 thousand |
| effort, measured with one agent | three villagers from one body: 6 minutes | one figure: two hours and more |
| read | `references/short-way.md`, copy `scripts/example/villager.py` | on from here, copy `scripts/example/creature.py` |

Steps 2 (crowd picture first) and 6 (poses) and the list "What good looks like" hold for both.

**A third way: the base from a picture-to-3D service**, cut, paint and rig by you. Good for people in clothes, weak in hands. If the owner has such a service or asks for it: `references/generated-base.md` first.

**Small in the field, large in the dialogue** is the usual conflict, and it has to be decided aloud, because it multiplies the work by twenty:

- *The largest picture decides mesh and texture, the smallest one decides the forms.* So: the long way with 8 to 12 thousand triangles and one 2048 sheet; hat, belly, hands and colour patches as large as the *field* needs them; every round judged in both pictures. One figure is enough for both: the finished lady thinned to 2,500 triangles, a matter of seconds, could not be told from the full one in the field (what breaks first: `mesh-uv-bake.md`).
- Many figures and only a few that talk: all the short way, and a large head and shoulders the long way for those few, shown only in the dialogue. Reasoned, not tried.
- No dialogue after all: the short way. Ask; it is the cheapest question of the project.

## The long way

`scripts/README.md` shows the whole chain on a small made-up creature; run it once, it takes about ten minutes and explains more than a page of text. All scripts take plain paths. Only `lowmesh.py` and the bake need Blender. (The newt is the example to run; the lady above was made with the same scripts.)

### 1. Read the pictures (15 minutes)

Write ten lines: which parts, what is hard, what is soft, what lies on what, what glows, **what is the one hard thing**, where the views contradict each other and which view you believe. Paintings always contradict each other; a compromise is wrong in all of them.
Then `measure.py`: scale, axis, rows of every view. A table of ten landmarks with their row in each view comes before any reading of depth.
Have the head repainted larger once, from front and side, if it is under 200 pixels high.

### 1b. No pictures? Plan in words (10 minutes)

Assumptions, one sentence for the outline ("an old woven beehive that has put on a straw hat"), the one hard thing, a table of measures in heads, a table of parts with what each follows and its colour. Filled example: `references/measure-and-sculpt.md`, last section.

### 2. Volumes, and the crowd picture (first hour)

Trunk, limbs, head, hands, feet, hat, coat as plain volumes in their real colours: `sdf.py` for what grew, `sheets.py` for what hangs. Copy the pattern from `scripts/example/creature.py`. A round takes seconds, so do many.

- `overlap.py`: over 90 % in the main view, over 80 in the others, before details.
- **`crowd.py` now, not at the end, and before the part you are afraid of** (usually hands or face): six copies, four directions, your floors, black, beside the neighbours. A figure of ours was accepted from the front and turned out to be a brown ball from behind. What must be seen on the back? Fix it here, where it costs minutes.

### 3. Head

Closed skull with ears first, face on it, hair last. Compare the width of eyes, thickness of brows, length of nose and chin with the painting *as numbers*. After the first hour look at the face in flat colours beside the painting; grey clay does not tell whether it is the same person.
**Judge the expression from the game's angle in every round**: `look.py model.glb face.png --face --camera …` puts three views from there under the three at eye level. A smile from the front can be a worry from above, and that is the face the player meets.
`visible.py` says how much of the eyes the game camera sees and what one would gain by removing each part; usually it is the figure's own brow. Everything else: `references/heads-hair-fur.md`. **Read it before the first face**: it says what our first heads all did wrong.

### 4. Hands, forms, cloth, hard parts

**Hands: `references/hands.md` and `hand.py`**, open and as a fist, bare or in a glove, from the joints. Do not start from nothing, and do not leave them to a remesher.
Muscles as planes, few strong ridges. Fine forms smaller than 5 cm may come from a painted height map, weakly. Cloth and locks of hair as formulas, so that sculpt and game mesh come from the same curves. Buckles, plates, horns, teeth as separate bodies with real chamfers.
One material per real substance; that is what keeps colours apart later. Show the clay: five sides, head large, from above in front and behind. It has to please without paint.

### 5. Game mesh and cut

One part per thing that moves in its own way, with the name the rig knows, air between what must not stick together, joints as empties: `references/cut-for-the-rig.md`.
`lowmesh.py` with a recipe per part: rows of quads for limbs and trunk, thinned triangles for stiff and torn things **and for small heads** (quads wiped mouth and sockets out below some 5,000 faces), hand-laid rings for hands, given meshes for cloth and hair. One sheet for all, face 1.5 to 2 times as fine as the clothes.

*Stop the chain here if something is wrong*: `uvcheck.py low.glb && headcheck.py low.glb && pink.py low.glb`, then pictures from four sides (`look.py --wire` shows the rows); pink is the inside of a face and may show nowhere but in real openings. The remesh differs from run to run: look every time, keep a good one.

### 6. Rig test with plain colours

`pose.py low.glb poses --pic poses.png --camera …`: step, arms up, wave, fist, from the joints alone, in seconds. It prints how much every part is stretched and stops when a hand sits on the wrong arm. Look at armpits, elbows, the inside of the fist, the skirt in the step.
With a real skeleton: run with each leg in front, both arms up, strongest twist, from front, behind and the game camera. Now, because every fault found later costs a new sheet, bake and paint.

### 7. Bake

Part by part, never everything on everything: `bake.py maps` of the skill `game-blender-props` (normals, occlusion, edges). Arms of the A-pose do not darken the hips. If that skill is not installed: Blender, Cycles, selected to active, one part at a time with the others hidden. Details: `references/mesh-uv-bake.md`.

### 8. Colour

`project.py` lays the paintings on to the sheet, `colour.py` turns them into clean colour + tone + strokes + wear per substance, in seconds per try. `references/projection-and-colour.md` has the values for skin, leather, gold and iron, and what to do for places no painting shows.
Without paintings `paint.py` draws what they would have shown: eyes, cheeks, lips, seams, hems, simple patterns; copy `scripts/example/paint_newt.py`.
**Large plain surfaces (coat, cape, skirt, hat) that no painting shows well: read `references/cloth-and-painting.md`, then `brush.py`.** They are the largest areas the player sees; plan them before the head.
The face takes its colour from the front painting alone.

Then the five worst differences to the painting, as a list. Mend them, again five. Two to four rounds are normal. If a spot survives two repaints it is not a colour: look at sheet, relief and normal map.

### 9. Last pictures, delivery

- painting and model side by side at the same size; face large; one hand; **the back from the game's angle**; the crowd on the real floors, old version above new;
- `pack.py`, `check_delivery.py`, one picture made *from the delivered file*;
- in the engine, in motion, among its neighbours. Before that it is not finished, whatever the pictures say.
- Notes: whom you believed where, how to run it again, the three weakest things, honestly.

## Decisions and their reasons

- **Distance fields and formulas instead of sculpting strokes.** An agent cannot feel a brush. A form that is a line with numbers can be measured, changed and repeated. Someone with a hand and a tablet should sculpt, and join in at step 5.
- **The outline is measured, the face is judged.** Outlines have a truth (the painting) and a number. A face with 95 % overlap can be a stranger.
- **Paintings straight on, not a dynamic picture.** One can measure and project them. The dynamic picture stays on the wall for the mood.
- **One material, one sheet per figure.** Cheapest in every engine, and the paint crosses the parts without seams, because everything is computed in space and only written to the sheet.
- **Locks and sheets of real geometry instead of transparent cards.** No sorting, no shimmer, casts a right shadow. Right for a distance of 3 to 20 m; for a close realistic head use the engine's hair.
- **Names of parts everywhere.** Rig, bake, checks and colours all speak about `cape` and `head`, never about vertex numbers.
- **Simple substances with few numbers instead of node trees.** Two dozen numbers per figure in a text file can be compared, copied to the next figure and explained.

## Twelve traps that cost most

1. **Judged from the front, standing, one figure, large.** The fault sits where one does not look: behind the ear, on the back, from above, in motion. → the pictures of step 9 in every round.
2. **A hole in the head between jaw and ear.** Four finished heads. Hair hides it in every front picture. → `headcheck.py`.
3. **Paint against a fold in the sheet.** Three repaints of one brow; the sheet lay double there. → `uvcheck.py` after the second.
4. **Large plain leather painted by chance.** Marble, then wood, then camouflage, hours each. → light and dark only from the real folds, strokes down the fall.
5. **Detail on a wrong path.** Six rounds on strands of hair, while the big locks had no S. → outline, crossings, then strands.
6. **The height map believed.** Bags, long noses, fifteen years older. → a quarter of its strength, only the finest forms.
7. **Lining through the coat in the run.** Its rows lay between the rows of the outside. → same heights, 1 cm thick, a row every 6 cm.
8. **Overlap measured against bent pictures.** 98 % reported, 63 to 91 true. → always the untouched painting.
9. **"The hat hides the eyes."** It was the brow. → ask the model, not the eye.
10. **A cut that no rig can move.** Short skirts hung like long ones, arms touching the coat, sleeves without points. → `pose.py` before paint.
11. **A hand on the wrong arm.** Beautiful in every picture of a hand, and the thumbs pointed backwards; two reviews praised it. → `joints.py`, and look where the thumb points in the wave.
12. **The smooth sculpt believed.** Belt and apron crossed, an apron was inside out, a head lost its mouth: all in the *game mesh*, none in the sculpt. → `pink.py`, and pictures of `low.glb`, not of `sculpt.glb`.

More, by symptom: `references/checks-and-traps.md`.

## Which file for what

| You … | Read |
|---|---|
| make small figures that are never seen large | `references/short-way.md` |
| have paintings, or none, and begin the shape | `references/measure-and-sculpt.md` |
| make hands or gloves; need the joints' names of your engine | `references/hands.md` |
| make a face, hair, a beard, fur, feathers | `references/heads-hair-fur.md` |
| make a coat, cape, skirt; or paint any large plain surface | `references/cloth-and-painting.md` |
| cut the figure into parts, set joints, plan gaps | `references/cut-for-the-rig.md` |
| need budgets, the game mesh, UVs, a bake | `references/mesh-uv-bake.md` |
| colour, wear, metal, glow; other styles than painted | `references/projection-and-colour.md` |
| see something wrong and do not know why; need engine notes, time, cost | `references/checks-and-traps.md` |
| want to run a script | `scripts/README.md`, or `--help` |

## With the neighbours

- `game-concept-art` makes the paintings. Missing? The wording that works stands in `references/measure-and-sculpt.md`.
- `game-blender-props` has `bake.py` (maps part by part), `check_glb.py` (loose shells, open rims, texel density, material values of any .glb) and `gameview.py` (a .glb at true size with real perspective and shadows, needs Blender). Hard gear is made faster with its kit. Missing? Bake in Blender by hand, look with `look.py` and `crowd.py`.
- `game-rigging-animation` takes the .glb with named parts and joints. Missing? `references/cut-for-the-rig.md` holds what any rig needs.

## Limits

This way was made for figures seen from some 15 m with a close-up in the menu, in a painted style. For first-person arms, realistic skin or speaking faces the order and the checks still hold, the numbers do not.
The kit in this form has made a newt, an old lady and three villagers from start to finish; none of them has walked in an engine yet. The figures it comes from were made with its rougher ancestors.
