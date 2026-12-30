# From paintings to a sculpt that lies on them

- [What the paintings must be](#what-the-paintings-must-be) · [Measure](#measure-before-you-model) · [When they contradict each other](#when-the-paintings-contradict-each-other)
- [Volumes](#volumes-as-distance-fields) · [Fine forms from a height map](#fine-forms-from-a-painted-height-map) · [Overlap](#overlap-and-what-it-does-not-say) · [Traps](#traps)
- [Without paintings: the plan in words](#without-paintings-the-plan-in-words)

Lengths for a figure of 1.8 m unless something else is said; for a mouse or a giant scale them with the height.

## What the paintings must be

Front, back and both sides, the whole figure, standing in an A-pose with the arms about 40 degrees down, **straight on, orthographic, no perspective, one flat grey background, no cast shadow, hands empty**.
At least 1400 pixels high. Then every painting is a drawing one can measure. A dynamic three-quarter picture is good for the mood and useless for measuring.
How to get such pictures out of an image model belongs to the skill `game-concept-art`; without it: ask for exactly the words in bold, one view per picture, the front painting as reference for the others.

In a full-figure painting the face is only 80 to 120 pixels high, too little to trace an eyelid. Have the head repainted once, large, from front and side ("same picture, same framing, only sharper"),
lay it over the old one and look whether it still fits. This was the best spent money of every figure (.06 to .20 dollars).

## Measure before you model

1. `measure.py` finds outline, floor and scale of every painting and writes `views.json`. Look at `grid_<view>.png`: the axis (`cx`) has to run through the middle of the head and between the feet.
   In the side views the box of the outline is *not* centred on the body (a tail, a backpack, a long nose shift it). In a test with a tail the overlap was 46 % for this reason alone, and 98 % after the frame was corrected.
2. Write one table of rows before you read any depth: ten landmarks (chin, eye, shoulder, elbow, wrist, belt, crotch, knee, ankle, hem) with their row in *every* view. Side paintings show the same belt 15 to 40 pixels higher or lower than the front.
   In `views.json` a view may have `"rows": [[row, true height], ...]`; from then on sculpt, height maps and projection share one frame.
3. Read points only from gridded crops (`--crop front,300,80,420`). Read by eye from the whole picture they were wrong by up to 30 pixels, 4 cm.
4. Write the numbers into the sculpt script as metres or as pixels, but only one of both, and note which.

## When the paintings contradict each other

They always do: a strap that slopes differently in every view, a hand with a finger too few, a halo that always faces the viewer. Things decided once at the start save rounds later:

- **One view is the truth**, usually the front for persons and the side for four-legged creatures. Write down in one line per case whom you believe.
- **Do not build a compromise.** A buckle halfway between two paintings is wrong in both. Build it where the truth has it; tell the projection not to use the other painting there.
- *Cut out* or *not painted*? What the model does **not** have (an extra lantern, a far arm drawn differently) is erased from the painting, because the outline counts when the picture is fitted. What the model **has** but is painted
  wrong there stays in the outline, and only its paint is refused: either for a whole substance or part (`"views"` in colours.json, given to `project.py` with `--rules`), or for one place: copy `cut_back.png`, make the place transparent, and name
  the copy as `"cut"` in a second views.json that only `project.py` gets. Erasing the second kind made one back painting come out 5 % too small.
- The two sides of a symmetric figure: take the better one and turn it round, with the weapon hand, bag or asymmetric cloth left out.
- A head painted from slightly below in the front view: the rows of eyes, nose, mouth and chin sit too high against the side. Bend its rows first (row table), then measure. Otherwise nose and chin are wrong in one of the two views whatever you do.

## Volumes as distance fields

`sdf.py` builds soft bodies from measured rows, balls, rods and angular blocks, joined with a chosen fillet. A round takes 5 to 60 seconds without Blender, so twenty rounds an hour are possible. It was the fastest way for an agent, because every form is a line with numbers one can change.
`example/creature.py` is a whole small figure in 100 lines.

- **Order**: rows of the trunk → limbs → head as a block → hands and feet → only then muscles and planes. Check the outline after each step, not at the end.
- **Fields**: 5 mm steps for the first round, 2 to 2.5 mm for the last, 1.5 mm for ears, hands and faces. A form is only as sharp as three steps. Enlarging a coarse field gives ribs; build again in the fine one.
- **Fillet k**: two muscles .01, arm to trunk .03, horn in skull .003, 0 for a crease. Sum of fillets makes everything swell a little: compare the width after joining.
- **Planes, not balloons.** Stylised work reads through big facets with clear ridges: brow, cheek bone, knuckle and kneecap as angular blocks (`block` from measured points), not as balls. For a realistic figure use the same volumes with softer k and take the fine forms from references of anatomy.
- **Large forms strong, small relief sparse.** Evenly spread fine relief turns into flicker at game distance. Take it down until the clay reads as a thumbnail.
- **One field per part that must move apart later.** What grows together here cannot be cut cleanly again.
- **Hands** are seen in every attack and every wave: `hands.md` and `hand.py`. Palm half of the hand, air between the fingers, half open. Heavy figures have thick fingers with blunt tips; thin bony ones were the most frequent fault. The grip closes round the real weapon: measure its handle.
- **Thin sheets** (ears, collars, flaps) are made apart and joined last, with thickness, sunk into the body at the root. Formed together with the head, the painted ear printed itself on the skull behind it.
- **Close every rim** (neckline, sleeve, cut arm) before anything remeshes it. An open rim becomes a double wall and the game mesh folds up (1,730 folded faces on one figure, 9 after closing).

**Hard parts** (buckles, rivets, plates, horns, teeth, eyeballs) are separate objects with real chamfers, sunk slightly into what carries them, a little irregular. Plates want 1 to 1.5 cm at the rim and a real inner side.
**Cloth** has its own reference, `cloth-and-painting.md`.

## Fine forms from a painted height map

An image model can turn a painting into a grey height map *in place* (white = near), for some cents. Prompt that worked, in short: "Turn this painting into a precise grey-scale height map of the same object for 3D sculpting. Keep every outline, fold and ornament at exactly the same position and size.
White = closest to the viewer, black = deepest, background black. Smooth gradients on curved forms, crisp steps where one layer lies on another. No colour, no lighting, no shadows, no noise, no text. Closest: ...", followed by **every form named in its order of depth**. That last sentence matters most.

- Take from it only what is finer than about 5 cm (`relief(size=.05)`), on a face a sixth of the face height. The volumes come from your measurements: a map does not know how far a knee stands out.
- What is modelled *and* in the map is there twice. That is what makes noses 5 pixels too long and faces look like dough.
- Clip it (a face: a quarter of its strength; a body 3 to 6 mm). It reads painted shadows, soot and freckles as relief. On skin that alone made faces 15 years older.
- It fades out where the surface turns away more than 50 to 60 degrees from the painting, otherwise it grows spikes on shoulders and hoods. `relief()` does this.
- 8-bit maps have steps: blur by 1 to 2 pixels on calm surfaces. Enlarge with linear interpolation; cubic makes ripples.
- Cloth folds from a map come out as lumps. Trace the valley of each fold and cut it (`crease`), or build the cloth as a sheet.

## Overlap, and what it does not say

`overlap.py sculpt.glb views.json --out check.png` shows painting, clay and overlay per view. Red = painted, but nothing is there. Blue = the model sticks out.

| view | good, from finished figures | reason for the rest |
|---|---|---|
| the one you believe | 89 to 95 % | loose hair, fur, tatters |
| back | 75 to 92 % | drawn a little smaller or in another stance |
| sides | 76 to 93 % | arms and coat tails in another place |

- Below 80 % in the main view the projection smears. Mend the shape, not the paint.
- **Measure against the untouched paintings.** As soon as a script has bent the painting on to the model, the number compares the model with itself: one figure reported 98 % and had 63 to 91.
- A surprising number is a reason to draw it first. "46 %" was a wrong axis, "100 %" was the wrong file.
- The outline says nothing about faces, folds, depth. A figure with 95 % can still be a stranger. Put painting and model side by side at the same size (`look.py --beside views.json`) and name the five worst differences, each round.

## Traps

| symptom | cause | cure |
|---|---|---|
| a part has vanished, nobody said anything | it lost contact to the body after a small move, and "keep the largest piece" dropped it | look at the clay after every move; `sdf.py` prints a WARNING with the place of every piece it drops, read it |
| details "do not read", two colour rounds do not help | relief of that sheet is turned inwards | look at one place in the clay from the side; turn the sign |
| spikes on shoulders and top of the hood | relief from a painting that only grazes the surface | fade with the angle |
| the ear is there twice | its paint became relief on the skull | build the skull without ear, join the ear last |
| ribs on cheeks or thighs | cubic interpolation, or a coarse field enlarged | linear + a small Gaussian; build in the fine field |
| the whole body grew by 2 % | the export scales to a given height, and the hat or helmet had become lower | fix the scale once, or keep the highest point where it was |
| numbers read by eye do not fit | whole picture instead of a crop | gridded crop |

## Without paintings: the plan in words

Then the order stays, only the truth is another one: a page of words and numbers, written **before** the first form. It takes ten minutes. On our one figure made this way neither outline nor list of parts changed afterwards, and everything that had to be guessed stood in one place where the owner could correct it.

1. **Assumptions**: camera, closest view, engine, rig. Whatever the owner did not say, with the number you took.
2. **One sentence for the outline**, a comparison and not a description.
3. **The one hard thing.** Build that first in volumes.
4. **Measures** in metres and in heads (stylised figures 3 to 5 heads high, realistic ones 7 to 7.5). Photos of people, animals, tools for the depth.
5. **Parts**: name, what it follows, colour. Then in one line what is seen from every side.

A filled example, for "an old beekeeper lady, round, friendly, straw hat with a veil flipped up, big gloves, apron":

> **Camera (assumed; the owner said "about 45 degrees, pretty small"):** 45 degrees down, 16 m, 35 degrees vertical, 1080 lines = 107 pixels per metre, she is about 110 pixels high. Closest: dialogue, head and shoulders fill the height (.75 m). **Engine:** not named; .glb, green up, one material. **Rig:** humanoid with five fingers.
>
> **Outline:** an old woven beehive that has put on a straw hat: round and wide below, no waist, hat as wide as the skirt, two big gloves standing off at the sides.
>
> **The one hard thing:** hat with the veil thrown back over it, read from 45 degrees above, without the brim eating the eyes.
>
> | measure | metres | |
> |---|---|---|
> | chin / crown | .93 / 1.31 | head = .38, figure 3.4 heads without hat |
> | brim across, skirt at its widest | .58, .58 at .35 high | equally wide |
> | shoulder joint | .15 out, .795 high | upper arm .14, forearm .14, glove .165 |
> | hem / belt | .20 / .61 | |
>
> | part | follows | colour |
> |---|---|---|
> | body with sleeves, collar | bends | dusty blue, cream |
> | gloves | cuff: forearm, rest: hand and 15 finger bones | honey leather, canvas |
> | skirt, apron | pelvis above, thighs below | blue, cream |
> | belt and bow, straps, bib | pelvis, chest | cream |
> | legs | thigh, calf, foot | wool, red brown |
> | head, eyes, lids, hair, hat, veil | head | skin, silver, straw, dark green net |
>
> **From every side:** straw yellow above, cream apron in front, crossed straps and bow behind, honey gloves.

Then the crowd picture (`crowd.py`) with the first three volumes, and decide there. `measure.py`, `overlap.py` and `project.py` fall away. Later `brush.py` starts from the bare model, `paint.py` draws what a painting would have shown (eyes, cheeks, lips, patterns, hems, seams), and `colour.py` finishes.
