# The kit

Python 3.10 or newer with numpy, scipy, Pillow (`cutout.py` also opencv-python). Blender for occlusion, bakes and pictures; written and tried with 5.3 on Windows. Nothing installs
itself, nothing goes to the internet, nothing has fixed paths: results land in the folder you are in, or in `--out`. What the shapes want stands in `../references/parts.md`.

    BLENDER            environment variable: Blender's program file, or a whole command that starts it (for a queue on a shared machine)
    BLENDER_THREADS    how many cores it may take

## Five minutes

    mkdir try && cd try
    python <kit>/propkit.py <kit>/examples/vending_machine.py

Then open `vending_machine_look.png` (it should look like `examples/vending_machine_look.jpg`) and read `examples/vending_machine.py`. Copy it, change it, run again. While you work on the shape, `propkit.py mine.py build look`
is enough. The steps: `build ao paint export check look`; the mesh is always built afresh, so no step can run on an old one.

    vending_machine/             .glb, pictures, .json: this folder is what you hand over
    vending_machine_look.png     the sheet for your eyes
    _work/vending_machine/       in between, may be deleted

| Example | Shows |
|---|---|
| `vending_machine.py` | one rich piece for a camera from above: openings, copies, label, sockets |
| `toy_family.py`, `track_barrier.py`, `track_barrier_end.py` | a set: camera, style and recipes in one shared file; pieces that meet, seen from a low camera, clean and shiny |
| `swatches.py` | every substance on one board: run it when you change recipes |
| `kart_set.jpg` | only a picture: what somebody made who had nothing but this skill. The scene with road and kart is from a script of theirs |

On one desktop processor the example took 3 to 5 minutes, depending on what else was running; most of it goes to Blender's occlusion and pictures, about 40 s to painting 2048 x 2048.

## A description file

| Name | Meaning |
|---|---|
| `NAME` | name of the piece and of all files |
| `build(p)` | adds parts: `p.add(part, "recipe", name=, tone=, weight=, share=, seed=, picture=)`, sockets: `p.socket("light", (x, y, z))` |
| `RECIPES` | own substances, added to those of `recipes.py` |
| `SIZE` | texture, 2048 if missing. `DENSITY` limits the texels per metre |
| `BELOW` | faces wholly under this height are dropped (the underside) |
| `CAMERA` | `dict(angle=50, distance=15, fov=36, height=1080)`, for a low camera `eye=1.5` (metres over the floor) instead of `angle`. The command line wins. Without either the script says that it guesses |
| `CLEAN` | `True` for smooth, flat or toy-like styles: the checker then accepts a flat normal map and nearly white colours |
| `PIVOT` | a few words if the origin is meant to lie beside the middle ("the hinge"): no warning then |
| `CHAIN` | pieces that meet: `dict(step=2, bend=(0, 0, 20, -20), end="name_of_the_last_piece")`; the sheet shows them as a row round a bend instead of single copies |
| `GROUND` | height of the floor for the occlusion, 0; `None` for things that are held or hang |
| `FOOTPRINT` | (width, depth) that the checker holds against the piece |
| `REFLECTION` | .022 if colours were picked from a painting or photograph, else leave out |

Files beside the description can be imported (a set keeps its recipes, camera and own shapes there). Do not give them the name of a script of the kit. A substance that you
write yourself drifts by 8 % in lightness unless it says `drift=0`.

Metres, z up, front towards -Y, origin where the pivot shall be. `picture=dict(image=array, box=(x0, z0, x1, z1), glow=0..1)` lays a label or a screen on the front (-Y) face of a part, in
the part's own axes; other faces: `look=(x, y, z)`, the picture's axes stay x and z.

## Each script alone

    python check_glb.py thing.glb --camera 50,15,36,1080          any .glb, not only from this kit
    python gameview.py thing.glb --angle 50 --distance 15 --fov 36 --beside old.glb --copies 7
    python gameview.py fence.glb --eye 1.5 --distance 5 --fov 60 --chain 2 --bend 0,15,15,-20 --end post.glb
    python bake.py maps --low low.glb --high high.glb --out bake/thing --size 2048 --apart ring --green down
    python bake.py occlusion --low low.glb --out ao.png
    python cutout.py leaves.png --points 9 --height .12
    python letters.py "START" start.json --fat .05
    python unity_masks.py "*/*_ORM.png"
    python glbio.py thing.glb

The sheet never shows more than one picture of the game holds: at a near camera `--copies` gets fewer, and a note says so.

Limits: `glbio.py` reads no Draco or meshopt compression and no skeletons (positions as stored); it writes one material per file. `propkit.py` makes one mesh with one material and one sheet per piece; there is no tool for a common sheet or for levels of detail (`../references/bake-uv-export.md`, "Not in the kit").
`atlas.raster` works triangle by triangle in Python: fine up to some 100,000 triangles.

## Together with game-blender-characters

That skill has, in its `scripts/`, the tools for grown and soft things: `sdf.py` (sculpting with distance fields), `lowmesh.py` (soft sculpt to game mesh), `measure.py` and `overlap.py`
(concept pictures as measuring tools), `uvcheck.py` (stricter than `check_glb.py` on faces, and finds places that are used twice), `look.py` (quick pictures without Blender, no perspective
or cast shadows), `crowd.py` (several figures at true size, new below old). They take the game camera like `check_glb.py`: `--camera ANGLE,DISTANCE,FOV,LINES`. `bake.py` was used there on a figure of six bent parts, 680,000 dense triangles, 2048, `--over 2`: 238 s, at most 2.7 % of
the rays without a hit (hair). It uses `bake.py`, `check_glb.py` and `gameview.py` from here. Both hand over nothing but .glb and .png, so each works without the other.
