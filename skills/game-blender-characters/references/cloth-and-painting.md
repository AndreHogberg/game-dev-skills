# Cloth that moves, and painting large plain surfaces

Two things that belong together: coats, skirts, capes and linings that survive a run, and a way to paint their large empty faces by script so that
they look like cloth and not like camouflage. Lengths are shares of the figure's height, in brackets for a figure of 1.8 m.

- Building: [what good looks like](#what-good-looks-like) · [build](#building-a-piece) · [rows](#rows-why-linings-poke-through) · [layers](#layers-and-distances) · [cut for motion](#cut-for-motion) · [traps](#traps-in-the-shape)
- Painting: [the idea](#painting-a-plain-surface-by-script) · [steps](#the-steps) · [three rounds in numbers](#three-rounds-of-one-coat) · [near and far](#close-up-and-from-the-game-camera) · [traps](#traps-in-the-paint) · [judging](#how-to-judge-it)

## What good looks like

- From the game camera one sees few, broad folds that begin where the cloth is held and open towards the hem. Between them it is quiet.
- The hem is an uneven line with a character of its own. It draws the outline of the figure in motion, more than any fold does.
- The lining flashes in the slits when the figure runs, and nowhere else.
- Players look at a back most of the time. No concept painting shows the back as carefully as the front, so plan time for it.

## Building a piece

Every hanging piece is **one function P(u, v)**: u round the body, v from the grip (0) to the hem (1). `scripts/sheets.py` makes the dense sculpt and the
game mesh from the same function, with both sides, a closed rim and UVs. `scripts/example/coat.py` is a whole coat in 40 lines:

```python
hang = drape(top, hem, folds=11, depth=.028, bulge=.015, uneven=.5)
high, low = sheet("coat", hang, .012, "wool", "lining", outside_from=((0, 0, 0), (0, 0, 1)), size=(420, 200), game=(56, 14))
border = lambda u, v: along(hang, u, .965 + .035 * v, .010, outside_from=((0, 0, 0), (0, 0, 1)))[0]        # a trim ON the cloth
```

- **All the way round** (skirt, sleeve, tunic): `closed_sheet()`. `sheet()` leaves a slit where u = 1 meets u = 0. Folds that run round a body have to be **periodic** (`cos(2 pi n u + …)`, n whole). A fold curve with free ends left a kink of 8 degrees in the middle of an apron:
  in the sculpt a hair line, in the game mesh the two sides changed places there, a hand wide. Both functions say so now.
- **Hem**: draw it as its own list of points, measured from the paintings (front and back straight from the picture, the sides by the angle round the body).
  Tears and teeth are geometry. Let fine relief fade out before the hem, or the layer below prints itself on it.
- **Folds**: what catches the light is the slope, so the number to watch is depth over width. Half the height of a fold divided by the distance from fold to
  fold: .06 (7 mm on about 12 cm) looked flat from above on a finished coat, .15 (2.8 cm on 19 cm) reads at once. Folds narrower than three pixels of the
  player's picture do not exist for him: at 110 pixels of figure height that is 2.7 % (5 cm). Those are for close-ups, in the sculpt only (`relief=`).
- **Uneven**: distances and depths of the folds differ by a third or more. Equal folds look like corrugated iron.
- **Thickness**: .6 to .8 % (1.1 to 1.5 cm) for coats and capes, both sides modelled. Real cloth is thinner, but under .55 % (1 cm) the two sides of
  the game mesh cut each other in motion and show white slits.
- **Game mesh round the body**: 5 points per fold in the example. Fewer, and the round of the fold has to come from the normal map alone; look at the outline of the hem.
- **Trims, buttons, rivets**: with `along()` on the same function, .5 % (8 to 10 mm) above it. Then nothing floats when you change the folds.
- If folds come from a painting instead (its brightness as height): blur wide first (sigma 5 to 7 % = 9 to 13 cm for large folds), and limit the height to
  2 to 3 % (4 to 6 cm). Finer than that you model the brush strokes, and the clay looks like bark.

## Rows: why linings poke through

Symptom: in the run, bands of lining colour flash through the outside of the coat, always at the same heights. In the A-pose everything is fine.

Cause: the game mesh is a chain of straight pieces. Where the cloth bends with radius R, a piece of length s cuts the curve short by **s² / (8 R)**.
If the lining has its row in the middle of that piece, it stays out on the curve and stands in front of the outside as soon as s² / (8 R) is larger than
the thickness t. With rows at the same heights both sides are cut short by the same amount, and nothing can happen.

| thickness 9 mm, panel bent by 90 degrees over 90 cm, 4 bones | rows every 5 cm | 7 cm | 10 cm | 14 cm |
|---|---|---|---|---|
| rows of the lining shifted by half a step | 7 mm inside | 3 mm inside | 3 mm inside | **2.6 mm outside** |
| rows at the same heights | 8 mm inside | 8 mm inside | 8 mm inside | 8 mm inside |

(Calculated on a bent panel. The coat that taught us this had 9 mm and shifted rows 13 to 15 cm apart; cut into rows every 6 cm at common heights it was cured.)

- **Give outside and lining their rows at the same heights.** `sheet()` does that by itself. It goes wrong when the two sides are built or thinned separately.
- A row every 3 to 4 % (5.5 to 7 cm) of length. In the same coat that is also what the swinging bones need to bend it round instead of folding it.
- Where rows cannot match (old mesh, a lining that somebody simplified): s < 0.7 · √(8 · R · t). For 9 mm and a knee pushing the cloth (R about 15 cm) that is 7 cm.
- Rigging can help with the rest: the lining takes the weights of the nearest point of the outside instead of its own.

## Layers and distances

- The upper edge lies 1 cm **inside** what holds it. A coat goes on 4 to 6 cm under the belt; if it ends at the belt line, a gap opens when the back bends.
- Let the lining fade to nearly black over the last 5 to 7 % (9 to 13 cm) below the belt. If a gap does open there, it reads as shadow and not as a red stripe.
- Every layer leaves the body on its way down: 3 to 6 % (5 to 10 cm) further out at the hem than at the grip. Otherwise the figure is a sack, and the thighs come through
  with the first step.
- Air: 3 % (5 cm) between hands and skirt, arms a hand's width clear of the coat, hems clear of the boots and not joined to the legs.
- Legs, hips and a seat have to exist under a long skirt. One sees them in every jump and through every slit.
- **Bake**: where outside and lining lie close and the game mesh is coarse, rays of the bake find the wrong side (lining colour in the collar). Make the lining a part of its
  own, or ask by direction: only surfaces of the sculpt that face the same way as the texel count. `project.py` does the latter.

## Cut for motion

| piece | what it follows | cut |
|---|---|---|
| ends above mid thigh (fur skirt, tassets, short jacket) | the limb under it, like skin | two halves, open or overlapping in the middle. As free-hanging cloth it stays behind when the thigh comes up, and the bare trousers stand in front of it |
| one flap in front of both legs, to the knee | a mix of both thighs, fading into the pelvis towards the belt | 3 % (5 cm) of air to the thighs |
| past the knee (coat, robe, cape) | hangs free, chains of bones or cloth simulation | panels: front left, front right, back, with real slits between them |
| wide cuffs over a joint | the joint | otherwise one looks into the empty cuff behind a bent knee |

- **Slits are what makes running possible.** A long coat wants the front open and a vent behind up to 45 % of the height; the figure steps out of it instead of through it.
- Slits show the edge: closed rim, lining on the inside. They end below the belt in cloth that is closed, so that no gap can run up to it.
- Sew the upper edge to trunk, hips or head, never to an arm or a leg. What lies over the shoulders (mantle, fur collar) belongs to the trunk; the cape begins below it.
- Bones: about one per 12 % (22 cm) of hanging length, 4 at most. Pieces under 6 % (11 cm) do not swing, let them be stiff. More in the rigging skill.
- Test poses before you paint: run with each leg in front, deepest step, both arms up, strongest twist. Front, back and from the game camera. A still picture has no
  collision between leg and cloth, so a boot through the back of a coat in the tool is not yet a fault of the mesh; the lining in front of the outside is one.

## Traps in the shape

| symptom | cause | cure |
|---|---|---|
| pink or lining-coloured stripes in deep folds | cloth was thickened along its normals; in a narrow fold the inner side turns over | second sheet with the same folds and a smaller radius, or wider folds |
| thin slits in lining colour along a torn hem | the outline runs backwards there, the sheet lies over itself inside out | outer colour on both sides of that strip |
| a strip in the middle of the front shows its inside | free ends of the folds at the seam, the two sides of the game mesh cross | periodic folds; `pink.py` |
| tips of tatters become threads | they went through a quad remesh | `lowmesh.py`, method `triangles` or `given` |
| dark patch between belt and skirt in the run | the seat of the trousers swings with the thighs | the seat belongs to the pelvis, stiff |
| folds of a turban or a sleeve come out as lumps | a height map was pushed out along the normals | trace the valley of each fold as a line on the painting and cut it into the form: sharp valley, round shoulders, one side a little higher (`crease()` in `sdf.py`) |

---

## Painting a plain surface by script

A painting projected on to a coat covers perhaps 40 % of it: sides, inner folds, everything under a cape and behind a bag stay empty. Filled with a clean colour they
look like plastic, filled with noise like marble. What a painter does there is simple, and it can be calculated:

1. **Light and dark come from the folds of the model and from nothing else.** Light on ridges, dark in valleys, along the whole fold.
2. **The brush runs with the fall of the cloth**, in long narrow strokes, a few degrees askew at most.
3. **Strong contrast is kept for damage** at hems and trims. The open surface stays quiet, and the eye goes where something happened.

This holds for hand-painted and stylised looks. For a **realistic** style the engine makes the light: take `depth` and `glaze` down to .03 to .05 and use the same strokes for roughness
instead. For **flat or low-poly** looks leave out the strokes and keep a little of the glaze, or nothing.

## The steps

`scripts/brush.py` sits between `project.py` and `colour.py`, or starts from a bare model when there is no painting at all. Try it on `scripts/example/coat.py`.

```
python brush.py work/paint/paint.npz brush.json --sculpt work/sculpt.glb --out work/paint/brushed.npz
python colour.py work/paint/brushed.npz colours.json tex/newt         # "tone": 1, "fine": 1, "strokes": 0, "hue": 40 for the brushed substances
```

What it does, if you want to build it into your own tools:

- **Ridges**: how far does a point stand out of the surface round it? Measured at two sizes (folds of 1.7 % and 3 %; 3 and 5.5 cm), minus the same at twice the radius, so that the roundness of the
  body drops out. Then averaged *along the fall* (one sigma 4 %, 7 cm). That averaging is the step that matters: a light now runs down its whole fold, and a light spot alone in
  a dark area cannot arise. Divide by what is usual within 7 % (13 cm), or the deep folds at the sides eat all the contrast and the back stays plain.
- **Fall**: straight down, projected on to the surface. On sleeves along the arm. On surfaces that lie flat (brim of a hat, shoulders) outwards from the middle.
- **Strokes**: 13 to 27 cm long, 1.5 to 3.5 cm wide on 1.8 m, so about 8 to 1; under 4 to 1 they become spots. Four layers of cover, large first, then smaller ones,
  last thin lights on ridges and thin darks in valleys. Tone in steps of .07: strokes on one ridge melt together, here and there an edge stays. That is what looks painted.
- **Glaze**: a wide soft light along the big folds only, under the strokes. See the next but one section.
- **Damage**: patches with a crisp edge and a dark border where the lower layer shows, 3 to 8 % of the surface, drawn to the hem and the trims by the formula. Plus a thin
  dark line beside every trim, which does more for the drawing than any cavity map.
- All of it is laid on the surface in space, never on the texture sheet: no seams, and strokes that do not change direction from island to island. 3.3 million texels take under a minute.

**Strokes come from folds.** On an apron that has almost none `brush.py` invented a grey blotch and something like wood grain. Leave such cloth out of `brush.json`, or give it a little glaze only.

Hems, seams, stitches, stripes, checks and strewn flowers are not strokes but drawings: `scripts/paint.py`, after `brush.py` and before `colour.py`. For a band along a hem it needs the function that made the sheet, so keep these functions importable.

## Three rounds of one coat

The same long leather coat, same mesh, only the colour map changed. Picture = back of the skirts in the light of the game, camera 53 degrees above: "folds" is the spread of brightness between the bands
that run down the coat, "spots" the spread of the rest. Last columns: `brush.py --judge`, change of brightness along the fall divided by the change across it.

| round | what was done | contrast of neighbouring planes | folds | spots | ratio, skirts | ratio, all | how it read |
|---|---|---|---|---|---|---|---|
| 1 | soft noise, light folds by hand, crooked cracks | – | .19 | .11 | .44 | .75 | marble with veins, but the form was there |
| 2 | 7,500 flat strokes, each with the tone of one place, up to 60 degrees across the fall | .19 | .14 | **.15** | .55 | .78 | camouflage cloth |
| 3 | 18,300 narrow strokes down the fall, tone from the ridges, glaze | .09 | .15 | .11 | **.25** | **.47** | leather, accepted |

Read it like this: in round 2 the spots became stronger than the folds. That moment is camouflage, whatever the strokes look like close up. Round 3 is as calm as round 1; its folds are a little softer,
which was accepted because the hem and trims carry the drawing.

Before round 2 there were others that failed faster: 51,000 small strokes with random tones (fur, or camouflage again), long blunt strokes in a warm brown with rust in stripes (weathered wood), very many thin
slashes (straw). Common cause of all: tone by chance. No size, number or shape of strokes repairs that.

## Close up and from the game camera

The first try of round 3 was right close up and dead from the game camera. Reason: at 110 pixels of figure height one pixel is .9 % (1.6 cm). Bands of light 5 cm wide are three pixels, and from above fewer, so
they average out to grey: of a spread of .13 on the surface about .04 arrived in the picture.

- **More contrast in the strokes is the wrong cure**, it brings the islands back.
- **Wider light is the right one**: the glaze, 6 to 12 cm wide, soft edges. With it .05 to .08 arrived, and the strokes stayed calm.
- So there are two jobs, and two settings: `depth` (strokes, .12 to .14, up to .2) for the close-up and for the look of a hand, `glaze` (.15 to .21) for the distance.
- With a closer camera (300 pixels and more) the strokes should carry by themselves; glaze .08 to .1 would be our start. A guess, we had only the far camera.
- The largest surface seen from above is often not the coat but the **hat, hood or shoulders**. Same brush, gentler (depth .08), from the middle outwards.

## Traps in the paint

| symptom | cause | cure |
|---|---|---|
| camouflage | strokes take their tone from chance or from single places of a painting; edges run across the folds | tone only from the ridges, averaged down the fall; half the contrast |
| every small dent is ringed with a dark scallop | dirt or shadow from a cavity map with full strength in every hollow | dirt only where the sky is really hidden (from an occlusion of about .55 downwards) **by the same part**, see the next line; wear only on outer edges |
| in the run dark ragged strips appear beside the slits and above the belt, in still pictures nothing is wrong | occlusion was baked in the standing pose: where a front panel lies over the back panel it is near 0, and when the panels swing apart that shadow comes to light, in the occlusion map and a second time as dirt in the colour (half as bright as the cloth beside it on our coat) | what covers and is covered by a part that moves by itself must not shade it: bake every moving part alone, or lift the occlusion there to about .6 and leave the dirt out. Found late, on a finished coat; the cure is reasoned, not tried yet |
| leather looks like grey stone | the painted colour taken as clean colour: a painting contains its light | start at .7 of the painted brightness for dark leather and cloth, then compare numbers, not impressions |
| dark cloth gets red shadows | the shadow colour of skin was used for everything | neutral shadow; take the colour out of everything darker than about 30 % |
| rust looks like stripes of another cloth | damage laid in strokes along the fall | patches with a crisp edge, at hem and trims |
| strokes fray or jump on thin overlapping locks and tatters | place of the texel taken from the sculpt; its nearest point jumps from layer to layer | places from the game mesh (`paint.npz` has them) |
| round dents stay visible in the calm paint | they are in the normal map | no colour cures relief. Smooth the sculpt and bake again, or leave them if the game camera does not show them |
| ornament or pattern is gone | the brush replaced it | `"keep": 1`, or give the pattern a substance of its own |

## How to judge it

1. **Three pictures from behind**: whole back, skirts close, game camera. Older rounds as rows in the same picture and the same light. Say honestly when an earlier round is better in one respect; we
   put the first round into every later picture, and that kept the folds from getting lost.
2. **Numbers**: `python brush.py brushed.npz --judge wool --picture tex/newt_BC.png --ao AO.png`. Under .5 it falls, over .65 it is spotted. True camouflage gives 1. These limits come from one coat, one made-up
   coat and one made-up camouflage, so trust the order more than the value. It leaves out damage and trims, and it knows nothing of the engine's light.
3. **What must not change**: in a round that is only colour, compare normal, roughness and glow maps byte by byte and count changed texels outside the substance. It takes seconds and
   lets everybody else go on working with the mesh.
4. **In motion**: swinging bones move folds whose light is painted. Look at a run from behind in the engine before you call the coat finished (that is where the strips of the table above showed), and before you raise `glaze` over .2, and leave cast shadows (of a belt, a cape) out of the colour
   altogether: they would stay where they are while the cloth goes on. We judged the colour in still pictures and the motion separately, not both together.

Not known: how the method does on thin silk or wet cloth, and in a realistic style; there the advice above is reasoned, not tried.
