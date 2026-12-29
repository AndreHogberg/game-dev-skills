# Materials: one family over many pieces

Read this when you paint, or when pieces of one set do not look related.

## Recipes instead of paintings

Write each substance down once and use it everywhere. A recipe is: colour, spread of tone between parts, roughness range,
relief at two sizes, what the low places do, what worn edges look like, where dirt gathers, what lies on top. The file
`scripts/recipes.py` holds fourteen; copy the ones you need into the project's own file and change them to its art
bible. Then one change to "stone" changes the whole town, and pieces of different days and different artists fit.

What does the most for "belongs together", in this order: the same hue and lightness of the main substances, the same
width of chamfers, the same kind of wear, the same size of relief. Then share *things*: the same rivet, the same bracket,
the same moss. Two of our artists used one and the same rust function for this reason, and nobody saw that the pieces had two makers.

A palette for a set: two main substances, one accent, one sign of age or use (moss, stickers, snow, oil). More makes a flea market.

## Numbers to start from

Roughness and metal are those of finished pieces in our game; the depths of relief belong to this kit and were tried on its examples only.

| | Roughness | Metal | Relief that shows from 15 m | Remarks |
|---|---|---|---|---|
| Stone, old | .78 to .92 | 0 | 2 to 4 mm at 5 to 10 cm | each stone its own tone, spread 8 to 10 % |
| Wood, raw | .68 to .86 | 0 | grain 1 mm, stretched 14 : 1 | grain runs along the plank, end faces show rings |
| Painted metal | .35 to .52 | 0 (paint is not metal) | dents 1 mm at 10 to 16 cm | metal 1 only where the paint is off |
| Iron, forged | .45 to .68 | 1 | hammer marks 1 mm at 2 cm | |
| Steel, used | .28 to .46 | 1 | scratches only | |
| Cloth | .84 to .95 | 0 | folds as geometry | |
| Skin of fruit, plastic, satin paint | .30 to .50 | 0 | nearly none | the *variation* of roughness makes it real |
| Shiny toy, enamel, new car paint | .10 to .36 | 0 | one broad wave, .7 mm at 30 cm | recipe `gloss`; tried in a made-up toy set only |

- Metal is 0 or 1. Values between belong only to the thin border where rust or paint begins.
- Roughness has to vary by at least .1 over a face, even on new things. One flat value is the look of cheap plastic.
- If the style is worn, natural or painted: colour drifts broadly over every surface (8 to 10 % over 30 cm), or the piece looks like a filled polygon. If it is new, moulded or toy-like: no drift (`drift=0`), there it
  looks like grime. The kit drifts by 8 % unless a recipe says otherwise.
- Occlusion belongs in its own channel and not multiplied into the colour: the engine applies it to the sky light only,
  and a painted shadow stays when a lamp shines into the corner. For a stylised, unlit look the opposite holds: there the
  colour is all there is, and you paint light and occlusion in.

## Wear with a reason

(Skip this for clean styles: no wear, no dirt, no moss. Life then comes from round edges, clear colours and what the gloss mirrors: without a bright sky or a reflection probe shiny things look dull.)

Edges rub off where hands, feet and wheels go: rims, corners, handles, the lower third. Not every edge evenly. In the kit
wear = distance to the edge x fine noise x a broad noise that leaves whole stretches clean. An even bright line round
every edge is the mark of a generator with default settings.
Dirt sits in the occlusion and climbs 20 to 30 cm from the floor. Dust, snow and moss lie on what looks up.
Moss should be a body and not only a green stain: shape and colour come from the *same* ragged mask, 5 to 20 mm thick, over
an edge. Otherwise the green stops at the joint as if it were painted by numbers.

## Dark and strong colours look milky

Symptom: black leather turns grey, deep red turns pink as soon as the piece stands in the engine, although the texture is
right. Cause: every non-metal reflects about 4 % white light on top of its colour. If the colour was
taken from a painting or a photograph, that white is in it already, and now it is there twice. Cure: subtract about .022
(linear, .020 to .030) from the base colour where the surface is not metal, never below a third of the original. This brought
the mean difference to the painting from 11.4 to 7.0 of 255, with matched tones to 5.1. In the kit: `REFLECTION = .022` in the
description. Colours chosen by number (as in the recipes) do not need it.

