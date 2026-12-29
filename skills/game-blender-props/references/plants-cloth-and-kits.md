# Moss, wax, feathers, draped cloth, and kits whose pieces meet

Read this when something has *grown, run or been laid* over a finished piece, or when pieces stand side by side and nobody may see where one ends.
Grass, leaves, ivy, banners and crowds stand in `foliage-cloth-crowd-effects.md`, masonry and the general rules for copies in `buildings-and-sets.md`.

Our camera: 53 degrees down, 15.6 m away, 36 degrees, 1080 lines, so 107 pixels per metre. Sizes below in metres hold for that; the pixel
sizes beside them hold for any camera.

## Moss, and everything else that lies in patches

Snow, rust, soot, sand, lichen, graffiti and slime follow the same rules; only the colour and the places change.

**What went wrong first.** Our walls had neat tufts of moss, all about the same size, at even distances. Close up they looked rich. From the game camera they were
*dots*, and the eye counts dots. The stone had become one building, and the moss gave it away as a kit.

**What worked: few, connected, unequal.**

1. **Three to five patches per face of about 4 x 4 m**, not twenty tufts. One large, one or two middle, the rest small. On the screen ours had about 2,500, 900 and 350 pixels
   (50, 30 and 19 px across). Together they covered less than 1 % of the picture, and that is enough to make the stone look old.
2. **Draw each patch as a line of three to five points with a radius at every point**, not as a circle. Radii from 7 to 29 cm, lines from .3 to 1.25 m. The radius
   swells and dies away along the line: this is what makes a patch look grown and not stamped.
3. **Place them where water stays**: along the foot, up one shady corner, on a ledge, in the joint below a step. The largest goes *away from the middle* of the piece. Keep the centre, ornaments and
   everything that is walked on free: worn places have no moss, and feet need a clear ground.
4. **Joints first, stone second.** Add to the value of the patch: + .45 x how hollow the surface is, - .2 x how much it bulges, + .35 x (1 - occlusion), + .1 x how far it looks up. The rim of the patch then
   creeps along the joints, and only its middle closes over the stone.
5. **Ragged at three sizes**: noise of about .7, .25 and .2 of the usual radius, weights .30, .15, .20. One size of noise looks like a cloud.
6. **One value for everything.** The same number per point drives colour, relief and roughness. The middle becomes a low cushion (12 mm), and the relief of the stone below fades there by 70 %,
   or cracks show through the moss.
7. **Paint**: a dull olive, not green. Ours measured .32, .33, .16 (sRGB) on stone of .24 to .53. Roughness .95, metal 0, lightness varied at three sizes by 13 to 20 %.

The cushion does not need to be in the game mesh. If moss lives only in the dense model, you can redo it later with **textures alone**: carve, bake, export on the unchanged mesh.
For three pieces that took 40 minutes from order to delivery, and the level only had to import pictures. Prove that nothing else changed: compare positions, normals, UVs and indices of old and
new .glb as arrays, not by eye.

**Match the colour by measuring the finished sheet**, not by typing the same number. Pick the moss pixels by hue and saturation on both sheets and compare lightness at 10, 50 and 90 %. With the same intent ours came out 9 %
darker than the neighbour's moss, because the darkening in hollows comes on top. We raised the base colour once and measured again: .26 / .31 / .37 against .27 / .31 / .36.

## Pieces that meet at an angle

Stands round an arena, a curved wall, a round tower, a bend of a track: the piece is a wedge.

    width of the piece at distance d from the centre = 2 x d x tan(step / 2)          every 18 degrees, d = 13.3 and 19.2 m: 4.2 m in front, 6.1 m behind

- Cut both sides by the plane through the centre. Get radius, step and pivot from the level, not from the old model, and write them into the description.
- **Let neighbours run into each other by 1 to 3 cm per side.** Exact contact leaves hairlines of sky after rounding. Hidden sides may be flat and dark, but nothing may stick out further than that.
- **Everything that runs through has a fixed height**: courses, ledges, treads, seats. Measure it on the exported file. Our seats came out 2.4 cm too high, because the exporter
  lifts a piece by its lowest point and one stone reached 1.6 cm below the ground. Press what is below zero flat instead, or level the piece by its treads.
- **Something upright near each end** (pier, post, buttress) makes the joint a corner that is meant to be there. A stone joint on the seam does the same.
- **Look at both ends of the row.** Where a ring opens, the last piece shows its side. Ours were bare and dark there. Side and back need real masonry too, half the texel density is enough.

### Patches across the seam

Symptom: every large patch ends in a straight vertical line. Cause: the piece stops, and the neighbour knows nothing about it. It is the loudest sign of a kit, louder than the repetition.
Cure: what leaves on the right has to come in on the left. We placed the points on both sides by hand and by eye. The function below does it exactly. We wrote it afterwards and tested it on
a made-up ring (both sides agree to seven decimals), not in a shipped piece.

