"""creature.py: worked example of a sculpt script. A made-up courier newt, about .88 m high, with a peaked cap, a short cape and a tuft of hair on each cheek.

    python creature.py work              -> work/sculpt.glb (dense), work/given.glb (game meshes that sheets.py already knows), work/recipe.json (for lowmesh.py)
    python creature.py work --paintings  -> work/front.png left.png back.png: stand-ins for concept paintings, drawn from a slightly different newt.
                                            In real work these come from a painter or an image model, and you never have this function
    --step .003    size of the sculpt's faces in metres (.005 for a quick look)
Everything is measured in metres in the paintings; the names of the parts are the names the rig will use."""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.dont_write_bytecode = True
from common import Part, corner_mix, merge, shot, vertex_normals, write_glb
from sdf import Field
from sheets import drape, sheet, strand

COLOUR = dict(skin=(.45, .72, .62), belly=(.90, .84, .62), eye=(.96, .95, .90), iris=(.16, .10, .08), felt=(.20, .26, .50), brass=(.80, .62, .25), wool=(.78, .28, .22),
              lining=(.95, .75, .35), hair=(.93, .55, .22), mouth=(.35, .12, .14))


def newt(step=.003, chubby=1., tilt=0.):
    sculpt, given = [], []
    c = chubby
    # ---- body: trunk, legs, arms, tail in one skin, because it bends as one
    b = Field((-.48, -.24, 0), (.48, .42, .62), step)
    b.stack([(.13, -.10 * c, .10 * c, -.09, .10), (.24, -.155 * c, .155 * c, -.15 * c, .14), (.36, -.13 * c, .13 * c, -.125 * c, .12), (.47, -.08, .08, -.075, .085), (.56, -.06, .06, -.055, .07)])
    b.rod([(.085, 0, .20), (.115, -.01, .11), (.105, .01, .05)], [.075 * c, .055, .045], k=.03)
    b.block([(.105 + x, y, z) for x in (-.045, .055) for y in (-.125, .05) for z in (0, .035)] + [(.105 + x, -.04, .06) for x in (-.035, .04)], k=.02, edge=.012)
    b.rod([(.07, 0, .45), (.17, .005, .40), (.255, -.03, .33), (.29, -.06, .29)], [.045, .042, .034, .030], k=.025, bend=.02)
    for x, y, z in ((.32, -.105, .27), (.335, -.085, .245), (.325, -.06, .225)):           # three fingers, half open, air between them
        b.rod([(.292, -.066, .285), ((.292 + x) / 2 + .008, (y - .066) / 2 - .008, (z + .285) / 2), (x, y - .006, z)], [.021, .016, .013], k=.006, smooth=10)
    b.rod([(.292, -.07, .29), (.275, -.105, .285), (.27, -.125, .275)], [.018, .015, .012], k=.006)
    b.mirror()
    b.rod([(0, .08, .20), (0, .20, .13), (0, .30, .10), (0, .37, .13)], [.075, .055, .035, .016], k=.04, smooth=24)
    b.plane((0, 0, -1), 0)                                                                 # flat soles
    belly = lambda p, n: np.where((p[:, 1] < -.03) & ((p[:, 0] / .105) ** 2 + ((p[:, 2] - .29) / .15) ** 2 < 1), "belly", "skin")
    sculpt.append(b.part("body", belly, COLOUR))
    # ---- head: its own finer field, a real socket for a real eyeball
    s = min(step, .0025)
    h = Field((-.22, -.24, .50), (.22, .22, .86), s)
    h.ball((0, 0, .66), (.155 * c, .145, .125))
    h.ball((0, -.095, .615), (.105, .085, .062), k=.03)                                    # muzzle
    h.rod([(0, 0, .60), (0, .01, .51)], [.075, .062], k=.02)                               # neck goes on into the trunk
    h.block([(.03, -.098, .738), (.125, -.058, .748), (.03, -.08, .76), (.125, -.035, .77), (.03, -.04, .73), (.12, -.02, .74)], k=.012, edge=.006)      # brow as a block, high and far back: from above it is the first thing that hides an eye
    eye, r = np.array([.073, -.098, .682]), .046
    h.ball(eye + [0, -.006, 0], r + .004, k=.004, op="cut")                                # socket
    lid = Field(h.lo, h.lo + (h.n - 1) * h.step, s)
    lid.ball(eye, r + .0075).ball(eye, r + .001, k=0, op="cut")
    lid.plane((0, -.25, -.97), -.97 * (eye[2] + .024) - .25 * eye[1], k=.002)              # upper lid: a shell round the ball, only its top fifth
    h.other(lid, k=.004)
    h.mirror()
    m = h.cast(np.c_[np.linspace(-.075, .075, 21), np.full(21, -.3), .603 + .018 * np.linspace(-1, 1, 21) ** 2], (0, 1, 0))
    h.crease(m, .006, .010, .002)                                                          # smile
    sculpt.append(h.part("head", "skin", COLOUR))
    # ---- eyes: balls, iris as a colour by angle from the direction of view
    look = np.array([.10, -.95, .32]) / np.linalg.norm([.10, -.95, .32])                    # a little upwards, towards a player who looks from above
    e = Field(eye - r - .012, eye + r + .012, .0016)
    e.ball(eye, r)
    k = e.part("eyes", lambda p, n: np.where(((p - eye) @ look) / np.maximum(np.linalg.norm(p - eye, axis=1), 1e-9) > .80, "iris", "eye"), COLOUR)
    sculpt.append(merge([k, k.mirrored("eyes")], "eyes"))
    # ---- cap: felt body, peak, band of brass
    q = Field((-.21, -.29, .68), (.21, .21, .93), s)
    q.stack([(.735, -.142, .142, -.10, .165), (.80, -.165, .165, -.13, .175), (.86, -.15, .15, -.10, .16), (.885, -.09, .09, -.05, .10)])
    q.ball((0, .02, .69), (.135, .135, .085), k=.004, op="cut")                            # hollow, so it can sit on the head
    q.block([(x, y, z) for x, y, z in ((-.10, -.09, .765), (.10, -.09, .765), (-.075, -.160, .757), (.075, -.160, .757), (-.10, -.09, .780), (.10, -.09, .780), (-.075, -.160, .769), (.075, -.160, .769))], k=.004, edge=.004)
    a = np.radians(tilt - 2)
    q = q.part("cap", lambda p, n: np.where((np.abs(p[:, 2] - .772) < .014) & (p[:, 1] < -.05) & (p[:, 1] > -.145), "brass", "felt"), COLOUR)
    q.v = (q.v - [0, .1, .75]) @ np.array([[1, 0, 0], [0, np.cos(a), np.sin(a)], [0, -np.sin(a), np.cos(a)]]).astype(np.float32) + np.array([0, .1, .75], np.float32)         # peak short and turned up a little. Turned DOWN by 17 degrees it lay across the eyes like a pair of glasses: visible.py 59 % seen, now 83 %
    sculpt.append(q)
    # ---- cape: one function for sculpt and game mesh
    t = np.linspace(-2.45, 2.45, 40)
    top = np.c_[.085 * np.sin(t), .02 + .085 * np.cos(t), np.full(40, .545)]
    hem = np.c_[.235 * np.sin(t), .03 + .215 * np.cos(t), .30 + .018 * np.sin(4 * t) - .05 * np.cos(t)]
    hi, lo = sheet("cape", drape(top, hem, folds=7, depth=.014, bulge=.02), .011, "wool", "lining", outside_from=((0, .02, 0), (0, .02, 1)), size=(220, 90), game=(30, 7), colours=COLOUR)
    sculpt.append(hi); given.append(lo)
    # ---- tufts: three locks a side, one crossing the others, tips free and of different length
    H, L = [], []
    for path, w in (([(.135, .0, .655), (.175, .01, .665), (.205, .02, .63), (.215, .03, .575)], [.016, .024, .018, .0006]),
                    ([(.130, .02, .640), (.165, .035, .640), (.185, .05, .60), (.18, .065, .55)], [.014, .022, .016, .0006]),
                    ([(.135, -.015, .670), (.165, -.012, .650), (.190, -.018, .595), (.180, -.02, .535)], [.012, .018, .014, .0006])):
        hi, lo = strand("hair", path, w, .010, up=[(.4, -.2, .9), (.8, -.3, .5), (1, -.2, .1), (1, 0, 0)], colour=COLOUR["hair"])
        H += [hi, hi.mirrored("hair")]; L += [lo, lo.mirrored("hair")]
    sculpt.append(merge(H, "hair")); given.append(merge(L, "hair"))
    joints = dict(joint_pelvis=(0, .01, .22), joint_head=(0, .01, .56), joint_upperarm_l=(.10, 0, .44), joint_lowerarm_l=(.20, 0, .375), joint_hand_l=(.275, -.045, .305),
                  joint_thigh_l=(.085, 0, .19), joint_calf_l=(.11, -.005, .11), joint_foot_l=(.105, .01, .05), joint_tail_01=(0, .12, .17), joint_tail_02=(0, .26, .11))
    recipe = dict(parts=dict(body=dict(method="quads", faces=2600, symmetric=False, fine=[[.30, -.08, .27, .07, 1.7], [-.30, -.08, .27, .07, 1.7]]),
                             head=dict(method="triangles", faces=3000, soften=0, texel=1.5),
                             eyes=dict(method="triangles", faces=500, texel=1.5), cap=dict(method="triangles", faces=1100), cape=dict(method="given"), hair=dict(method="given")))
    return sculpt, given, joints, recipe


