"""Example for propkit.py: a street vending machine, 1.9 m high, for a game seen from above at an angle.

    python propkit.py examples/vending_machine.py

What it shows: big shapes first; every opening is real depth instead of a dark picture; no transparent glass; copies share
their place in the texture; the lid leans towards the camera because the camera sees the top more than the front."""
import numpy as np
from solids import box, lathe, plate, rivet, sheet, tube

NAME = "vending_machine"
SIZE = 2048
BELOW = .002
FOOTPRINT = (1.22, .92)
W, D, H = .98, .74, 1.62  # the cabinet without lid and feet

# what differs from the stock; the rest comes from recipes.py
RECIPES = dict(
    body=dict(colour="#c2452f", vary=.02, drift=.05, rough=(.34, .50), metal=0, relief=[("dents", .16, .0012), ("noise", .012, .00004)], cavity=.10,
              wear=dict(colour="#e08a6c", metal=0, rough=.5, width=.006, amount=.50), dirt=dict(colour="#3a2620", rough=.85, amount=.55)),
    trim=dict(colour="#e9dcc0", vary=.03, drift=.025, rough=(.40, .55), metal=0, relief=[("dents", .09, .0006)], cavity=.10,
              wear=dict(colour="#8f9294", metal=1, rough=.35, width=.004, amount=.50), dirt=dict(colour="#4a3a2a", rough=.85, amount=.60)),
    drink_a=dict(colour="#e3b23c", vary=.0, rough=(.30, .40), metal=0, relief=[], cavity=0),
    drink_b=dict(colour="#3f9aa0", vary=.0, rough=(.30, .40), metal=0, relief=[], cavity=0),
    drink_c=dict(colour="#d8e0d4", vary=.0, rough=(.30, .40), metal=0, relief=[], cavity=0))


def screen():
    """a small picture made on the spot: three bars and a frame. A real project loads its own label here"""
    im = np.zeros((48, 64, 3), np.float32) + (.05, .16, .16)
    im[4:44, 4:60] = (.08, .30, .28)
    for i, w in enumerate((40, 26, 33)): im[11 + i * 11:16 + i * 11, 10:10 + w] = (.62, .95, .80)
    return im


def ring(w, h, x=0., z=0.):
    return [(x - w / 2, z - h / 2), (x + w / 2, z - h / 2), (x + w / 2, z + h / 2), (x - w / 2, z + h / 2)]


