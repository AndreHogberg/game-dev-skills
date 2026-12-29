---
name: game-blender-props
description: Builds finished game props in Blender by script - crates, machines, furniture, weapons, vehicle parts, modular houses and walls, fences, rocks, plants, banners, spectators, meshes for effects - with clean game meshes, textures, checks and pictures from the real game camera. Use it when somebody says "make me a barrel for the level", "the shop looks empty", "these props look like plastic", "everything looks copied", "the sword is too thin in the hand", "bake this sculpt", or asks for a set of assets in one style. Not for heroes and creatures (game-blender-characters), placing and light (game-levels-lighting), or particles (game-vfx).
---

# Props, weapons, buildings and other hard things

## What good looks like

Look at the piece in the game, from the camera of the game, at the size it really has. It is good when

1. one can say in a second what it is, from the outline alone;
2. light catches its edges and the sides that the camera sees, and hollows are dark, wherever the lamp stands;
3. it looks *built*: boards are fixed to something, stones lie in courses, everything has a thickness;
4. it is visibly of one family with its neighbours: same chamfers, same wear, same handful of substances;
5. ten copies in one picture do not look like ten copies;
6. it stays behind the figures and the play. Set dressing that pulls the eye away from them is a fault, however pretty (in a dark world by being the brightest thing).

Close-up beauty is not on the list. Most lost hours of our artists went into detail that nobody could see in the game.

## Before you begin: five answers

Get them from the project's documents or measure them; ask only for what cannot be found.

| Question | Why |
|---|---|
| **Camera**: degrees down (a low one: its height over the floor), distance, vertical field of view, lines of the picture. Also: closest view (menu, shop)? | decides size of every detail, texture, triangles |
| **Style**: is there an art bible or one accepted piece? | the style comes from there and not from this skill |
| **Size and footprint** in metres, largest scale in the level | a piece 20 cm too wide closes a path |
| **Pivot, front, sockets** as the project has them | wrong ones break every placed copy |
| **How many copies, and what stands beside it?** | decides sharing, second versions, lightness |

    pixels per metre = lines / (2 x distance x tan(field of view / 2))         15 m, 36 degrees, 1080 lines: 111

With that number: nothing on its own under 4 px, chamfers of 1 to 1.5 px, raised ornament of 6 px and more, 1.5 to 3 texels per pixel.
At 111 px per metre that is 4 cm, 10 to 14 mm, 5 cm, and 170 to 330 texels per metre. With a camera at 2 m everything is a
fourth of that; toys take three to five times the chamfer. The table for other cameras stands in `references/shape-and-camera.md`; read that file before the first
piece of a project, and whenever a piece "looks good in Blender but not in the game".

**Most examples here come from a camera that looks down.** If yours looks down by less than about 25 degrees (behind a kart, over a shoulder), read "the side towards the camera" wherever
this skill says "top", and see "A low camera" in that file: tall signs then lean *down*.

## The way, step by step

### 1. Plan in words, top first

Write five lines: what it is and one thing that has happened to it; three to seven main shapes with sizes; what the camera sees most of (from above the top) and whether one knows the thing from there; the two
main substances and the accent; what is *left out*. For a set, plan all pieces at once, with a list of what they share
(rivets, brackets, boards, wear).

A concept picture is a source for design, colour and outline. It is not a list of details to be copied.

### 2. Grey dummy from the game camera

A dummy is a description file as in step 4 with three to ten boxes of the right size. If the real parts are quickly written, take those at once. Then

    python <kit>/propkit.py bench.py build look --angle 50 --distance 15 --fov 36 --height 1080        (low camera: --eye 1.5 instead of --angle)

with the numbers of *your* game; for a set they stand once in the shared file (`CAMERA`). This makes the **sheet**, `bench_look.png`: rows 1 and 2 show the piece large, coloured and grey, row 3
at the size it has in the game, beside a figure, with its black outline and a row of copies. Look only at row 3 and change proportions now: it takes a minute here
and an hour after the texture. Tip faces, signs and screens towards the camera.

### 3. Choose how to make it

- **Direct** (made things, clean or stylised looks): real parts with chamfers, relief and wear by recipe. `propkit.py`, minutes per round.
- **Over a dense model** (rock, carved stone, skulls, roots, torn metal): sculpt, light mesh body by body, `bake.py maps`. Hours.
  The tools for soft sculpting by distance fields and for projecting a painting belong to `game-blender-characters`
  (`scripts/sdf.py` and its neighbours there). If that skill is missing: Blender's own sculpting, remesh and multires do as well, and
  instead of projecting, lay cut-out patches of the painting on the faces by hand (`references/materials.md`).