def paintings(folder, step):
    """a slightly different newt, coloured with strokes and painted light, one picture drawn 3 % smaller and off the axis: paintings are like that"""
    import cv2

    from look import render
    p = merge(newt(step, chubby=1.04, tilt=2.)[0])
    n = vertex_normals(p.v, p.f)
    for name, yaw, scale, shift in (("front", 0, 1., (0, 0)), ("left", 90, .97, (14, 5)), ("back", 180, 1., (-8, 0))):
        px, size = 1400, 1.16
        mid = (0, .06 if name == "left" else 0, .46)
        img, m = render(p, n, yaw, 0, mid, size, px, back=(.62, .62, .63), mode="flat")
        tri, _, bar = shot(p, yaw, 0, mid, size, px)
        q = np.zeros((px, px, 3))
        q[tri >= 0] = corner_mix(p.v, p.f, tri, bar)
        spots = np.sin(q[..., 0] * 95 + 2) * np.sin(q[..., 1] * 80) * np.sin(q[..., 2] * 90 + 1)
        img = img * (1 - .30 * (spots > .35) * (tri >= 0))[..., None] * (1 + .05 * np.sin(q[..., 2:] * 700 + 40 * q[..., :1]))        # spots and brush strokes
        img = cv2.warpAffine(img.astype(np.float32), np.array([[scale, 0, px / 2 * (1 - scale) + shift[0]], [0, scale, px / 2 * (1 - scale) + shift[1]]], np.float32), (px, px), borderValue=(.62, .62, .63))
        cv2.imwrite(f"{folder}/{name}.png", (np.clip(img, 0, 1)[..., ::-1] * 255).astype(np.uint8))
        print(f"{folder}/{name}.png")


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("folder"); a.add_argument("--paintings", action="store_true"); a.add_argument("--step", type=float, default=.003)
    o = a.parse_args()
    os.makedirs(o.folder, exist_ok=True)
    if o.paintings:
        paintings(o.folder, o.step)
        sys.exit()
    sculpt, given, joints, recipe = newt(o.step)
    write_glb(f"{o.folder}/sculpt.glb", sculpt, joints)
    write_glb(f"{o.folder}/given.glb", given)
    with open(f"{o.folder}/recipe.json", "w") as h:
        json.dump(recipe, h, indent=1)
    print("sculpt:", ", ".join(f"{p.name} {len(p.f)}" for p in sculpt), "triangles")
