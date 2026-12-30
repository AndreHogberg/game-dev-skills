"""paint.py: eyes, cheeks, lips, seams, hems and simple patterns when no painting shows them. A library for a small script of your own, after brush.py and before colour.py.

    python brush.py work/low.glb brush.json --sculpt work/sculpt.glb --tall 1.4 --out work/brushed.npz     every texel with its place in space (from project.py: paint.npz, just as good)
    from paint import Paint
    A = Paint("work/brushed.npz")
    A.eye("eyes", centre=(.07, -.13, 1.07), look=(.03, -.95, .2), iris="7d4a26")       both eyes: ring, iris, pupil, shadow of the lid, two lights; sizes are ANGLES on the ball
    A.cheek("head", at=(.096, 1.00), size=(.046, .034), colour="dd7a68", much=.6)      a blush on both sides; also nose, ears, a light brow (both=False)
    A.lips("head", line, "cf6f63")                                                     line = the gap of the mouth from corner to corner, (x, z) seen from the front or (x, y, z)
    A.line("head", points, wide=.004, colour="a8604f", much=.2)                        a fold, a scar, a freckled edge
    A.seam("glove_l", points, "8a5222", thread="f0cf92")                               dark line, stitches beside it
    A.hem("skirt", at=.02, wide=.007, colour="f2ead6")                                 a band round a closed skirt or sleeve, that far above its lower edge
    A.hem("apron", fn=apron, at=.017, wide=.010, colour="dd9f3a", thread="9a6a35")     a band along the border of a sheet; fn = the function that made it (sheets.py)
    A.flowers("skirt", gap=.04, size=.009)    A.stripes("legs", gap=.026, wide=.012, colour="b9543f")    A.checks("body", gap=.03, wide=.01, colour="...")
    A.save("work/painted.npz")                                                         then colour.py with "tone": 1, "fine": 1, "strokes": 0, "hue": 100 for what was painted

Everything is computed in space, so no seam of the texture can cut a flower and left and right are the same. First argument: a pattern for part names; kind="cloth" narrows it to a substance.
Where two substances meet INSIDE a part, the border follows the faces of the game mesh and is jagged (a belly, a hat band): paint it, or lay an edge of the mesh there.
Own drawings: i = A.on("bib"), m = 0..1 for each of these texels from A.P[i], A.N[i], then A.ink(i, m, "colour").
All lengths in metres. Colours are hex. Needs numpy, scipy."""
import json
import re
import sys

import numpy as np
from scipy.spatial import cKDTree

sys.dont_write_bytecode = True
from common import norm, smoothstep, stop
from colour import noise                                                           # smooth noise in space, for drawings of your own
from project import lab


def hexa(h):
    return lab(np.array([int(h.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)])[None])[0]


def along_line(q, line):
    """distance of the points q from a line of points, how far along it (0..1), its length"""
    line = np.asarray(line, float)
    a, b = line[:-1], line[1:]
    e = b - a
    r2, k, t0 = np.full(len(q), np.inf), np.zeros(len(q), int), np.zeros(len(q))
    for j in range(len(a)):
        d = q - a[j]
        t = np.clip(d @ e[j] / max(e[j] @ e[j], 1e-12), 0, 1)
        x = ((d - t[:, None] * e[j]) ** 2).sum(1)
        m = x < r2
        r2[m], k[m], t0[m] = x[m], j, t[m]
    s = np.r_[0, np.cumsum(np.linalg.norm(e, axis=1))]
    return np.sqrt(r2), (s[k] + t0 * (s[k + 1] - s[k])) / max(s[-1], 1e-12), s[-1]


