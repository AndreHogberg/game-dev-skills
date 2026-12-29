"""Example for propkit.py: every substance of recipes.py on one board, a block, a knob and a strip each. Run it when you change recipes, and
once at the start of a project: this board, in the engine and in the light of the game, is the family that all pieces belong to.

    python propkit.py examples/swatches.py --distance 5

Order, front row first, left to right: as they stand in recipes.py."""
from recipes import RECIPES as ALL
from solids import box, lathe, tube

NAME = "swatches"
SIZE = 2048
ACROSS = 5


def build(p):
    for i, m in enumerate(ALL):
        x, y = (i % ACROSS - (ACROSS - 1) / 2) * .62, (i // ACROSS - 1) * .62
        p.add(box((.44, .30, .30), .012, wobble=.8, cuts=3, cut=.015, seed=i).at((x, y + .06, .15)), m, name=f"{m}_block")
        p.add(lathe([(0, 0), (.055, 0), (.075, .03), (.075, .07), (.045, .10), (0, .11)], 14).at((x - .13, y - .19, 0)), m, name=f"{m}_knob")
        p.add(tube([(x - .02, y - .19, .03), (x + .21, y - .19, .03)], .028, 8, bevel=.006), m, name=f"{m}_strip")
