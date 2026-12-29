"""Example for propkit.py: a road barrier that is repeated along a curve, 2 m from post to post, seen by a low camera.

    python propkit.py examples/track_barrier_end.py                the post that closes a row, first, so that the row can show it
    python propkit.py examples/track_barrier.py                    then look at the last picture of the sheet: seven pieces round two bends

What it shows: recipes, camera and style in one file for the whole set (toy_family.py); the pivot in the post, round which each piece turns; one post per
piece, because the next piece brings the other; every body thinner than the post at every height, so that no bend opens a gap; edges of 3 to 6 cm, because
toys are rounder than real things."""
from solids import ball, lathe, pillow, tube
from toy_family import CAMERA, CLEAN, RECIPES

NAME = "track_barrier"
SIZE = 1024
BELOW = .002
STEP = 2.
FOOTPRINT = (2.25, .49)
PIVOT = "the post, round which the piece turns"
CHAIN = dict(step=STEP, bend=(0, 0, 20, 20, 0, -25, -25), end="track_barrier_end")

# half of the cross-section, (side, height) from the floor up. The foot flares: its slope catches the light
HALF = [(.150, .0), (.170, .025), (.170, .105), (.158, .145), (.126, .235), (.114, .50), (.102, .560), (.070, .604), (.0, .620)]
MID = .31


def post(p):
    p.add(lathe([(.200, 0), (.240, .03), (.240, .10), (.230, .135), (.200, .215), (.196, .52), (.196, .625), (.182, .670), (.140, .693), (0, .700)], 20,
            crease=50), "yellow", name="post")
    p.add(ball(.118, 16, 8, cut=-.75).at((0, 0, .768)), "red", name="knob")


def build(p):
    post(p)
    s = [(h - MID, -w) for w, h in HALF] + [(h - MID, w) for w, h in HALF[-2::-1]]
    p.add(pillow(s, [(0, 0, MID), (STEP / 2 + .004, 0, MID)], .055), "red", name="block_red")
    p.add(pillow(s, [(STEP / 2 - .004, 0, MID), (STEP, 0, MID)], .055), "cream", name="block_cream")
    for k in (-1, 1):
        # round ends, well short of the posts: nothing stabs into them, not even in a bend
        a, b = .27, STEP - .27
        p.add(tube([(x, k * .112, .345) for x in (a, a + .024, b - .024, b)], [.026, .050, .050, .026], 8), "navy", name=f"bumper{k}", share="bumper")
