# Ground

In a game seen from above the ground is the picture. It has two duties that pull against each other: be interesting for the eye that wanders, and be quiet under the figure.
The solution is not a compromise everywhere but a map: quiet where play happens, rich at the rim.

## Build it from layers with reasons

| Layer | Where, and why there | How strong |
|---|---|---|
| base soil (earth, sand, ash) | everywhere, seen in gaps and holes | the calmest texture of all |
| second soil (gravel, clay, damp) | at rocks and walls, along tracks, where water ran | wide soft edges, 0.5 to 2 m |
| paving or rock | where somebody built it or the wind uncovered it | a few **large** places instead of many small ones |
| joints and gaps | between stones | 2 to 5 cm wide, 1 to 4 cm deep; narrower than two texels they break up |
| wear | on the ways people take, on edges of steps | lighter and smoother, 5 to 10 % |
| dirt, leaves, growth | where nobody walks: corners, walls, north side, under trees | dense at the wall, gone after 1 to 2 m |
| water | lowest places, wheel ruts, blocked drains | see below |
| history | blood where the fights were, soot at fires, claw marks at the gate, tyre marks before the bend | few, large, all different |

Compute the masks from the ground plan (distance to walls, to the ways, height, noise) instead of painting them: when a wall moves, the dirt moves with it.
Two texture sizes are enough: tiling details at 2 to 4 times the needed sharpness, and one set of maps over the whole zone (4096 for 50 m = 1.2 cm per texel) with height, masks and
a number per stone. For very large maps use the same masks at 5 to 10 cm per texel, by square or as vertex colours, and add decals for the close marks.

## No visible tiling

1. **Per-stone variation.** Give every stone or plank a number. Let it choose a turned and shifted piece of the texture and a small change of tone (up to 5 L, 2 to 3 in hue). A paving never tiles after that.
2. **Two scales.** Soil: the same texture twice, second time turned by about 37 degrees and 2 to 3 times larger, mixed by noise.
3. **Slow variation.** One very soft pattern of 5 to 15 m, up to 10 % lighter and darker. It ties the floor together, and hides the rest.
4. **Remove striking marks from the tiling texture itself.** The eye does not find the pattern, it finds the one white pebble that comes again. Calm the source: press its light and dark together before use.
5. Check with `scripts/repeat.py` on a view from straight above, then look at the place it names.

Numbers per stone must not be interpolated. Halfway between stone 3 and stone 15 lies 9, a stone that does not exist: borders get saw teeth or foreign colours. Read them without filter, or read the
neighbours one by one and mix the *results*.

## Paving that looks laid

Stones follow the thing they belong to: rings round a statue, rows across a street, a border along the edge of another pattern. Row widths vary (0.3 to 0.8 m), joints never line up,
long stones lie along the kerb. A pattern ends at a border stone, not in mid-air. Take 2 to 4 stones out where nobody walks, sink a few by 1 cm, crack a few. Inlays and carvings run across the joints.
Hexagons, planks, metal plates, tarmac slabs: the same rules.

At the boundary of soil and stone, let the soil lie *over* the stone and thin out (a transition of 3 to 4 cm of height). A hard cut along the joints looks like paper.

## Relief and feet

Figures stand on a flat plane in most games. So the walking height is zero and relief goes **down** from it: joints, hollows, washed-out sand. Anything that rises above it eats feet; 1 to 2 cm is
the limit, 3 cm visibly swallows toes. We had to lower all sand by 1 to 3 cm after the first close pictures. Outside the walkable area the ground may rise freely, and should.
Real terrain with slopes needs feet that follow it, which is an animation task; ask before you build slopes into a flat game.

Do depths smaller than a pixel by normal map and by painted occlusion. Real geometry pays off for joints under a low camera and for hollows with water.

## Puddles

- They need a hollow. A flat wet patch reads as the shadow of something.
- They mirror **the sky of the place, blurred, and about half as bright**. A sharp clouded sky in a puddle of 1 m looks like torn paper; an even blue one looks like film.
- A soft wet rim, darker than the dry ground and a little lighter just at the water's edge, tells the eye "water".
- From steep above there is little mirror and much bottom: make them dark and clear. From a flat camera they are the brightest thing in the picture: watch them in the menu.
- Keep them off the ground where figures fight. We removed the last two from an arena because nobody had a reason for them.
- Publish the water mask to the game, so that steps splash.

## Marks of history

Make them from strokes with a direction and a story: a claw starts deep, gets thin, skips a stone, throws up a small wall of sand beside it. Three or four shapes, sizes from
70 to 110 %, turned, unevenly spread; ten in a zone of 40 m are plenty. Two of the same shape are never in one picture. Blood, oil and scorch marks are darker and less colourful than the danger colour of the game.

## Loose things and guide marks

Everything that lies on the floor belongs to one of two kinds, and the trouble begins with what is neither.

| | loose things: stones, leaves, bones, stains, repairs | guide marks: arrows, edge lines, kerbs, zones, places to stand |
|---|---|---|
| lightness | within 10 of the floor | a light part 40 or more away from it (ours: 90 and more on a road of 43); a coloured part alone gets lost in grey |
| colour | dull | the one colour that is reserved for this |
| where | in groups at the rim, almost never in the middle | exactly where the decision is made, and nowhere for beauty |
| how many | as few as tell the story | every one is true |

Pebbles under 4 pixels are noise: leave them out or put them into a texture with little contrast. Leaves, bones, paper: within 10 steps of lightness of the floor, dull, in groups at walls and corners, almost none in the
middle. Seen from the player's camera a loose bone must not look like a skeleton enemy, a leaf not like a coin. We started with 155 groups of bones in one arena and ended with about 60, and it looked *more* like a place of death, because they lay where something had eaten.

## Steep sides

A texture laid from above is pulled into hair on steep faces. Use a second projection from the side for everything steeper than about 50 degrees, but only away from paving, where single tilted triangles would
light up.

## Continue beyond the border

Mirror the same maps outwards: the seam is invisible by construction. Make the outer part duller with its own material (from above and at night also darker; towards an open horizon by day lighter), let it climb to a few metres so that the horizon closes, and put big simple things on it.

## Other places

- **Road, track, path**: the way itself is the calm area, and it differs in *lightness* from what lies beside it (`way.md`). Layers follow the distance from its middle: way, edge line, kerb, a strip of gravel or trodden earth outside of bends, mown grass, meadow; compute them from the line of the way, then they move with it.
  Wear tells who uses it: wheels leave a dark line on the ideal path and black strokes before bends; things that hover, march or gallop leave something else (we took soot from the engines). A seam every half second or so (24 m at 40 m/s) and posts beside the way give a feeling of speed; both by eye.
  Speed stretches everything along the way, so repetition *across* is hidden and *along* is seen. `repeat.py` cannot find that from above: give it the verge rolled out straight. Blocks in two colours: count them per frame (`way.md`, 7).
- **Clean interiors**: layers become plates, seams, scuffs along the walking line, one stain with a reason per room. Value plan and the numbers for figure against floor stay the same.
- **Pixel or low poly**: the per-tile variation takes the place of the texture; value plan, calm middle, rim with detail are the same.