```python
import numpy as np
from recipes import noise, step                  # scripts/ of this skill; run with that folder on the path

def spin(p, deg, centre):                        # turn points round the upright axis through centre = (x, y)
    a = np.radians(deg); c, s = np.cos(a), np.sin(a); x, y = p[:, 0] - centre[0], p[:, 1] - centre[1]
    return np.stack([x * c - y * s + centre[0], x * s + y * c + centre[1], p[:, 2]], 1)

def reach(p, lines):                             # 0 on a line, 1 at its radius
    e = np.full(len(p), 9.)
    for l in lines:
        l = np.asarray(l, float)
        for a, b in zip(l[:-1], l[1:]):
            d = b[:3] - a[:3]; t = np.clip((p - a[:3]) @ d / max(d @ d, 1e-9), 0, 1)
            e = np.minimum(e, np.linalg.norm(p - a[:3] - t[:, None] * d, axis=1) / (a[3] + (b[3] - a[3]) * t))
    return e

def ragged(p, size, seed): return .30 * noise(p, size * .7, seed) + .15 * noise(p, size * .25, seed + 1)

def patches(p, lines, size, seed=0, deg=None, centre=(0, 0)):
    """> 0 inside a patch. lines = [[(x, y, z, radius), ...], ...]; size = usual radius. With deg the piece stands every
    deg degrees round centre, front towards it: what runs over one side comes in again at the other."""
    p = np.asarray(p, float); e, n = reach(p, lines), ragged(p, size, seed)
    if deg:
        angle = np.degrees(np.arctan2(p[:, 0] - centre[0], p[:, 1] - centre[1])); own = n
        for k in (-1, 1):                        # the same place, in the axes of the neighbour on this side
            q = spin(p, k * deg, centre); e = np.minimum(e, reach(q, lines))
            n = n + .5 * step(k * angle, deg * .3, deg * .5) * (ragged(q, size, seed) - own)      # half and half on the joint
    return 1 - e + n
```

`patches(points, lines, .2, deg=18, centre=(0, -14.6))` is for a piece with its front towards -Y. Two traps in it: join the *shapes* of both neighbours but blend only the *noise* (blending all of it erased
the patch at the joint in our first try), and leave the hollows and occlusion of step 4 out of the last centimetres, for they differ from side to side. For a straight wall, shift by the length of the piece instead of turning.

**Mirroring every second piece** also makes the edges meet. It worked for the eight sides of a plinth with plain masonry. We would not do it with moss, cracks or stains: they turn into a butterfly at the joint
(expected, not tried).

## Repeating, seen from afar

- **Count how many copies one picture shows** before you make a second version: width of the picture in metres / width of the piece. For us 18 m / 4.6 m, so four. Seven steps two metres apart
  stand in one picture too, and there the same patch *is* visible every two metres. We left it, and it is the weakest place of that set.
- Even distances *inside* one piece are as bad as copies beside each other. Four tufts in a row on one wall already look like a pattern.
- **What stands in front decides.** A crowd on the stands broke the rhythm so well that the second version was never needed. Judge with everything in its place, or you repair what nobody sees.
- Cheapest first: take the landmark out, make sizes unequal, run patches over the seam, let something stand in front, a second *texture* on the same mesh for every other piece, and only then a second mesh. A second texture costs
  memory for one more set and no modelling at all.
- Two versions of one piece: put the largest patch on opposite sides, left foot in one and right foot in the other. That did more than any other difference.

## Wax, drips, slime

- **A run is a story**: it starts *inside* the rim, follows the wall, wavers a little, ends in a drop about a quarter wider than the run. No two of the same length, three to six per candle. Runs that begin outside the rim stand
  off like ears, and small dark gaps open behind them.
- Hollow top with a rounded rim, one notch where the wax broke out, a wide foot, and one common puddle made of tongues. Sink the puddle 3 cm into the ground.
- Fat candles: 8 to 9 cm (9 px) and more. Tips of the wicks at least 9 cm apart, or the flames melt into one. The wick is a part of its own; hand over its tips as sockets, for that is where the flame goes.
- **Lay the game mesh by hand** (rings round the candle, half tubes for the runs, the drawn outline for the puddle). Reducing the sculpt gave folds and 700 texture islands, by hand it was 260. The reduced
  bowls had dark creases like spokes that showed even from the game camera. Eight candles: 2,800 triangles.
- Wax over an edge is a piece of its own, pivot *on the edge*, puddle behind it, runs in front. It then fits every step in the level.

## Feathers

- Each feather is a curved blade with a raised shaft, split vanes and a worn rim, laid over a smooth body. Lay the rows from tail to head, each on the one behind it, like tiles from the eaves up. A bird of
  60 cm needed some 900. Put a closed skin below them, so that no ray of the bake falls through.
