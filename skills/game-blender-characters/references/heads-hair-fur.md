# Heads, faces, hair, beards and fur

- [Order of work](#order-of-work) · [Alive and the right age](#alive-and-the-right-age) · [Parts of a face](#the-parts-of-a-face) · [Seen from the game camera](#seen-from-the-game-camera) · [Colour of a face](#colour-of-a-face) · [Traps, head](#traps-head)
- [Hair in locks](#hair-in-locks) · [Fur and feathers](#fur-and-feathers) · [Traps, hair](#traps-hair)

px = pixels of a sharp front picture in which the face is about 100 px wide; per cent are shares of the face width at the eyes. The numbers come from about twenty stylised human and monstrous heads; where a realistic one differs, it says so.

## Order of work

1. Sharp large pictures of the head from front and side (see `measure-and-sculpt.md`), one table of rows between them.
2. **A closed skull with ears first.** Then the face on it, hair last. A script that builds only the face and ends behind the jaw leaves a hole between jaw and ear that hair hides in every picture from the front: four finished heads had it.
3. Proportions as numbers, painting against model: width of the eye opening, height of it, thickness of the brows, length of the nose, height and width of the mouth, chin. Correct these before anything fine.
4. Planes: brow shelf, side of the nose, cheek plane from cheek bone to jaw, muzzle, chin block. 45 traced lines or 60 to 115 measured points give a head one recognises; the painted height map only adds what is finer than a sixth of the face.
5. Eyeballs, lids, brows, lips, teeth.
6. **After the first hour: the face in flat colours beside the painting at the same size.** Dark brows, coloured iris, hair in its colour. Grey clay does not tell whether it is the same person: one head had every line in the right place and was a stranger until the brows were dark.
   Grey is for finding bumps.
7. Profile and 35 degrees every round. An upper lip can be right from the front and stand out like a shelf from the side. Read the profile *before* the front.
8. **The expression from the game's angle, every round**: `look.py model.glb face.png --face --camera 45,16,35,1080` puts three views from there under the usual three. An old lady who smiled from the front looked worried from 45 degrees above, and the player would have met only the worried one.
   What frowns from above: level lids, folds beside the nose, two sockets that meet in a V at the root of the nose. What helped: lids that fall towards the outside, the root of the nose filled up, folds at a third of their strength, a wider mouth. It did not go away altogether: from there the crease between the inner corners still draws a trace of worry. Plan the root of the nose flat from the first field on.

## Alive and the right age

Nearly every first head was **too old, too realistic and too tired**, although its outlines were exact. The third dimension did it: folds, bags and hollows that were only shadow in the painting.

| | first round | accepted |
|---|---|---|
| eye opening, width | 28 % | 32 % (24 to 27 % on a calmer adult woman) |
| eye opening, height | | another 24 % higher; 34 % made a stare as soon as iris and highlight were in |
| iris | 11.8 % | 14 %, its top cut by the upper lid, pupil 40 % of the iris |
| brows | flat strips | wedges, 10 % thick, 44 % long, thick at the nose, standing out 1.4 px at the edge and 2 px in the middle |
| cheeks | folds, sockets | smooth, no line from nose to mouth, lower lid runs into the cheek |
| head against the body | 1.00 | 1.04 |

- Young: cheeks smooth, height map at a quarter of its strength and off near lids and lips. A woman read as a woman through **one smooth plane from cheek bone to jaw** and a heavy lid over a third of the iris, not through a thinner chin.
- **Old and friendly** is not old and tired. Folds much weaker than one believes (1.5 mm deep on a head of 38 cm was enough); the age comes from silver hair, a thick soft nose, heavy cheeks and lids that fall outwards.
- Old: wrinkles are traced grooves 1 to 2 px deep with a small swelling beside each. Uneven, never in parallel rows. Spots and mottled skin on the crown by formula, because no painting shows it.
- **Uneven is alive.** One corner of the mouth up, the lid above it pushed up, a fold in that cheek only. Mirrored smiles are dead. So: symmetric skull, asymmetric face.
- A smile pulls the corners back as well as up and pushes the cheeks up.
- Slightly larger head and hands than measured (3 to 5 %) read better from far away. Do it at the very end, as one factor.
- Realistic style: keep measured proportions, softer planes, real wrinkles from references. We have not made a realistic face; if you must, look first at what the engine offers (Unreal has MetaHuman) before sculpting one by script.

## The parts of a face

- **Eyeballs are real balls**, radius about 1.2 times half the width of the opening (stylised eyes are large: 23 mm). The middle lies a little inward and up, or the look goes outward. Under the lid make the ball 7 % smaller, else it shines through a lid .1 mm above it.
  First ring of points .3 degrees beside the pole, otherwise the pupil gets a star.
- **Iris, dark rim, pupil, highlight and the shadow of the upper lid** are drawn by formula into the colour, never projected: `Paint.eye()` in `scripts/paint.py`, with sizes as angles on the ball. Whites are greyish, not white. A sly half-closed look comes from that shadow, not from a smaller opening. Leave a ring of light round the pupil when the figure is small on the screen.
- **Lids are a shell round the ball**, 1.5 px thick, not a slit in the face. The upper lid sits lower than you think. Tight join above, soft below, or there are bags.
- **Cut the opening by angles on the ball**, not by a line drawn on the face: `F.lids(eye, ball, look, upper=(34, 13), lower=(-24, 9))` in `sdf.py` = the edge of the upper lid 34 degrees above the line of view, the lower one 24 below, the outer corner falling by 13 and 9. Two numbers per lid are the expression:
  `upper=(14, 6)` sleepy, `upper=(44, 0), lower=(-34, 0)` startled. In the skin the upper lid ends about 76 degrees up, the lower one 60 down.
  It also does the two things that five rounds of trench round the eye had taught us: first the face **steps back round the ball** (a flat ball cut out before each eye, 5.2 × 3.8 cm half size for an eyeball of 4.6 cm radius), then the shell melts into the cheek with a wide fillet (1.2 cm). The inner corner lies nearer to the viewer than the outer one.
- **Lashes** one dark wedge along the upper lid, thickest at the outer third, a little past the corner. No single hairs.
- **Brows** carry the expression more than the eyes. A body of its own or raised skin with a small groove round it.
- **Mouth.** Closed: a crease and two rolls. The dark line **thins and fades at its ends**; drawn to the very end it makes a puppet. Parted: step the skin back 1 to 4 px inside the traced opening, nearly black red. Upper lip in shadow, lower lip catches light.
- **Teeth** one smooth strip with shallow grooves behind the lips. Crowns modelled one by one read as a zipper. Monsters and skulls: single teeth, uneven, each with its own small shadow.
- **Ears** in rings from an outline of the side picture, 40 degrees off the head, with a hollow. From below the brow to the corner of the mouth.
- **Neck** goes 3 cm into the head and into the collar.
- **Glasses, visors:** opaque glass works: a dome with roughness .1, eye and reflection painted on it.

## Seen from the game camera

From 50 degrees above a head is hair or hat, brow and nose. The eyes disappear without anybody noticing in the front pictures.

- Measure it: `visible.py sculpt.glb --what iris --camera 50,15,36,1080`. Under 10 % the player sees a face without eyes; 25 % and more in the directions from -40 to 40 is worth the effort, two pixels in height the least.
- Ask *what* covers them. Our own guess was always the hat; it was the figure's own brow (without the helmet still 0 to 9 % visible).
  `visible.py` says in its last line what one would *gain* by removing each part. "Covered by hat 36 %" and "to gain: head +19, lids +2" stood under the same picture: the brow lay under the hat.
- Cures in the order of their cost: brow 1 cm higher and 2 cm further back; eyes 1 to 4 % of the height further forward; brim a quarter shorter or tilted back 10 to 15 degrees; hood edge 14 mm higher and the face 11 mm further forward; head pitch in the poses; a glow last.
- Running figures bend their heads another 5 to 8 degrees: `--bow 8`.
- Give the crown its own locks, cap seams or scars. Everything traced from front, side and back leaves a bald, empty top there.

## Colour of a face

- Lay the **front picture alone** on everything that looks forward (within about 60 degrees). A mix of front and side makes a grey nose and two mouth corners. In `colours.json`: `"parts": {"head": {"views": ["front"], "tone": 1, "fine": 1}}`, and give that file to `project.py` as well (`--rules colours.json`).
- Landmarks bend the painting until it fits: 6 to 12 points at eye corners, nose, mouth corners, chin (`"points"` in `views.json`). On a face painted 16 px too low this brought the colour error round the mouth from 11.9 to 2.3 units.
- Painted shadow: take about half out. The shape already has the hollow; both together look like a bruise.
- Painted brows, lashes and eyes print a second time beside the modelled ones: leave them out of the painting, let the skin run on.
- Roughness .6 to .75 on skin, .4 to .45 on nose tip, lips and gums, .2 on eyes. Shinier skin looks wet.

## Traps, head

| symptom | cause | cure |
|---|---|---|
| one looks through the head beside the ear | the skull behind the face was never built | `headcheck.py` before every delivery; close it with a strip of skull |
| brown combs or scribbles in brow or temple that come back after every repaint | the texture sheet is folded there, two places share one paint | if a second repaint does not change a fault, stop painting and run `uvcheck.py` (three repaints were lost on this) |
| eyes float, white band on the cheek | ball larger than the socket of a flat stylised face | let the ball fall back outside the opening |
| star in the pupil | points of the pole | first ring .3 degrees beside it |
| face right, person wrong | judged in grey | flat colours beside the painting |
| scowl or fright after making eyes larger | the lid moved away from the iris | move opening, lash and lid together; lid cuts the iris |
| nose bulb between the eyes | axis of the bridge put on the profile line | axis one radius behind it |
| smile from the front, worry from the game | expression only judged at eye level | the three lower pictures of `look.py --face --camera` |
| trench round the eye that no round cures | lid joined to the cheek with a small fillet | fillet a quarter of the ball, face stepped back first |
| sockets, mouth and ears melted in the game mesh | a small head as rows of quads | `triangles`, `soften` 0: table in `mesh-uv-bake.md` |
| cheeks pitted like leather | 8-bit height map | blur, quarter strength |

## Hair in locks

Hair at game distance is a **shape with a direction**, not strands. Locks of real geometry survive every camera, need no transparency and no sorting. (Hair cards or strand hair are right for close cameras and realistic heads. Not our field; there use the engine's own system.)

1. **Outline first.** Six to eight big locks give the silhouette. On long hair each front lock is an S: out at the temple, widest at the cheek, in at the neck, out in a curl. Without that it is a bell, then planks. More rows do not repair a wrong path.
2. **Count them in the painting** and build that many: 28 to 57 on our heads, 45 to 49 on most. 37 larger ones read better than 57 smaller; the first version with a hundred leaves looked like a hedgehog from above.
3. **Two or three locks cross over others**, and there are gaps. Neighbours have different heights, or they melt into a cap.
4. Trace every lock in the *one* painting that shows it best: two edges from root to tip, plus depth. Side locks from the side picture.
5. Body of a lock (`strand()` in `sheets.py`): flat below, one broad facet above with the crest off the middle, sunk and closed root, pointed tip. Sculpt and game mesh from the same formula. **Never remesh hair**, the tips turn to threads.
   8 rows × 7 points = 98 triangles for a normal lock, one row per 1.5 cm where it is seen close or curls. All hair of a figure 4,000 to 8,000 triangles, big manes up to 24,000.
6. Under it a dark ground, an egg just over the skull. On the temple one broad lock under the small ones, or skin shines through.
7. Fringe starts on the skull, only its tips stand free. Tips in the neck of different length.
8. Slick hair: few locks as long as the head, all from the hair line backwards. Short leaves in rows look like an artichoke. Beards: a body of their own with locks in the direction of growth; they hide the jaw. Braids: real crossing strands, dark in the partings.
9. Long curls that hang on the chest are parts of their own (`hair_l`, `hair_r`), otherwise they cannot swing.

**Colour of hair comes from the formula, per texel.** Strokes stored on the points of the sculpt (3 mm apart) are blurred for ever; computed for each texel they are crisp at any size. `"locks": .13` in `colours.json` does a simple version: a tone per lock, dark lines between strands, one broken band of light.
For more: dark at the root, light on the crest and at the tip, strokes along the lock. Shade by moving along the hair's own colours (red to deep red), never by multiplying with grey, that looks dirty.

## Fur and feathers

Single leaves of fur with their own light tip and dark gap read as **feathers** from the game camera, an owl instead of a wolf. No new mesh is needed, only the maps change:

- Join three to five neighbouring leaves (six on cuffs) into a lock: seeds with uneven distance, neighbours counted twice as far along the growth as across it.
- One tone per lock, dark at its root, light only along its lower edge. What a single leaf shows of its own drops to a tenth. Fine strokes run across the borders of the leaves.
- The larger half of the effect is light: turn the normals of the leaves 70 to 90 % to the smooth normal of the whole pelt, take the occlusion back to a third, roughness .88.
- The skin between the leaves gets the colour of its lock, a quarter darker. Dark flat skin looks like holes.
- Leaves mirrored to the other side of the body count "across" the other way; their normals point inwards until you turn them, and one side of the figure shines.
- Cost: 10 to 30 triangles per leaf. Many small leaves also eat the texture sheet (49 % used against 60).

Feathers are the opposite: single blades with a quill, an edge and a point, two or three lengths, some turned or broken, darker than hair and skirt.

## Traps, hair

| symptom | cause | cure |
|---|---|---|
| dark or white specks where locks lie close | the bake met the neighbouring lock first | one island of the sheet belongs to one lock: colour from its own formula |
| half of a lock is inside out | its normal changed sign where it bends away | one sign for the whole lock, by majority |
| hair has the colour of the forehead at its edge | soft border made between two materials along the triangles | draw the border inside one function; hair colour runs 3 to 5 px on to the skin |
| helmet | equal heights, no crossing, no gap | point 3 above |
| blurred strands | colour stored on points, or detail repaired while the path was wrong | path first, then colour per texel |
| bright hair glows pink | the engine multiplies the glow map | darker, more orange glow map |
