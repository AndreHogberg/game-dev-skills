# The kit

From flat paintings of a figure, or from a plan in words, to a finished game mesh with maps. Python 3.10 or newer with numpy, scipy, numba and opencv-python; Blender for `lowmesh.py` and the bake alone.
Written and tried with Blender 5.3, Python 3.12 and numpy 2 on Windows. Nothing installs itself, nothing goes to the internet, all paths are arguments.

**Frame of every file:** metres, Z up, the figure looks towards -Y, stands on z = 0, centred on x = 0; its own left hand is at +X. A camera is `yaw,pitch`: 0 front, 90 its left side, 180 back,
-90 its right side; pitch 53 looks down by 53 degrees. The game's camera is always `--camera ANGLE,DISTANCE,FOV,LINES`:
degrees down, metres to the figure, *vertical* field of view, height of the picture in pixels, for example `50,15,36,1080`. Put your game's numbers there, every judgement about size hangs on them.

## Try it: one made-up newt, start to finish

`<kit>` is this folder. The newt is a small courier with a cap, a cape and tufts of hair. In real work the paintings come from a painter or an image model; here the example draws stand-ins.

    mkdir try && cd try
    python <kit>/example/creature.py work --paintings                                        three "paintings"                                   20 s
    python <kit>/measure.py --height .879 --front work/front.png --left work/left.png --back work/back.png --out work       scale, axis, rows     10 s
    python <kit>/example/creature.py work                                                     the sculpt, and game meshes of cape and hair        25 s
    python <kit>/overlap.py work/sculpt.glb work/views.json --out check.png --fix             do the outlines agree?                              10 s
    python <kit>/look.py work/sculpt.glb clay.png --clay                                      look at it from five sides                           5 s
    python <kit>/crowd.py crowd.png work/sculpt.glb                                           six of them as the player sees them                 15 s
    python <kit>/visible.py work/sculpt.glb --what iris                                       does the player see its eyes?                        5 s
    blender -b --factory-startup -P <kit>/lowmesh.py -- work/sculpt.glb work/recipe.json work/low.glb --given work/given.glb                       1 to 3 min
    python <kit>/uvcheck.py work/low.glb && python <kit>/headcheck.py work/low.glb            before anything expensive                            5 s
    python <kit>/pink.py work/low.glb                                                         inside of a face, layers through each other?         5 s
    python <kit>/pose.py work/low.glb poses --pic poses.png --camera 50,15,36,1080            step, arms up, wave, fist, before there is a rig     5 s
    python <kit>/project.py work/low.glb work/views.json work/paint --sculpt work/sculpt.glb  the paintings on to the texture sheet               40 s
    python <kit>/colour.py work/paint/paint.npz colours.json tex/newt                         clean colours, paint, wear -> BC, ORM               10 s
    python <kit>/pack.py work/low.glb final/newt.glb --color tex/newt_BC.png --orm tex/newt_ORM.png
    python <kit>/look.py final/newt.glb newt.png --camera 50,15,36,1080
    python <kit>/check_delivery.py final

`colours.json` for the newt: `{"substances": {"skin": {"rough": 0.55}, "brass": {"metal": 1, "rough": 0.45, "hue": 6}, "hair": {"locks": 0.13}, "eye": {"rough": 0.25, "strokes": 0}, "iris": {"rough": 0.2, "strokes": 0}}}`

**Normal map, occlusion and edges** come from `bake.py` of the skill `game-blender-props`, which bakes part by part with the same names as here:

    python <props kit>/bake.py maps --low work/low.glb --high work/sculpt.glb --out bake/newt --size 2048 --distance .02 --distance-of head=.008        1 to 4 min
    python <kit>/colour.py work/paint/paint.npz colours.json tex/newt --ao bake/newt_AO.png --edge bake/newt_EDGE.png          and --normal bake/newt_N.png for look.py and pack.py

Without that skill: bake in Blender itself (Cycles, "selected to active", one part at a time, everything else hidden), or go without; the newt is then smooth but complete.

## Other ways through the kit

**Without paintings** `brush.py` starts from the plain colours of the materials, and a script of your own draws the rest with `paint.py` (its head comment is the manual):

    python <kit>/brush.py work/low.glb brush.json --sculpt work/sculpt.glb --tall .88 --out work/brushed.npz
    python <kit>/example/paint_newt.py work/brushed.npz work/painted.npz                      eyes, smile, stripes, checks, hem, seam: copy it for your figure
    python <kit>/colour.py work/painted.npz colours.json tex/newt --ao bake/newt_AO.png --edge bake/newt_EDGE.png