def build(p):
    f, z0 = -D / 2, .10  # front of the cabinet, height of its floor
    win, slot = ring(.60, .98, -.13, z0 + 1.00), ring(.60, .24, -.13, z0 + .28)
    # the frame is one plate with two real openings
    p.add(plate(ring(W, H, 0, z0 + H / 2), .16, .016, holes=[win, slot]).at((0, f, 0)), "body", name="front")
    p.add(box((W, D - .16, H), .016).at((0, .08, z0 + H / 2)), "body", name="cabinet")
    # window: a lit back wall, shelves, bottles
    p.add(box((.60, .012, .98), 0).at((-.13, f + .153, z0 + 1.00)), "lamp", name="light", weight=.4)
    for i in range(4):
        z = z0 + .535 + i * .235
        p.add(box((.60, .13, .018), .004).at((-.13, f + .09, z)), "steel", name=f"shelf{i}", share="shelf")
        for k in range(5):
            bottle = lathe([(0, 0), (.036, 0), (.040, .012), (.040, .105), (.017, .150), (.017, .172), (0, .176)], 8)
            p.add(bottle.at((-.355 + k * .1125, f + .085, z + .009), (0, 0, 45 * ((i + k) % 3))), "drink_" + "abc"[(i * 2 + k) % 3],
                    name=f"bottle{i}{k}", share="bottle" + "abc"[(i * 2 + k) % 3], weight=.8)
    p.add(plate(ring(.66, 1.04, -.13, z0 + 1.00), .022, .006, holes=[ring(.575, .955, -.13, z0 + 1.00)]).at((0, f - .014, 0)), "trim",
            name="window_frame")
    # delivery: dark box and a flap that hangs a little open
    p.add(box((.62, .02, .26), 0).at((-.13, f + .15, z0 + .28)), "rubber", name="slot_back", weight=.4)
    p.add(sheet(lambda u, v: np.c_[-.42 + .58 * u, f + .012 - .055 * (1 - v) ** 1.6, z0 + .175 + .20 * v], 1, 4, .008), "steel", name="flap")
    p.add(tube([(-.44, f + .010, z0 + .372), (.18, f + .010, z0 + .372)], .012, 6), "steel", name="hinge")
    # column with screen, keys, coins
    x = .325
    p.add(plate(ring(.21, .80, x, z0 + 1.08), .030, .008).at((0, f - .022, 0)), "trim", name="column")
    p.add(box((.16, .02, .12), .005).at((x, f - .028, z0 + 1.385)), "rubber", name="screen", picture=dict(image=screen(),
            box=(-.068, -.048, .068, .048), glow=.9))
    for r in range(4):
        for c in range(3):
            p.add(box((.040, .022, .040), .006).at((x + (c - 1) * .053, f - .030, z0 + 1.255 - r * .053)), "plastic", name=f"key{r}{c}", share="key")
    p.add(plate(ring(.075, .075, x, z0 + .965), .02, .005, holes=[ring(.010, .045, x, z0 + .965)]).at((0, f - .036, 0)), "steel", name="coin_plate")
    p.add(box((.13, .05, .075), .008).at((x, f - .035, z0 + .795)), "steel", name="change_tray")
    # lid with the sign. The sign leans to the camera and is wider than the lid: it is what breaks the outline
    p.add(box((W + .06, D + .06, .07), .018).at((0, 0, z0 + H + .025)), "trim", name="lid")
    sign = [(-.52, 0), (.52, 0), (.60, .07), (.60, .21), (.52, .28), (-.52, .28), (-.60, .21), (-.60, .07)]
    p.add(plate(sign, .09, .014).at((0, f + .16, z0 + H + .045), (-24, 0, 0)), "body", name="sign")
    p.add(plate([(q[0] * .91, .14 + (q[1] - .14) * .72) for q in sign], .02, .006).at((0, f + .148, z0 + H + .040), (-24, 0, 0)), "lamp",
            name="sign_light")
    drop = [(0, .222)] + [(.066 * np.cos(t), .115 + .062 * np.sin(t)) for t in np.radians((20, -10, -40, -70, -110, -140, -170, -200))]
    for k in (-1, 0, 1):
        p.add(plate([(q[0] + k * .30, q[1]) for q in drop], .02, .004).at((0, f + .136, z0 + H + .036), (-24, 0, 0)), "body", name=f"drop{k + 1}")
    p.add(tube([(-.30, .24, z0 + H + .04), (-.30, .24, z0 + H + .14), (-.30, .17, z0 + H + .18)], .045, 10, bevel=.006), "steel", name="vent_pipe")
    # sides, back, feet
    for s in (-1, 1):
        for i in range(6):
            p.add(box((.018, .40, .030), .006).at((s * (W / 2 + .004), .06, z0 + .30 + i * .060), (0, s * 28, 0)), "body", name=f"louver{s}{i}",
                    share="louver", tone=-.03)
        for y in (-.30, .30):
            p.add(box((.13, .13, .11), .012).at((s * .38, y, .055)), "rubber", name=f"foot{s}{y}", share="foot", weight=.6)
        for z in (.14, 1.48):
            p.add(rivet(.017, .010).at((s * (W / 2 - .045), f, z0 + z), (90, 0, 0)), "steel", name=f"rivet{s}{z}", share="rivet")
    p.add(tube([(.36, D / 2 - .01, .26), (.36, D / 2 + .05, .22), (.35, D / 2 + .06, .06), (.30, D / 2 + .05, .018), (.10, D / 2 + .04, .016)], .016,
            6), "rubber", name="cable")
    p.socket("light", (-.13, f - .10, z0 + 1.0))
    p.socket("drop", (-.13, f - .05, z0 + .18))
