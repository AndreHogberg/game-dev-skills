# The scripts

Python 3.10+, numpy, scipy, Pillow (tried with 3.12 on Windows; nothing in them is tied to it). No installs, no network, no engine. All read plain pictures and JSON and take plain paths.

Try them once on the invented examples, in a new folder:

    python example.py /some/new/folder
    blender -b --factory-startup -P blender_pictures.py -- --example /another/new/folder        (needs Blender; it prints the next two commands)

The first prints every call. What to expect: the lane to the west door is 0.80 m wide, at both ends of the long box; the dark figure has 0 % readable outline on the dark floor and nearly 100 % on the light one;
the lamp in `light_floor/p02` beats the figure (rank 2); `floor_tiled` repeats every 2.56 m, `floor_free` does not; twins among the spectators move from 0.6 m to about 1.9 m apart;
a rock lies on the track although the lane test lets a body of 4.8 m through; the hedge inside of the bend cuts a fifth of all lines of sight; `pale_way` vanishes in grey, `dark_way` is clear.

| Script | Input from your game |
|---|---|
| `points.py` | the walkable area as circles, boxes and an outer edge, or a way as a line with a width: export it from the rules, do not type it in |
| `way.py` | `plan`: speed and camera. `sight`: the same file as `points.py`, with heights. `look`: per place the picture and one in flat colours (`name_w.png`: way green, own figure red, signs blue) |
| `outline.py` | per place two pictures of the same moment: normal, and with the figure in one flat unlit colour (`name_m.png`) |
| `squint.py` | pictures from the play camera; `--camera ANGLE,DISTANCE,FOV,LINES` as in the neighbouring skills |
| `sheet.py` | folders of pictures with the same names, each with a `stamp.json` if possible |
| `repeat.py` | a view from straight above |
| `spread.py` | a list of places |
| `blender_pictures.py` | a level in a .blend file; runs inside Blender (seen with 5.3) |

Axes: a map seen from above, x to the right, y up, metres, headings in degrees from +x towards +y. Unreal: (x, -y) / 100. Godot: (x, -z). Unity: (x, z). Blender: (x, y). With one axis the wrong way round, left and right are swapped in every answer.
Two words mean different things: `--body` is the *width* in `points.py` (does it fit through) and the *height* in `squint.py` (how big is it in the picture); `--camera` is for a figure at a distance, `--chase` for an eye that moves along a way.

`outline.py` and `squint.py` were compared with the tools used in a real game on its pictures: the same order of light settings, numbers within one or two per cent. `repeat.py` was tried on four finished floors of that
game and on invented ones; what it reported on one of them were not marks in the ground but two equal fire bowls, so it sees repeated props too. Its limit is a guess.
`way.py`, `sheet.py`, `blender_pictures.py` and the parts of `points.py` for ways were written after a trial with a racing track and tried on its 50 pictures, on its level and on the invented examples. No finished game has used them yet.

`lookcommon.py` holds colour conversion and camera numbers, `wayline.py` the line of a way and the projection into the picture.