**Hands** alone, for any figure that has joints, bare or in gloves; into your own figure as a library, see the head of the file:

    python <kit>/joints.py figure.glb                                                         which joints are there, are left and right the right way round?
    python <kit>/hand.py hands.glb --joints figure.glb --high hands_high.glb                  low mesh and sculpt, looking like example/hand.jpg

**Small figures without sculpt and bake**, no Blender at all (`references/short-way.md`):

    python <kit>/example/villager.py out && python <kit>/palette.py out/*.glb --out final/village

## Which script for what

| Script | Does | Needs |
|---|---|---|
| `measure.py` | paintings -> scale, axis, rows, gridded crops for exact points; says where the paintings contradict each other | front view, more are better |
| `sdf.py` | library: grown forms as distance fields (muscles, faces, boots), creases, relief from a height map, trimming to a painted outline | |
| `sheets.py` | library: cloth, leather, locks of hair as exact surfaces; sculpt and game mesh from one function | |
| `cage.py` | library: game mesh laid by hand ring by ring and pulled on to the sculpt, for hands, sleeves, tails | field from `sdf.py` |
| `hand.py` | hand with five fingers, bare or in a glove, from its joints: sculpt and game mesh with rows at every joint | joints, or proportions |
| `joints.py` | which joints a file has, in whose names (Unreal, Unity, Godot, Mixamo, Rigify), hands on the right arm? | any .glb with joints |
| `overlap.py` | model against painting, per view, in per cent and as a picture; `--fix` corrects the frame, not the model | `views.json` |
| `look.py` | pictures in seconds: clay, colours, all maps, beside the paintings, as small as in the game; `--face` from the game's angle, `--wire` rows, `--flat` even light, no shadows | any .glb |
| `crowd.py` | six of them running in four directions, on your floors and in black, beside other figures, old above new | any .glb |
| `visible.py` | what share of eyes, badge or grip the game camera sees, and what hides the rest | sculpt with materials |
| `headcheck.py` | can one look into the head or through it? | any .glb |
| `pink.py` | the inside of a face showing, pieces inside out, layers of cloth through each other: before every bake | any .glb |
| `pose.py` | bends the mesh over its joints: rest, step, arms up, wave, fist; how much is each part stretched? | mesh with joints |
| `lowmesh.py` | inside Blender: sculpt -> game mesh part by part, UVs on one sheet, folded islands mended (`uvfix.py`) | sculpt, recipe |
| `uvcheck.py` | folded, doubled, stretched places of the texture sheet | mesh with UVs |
| `project.py` | paintings on to the texture sheet: visible, not grazing, right substance | mesh, `views.json` |
| `brush.py` | brush strokes along the fall of the cloth, damage at hems: for large plain surfaces | from project.py, or any mesh |
| `paint.py` | library: eye, cheek, lips, seam, hem, stripes, checks, flowers, when no painting shows them | from brush.py or project.py |
| `palette.py` | the short way to colour: one tiny shared texture, light in the corners | any .glb with material colours |
| `colour.py` | clean colour per substance + tone + paint + occlusion + wear -> BC, ORM, E | from project.py or brush.py |
| `pack.py` | game mesh + maps -> one .glb, keeps names and joints | |
| `check_delivery.py` | are the files whole? png, glb, fbx, json; glb against fbx | a folder |
| `common.py` | reading and writing .glb, drawing; imported by the others | |
| `example/creature.py`, `paint_newt.py`, `coat.py`, `villager.py` | to copy from: the newt, its drawing without a painting, a coat, three small villagers | |

Every script explains itself with `--help`; the libraries have their manual at the top of the file.

## Limits

- `.glb` only (Blender writes and reads it); no Draco or meshopt compression; skeletons and clips are ignored, positions are read as stored. Export single poses if you want to see them in `crowd.py`.
- Only orthographic paintings: front, left, right, back, or any other `yaw`/`pitch` in `views.json`. A three-quarter picture with perspective is a help for the eye, not for these scripts.
- One texture sheet and one material per figure.
- `pose.py` guesses its weights from the joints. It shows a bad cut in seconds; it does not replace the weights of a rigger.
- `hand.py` makes human hands with five fingers. Claws, paws and four fingers: `cage.py` by hand.
- Memory: `project.py` 1.5 GB at 2048, 5 GB at 4096. A sculpt of 2 million triangles needs about 3 GB in `lowmesh.py`.
- `look.py` and `crowd.py` have no perspective and no real shadows. Judge shape and contrast there, mood in the engine.
- The first start of a script takes some 20 seconds longer (numba translates once).
