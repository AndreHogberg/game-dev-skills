# Game mesh, texture sheet, bake

- [Budgets](#budgets-by-camera) · [Two kinds of game mesh](#two-kinds-of-game-mesh-and-a-third) · [Texture sheet](#one-texture-sheet) · [Check before the bake](#check-before-the-bake) · [Bake part by part](#bake-part-by-part) · [Traps](#traps)

## Budgets by camera

    pixels per metre = picture lines / (2 × distance × tan(vertical field of view / 2))

From 15.6 m with 36 degrees and 1080 lines that is 107 pixels per metre. Seen level, a person of 1.85 m would be 197 pixels high. Seen from 53 degrees above, everything upright shrinks by the cosine (.6): **118 pixels**,
while shoulders, hats and the tops of heads keep their full size. That is why, from above, width and top make the figure and legs hardly count. (Two of our own tools once mixed up these two numbers and drew the figures almost half too small.
Engines may also give the horizontal field of view: 60 degrees at 16:9 are 36 vertical.)

| figure on the screen | triangles of a figure | texture | smallest form that counts |
|---|---|---|---|
| 60 to 150 px (view from far above) | 5 to 30 thousand are enough for the play | 1024 to 2048 | 3 px, about 3 cm |
| 300 to 600 px (over the shoulder, menus, choice of figure, victory screen) | 30 to 70 thousand | 4096 | 1 cm |
| face fills the picture | 80 thousand and more, half of it in head and hands | 4096, head on a sheet of its own | skin, lashes |

- **The largest picture in which the figure ever appears decides the mesh, the smallest one decides the shapes.** Ours are 120 pixels high in the play and 600 in the menu: 30 to 70 thousand triangles, one 4096 set, and simplified versions made by the engine for the play.
  Without such a menu, 10 thousand would have done. (That row is reckoned, we did not try it.)
- How many at once? One monster that comes thirty at a time got 30 thousand and simplified versions, single heroes up to 70. The number of materials and separate meshes costs more than triangles: one material, one sheet per figure.
- 4096 with half of the sheet used gives a person 14 to 20 texels per centimetre.
- **Never seen large** (field on a phone, crowd, low-poly style): 1.5 to 3 thousand triangles, no sculpt, no bake, one tiny texture for all: `short-way.md`.
- **Small in the field and large in the dialogue**: 8 to 12 thousand, one 2048 sheet, the long way. Ours: 11,400 triangles, 5 texels per centimetre, head twice that.
  Her version for the field, tried with Blender's *Decimate* at one ratio for all parts, 6 seconds each: at 5,000 triangles one corner of the skirt showed its inside; at 2,500 she stood 63 instead of 67 pixels high and could not be told from the full figure
  at 100 %, but large, the belt had sunk into the belly and the lining came through veil and bib; at 1,500 there were holes in the apron. So look at `pink.py` for every version, and leave thin cloth and belts more than their share. Weights and joints were not part of this trial.

## Two kinds of game mesh, and a third

| kind | for | in `lowmesh.py` | why |
|---|---|---|---|
| rows of quads | everything that bends and is thick enough: trunk, arms, legs, large faces | `"method": "quads"` (QuadriFlow) | loops run round shoulder, elbow and knee; both halves equal |
| thinned triangles | stiff plates, boots, rocks of armour, torn thin cloth | `"method": "triangles"` | keeps points and tears. A quad remesh thins the tips of tatters to threads |
| from the formula | cloth sheets, locks, tubes, buckles | `"method": "given"` | the edge of every hem lies on a real edge, nothing pokes through |
| laid by hand, ring by ring | hands, sleeves at the shoulder, tails, anything thin that bends | `"method": "keep"`, made with `cage.py` or `hand.py` | rings exactly at the joints; no remesher finds them (`hands.md`) |

**A small head wants triangles, not quads.** Four trials on one sculpt of an old, round face, 2,400 to 2,970 triangles each:

| recipe | what was left of the face |
|---|---|
| quads 1450, soften 1, `fine` at eyes, mouth, ears | no sockets, no mouth, ears melted |
| quads 1100, soften 2, `fine` as above | the same, worse |
| quads 1450, soften 0, `fine` stronger | 97 folded faces, pink holes beside the nose, still no mouth; `uvcheck.py` calls it clean |
| **triangles 2700, soften 0** | everything |

The finished figure has 2,400. A face that only has lids, brows and mouth moved by bones or shapes can live with triangles; one that speaks wants loops round mouth and eyes. Our guess for that: quads, from about 5,000 faces for the head alone. **Not tried**, and neither was `triangles` with softening.

- **Lay a mesh of quads on a softened copy.** Quads that follow every groove fold up; grooves belong into the normal map (`soften`). For thinned triangles on a small face it is the wrong advice: there the grooves *are* the face.
- 3 loops at every joint are the least, 5 at shoulder and hip. Places finer by 1.5 to 2 with `fine` (quads only). `lowmesh.py` warns when such a spot hits nothing: usually the part was moved after the recipe was written.
- **The remesh is not the same every time.** From one sculpt it gave once a clean face, once a patch folded on to itself on the forehead, once a gap between the legs. Look at every new mesh all round, also when "nothing changed", and **pin a good one**: save it with its UVs and use it as `given`. Delete the pin when the shape changes.
- Thinning with weights (Decimate): a weight of 1 keeps every point and the rest collapses instead; stay under .8, and set the factor of the vertex group to about .001. Blender 5.3.
- QuadriFlow fails or stops on very small models (edges under .1 mm): scale up by ten, remesh, scale back.
- Thin points of a dress or a crown vanish in the remesh: small mesh of their own.
- Cut quads along the diagonal that lies closer to the sculpt, *after* the unwrap.

## One texture sheet

- **One layout for the whole figure**, no overlaps. 50 to 62 % of the sheet in use is normal, many small leaves or feathers 45 to 50.
- Seams where another part covers them or where substances change: inner side of arm and leg, under the hair, sole, below the belt. One long hidden seam is better than three short visible ones.
- **"Seam-free" is not made by having no seams**, but by paint that does not know about them: everything in this kit is computed for places in space (projection, strokes, noise) and only then written into the sheet. Then a seam cannot be seen even across the cheek.
- Room by importance: face 1.5 to 2.2 times as fine as the clothes, eyes 2.2, undersides, soles and inner sides .4 to .6. Do not go over that, the rest gets visibly softer.
- Lay the face flat with least stretch. Flattened from the front view, brows and lids fold over.
- Pits behind lids and lips, the inside of the mouth: islands of their own.
- Mirrored halves on the same texels save half of the sheet and cost every asymmetry (scars, shadows, badge). For heroes: no. For small crowds: yes.
- Margin round islands: 8 texels at 2048 (`--margin .003` of the width). Whoever changes a map later has to fill the margin again, or thin dark lines appear along the seams.

## Check before the bake

The bake is the expensive step, so the chain should stop by itself before it:

    python uvcheck.py low.glb && python headcheck.py low.glb && python pink.py low.glb && python pose.py low.glb poses --pic poses.png || exit 1

Then four pictures with `look.py low.glb a.png 0,0 90,0 180,0 -90,0 0,53`: **pink = the inside of a face.** Nothing may be pink except openings that are meant to be open.
`pink.py` looks from 14 sides and names part and place, finds closed pieces that are inside out, and warns where two layers of cloth lie nearer to each other than 5 mm plus what their corners cut off. An apron with both sides swapped (71 cm² in the middle of the front) had passed every older check.
Blender's unwrap "minimum stretch" (5.3) now and then spoils a single island: folded, or lying on itself. On the finished figure it is a hand in one flat colour, or dark scribbles beside the eye. No picture of the clay shows it. `uvfix.py` mends most, `uvcheck.py` finds the rest and names the place.

## Bake part by part

Rays from a belt buckle must not hit the hand that hangs beside it. So every low part takes only from the dense parts of its own name (`head` from `head`, `head__eye`, `head__ear`), and occlusion is reckoned with everything present.
`bake.py maps` of the skill `game-blender-props` does exactly that; tried with our newt: 680 thousand dense triangles, 2048 with four rays per texel, 1 to 4 minutes on a shared computer, .0 to 2.7 % rays without a hit.

- **Distance**: .02 m for clothes, .008 for a head, less than half of the gap to the neighbouring layer. Where it says "many missed", the low mesh is too far from the sculpt, or the distance too small.
- **Arms down in the A-pose darken hips and ribs**, hands the thighs. In motion this shadow stays on the skirt. Leave arms and hands out of the occlusion of the others (`--apart`), and limit its reach (.25 m).
- **Outside and lining of coats** are two parts, or the rays find the wrong side in the collar.
- **Two layers of the sculpt some millimetres apart** (a gold toe cap over leather): the game mesh has to run on the outer one, otherwise the bake finds the leather.
- **Never bake light.** Colour stays without shadows; only a part of the occlusion goes into it (see `projection-and-colour.md`).
- **A place that no ray met** gets its occlusion from the neighbours and stays flat in the normal map; the report counts them. A ray that starts inside the next finger is normal (7 % on a glove) and nearly always lands right.
- **Fingers are baked black between each other**, honestly, because they lie close at rest. When the hand opens these are black crumbs in the palm: `"floor": 0.6` for hands in `colours.json`.
- Green channel: **up** for glTF, Blender, Unity, Godot; **down** for Unreal. If dents look like bumps under light from above, it is the wrong one.
- Relief from brush strokes in the painting (their fine light and dark as height) helps skin and cloth a little. On metal it looks like melted wax: off.
- A layer in thin air over another (veil over a dress): look at the figure once with every upper layer hidden. Hems had printed themselves on arms below.

## Traps

| symptom | cause | cure |
|---|---|---|
| hand in one flat colour, black shade | island folded or upside down | `uvfix.py`; if it stays, a new seam |
| mesh with thousands of folded faces | open rim in the sculpt became a double wall | close rims before any voxel or quad remesh |
| dark hair lines along seams | margin not filled after the map was changed | spread the colour over the margin |
| white specks on dark hair, lining colour on the outside | the ray met the neighbour | separate parts, smaller distance, or ask only for surfaces that look the same way |
| pure black texels in finished colour | no painting and no neighbour of the same substance reached them (2 % of one sheet) | treat black as "not seen", fill from the substance |
| two sides of a sheet cut each other in the run | under 1 cm thick at the game mesh | 1 cm and more, common rows |
| one hand 3 cm off, all else fine | a point not a number, or a flipped bit | `check_delivery.py`, export again |
