"""coat.py: made-up example for brush.py. The skirt of a long courier's coat for a figure of 1.7 m: folds, a lining of its own colour, a brass border at the hem.

    python coat.py work        -> work/coat_sculpt.glb (dense), work/coat_low.glb (game mesh with UVs), work/coat_brush.json, work/coat_colours.json
    python ../brush.py work/coat_low.glb work/coat_brush.json --sculpt work/coat_sculpt.glb --tall 1.7 --out work/coat.npz
    python ../colour.py work/coat.npz work/coat_colours.json work/coat
    python ../look.py work/coat_low.glb work/coat.png 180,8 180,53 90,10 --color work/coat_BC.png"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.dont_write_bytecode = True
from common import write_glb
from sheets import along, drape, sheet

COLOUR = dict(wool=(.30, .33, .42), lining=(.78, .45, .22), brass=(.72, .55, .24))
AXIS = ((0, 0, 0), (0, 0, 1))


def coat():
    t = np.linspace(.35, 2 * np.pi - .35, 60)                                       # open in front, so that the legs can step out
    top = np.c_[.17 * np.sin(t), -.13 * np.cos(t), np.full(60, 1.02)]               # 2 cm under the belt line
    hem = np.c_[.36 * np.sin(t), -.33 * np.cos(t), .20 + .03 * np.cos(t)]           # 18 cm further out than the grip: room for a knee
    hang = drape(top, hem, folds=11, depth=.028, bulge=.015, uneven=.5, seed=4)
    ripple = lambda u, v, p: .004 * np.sin(u * 95 + 3 * np.sin(v * 4)) * np.clip(v * 2 - .3, 0, 1)          # narrow folds only the sculpt has
    parts = [sheet("coat", hang, .012, "wool", "lining", outside_from=AXIS, size=(420, 200), game=(56, 14), relief=ripple, colours=COLOUR)]          # 14 rows on 82 cm: one every 6 cm
    border = lambda u, v: along(hang, u, .965 + .035 * np.asarray(v, float), .010, AXIS)[0]          # on the same function: it cannot float or sink in
    parts.append(sheet("border", border, .008, "brass", outside_from=AXIS, size=(420, 12), game=(56, 2), colours=COLOUR))
    return parts


def pack(parts):
    """both pieces one below the other on a square sheet"""
    y, w = 0., max(np.ptp(p.uv[:, 0]) for p in parts)
    for p in parts:
        p.uv = p.uv - p.uv.min(0) + [0, y]
        y = p.uv[:, 1].max() + .02
    for p in parts:
        p.uv = .005 + .99 * p.uv / max(w, y)
    return parts


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    folder = sys.argv[1]
    os.makedirs(folder, exist_ok=True)
    high, low = zip(*coat())
    write_glb(f"{folder}/coat_sculpt.glb", high)
    write_glb(f"{folder}/coat_low.glb", pack(low))
    with open(f"{folder}/coat_brush.json", "w") as h:
        json.dump(dict(substances=dict(wool=dict(damage=.05, damage_colour="8f7d62", near=["brass"]))), h, indent=1)
    with open(f"{folder}/coat_colours.json", "w") as h:
        json.dump(dict(substances=dict(wool=dict(tone=1, fine=1, strokes=0, hue=40, rough=.88), lining=dict(rough=.75), brass=dict(rough=.4, metal=.85))), h, indent=1)
    print("sculpt", sum(len(p.f) for p in high), "triangles, game mesh", sum(len(p.f) for p in low))