class Paint:
    def __init__(self, file):
        try:
            self.d = dict(np.load(file))
            info = json.loads(str(self.d["info"]))
        except (OSError, KeyError, ValueError) as e:
            stop(f"{file}: not a paint file of brush.py or project.py ({e})")
        self.kinds, self.parts = info["substances"], info["parts"]
        self.P, self.N, self.L = self.d["P"].astype(float), norm(self.d["N"].astype(float)), self.d["lab"].astype(float)
        self.kind, self.part = self.d["one"].astype(int), self.d["part"].astype(int)
        q = np.random.default_rng(0).choice(len(self.P), min(4000, len(self.P)), replace=False)
        self.texel = float(np.median(cKDTree(self.P).query(self.P[q], k=2)[0][:, 1]))      # size of a texel in metres: every edge is drawn about that soft

    # ---- where
    def on(self, part=".*", kind=".*"):
        """numbers of the texels whose part and substance match"""
        a = [k for k, n in enumerate(self.parts) if re.fullmatch(part, n)]
        b = [k for k, n in enumerate(self.kinds) if re.fullmatch(kind, n)]
        if not a or not b:
            stop(f"paint: nothing is called part '{part}', kind '{kind}'. Parts: {', '.join(self.parts)}. Kinds: {', '.join(self.kinds)}")
        return np.flatnonzero(np.isin(self.part, a) & np.isin(self.kind, b))

    def onto(self, i, points, wide):
        """a line in space laid on to the skin: between the points it is cut fine, and what floats above or lies below comes to the nearest texel"""
        p = np.asarray(points, float)
        fine = np.concatenate([np.linspace(a, b, max(2, int(np.linalg.norm(b - a) / max(3 * wide, 2 * self.texel)) + 1), endpoint=False) for a, b in zip(p[:-1], p[1:])] + [p[-1:]])
        r, j = cKDTree(self.P[i]).query(fine)
        if r.max() < wide / 2:
            return p
        if np.median(r) > .015:
            print(f"paint: a line at {np.round(p[len(p) // 2], 2).tolist()} lay {np.median(r) * 100:.1f} cm off the skin and was fetched to it. Look whether it is where you want it")
        fine[r >= wide / 2] = self.P[i][j[r >= wide / 2]]
        return fine[np.r_[True, np.linalg.norm(np.diff(fine, axis=0), axis=1) > 1e-6]]

    def _i(self, part, kind=".*"):
        return self.on(part, kind) if isinstance(part, str) else np.asarray(part)

    def soft(self, x, w=None):
        """1 where x < 0, 0 where x > 0, x in metres, with an edge one texel wide"""
        return np.clip(.5 - x / (w or max(self.texel, 1e-4)), 0, 1)

    def border(self, i, fn, sides="lrb", n=(500, 400)):
        """distance in metres from the border of a sheet fn(u, v) and how far along that border. sides: l = u 0, r = u 1, t = v 0, b = v 1"""
        u, v = np.meshgrid(np.linspace(0, 1, n[0]), np.linspace(0, 1, n[1]), indexing="ij")
        g = fn(u, v)
        x = np.r_[np.zeros((1, n[1])), np.cumsum(np.linalg.norm(np.diff(g, axis=0), axis=-1), 0)]
        y = np.c_[np.zeros((n[0], 1)), np.cumsum(np.linalg.norm(np.diff(g, axis=1), axis=-1), 1)]
        far = {"l": x, "r": x[-1:] - x, "t": y, "b": y[:, -1:] - y}
        r, j = cKDTree(g.reshape(-1, 3)).query(self.P[i], k=4, workers=8)
        w = 1 / (r + 1e-5) ** 2
        w /= w.sum(1)[:, None]
        at = lambda q: (q.ravel()[j] * w).sum(1)
        d = np.stack([at(far[s]) for s in sides], 1)
        k = d.argmin(1)
        run = np.stack([at(y) if s in "lr" else at(x) for s in sides], 1)
        return d[np.arange(len(i)), k], run[np.arange(len(i)), k]

    def edge(self, i, towards=(0, 0, -1), bins=180):
        """the same for something closed (skirt, sleeve, trouser leg): distance from its end in the direction `towards`, and how far round"""
        t = norm(np.asarray(towards, float))
        p = self.P[i]
        h = p @ t
        a = norm(np.cross(t, [.0, 1., .001] if abs(t[1]) < .9 else [1., 0, 0]))
        b, q = np.cross(t, a), p - p.mean(0)
        th = np.arctan2(q @ b, q @ a)
        k = ((th / (2 * np.pi) + .5) * bins).astype(int) % bins
        e = np.full(bins, -np.inf)
        np.maximum.at(e, k, h)
        full = np.flatnonzero(np.isfinite(e))
        e = np.interp(np.arange(bins), full, e[full], period=bins)
        e = np.median(np.stack([np.roll(e, s) for s in (-2, -1, 0, 1, 2)]), 0)
        return np.interp((th / (2 * np.pi) + .5) * bins - .5, np.arange(bins), e, period=bins) - h, th * np.hypot(q @ a, q @ b).mean()

    # ---- how
    def ink(self, i, m, colour, much=1.):
        m = (np.clip(m, 0, 1) * much)[:, None]
        self.L[i] = self.L[i] * (1 - m) + hexa(colour) * m

    def shade(self, i, m, much):
        """much -.1 = a tenth darker where m = 1"""
        self.L[i, 0] *= np.exp(np.clip(m, 0, 1) * much)

    def stitches(self, i, d, run, colour, wide=.0013, long=.008, gap=.42):
        """dashes where d (metres from a line) is about 0; run = metres along the line"""
        f = np.mod(run / long, 1.)
        self.ink(i, self.soft(np.abs(d) - wide) * smoothstep(np.minimum(f, 1 - f) * 2, gap - .12, gap + .12), colour)

    # ---- face
    def eye(self, part, centre, look=(0, -1, 0), iris="7d4a26", ring="4a2c1c", glow="c48a4a", rays="5b3319", pupil="1d1210", corner="e3c4b4", size=26., hole=14., lid=.42, inwards=.10, both=True):
        """centre: of the LEFT eyeball; the right one is its mirror image. size, hole: radius of iris and pupil in degrees on the ball (eye of a figure seen from above: 24 to 28).
        lid: strength of the shadow under the upper lid: without it eyes stare. inwards: a little cross-eyed is right, or the figure looks past the player.
        The lights stand on the same side in both eyes. A slit pupil: draw it yourself with ink()"""
        i = self._i(part)
        c = np.asarray(centre, float)
        s = np.where(self.P[i, 0] < 0, -1., 1.) if both and abs(c[0]) > 1e-6 else np.ones(len(i))
        q = norm(self.P[i] * np.c_[s, np.ones(len(i)), np.ones(len(i))] - c)
        look = norm(np.asarray(look, float))
        side = norm(np.cross([0, 0, 1.], look))
        look = norm(look - inwards * side * np.sign(c[0] or 0) * 1.)
        side = norm(np.cross([0, 0, 1.], look))
        up = np.cross(look, side)
        x, y = np.degrees(np.arctan2(q @ side, q @ look)), np.degrees(np.arctan2(q @ up, q @ look))
        r, w = np.hypot(x, y), 1.4
        soft = lambda d, w=w: np.clip(.5 - d / w, 0, 1)
        a = np.arctan2(y, x)
        self.ink(i, np.clip((r - 30) / 30, 0, 1), corner, .8)                      # the white is never white at its corners
        self.ink(i, soft(r - size - 2), ring)
        self.ink(i, soft(r - size), iris)
        self.ink(i, soft(r - size + .6) * (.5 + .5 * np.sin(a * 23 + 2 * np.sin(a * 5))) * smoothstep(r, hole - 1, size - 2), rays, .45)
        self.ink(i, soft(r - size + 1) * smoothstep(-y, 0, 16), glow, .75)          # light falls through the iris to its lower half
        self.ink(i, soft(r - hole), pupil)
        self.shade(i, smoothstep(y, 6, 34), -lid)
        wx, k = -x * s, size / 26
        self.ink(i, soft(np.hypot(wx - 9.5 * k, y - 10.5 * k) - 6.4 * k, w * 1.3), "ffffff")
        self.ink(i, soft(np.hypot(wx + 9.0 * k, y + 10.5 * k) - 3.0 * k, w * 1.3), "fff3df", .75)

    def _front(self, i):
        return smoothstep(-self.N[i, 1], .05, .45)

    def cheek(self, part, at, size, colour="dd7a68", much=.6, both=True):
        """a soft patch seen from the front. at = (x, z), size = (half width, half height)"""
        i = self._i(part)
        x = np.abs(self.P[i, 0]) if both else self.P[i, 0]
        self.ink(i, np.exp(-(((x - at[0]) / size[0]) ** 2 + ((self.P[i, 2] - at[1]) / size[1]) ** 2)) * self._front(i), colour, much)

    def line(self, part, points, wide, colour, much=1., fade=(.1, .1), both=False):
        """a line with soft sides. points (x, z) are seen from the front, (x, y, z) lie in space and are laid on to the skin; fade: share of its length in which each end runs out"""
        i, points = self._i(part), np.asarray(points, float)
        for s in (1, -1) if both else (1,):
            q = self.P[i] * [s, 1, 1]
            flat = points.shape[1] == 2
            r, t, _ = along_line(q[:, [0, 2]] if flat else q, points if flat else self.onto(i, points * [s, 1, 1], wide) * [s, 1, 1])
            ends = smoothstep(t, 0, max(fade[0], .02)) * smoothstep(1 - t, 0, max(fade[1], .02))
            self.ink(i, np.exp(-(r / wide) ** 2) * ends * (self._front(i) if flat else 1.), colour, much)

    def lips(self, part, line, colour="cf6f63", gap="7a302c", full=.0065, much=.6):
        """line: from corner to corner along the gap. full: half height of the lower lip, the upper one is thinner. Lips end before the corners, the gap does not"""
        i, line = self._i(part), np.asarray(line, float)
        p = line[:, [0, -1]]
        p = p[np.argsort(p[:, 0])]
        x, z = self.P[i, 0], self.P[i, 2]
        up, mid, half = z - np.interp(x, p[:, 0], p[:, 1]), (p[0, 0] + p[-1, 0]) / 2, (p[-1, 0] - p[0, 0]) / 2
        near = smoothstep(.93 - np.abs(x - mid) / half, 0, .5) * self._front(i)
        self.ink(i, np.exp(-((up + 1.6 * full) / full) ** 2) * near, colour, much)
        self.ink(i, np.exp(-((up - .92 * full) / (.62 * full)) ** 2) * near, colour, much * .75)
        self.line(part, line, .55 * full, gap, .95, (.05, .05))

    # ---- cloth
    def seam(self, part, points, colour, thread=None, wide=.0016, beside=.0032, long=.0065, both=False, kind=".*"):
        i = self._i(part, kind)
        for s in (1, -1) if both else (1,):
            r, t, length = along_line(self.P[i], self.onto(i, np.asarray(points, float) * [s, 1, 1], wide))
            self.ink(i, np.exp(-(r / wide) ** 2) * smoothstep(1 - t, 0, .08) * smoothstep(t, 0, .02), colour, .8)
            if thread:
                self.stitches(i, r - beside, t * length, thread, wide * .45, long)

    def hem(self, part, at, wide, colour, thread=None, fn=None, sides="lrb", towards=(0, 0, -1), kind=".*"):
        """a band, `wide` in all, its middle `at` metres from the edge; thread: colour of stitches between band and edge"""
        i = self._i(part, kind)
        d, run = self.border(i, fn, sides) if fn else self.edge(i, towards)
        self.ink(i, self.soft(np.abs(d - at) - wide / 2), colour)
        if thread:
            self.stitches(i, d - (at - wide / 2) * .52, run, thread)

    # ---- patterns
    def stripes(self, part, gap, wide, colour, along=(0, 0, 1), much=1., kind=".*"):
        i = self._i(part, kind)
        t = self.P[i] @ norm(np.asarray(along, float))
        self.ink(i, self.soft(np.abs(np.mod(t / gap, 1.) - .5) * gap - wide / 2), colour, much)

    def checks(self, part, gap, wide, colour, much=.45, kind=".*"):
        """bands down and round, where they cross the colour is double: the simplest woven cloth. Round the body in whole numbers, so it closes at the back"""
        i = self._i(part, kind)
        q = self.P[i] - self.P[i].mean(0)
        n = max(round(2 * np.pi * np.hypot(q[:, 0], q[:, 1]).mean() / gap), 3)
        a = np.abs(np.mod(np.arctan2(q[:, 0], q[:, 1]) / (2 * np.pi) * n, 1.) - .5) * 2 * np.pi * np.hypot(q[:, 0], q[:, 1]) / n
        for d in (a, np.abs(np.mod(self.P[i, 2] / gap, 1.) - .5) * gap):
            self.ink(i, self.soft(d - wide / 2), colour, much)

    def flowers(self, part, gap=.04, size=.009, colour="f2ead6", middle="e0a63c", petals=5, seed=1, kind=".*"):
        """strewn in space, never nearer than about `gap` to each other. petals=0: plain dots -> how many"""
        i = self._i(part, kind)
        P, N, r = self.P[i], self.N[i], np.random.default_rng(seed)
        pick = r.permutation(len(i))[:26000]
        p, n, free, at = P[pick], N[pick], np.ones(len(pick), bool), []
        tree = cKDTree(p)
        for k in range(len(pick)):
            if free[k]:
                at.append(k)
                near = np.array(tree.query_ball_point(p[k], gap * r.uniform(.9, 1.25)))
                free[near[(n[near] @ n[k]) > 0]] = False                            # the other side of thin cloth has flowers of its own
        C, CN = p[at], n[at]
        k3 = min(3, len(C))
        j = np.reshape(cKDTree(C).query(P, k=k3, workers=8)[1], (len(P), -1))
        turn, big = r.uniform(0, 6.28, len(C)), r.uniform(.85, 1.12, len(C))
        for c in range(k3):
            k = j[:, c]
            e1 = norm(np.cross(CN[k], [.13, .21, 1.])); e2 = np.cross(CN[k], e1)
            o = P - C[k]
            a, b, h = (o * e1).sum(1), (o * e2).sum(1), np.abs((o * CN[k]).sum(1))
            rad, th = np.hypot(a, b) / big[k], np.arctan2(b, a) + turn[k]
            ok = (h < size) & ((N * CN[k]).sum(1) > .3)
            self.ink(i, self.soft(rad - size * (1 if not petals else .62 + .38 * np.abs(np.cos(petals / 2 * th)))) * ok, colour, .92)
            if petals and middle:
                self.ink(i, self.soft(rad - size / 3) * ok, middle)
        return len(C)

    def save(self, file):
        self.d["lab"], self.d["seen"] = self.L.astype(self.d["lab"].dtype), np.ones(len(self.P), bool)      # "seen": colour.py keeps strokes and patterns only where paint is known
        np.savez(file, **self.d)
        print(f"painted: {len(self.P)} texels of {self.texel * 1000:.1f} mm -> {file}")