- **Tiling sheets** (floors, long walls, cliffs over 10 m): one unique texture would be too soft. Build modules and use tiling materials in the engine; this
  kit makes only the modules.

### 4. Build it from parts, the way it would be built

Write a description file as in `scripts/examples/vending_machine.py`:

```python
from solids import *
NAME = "bench"; SIZE = 1024; BELOW = .002; FOOTPRINT = (1.7, .5)
RECIPES = dict(slat=dict(colour="#b98a56", vary=.08, rough=(.6, .8), metal=0, relief=[("grain", .011, .001)], cavity=.3))
def build(p):
    for i in range(3): p.add(box((1.6, .11, .035), .006, wobble=.6, seed=i).at((0, (i - 1) * .13, .45)), "slat", tone=.03 * (i - 1))
    for s in (-1, 1): p.add(plate([(-.2, 0), (.2, 0), (.16, .43), (-.16, .43)], .04, .006).at((s * .6 + .02, 0, 0), (0, 0, 90)), "cast_iron", share="leg")
```

- `box`, `round_box`, `plate`, `tube`, `pillow`, `lathe`, `drum`, `ball`, `sheet`, `rivet`, `polytope`, `letters`: what each one wants, one line per call, in `references/parts.md`. Read that instead of the source.
- Cloth takes a function: `sheet(lambda u, v: np.c_[u * .7, .05 * np.sin(6 * u), 1.9 - v * .4], 9, 3, .02)`.
- Give each part a name, its own `tone`, and a `seed`. Copies get `share="word"` and use one place in the texture.
- Let parts run into each other by some millimetres. What lies completely inside another part is dropped by the script.
- Lay moving or lit parts as sockets: `p.socket("flame", (0, 0, 2.3))`.

*Check*: `build look` again, everything is still grey. Rows 1 and 2 for faults, row 3 for the decision. No texture before row 3 is right.

### 5. Substances

Take the project's recipes; if there are none, copy those you need from `scripts/recipes.py` into one file beside the descriptions, import it there, and change them to the
art bible *before* the second piece exists (`scripts/examples/toy_family.py` with its two barriers shows it). One substance = one recipe for all pieces. `scripts/examples/swatches.py` puts them all on one board: bring that board into the
engine once and tune the recipes there, in the real light.
Read `references/materials.md` when you paint: roughness and metal values, wear with a reason, why dark colours turn milky, taking paint from a concept picture.

**Clean looks.** Shiny toys, new enamel: recipe `gloss` (no wear, no dirt, `drift=0`), rounder edges, and something in the level to mirror. Flat, low-poly or pixel: recipes without relief, wear and dirt, `vary` for the
tone of single parts, small texture, filter off in the engine. Write `CLEAN = True` into the description. Shapes, pivots, sharing and checks stay the same.

### 6. Occlusion, paint, export, checks

    python <kit>/propkit.py bench.py --angle 50 --distance 15 --fov 36 --height 1080

makes everything: in `bench/` the .glb, the pictures and `bench.json` (size, sockets, direction of green), beside it `bench_look.png`. Then

1. read the report of `check_glb.py`. ERROR has to go. Every WARN gets a look at the place that it names; some are right as they are: an open bottom on the floor, a
   pivot in the post (`PIVOT`), and in a clean style a flat normal map and nearly white colours (`CLEAN`). *Roughness is one flat value* is never right: let it vary by .1 even on new plastic;
2. look at the sheet at 100 %, first row 3, then the others. Compare with the concept or the accepted neighbour *side by side* (`gameview.py new.glb --beside old.glb`), not from memory;
3. write down what the three weakest things are, repair them, once. A second round if row 3 still has a fault. Then the next piece: the weakest piece in
   the picture decides how the place looks. **Things that meet** (fences, barriers, rails) are judged as a row round a bend: `CHAIN` in the description, or `gameview.py --chain 2 --bend 0,15,15,-20`.

### 7. In the engine

Put it beside a figure and beside two finished neighbours, in the real light, and move the camera. Look for flicker on thin edges, a wrong green channel (dents
look like bumps under light from above), glow that is too strong, feet that hover. Replace an old piece only after the new one has been seen beside it, with the same pivot, front and footprint.
Details for Unreal: `references/bake-uv-export.md`.

## Decisions and their reasons