- Let every point remember its feather: number, place along it, place across. Then the paint is easy: own tone per feather, light rim, dark root, some old brown ones. With one even tone the bird was a grey lump.
- The game mesh is a body of rings; only wing and tail get the torn outline as geometry, traced from the shadow of the real feathers. 1,000 triangles sitting, 570 for the body in flight, 230 per wing. No transparency.
- The wing is a piece of its own, pivot in the shoulder, and reaches 2.5 cm into the body, so that no gap opens between -50 and +66 degrees.
- Faults of the first round: feathers over the eye; ends of the wings like tubes; tail tips too round; crest floating above the head; and a light ring round the eye, which made a grim bird look friendly.

## Cloth that hangs or lies, without simulation

- **Hanging folds** round a figure or a post: 15 to 21 all round, broad round ridges with narrow valleys (`sin(pi x f) ** .6`), each of another depth, drifting sideways on the way down. The depth grows from a tenth
  at the top to all of it at the hem; all of it was 1 % of the figure's height. Even depth from top to bottom is a curtain made of pipes.
- **A sack**: folds run together at the rope and die out at the belly; the bottom is pressed flat on the ground and bulges beside it. The first try looked like crumpled paper, until the folds became longer and fewer. 550 triangles.
- If the colour comes from a painting and the folds are now real, lift the painted shadows (we used lightness to the power of .8). Otherwise every fold is dark twice.
- **Cloth on a bar, made by two people.** Agree on the bar first: its axis (height and distance in front of the pole), thickness, length, where loops begin and end, and how far anything may stick out in front of the pole below it.
  Five numbers on both sides saved us a second simulation.

## Bare trees

- From above, the foot is what one sees. With a narrow foot ours read as a stump. Spread low claw roots (to 1.25 m on a tree of 6 m), and keep the collision smaller than the roots (1.0 m), since one can step on them.
- A painting shows branches only to the left and right. Give them depth towards all sides, or the tree is a hedge from the side.
- Model the main twigs only. The finest ones of the painting cost thousands of triangles and vanish below 4 px. We ended at 33,000 to 37,000 triangles, for an engine with virtual geometry; otherwise plan levels of detail.
- Dark teeth along the rims of branches come from paint that was projected edge-on. Limit the angle, and take the rim's colour from another view.

## Mistakes: symptom, cause, cure

| Symptom | Cause | Cure |
|---|---|---|
| Green dots from afar, rich moss close up | many tufts of one size at even distances | three to five connected patches, sizes about 7 : 3 : 1, the largest off the centre |
| Patch cut off by a straight line, once per piece | the patch ends with the mesh | let it run on into the neighbour, see above |
| Moss darker than the same moss next door | same base colour, but other darkening in hollows | compare the finished sheets at 10, 50, 90 % and correct once |
| Same green strip along every board | the paint patch cut from a picture still had moss on its rim | take growth and background out of paint patches *before* they go into the library |
| Treads or seats some centimetres off | exporter levels by the lowest point | press flat what is below zero; measure the exported file |
| Measured heights are right, the piece is wrong | the measuring script read the old delivery | let every check print path and time of the file it has read |
| Tops of stones glare pale blue from above | tops see the whole sky and were painted as light as the fronts | tops 10 to 14 % darker and a third less saturated |
| Delivery folder half empty, importer fails | script deleted the old folder, stopped at a file that somebody was reading, and never brought the new one in | swap whole folders by renaming, see below |

**Swap, do not delete.** A folder that others read must be the old one or the new one at every moment, apart from the blink between two renames. A rename works for the whole folder or not at all:

```python
import os, shutil, time
def swap(new, live, tries=30):                   # both on the same disk
    old = live + "_old"
    def move(a, b):
        for _ in range(tries):
            try: return os.rename(a, b)
            except PermissionError: time.sleep(2)            # Windows: somebody is reading a file in it
        raise SystemExit(f"{a} is in use")
    if os.path.isdir(old): raise SystemExit(f"{old} is left from an earlier run, look at it first")
    if os.path.isdir(live): move(live, old)
    try: move(new, live)
    except BaseException:
        if os.path.isdir(old): os.rename(old, live)          # put the old one back
        raise
    shutil.rmtree(old, ignore_errors=True)
```

Keep a copy of the last good version elsewhere as well, and tell whoever imports that the folder has changed.

## How we checked, and what that misses

1. **Three pieces side by side, at the true angle and radius**, from the game camera, at the true size (1920 x 1080, not scaled), with a grey figure. One piece alone shows neither seam nor rhythm. All of the faults
   with dots and seams were found in this picture and none in the review of the single piece.
2. Then, and only then, the seams enlarged twice.
3. The new piece beside an accepted neighbour with the same growth on it, plus the measured colour.
4. Arrays of old and new file compared, sizes and fixed heights measured on the *delivered* file.

This picture has one still light, no figures and no movement. It does not show flicker where two pieces overlap at the same height, nor how the level's lamps change the colour. We have not looked at either in the engine.
