"""paint_newt.py: paint.py at work on the newt of creature.py, as if there had never been a painting. Copy it and change the numbers.

    python ../brush.py work/low.glb brush.json --sculpt work/sculpt.glb --tall .88 --out work/brushed.npz       brush.json: {"substances": {"wool": {"depth": 0.06}, "felt": {"depth": 0.06}, "skin": {"depth": 0.05}}}
    python paint_newt.py work/brushed.npz work/painted.npz
    python ../colour.py work/painted.npz colours.json tex/painted       with "tone": 1, "fine": 1, "strokes": 0, "hue": 100 for every substance

All numbers are the ones that built the model: centre of the eye, line of the mouth, function of the cape. So every drawing sits where the form is."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.dont_write_bytecode = True
from paint import Paint
from sheets import drape

if len(sys.argv) != 3:
    sys.exit(__doc__)
A = Paint(sys.argv[1])
# body: the belly is a substance of its own, and its border runs along the faces of the game mesh, jagged. So: skin over it, stripes, then the belly drawn clean
i = A.on("body")
A.ink(i, (A.kind[i] == A.kinds.index("belly")) * 1., "73b89e")
A.stripes("body", gap=.05, wide=.020, colour="2f7f86", much=.7)
x, y, z = A.P[i].T
A.ink(i, A.soft(np.hypot(x / .115, (z - .29) / .16) * .13 - .13) * (y < -.02), "e6d69e")          # soft(d): 1 inside, 0 outside, one texel wide; d in metres
# head
A.cheek("head", at=(.105, .610), size=(.030, .022), colour="e0785e", much=.7)
x = np.linspace(-.075, .075, 21)
A.lips("head", np.c_[x, .603 + .018 * np.linspace(-1, 1, 21) ** 2], "b5563f", full=.004)
A.eye("eyes", centre=(.073, -.098, .682), look=(.10, -.95, .32), iris="c07a1e", size=36., hole=17.)
# cape: checks, and a hem that follows the function the cape was made with
A.checks("cape", gap=.036, wide=.010, colour="f2d9a0", much=.6, kind="wool")
t = np.linspace(-2.45, 2.45, 40)
top = np.c_[.085 * np.sin(t), .02 + .085 * np.cos(t), np.full(40, .545)]
hem = np.c_[.235 * np.sin(t), .03 + .215 * np.cos(t), .30 + .018 * np.sin(4 * t) - .05 * np.cos(t)]
A.hem("cape", at=.012, wide=.009, colour="f2ead6", thread="8a5222", fn=drape(top, hem, folds=7, depth=.014, bulge=.02), kind="wool")
# cap: flowers, and a seam over the top. Its points are rough, they are laid on to the cloth
A.flowers("cap", gap=.05, size=.010, colour="f2ead6", kind="felt")
A.seam("cap", [(0, y, z) for y, z in ((-.09, .82), (-.03, .875), (.05, .90), (.12, .87), (.17, .80))], "141c3c", thread="d8c48a", kind="felt")
A.save(sys.argv[2])
