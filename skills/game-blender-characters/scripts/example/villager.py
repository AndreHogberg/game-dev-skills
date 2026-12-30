"""villager.py: the SHORT way. Small figures built directly as game meshes, ring by ring: no sculpt, no Blender, no bake. Copy it and change the numbers.

    python villager.py out                     three of one village from one body: farmer, baker, porter (out/farmer.glb ...), under 2,000 triangles each
    python ../palette.py out/*.glb --out final/village          colours and shading from one tiny texture
    python ../pose.py out/farmer.glb poses --pic poses.png      python ../crowd.py crowd.png final/village_farmer.glb final/village_baker.glb final/village_porter.glb

The rules of this way:
  every limb is a tube of its own whose end sits 2 to 3 cm inside the trunk. Nothing is welded, so nothing tears; from 15 m nobody sees the join
  rings of 12 round trunk and head, 8 round limbs, 5 round a thumb; three rings at elbow, wrist and knee
  one outline per person that also works in black (hat, bundle, tall cap), one patch of colour that is there from behind too
  eyes, brows and mouth are small flat meshes a few millimetres in front of the skin; at this size a painted iris is one pixel"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.dont_write_bytecode = True
from cage import Cage, ring
from common import merge, norm, write_glb
from sdf import curve

X, Y, Z = np.eye(3)
C = dict(skin=(.90, .68, .54), blush=(.86, .52, .44), dark=(.22, .15, .13), shirt=(.93, .88, .76), trousers=(.38, .33, .30), boot=(.40, .25, .17), leather=(.55, .36, .20),
         straw=(.92, .76, .38), red=(.74, .25, .19), white=(.95, .94, .90), blue=(.27, .42, .60), green=(.35, .47, .27), sack=(.70, .56, .38), brown=(.36, .23, .15), grey=(.72, .72, .73), rust=(.66, .36, .20))
BODY = [(.40, .135, .118, 0), (.46, .188, .160, -.004), (.54, .204, .176, -.008), (.62, .192, .166, -.006), (.71, .174, .146, 0), (.795, .160, .124, .003), (.850, .118, .098, .005), (.915, .060, .058, .005)]      # height, half width, half depth, y: a pear
HEAD = [(.915, .070, .070, .000), (.940, .120, .118, -.008), (.990, .160, .152, -.012), (1.06, .172, .162, -.010), (1.14, .168, .164, -.004), (1.215, .146, .148, .002), (1.27, .100, .104, .004)]
J = dict(pelvis=(0, 0, .46), spine_01=(0, 0, .56), spine_02=(0, 0, .70), neck=(0, .005, .87), head=(0, .005, .93), clavicle_l=(.04, .005, .82), upperarm_l=(.140, .004, .800), lowerarm_l=(.255, .004, .660),
         hand_l=(.350, -.018, .525), middle_01_l=(.395, -.028, .455), middle_02_l=(.412, -.034, .420), thumb_01_l=(.362, -.052, .500), thumb_02_l=(.374, -.080, .470), thigh_l=(.080, 0, .42), calf_l=(.088, -.004, .245), foot_l=(.090, .010, .075), ball_l=(.094, -.070, .025))
J = {k: np.array(v, float) for k, v in J.items()}


def at(table, z):
    t = np.array(table)
    return [np.interp(z, t[:, 0], t[:, k]) for k in (1, 2, 3)]


def turned(name, rows, n, mats, top=None, bottom=None):
    """rings lying flat, from below upwards: rows of (z, half width, half depth, y)"""
    c = Cage()
    r = [c.points(ring((0, y, z), X, Y, a, b, n)) for z, a, b, y in rows]
    c.loft(r, mats)
    first, last = (mats, mats) if isinstance(mats, str) else (mats[0], mats[-1])
    c.cap(r[0], first) if bottom is None else c.dome(r[0], bottom, first)
    c.cap(r[-1], last) if top is None else c.dome(r[-1], top, last)
    return c.part(name, C)


def tube(name, path, radii, n, mats, flat=1., up=-Y, tip=.6):
    """rings across a path. up: where its flat side looks, one direction or one per point; flat: thickness as a share of the width; tip: how far the rounded end stands out, in radii"""
    path, c = np.asarray(path, float), Cage()
    up = np.broadcast_to(np.asarray(up, float), path.shape)
    t = norm(np.gradient(path, axis=0))
    r = []
    for p, d, w, o in zip(path, t, radii, up):
        s = norm(np.cross(o, d))
        r.append(c.points(ring(p, s, np.cross(d, s), w, w * flat, n)))
    c.loft(r, mats)
    m = (mats, mats) if isinstance(mats, str) else (mats[0], mats[-1])
    c.dome(r[0], path[0] - t[0] * radii[0] * .3, m[0]); c.dome(r[-1], path[-1] + t[-1] * radii[-1] * tip, m[1])
    return c.part(name, C)


def patch(name, points, mat, bulge=.007):
    """a flat drop on the face: outline (x, z), laid on the head and a little in front of it"""
    q, c = np.asarray(points, float), Cage()

    def skin(x, z, off):
        a, b, y = at(HEAD, z)
        return np.array([x, y - b * np.sqrt(max(1 - (x / a) ** 2, .05)) - off, z])
    r = c.points([skin(x, z, -.004) for x, z in q])                                # the rim sinks into the skin: no gap from the side, no back needed
    m = q.mean(0)
    c.dome(r, skin(*m, bulge), mat)
    return c.part(name, C)


def oval(x, z, a, b, n=8, tilt=0.):
    w, t = np.arange(n) * 2 * np.pi / n, np.radians(tilt)
    p = np.c_[a * np.cos(w), b * np.sin(w)]
    return p @ np.array([[np.cos(t), np.sin(t)], [-np.sin(t), np.cos(t)]]) + [x, z]


def limbs(sleeve, trousers, boot, rolled=True):
    out = []
    s, e, w = J["upperarm_l"], J["lowerarm_l"], J["hand_l"]
    d1, d2 = norm(e - s), norm(w - e)
    p = [s - d1 * .030, s + d1 * .010, s + d1 * .065, e - d1 * .030, e, e + d2 * .030, e + d2 * .078, e + d2 * .080, w + d2 * .012]
    r = [.036, .056, .058, .050, .048, .047, .051, .036, .031]
    out.append(tube("arm", p, r, 8, [sleeve] * 6 + ["skin"] * 2 if rolled else [sleeve] * 8, tip=.2))
    k, f = J["middle_01_l"], J["middle_02_l"]
    out.append(tube("hand", [w - d2 * .012, w + (k - w) * .30, w + (k - w) * .72, k + (f - k) * .30, f], [.028, .037, .042, .040, .031], 8, "skin", flat=.62, up=norm([.75, -.05, .66]), tip=.75))
    a, b = J["thumb_01_l"], J["thumb_02_l"]
    out.append(tube("hand", [w + (k - w) * .25, a, (a + b) / 2, b], [.016, .019, .018, .014], 5, "skin", tip=.8))
    h, k, f = J["thigh_l"], J["calf_l"], J["foot_l"]
    out.append(tube("legs", [h + [0, 0, .03], h - [0, 0, .06], k + [0, 0, .035], k, k - [0, 0, .035], [.090, .004, .165]], [.080, .084, .070, .067, .066, .070], 8, trousers, tip=.1))
    out.append(tube("legs", [[.090, .008, .185], [.091, .008, .062]], [.060, .054], 8, boot, tip=.1))
    out.append(tube("legs", [[.090, .050, .040], [.092, .005, .044], [.096, -.060, .038], [.099, -.104, .032]], [.038, .050, .054, .036], 8, boot, flat=.80, up=Z, tip=.5))
    return [merge([q for q in out if q.name == n], n + "_l") for n in ("arm", "hand", "legs")]


def head(hair, beard=None, bald=False):
    rows = HEAD
    out = [turned("head", rows, 12, "skin", top=(0, .004, 1.300)), tube("head", [[0, -.150, 1.075], [0, -.186, 1.068]], [.026, .030], 6, "skin", tip=.7)]
    ear = tube("head", [[.150, .010, 1.085], [.182, .014, 1.090]], [.022, .026], 6, "skin", flat=1.3, tip=.3)
    out += [ear, ear.mirrored("head")]
    for s in (1, -1):
        turn = s if s > 0 else -1
        out += [patch("head", oval(s * .062, 1.112, .017, .026, 8)[::turn], "dark"), patch("head", oval(s * .092, 1.045, .030, .020, 8)[::turn], "blush", .005),
                patch("head", [(s * x, z) for x, z in ((.034, 1.158), (.066, 1.170), (.098, 1.156), (.066, 1.182))][::turn], hair)]
    if not beard:
        a, b, y = at(HEAD, 1.0)
        out.append(tube("head", [[.056 * k, y - b * np.sqrt(1 - (.056 * k / a) ** 2) + .001, 1.000 + .024 * k * k] for k in (-1, -.5, 0, .5, 1)], [.002, .0075, .009, .0075, .002], 4, "dark", flat=.5))
    w = np.arange(12) * 30. + 15                                                   # hair: a shell over the head whose lower edge is a line of heights, front high, back low
    low = np.interp(np.abs((w - 270 + 180) % 360 - 180), [0, 40, 62, 90, 180], [1.215, 1.205, 1.130, 1.085, .985])
    c, rows = Cage(), []
    for k in (0, 0, .33, .66, .9):
        p = []
        for a, z0 in zip(np.radians(w), low):
            z = z0 + (1.285 - z0) * k
            rx, ry, y = at(HEAD, z)
            off = -.012 if not rows else .015
            p.append([(rx + off) * np.cos(a), y + (ry + off) * np.sin(a), z + (.012 if rows else 0)])
        rows.append(c.points(p))
    c.loft(rows, hair); c.dome(rows[-1], (0, .006, 1.326), hair)
    out.append(c.part("hair", C))
    if beard:
        z = [(1.006, .022), (.975, .044), (.930, .050), (.885, .034)]
        c, rows = Cage(), []
        for zz, d in z:
            a, b, y = at(HEAD, max(zz, .94))
            rows.append(c.points(ring((0, y - b * .55, zz), X, Y, a * (.82 if zz > .9 else .5), b * .50 + d, 10)))
        c.loft(rows, beard); c.cap(rows[0], beard); c.dome(rows[-1], (0, -.10, .855), beard)
        out.append(c.part("head", C))
        out += [patch("head", oval(s * .034, 1.028, .042, .017, 8, -s * 14), beard, .022) for s in (1, -1)]      # moustache; without it a beard reads as a scarf
    return [merge([p for p in out if p.name == n], n) for n in ("head", "hair")]


def hat(kind):
    if kind == "straw":
        rows = [(1.205, .150, .152, .004), (1.190, .275, .262, .018), (1.201, .272, .259, .018), (1.222, .172, .174, .004), (1.262, .164, .166, .004), (1.262, .158, .160, .004), (1.330, .130, .134, .006)]
        p = turned("hat", rows, 12, ["straw", "straw", "straw", "red", "straw", "straw"], top=(0, .006, 1.362))
        t, o = np.radians(17), np.array([0, .10, 1.22])                             # pushed back: level, its brim hid both eyes from 45 degrees above
        p.v = ((p.v - o) @ np.array([[1, 0, 0], [0, np.cos(t), -np.sin(t)], [0, np.sin(t), np.cos(t)]]) + o).astype(np.float32)
        return [p]
    if kind == "tall":
        rows = [(1.195, .168, .168, .002), (1.275, .166, .166, .002), (1.300, .200, .196, .004), (1.375, .222, .214, .010), (1.430, .180, .176, .014)]
        return [turned("hat", rows, 12, "white", top=(0, .016, 1.455))]
    rows = [(1.200, .176, .176, .002), (1.240, .184, .186, .006), (1.300, .150, .160, .016), (1.330, .080, .090, .020)]
    peak = tube("hat", [[0, -.130, 1.222], [0, -.196, 1.234]], [.118, .100], 8, "green", flat=.10, up=Z, tip=.25)               # short and turned up, for the eyes under it
    return [merge([turned("hat", rows, 12, "green", top=(0, .022, 1.342)), peak], "hat")]


def front(name, z0, z1, half, mat, off=.010, back=False):
    """an apron or a bib: a plate that follows the trunk, eight across"""
    c, rows = Cage(), []
    for side in (1, 0):
        for z in np.linspace(z0, z1, 4)[::1 if side else -1]:
            a, b, y = at(BODY, z)
            b, a = (b, a) if z > .5 else (at(BODY, .5)[1], at(BODY, .5)[0])
            w = np.radians(np.linspace(-half, half, 7) + (90 if back else -90))
            k = off if side else -.004
            rows.append(c.points(np.c_[(a + k) * np.cos(w), y + (b + k) * np.sin(w), np.full(7, z)]))
    for i in range(len(rows)):
        c.bridge(rows[i], rows[(i + 1) % len(rows)], mat, closed=False)
    for e in (0, 6):
        r = [q[e] for q in rows]
        for i in range(3):
            c.face(r[i], r[i + 1], r[6 - i], r[7 - i], mat)
    return c.part(name, C)


def band(name, z, high, mat, off=.012):
    c, rows = Cage(), []
    for zz, o in ((z - high / 2, -.01), (z - high / 2, off), (z + high / 2, off), (z + high / 2, -.01)):
        a, b, y = at(BODY, zz)
        rows.append(c.points(ring((0, y, zz), X, Y, a + o, b + o, 12)))
    c.loft(rows, mat)
    return c.part(name, C)


def person(kind):
    shirt, legs = dict(farmer=("blue", "trousers"), baker=("shirt", "rust"), porter=("red", "trousers"))[kind]
    out = [turned("body", BODY, 12, [legs] + [shirt] * 6)]
    side = limbs(shirt, legs, "boot", kind != "porter")
    out += side + [p.mirrored(p.name[:-1] + "r") for p in side]
    if kind == "farmer":
        out += head("grey") + hat("straw") + [band("belt", .50, .035, "leather", .026), front("bib", .50, .74, 40, "trousers")]
        strap = tube("bib", [[.085, -.140, .73], [.085, -.112, .815], [.078, 0, .888], [.066, .116, .815], [.045, .160, .70], [.030, .184, .53]], [.020] * 6, 4, "trousers", flat=.35, up=[-Y, norm(Z - Y), Z, norm(Z + Y), Y, Y], tip=.1)
        out[-1] = merge([out[-1], strap, strap.mirrored("bib")], "bib")
    elif kind == "baker":
        out += head("brown") + hat("tall") + [front("apron", .27, .74, 62, "white", .014), band("belt", .56, .030, "white", .017), band("scarf", .885, .035, "red", .012)]
        bow = tube("belt", [[0, .182, .56], [.055, .200, .575], [.075, .196, .548]], [.012, .030, .012], 6, "white", flat=.5)
        out[-2] = merge([out[-2], bow, bow.mirrored("belt")], "belt")
    else:
        out += head("rust", beard="rust") + hat("cap") + [band("belt", .50, .035, "leather")]
        bag = turned("pack", [(.56, .130, .070, .215), (.60, .160, .088, .225), (.78, .165, .092, .232), (.86, .130, .070, .225)], 8, "sack")
        roll = tube("pack", [[-.20, .222, .905], [-.10, .226, .912], [.10, .226, .912], [.20, .222, .905]], [.052, .058, .058, .052], 8, ["blue", "sack", "blue"], tip=.15)
        strap = tube("pack", [[.092, .150, .840], [.090, .010, .884], [.096, -.108, .805], [.128, -.120, .690], [.196, -.020, .620], [.130, .150, .600]], [.019] * 6, 4, "leather", flat=.4, up=[norm(Z + Y), Z, norm(Z - Y), -Y, X, Y], tip=.1)
        out.append(merge([bag, roll, strap, strap.mirrored("pack")], "pack"))
    return out


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__); sys.exit(0 if len(sys.argv) == 2 else 2)
    for kind in ("farmer", "baker", "porter"):
        p = person(kind)
        write_glb(os.path.join(sys.argv[1], kind + ".glb"), p, {"joint_" + k: v for k, v in J.items()})
        print(f"{kind}: {sum(len(q.f) for q in p)} triangles: " + ", ".join(f"{q.name} {len(q.f)}" for q in p))