- **Real chamfers instead of baked ones.** A chamfer in the mesh with weighted normals costs 44 triangles per box, needs no dense model and
  never shows a wrong seam. Baked round edges are the choice for a very tight triangle budget.
- **Hard parts stay separate bodies** in one mesh. Welding them costs triangles and brings bad normals. The joint is hidden by occlusion.
- **Each body is made light on its own**, never the finished whole (see traps).
- **Geometry instead of transparent cards** for leaves, grass, torn cloth, feathers. `scripts/cutout.py` cuts them out of a picture.
- **Occlusion in its own channel**, not in the colour, unless the style is unlit.
- **Names of parts everywhere.** Checks can then say "flap floats 10 mm" instead of "island 37".
- **Not in the kit**: several small pieces on one common sheet, and levels of detail. By hand or in the engine: `references/bake-uv-export.md`.
- **The description file is the source.** Never repair the exported file by hand: the next run brings the fault back.

## Special kinds, one file each

| You make | Read |
|---|---|
| first piece for a new camera; faces, signs, outlines, budgets | `references/shape-and-camera.md` |
| a description file: what the calls want | `references/parts.md` |
| anything with texture | `references/materials.md` |
| weapons, tools, shields, held things | `references/weapons.md` |
| fences, barriers and tracks round a bend; houses, walls, roofs, rocks; many copies | `references/buildings-and-sets.md` |
| grass, leaves, ivy, banners, awnings, spectators, meshes for effects | `references/foliage-cloth-crowd-effects.md` |
| moss and patches across seams, kits that meet at an angle, repetition far away, feathers, wax, cloth on a bar | `references/plants-cloth-and-kits.md` |
| dense model onto game mesh, texture coordinates, import | `references/bake-uv-export.md` |
| something looks wrong and you do not know why | `references/traps.md`, first |

## The seven traps that cost most

1. **Judged too close.** Shapes were chosen in a flattering close view and fell apart at game size. Row 3 first, always.
2. **Judged from the wrong height.** From above, the skull was an egg and the shop's sign a line; for a low camera a stack of tyres was only a ribbed drum.
3. **The whole model reduced at once.** Stones melted into spikes. Reduce every body on its own.
4. **Small end faces with paint from the side.** Streaks that look like a broken bake. Faces stretched over 2 : 1 are only the candidates: look at each, most of them show nothing.
5. **Numbers all fine, half of the parts missing.** A loader stopped early. Grey picture (row 2) and the number of parts before every delivery.
6. **Things that hover by millimetres.** `check_glb.py` finds floating shells; in the level, look at the feet.
7. **Dark colours turn milky.** The painting already contained the white reflection: subtract .022 linear from non-metals.

More, with cause and cure: `references/traps.md`.

## Scripts

All take plain paths and work from any folder; `--help` prints the manual of each. Python 3.10+ with numpy, scipy and Pillow; Blender 5.3 was used for occlusion, bakes and
pictures (set `BLENDER` to its program file if it is not found). Details and the test run: `scripts/README.md`.

| Script | Does |
|---|---|
| `propkit.py` | description file -> mesh, textures, .glb, checks, picture |
| `solids.py`, `recipes.py` | the parts and the substances you write descriptions with |
| `gameview.py` | any .glb at game size, grey, outline, beside others, as a row of copies or a chain round a bend |
| `check_glb.py` | measures any .glb and names the place of each fault |
| `bake.py` | normal, occlusion, edge and substance maps from a dense model, part by part; occlusion alone |
| `cutout.py` | painted leaves, rags, feathers -> small meshes along their outline |
| `letters.py` | a word in a free font -> outlines for signs in relief |
| `unity_masks.py` | roughness and metal as Unity's own shaders want them |
| `atlas.py`, `glbio.py`, `blend.py` | packing, reading and writing .glb, starting Blender; for your own scripts |

## Working on a shared machine

One heavy bake at a time, and watch the free memory: several big jobs beside an open engine crashed ours. Test in a new folder with a unique name of its own, and look inside before you clear one.
Pictures for looking go into one place, finished pieces into another; never write over the version that is in the game.

## What we do not know

- The direct way was tried on made-up pieces: a vending machine, and by somebody who had only this skill a set of six for a kart race (`scripts/examples/kart_set.jpg`). It was never in a shipped level.
  Its shapes, chamfers, wear and checks come from pieces that are in our game; those were mostly painted from concept pictures.
- Numbers for first person and for phones are reckoned, not tried.
- Whether players notice repetition that we notice, nobody has tested.
