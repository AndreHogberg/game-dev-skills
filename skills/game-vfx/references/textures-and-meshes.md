# Pictures and pieces for effects

Contents: 1 One texture, every colour · 2 Painting or generating the sheets · 3 What to have · 4 Flipbooks · 5 Strokes for blades and beams ·
6 Stains · 7 Shaders worth having · 8 Solid pieces · 9 Traps

## 1 One texture, every colour

Paint in white and grey on black and let the shader colour it. Four channels, read as *linear* data (not as colour):

| Channel | Holds | Shader |
|---|---|---|
| R | painted light and shadow | `lerp(dark, light, R)`: two colours from the effect, not one times grey, or shadows turn to mud |
| G | order of erosion, 0 goes first, evenly spread | `alpha *= smoothstep(e - soft, e, G)` with e from 0 to 1 over life |
| B | hottest parts | added on top as a white core, strength per layer |
| A | silhouette, soft over one or two pixels | |

`scripts/pack_fx_texture.py` makes them from a picture. The erosion is what makes effects look drawn rather than faded: the shape is eaten from its edge along noise. Combine a part "distance from the edge" with a part "noise" (0.55 for puffs, 0.75 for splats, 0.25 for thin rune rings) and spread the values evenly, otherwise nothing happens for a while and then everything goes at once.

**Additive or covering?** Output premultiplied colour and let a number `add` from 0 to 1 decide how much of the alpha is written: `alpha_out = alpha * (1 - add)`. So one material makes smoke and sparks, they sort together, and everything stays one draw call. Bodies of flames look best at 0.3 to 0.6: they keep their colour on bright ground.

For a photographic style keep the channels, but take R from rendered or filmed smoke, use a normal map or six-way light, and a softer edge.

## 2 Painting or generating the sheets

An image model paints usable sheets; ours were made that way and then packed. What the order must say:

- subject and count, "an exact 4 by 4 grid of sixteen equal cells, each item centred in its own cell with wide black gaps, nothing touching a cell edge";
- the style in *words for shapes* (chunky, crisp painted edges, visible brush strokes, two tones, lit from the top left), taken from your art bible;
- "strictly greyscale on pure black #000000, no gradient, no vignette, no glow reaching the border, no text, no frame, no grid lines";
- for smoke: "the shadow side must still be clearly brighter than the background", or the shadow side becomes a hole;
- for things on the ground: "seen exactly from above, perfectly circular, perfectly centred, touching 96 percent of the width".

Then look at it: "black" is often 5 to 10 of 255 (raise `--lo`), items touch their cells, rings are ovals. Measure and correct centre and size by script instead of ordering again.
Rights and services: see `game-concept-art`.

## 3 What to have

Ours for a whole game with 154 effects: seven sheets of 16 pictures (explosion, puffs, flames, hit shapes, small bits, spirits, splashes), one sheet of strips, three strips that tile (flames, dust, spikes) and some sixteen ground pictures (rune ring, cracks, frost, swirl, dust ring, stains). 2048 for sheets, 1024 for ground. One texture array each, so everything draws together.

The sheet of small bits is used most: star, twinkle, soft ball, thin ring, feather, leaf, splinter, ice, stone, drop, bubble, coin, ember, long spark, two signs.

Pixels: size on the screen at the moment when it is largest, times one. A puff of 2 m at 110 px per metre needs 220 px; cells of 512 are generous, and sheets of 4096 are a waste at that distance.

## 4 Flipbooks

- 16 pictures in 0.3 to 0.35 s, blended from one to the next. Slower, one sees the jumps; with an image model as painter more pictures do not help, since they are not a real motion.
- Turn each copy at random, let speed vary by 20 %, never start two on one picture.
- Let size, colour and erosion change *in addition*. That hides the steps.
- For real motion: simulate or film. Then motion vectors allow 30 pictures to last a second (known practice, not tried by us).

## 5 Strokes for blades and beams

- A stroke is a long strip: thin and dry with split bristles at the old end, dense and white at the newest, with a crisp upper edge. Paint four: thin, heavy, wild, smoky.
- The strip must fill its height. `pack_fx_texture.py --outline` writes where the paint begins and ends, so the shader can stretch it to the full width; otherwise the arc of a sword is thinner than the reach it stands for.
- Along the trail use time, not length: fast parts then stretch the bristles, which is what the eye expects.
- Lightning: three to six different strips, change at 15 to 20 per second.

## 6 Stains

`scripts/spill_shapes.py` draws splashes thrown in one direction, jets, smears and loose drops. Rules that made them believable:

- the origin lies at the lower end and the drops fly away from it, so the decal is laid *along the blow*, with 15 degrees of chance and not 360;
- 6 to 10 different ones, remember the last two and do not take them again;
- a large one, some drops further on, and a delay of 60 to 120 ms;
- full colour within 30 ms, stays 5 to 8 s, dries darker, erodes from the edge.

Dark liquids disappear on dark ground and scream on light ground: judge the colour on both.

## 7 Shaders worth having

Few materials, many numbers. Ours: sprite and ribbon (one), ground picture, ring, warning, slash (arc or trail), wall (a cylinder without lids with a tiling strip), column of light, shell (sphere with a bright rim), standing card, solid piece.

- **Ring:** radius, width, wobble and fill computed, not painted. It scales without becoming thick, and the limit is exact.
- **Warning:** outline, fill level 0 to 1, teeth, danger or friend, computed. Never a texture, for the same reasons.
- **Column:** fades at the silhouette (view angle), frayed on top, thin at the height of the figures.
- **Soft depth:** fade where a sprite cuts the ground, over 0.2 to 0.5 m. Off for things that should look cut.
- Width of lines at least 1.5 real pixels, computed from the distance, or they flicker far away.

## 8 Solid pieces

Stones, bones, coins, shards, hands, arrows: real models of 50 to 400 triangles, 5 to 40 cm. They give a blast weight like nothing else.

- Colour by vertex colours (one channel light, one bright edges, one glow), hue from the effect. One material, instanced, no texture. If the same thing lies on the ground as a finished prop, use the prop's texture for the flying one too; the difference is seen.
- Exaggerate edges and make each piece lopsided. Symmetric pieces read as beads.
- Turn 300 to 1100 degrees a second, one or two bounces, then sink or shrink within 0.3 s.
- Things that fly from a hand (arrow, bolt, bottle): take the finished model from the hand and enlarge it.

## 9 Traps

| Symptom | Cause | Cure |
|---|---|---|
| Grey box round each sprite | background not quite black | raise the lower limit (`--lo`), look at alpha alone |
| Neighbouring picture shines in at a distance | paint too near the cell edge, small mips mix | border of 14 px at 512, fewer mips |
| Coloured fringe | texture read as colour and not as linear data | linear import, no sRGB |
| Flames look like jelly on bright ground | purely additive | `add` 0.3 to 0.6 with a painted dark side |
| Ring gets fat when large | painted ring scaled up | compute it |
