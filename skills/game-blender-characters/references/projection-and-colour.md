# From the painting to the texture

- [The idea](#the-idea) · [Projection](#projection) · [What no painting shows](#what-no-painting-shows) · [Clean colour, tone, paint](#clean-colour-tone-paint-wear) · [Values](#values-that-held) · [From above](#colours-for-the-game-camera) · [Glow](#glow) · [Traps](#traps) · [Other styles](#other-styles)

## The idea

A projected painting alone looks good from the front and falls apart everywhere else: it carries its own shadows, the colours of its neighbours, and holes. Clean colours alone look like plastic. What works is **both in layers**, for every substance separately:

    colour = clean colour + broad light and dark of the painting × tone + its strokes × fine       then what the real shape says: light from above, occlusion, worn edges

`project.py` brings the paintings on to the sheet and remembers for every texel what it is and whether it was seen. `colour.py` does the rest in seconds, so colours are a matter of trying and not of baking.
Large plain surfaces go through `brush.py` in between (`cloth-and-painting.md`).

**One material per real substance in the sculpt** (skin, bone, wool, brass …) is what makes this possible: bone colour cannot land on skin, unseen places are filled from their own substance, and borders are sharp because they come from the shape and not from the painting.

## Projection

A texel takes paint from a view only if it (1) looks towards that camera, begins at about 70 degrees, full from 45; (2) is not hidden; (3) keeps a small distance from the edge of every upper layer (.3 % of the height); (4) lies on the substance that the painting shows there.

- **The best view wins, no even mixing.** Two paintings never agree; their mean is a blur with two noses.
- Weights: front 1.6, back 1.3, sides 1. Faces from the front painting alone (`"parts": {"head": {"views": ["front"]}}` in colours.json, and `project.py … --rules colours.json`).
- The paintings differ in brightness: shift each to the strongest one, substance by substance.
- `--delight .5` to `.7` takes the painted light (bright from above) out again, because the engine lights a second time. Measured on a made-up figure: brightness between up- and down-looking skin differed by 66 units, with .5 by 31, with .8 by 10. Spots and patterns stay.
- Landmarks for what must fit to a pixel: eyes, mouth, buckles, emblems. Rows of a whole painting that sits 15 to 40 px too high: a row table, not landmarks.
- Three views cover 30 to 45 % of the sheet, four some 50. That is normal: the rest are inner sides, soles, what lies under a cape.

## What no painting shows

Top of head, shoulders, hats, backs of folds: the largest areas from a camera above, and no painting shows them. In this order:

1. filled from the nearest seen place of the same substance (the script does it), good for small places;
2. `brush.py` for cloth and leather, formulas for skin (spots, soft red at knuckles), hair and fur (`heads-hair-fur.md`);
3. **one more painting made from a render of your own model** from above: "Edit this picture. Keep every pixel of the drawing, outline and layout exactly in place, this is a texture touch-up. Only …". Give *only the render* as reference. With the concept paintings beside it, the image model painted a new creature that fitted nothing.
   Add it to `views.json` with its yaw and pitch.

Ornaments on round things (hat, turban, shield) are cut off at the border between two paintings, and one sees it from behind. Cut each ornament whole out of the painting that shows it best and lay it on as a stamp.
Ornaments that are raised in the sculpt belong to a substance of their own, or the painted one appears a second time beside them.

Without any painting there is a fourth: draw it. `scripts/paint.py` has eye, cheek, lips, lines, seams, hems and simple patterns, all in space. It also marks everything as *seen*; without that mark `colour.py` throws fine drawing away.

## Clean colour, tone, paint, wear

- **Clean colour**: median of the painting per substance (`colour.py` prints it) or five lit places picked by eye, then corrected by comparing the *finished* figure with the painting in numbers. The factor differs: painted leather and dark cloth came out 1.3 to 1.5 times too bright and needed about .7; a coat painted nearly black needed 1.2, and 1.5 for what is seen from above. So measure, do not take over.
- **Metal**: the painter drew the reflections. As real metal it turns nearly black. Own colour about 1.3 times brighter than the painting, strokes of the painting only faintly on top. Metallic .85 rather than 1.0 keeps the colour readable under a dark sky.
- **hue** (how far paint may leave the clean colour) throws out blue shadows on gold and red rims on leather. Too small, and it throws out embers, copper edges, freckles as well: raise it for these substances.
- **Occlusion** half into the colour, whole into its own channel. For parts that open later (hands) lift it: `"floor": 0.6`. **Wear** on outer edges only, **dirt** where the sky is really hidden. Gold edges on *every* plate turn into stripes: rank them, one bright, some dull, the rest none.
- Wear lines on torn cloth and carved borders: by distance to the real edge of the mesh, not by the substance border, which runs in steps along the triangles.

## Values that held

| substance | roughness | metal | remarks |
|---|---|---|---|
| skin, cloth, fur | .6 to .75, fur .88 | 0 | skin under .5 looks wet |
| leather | .55 to .7 | 0 | |
| bone, horn, teeth | .45 to .5 | 0 | |
| nose, lips, gums | .4 to .45 | 0 | |
| eyes, glass | .1 to .25 | 0 | |
| iron, steel | .45 to .7 | .85 | |
| old gold, brass | .57 to .6 | .45 to .6, own darker colour | .85 comes out too orange |

- Darkest large surfaces of a hand-painted look: 12 to 20 % grey, not black. Under 5 % of a figure nearly black, except holes. Compare this share with a finished figure of the same game.
- Compare in numbers: same place, painting and model, side by side. "A little violet" was a blue a quarter too strong. The eye gets used to everything within ten minutes.
- Judge under neutral light and neutral tone mapping. Blender's AgX view makes gold dull and red pink; the texture is not to blame.

## Colours for the game camera

- Light above the belt, darker below reads better than light everywhere. Lift worn light edges by 15 to 20 % on dark figures.
- The figure needs one bright accent that exists from *all four sides*, also on the back.
- Try it on the floors of the game (`crowd.py --floors`), not on grey: warm brown vanished on sand, ash grey on slate.
- Painted light on cloth that swings stays below .2 of contrast, and no cast shadows in the colour: they would stay where they are while the cloth moves on.

## Glow

Eyes, runes, embers: `"glow": 1` per substance, own texture. Most engines multiply it: a bright glow map turns pink or white, so make it *darker and more saturated* than the wish. A lamp on the figure that lights its own collar or hood is painted into the glow map with a fall-off, on nothing of the opposite colour (violet on gold turns salmon).
Colour detection usually throws thin glowing seams out as foreign paint; draw them by formula.

## Traps

| symptom | cause | cure |
|---|---|---|
| second nose, two mouth corners | two views mixed on a face | front only |
| painted ornament beside the sculpted one | the painting sits some pixels elsewhere | landmark, or no paint there |
| pale strip along a rim | the painting shows the *top* of the brim there; or model and painting differ by a few millimetres | larger `--margin`, steeper angle |
| lining colour on the outside of thin cloth | nearest face of the sculpt was the lining | look only at surfaces facing the same way |
| three colour rounds do not cure a spot | it is not a colour: folded sheet, inverted relief, dent in the normal map | `uvcheck.py`, clay picture, look at the raw projection |
| colours are fine, everything looks dusty | darks lifted too far, or dark colour picked with the white reflection still in it | compare the share of nearly black |
| purple steel | bluish fill light and blue paint added up | colour of steel towards warm |
| a colour script run twice doubles its effect | it read its own result as the raw map | keep raw maps in a folder nobody writes to |

## Other styles

- **Realistic**: projection of a painting gives hardly anything; use it to pick colours. `tone` 0 to .2, `fine` 0, delight irrelevant; detail comes from the sculpt, from photographic tiling materials and from masks (occlusion, edges, substance from the bake). Values in the table still hold.
- **Clean science fiction, toys**: clean colour, `vary` for the roughness, edges .05, no strokes, no wear.
- **Low-poly or flat colours**: `palette.py`, one small picture for all figures (`short-way.md`).
- **Pixel look**: project at 128 or 256, no filtering in the engine, colours snapped to a palette. Reasoned, not tried.