## Taking colour from a concept picture

This gives the richest hand-painted look, and we did most of our pieces that way. The tools for projecting (cameras, taking
light out, blending views, filling what no view shows) belong to the skill `game-blender-characters`; for hard pieces remember:

- The painting contains light. Take it out before use, or the piece is lit twice. A bright stripe along a rim is nearly
  always a painted highlight line that landed on the wrong face: move those faces to a calm place in the painting.
- **Faces that the painting sees edge-on get smears.** This cost our house builder the most time, three times over: ends of
  stones, narrow ledges, points of spires. A ledge seen from the front is a few pixels high, and those pixels are pulled over its
  whole depth. It looks like a broken bake, so one searches in the wrong place. Everything steeper than about 60 degrees takes its
  paint from another view, from a flat *patch* or a clean neighbour, or from a recipe. From the front the fault is invisible: look from above.
- **Patches** are the best tool for sets: cut single planks, stones, plates and rope out of the pictures, straighten them, take the light and
  the moss out, and lay one patch on each face of each plank, painted edge on modelled edge. That is how whole groups of our
  pieces got a painted look without a painting of their own.
- **Repairing smears on a finished sheet**, without touching mesh or coordinates: lay new stone or wood along the smeared faces, in metres, and make normal and roughness from the new
  paint. Four things we learned the hard way:
  - Two kinds of fault look alike in a number. *Stripes*: paint is squeezed, or lies outside the painted outline of its part, where the edge colour was only dragged outwards (that is not squeezed at all, test both).
    *Bands*: a top that carries the painting of a front, light and dark patches where even stone should be.
  - Stretch alone overstates. One building had 35 % of its surface under suspicion and about 4 % that the eye minded. Test whether the finished picture there really runs in one direction, and count only what the game camera sees.
  - Noise and moss in metres, not in pixels of the sheet, otherwise they become the next stripes on narrow faces. A soft mask that does not end at the edges of triangles.
  - Cut the new stone from the *original painting*, never from the finished sheet: charts are turned there, and a rectangle catches the dragged padding between them (ours looked like cement). Afterwards compare: nothing
    else on the sheet may have changed.
- Painted rivets, bolts and cracks appear twice when they are modelled as well and lie a few millimetres off. Either model them exactly
  where they are painted, or paint them out first.
- Two paintings of one thing never agree completely. Decide beforehand who wins: the front view for the outline, the order
  sheet for the size.
- Free textures under CC0 (ambientCG, Poly Haven) are good for relief and roughness. Match their colour to the recipe, not the other way round.

## Texture size

Texels per metre on the piece should be 1.5 to 3 times the pixels per metre on the screen at the closest usual distance.
`check_glb.py --camera` prints the ratio. From 15 m at 1080 lines (110 px per metre) that is 170 to 330 texels per metre: a 2048 sheet holds
about 60 m2 of surface at 250 per metre with 75 % filled, a cart or a small shop.
- Never give the whole piece one density by habit: undersides, backs and insides take .3 to .5 (`weight` in `Prop.add`).
- A piece that the level scales by 2 needs twice the density. Ask for the largest scale before you bake: our cliffs, 200 texels
  per metre, may be scaled up to 2.2 and no further.
- Several small pieces share one sheet: fewer pictures in memory, fewer draw calls, and the same paint by nature.

## Glass, water, lamps

- Transparent glass costs a lot and sorts badly. For most props open the window and show what is behind it, or make the
  glass opaque: nearly black, roughness .1, a hint of a room. Real transparency only where the player looks *through* it.
- A lamp needs three things: a glowing map (`_E`), a dark base colour below it (the kit does this, otherwise it is white and glows as well)
  and a real light in the engine at the socket. The glow of the map alone lights little.
- Only the source glows. Do not paint warm light onto the iron beside the fire, since the lamp in the level does that, and yours flickers.
