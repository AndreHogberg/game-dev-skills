"""hand.py: a hand with five fingers, bare or in a glove, built from its JOINTS: dense sculpt and game mesh with rows of points at every joint. No Blender.

    python hand.py out.glb                                        a pair of bare hands from proportions, to look at
    python hand.py out.glb --glove .003 --cuff .078               the same as gloves: 3 mm of leather, an open cuff 78 mm long
    python hand.py out.glb --joints figure.glb                    hands for the joints of an existing figure (names of Unreal, Unity, Godot, Mixamo, Rigify: joints.py)
    python hand.py out.glb --joints figure.glb --high sculpt.glb  also the dense sculpt, for the bake

In your own sculpt script:
    from hand import Hand, joints_from_numbers
    J.update(joints_from_numbers(wrist, direction, back, length=.17, side="l"))    # or take the joints of the rig
    h = Hand(J, "l", glove=0., stub=.05)
    F = h.field(.0012)                                   # step about a tenth of a finger's radius
    sculpt.append(h.sculpt(F, "hand_l")); low = h.low(F, "hand_l")       # -> recipe "keep" in lowmesh.py
    sculpt.append(sculpt[-1].mirrored("hand_r")) ...     # the other hand is its mirror image, joints too
    rim = h.into(cage, F)                                # or: laid into YOUR cage, open at the wrist; rim = 20 points to bridge an arm of 20 points to

Inside, every hand is a RIGHT hand: x from the wrist to the knuckles, y to the thumb, z the back. For a left arm it is mirrored on the way out, and a set of joints whose
thumb sits on the wrong side is refused. Why the numbers are as they are: references/hands.md. Needs numpy, scipy."""
import argparse
import sys

import numpy as np

sys.dont_write_bytecode = True
from cage import Cage
from common import Part, merge, norm, read_glb, stop, write_glb
from joints import FINGERS, hand_side, standard
from sdf import Field

FOUR = FINGERS[1:]
COLOUR = dict(skin=(.86, .64, .52), nail=(.93, .76, .68), leather=(.80, .55, .25), canvas=(.93, .88, .76))
TAPER, TAPER_THUMB = np.array([1, .935, .88, .81]), np.array([1.37, 1.17, 1.07, .93])                      # radius at the three joints and the tip, 1 = index finger at its knuckle
SIZE = (1., 1.03, .97, .87)                                                                               # index, middle, ring, little finger
ANGLES = np.radians([45, 90, 135, 180, 225, 270, 315, 360])                                               # a finger's ring: 0 = towards the thumb, 90 = back of the hand


def joints_from_numbers(wrist, direction, back, length=.17, side="l", curl=1., spread=1.):
    """no rig yet: joints of a half open hand. direction: from the wrist to the fingers; back: the way the back of the hand looks; length: wrist to the tip of the middle finger.
    Proportions by eye, for a sturdy, slightly stylised hand (palm half of the length). side: the arm it sits on"""
    k = length / .1535
    mcp = np.array([[.070, .0415, .002], [.075, .0140, .005], [.072, -.0140, .004], [.063, -.0415, .000]])
    long_ = ((.034, .023), (.037, .025), (.034, .023), (.027, .018))
    fan, bend = np.array([13, 4.5, -4.5, -14]) * spread, np.array([(7, 14), (8, 16), (9, 17), (10, 18)]) * curl
    out = {"hand": np.zeros(3)}
    for i, f in enumerate(FOUR):
        a, p = np.radians(fan[i]), mcp[i]
        out[f"{f}_01"] = p
        for j, b in enumerate(np.radians(np.cumsum(bend[i]))):
            p = p + long_[i][j] * np.array([np.cos(a) * np.cos(b), np.sin(a) * np.cos(b), -np.sin(b)])
            out[f"{f}_0{j + 2}"] = p
    for j, p in enumerate(((.014, .028, -.010), (.044, .058, -.020), (.068, .073, -.025))):
        out[f"thumb_0{j + 1}"] = np.array(p)
    x = norm(direction)
    z = norm(np.asarray(back, float) - x * (x @ np.asarray(back, float)))
    y = np.cross(z, x) * (1 if side == "r" else -1)
    return {f"{n}_{side}": np.asarray(wrist, float) + k * (p[0] * x + p[1] * y + p[2] * z) for n, p in out.items()}


class Hand:
    def __init__(self, J, side="l", glove=0., thick=1., cuff=0., flare=1.6, stub=None, wrist=None, detail=1., nails=None):
        """J: {name: xyz}, any naming. glove: metres of leather over the skin; cuff: its length, 0 = none; stub: how far a bare hand goes on into the sleeve;
        thick: 1 = fingers just apart; wrist: (half width, half height); detail: strength of creases and knuckles; nails: default only on bare hands"""
        s = "_" + side
        J = standard(J)
        miss = [k for k in ["hand"] + [f"{f}_0{i}" for f in FINGERS for i in (1, 2, 3)] if k + s not in J]
        if miss:
            stop(f"hand: these joints are missing for side {side}: {', '.join(k + s for k in miss)}")
        if hand_side(J, s) not in (None, side):
            stop(f"hand: the joints of side '{side}' describe a hand of the OTHER side (its thumb points backwards when the arm hangs). Mirror the joints of the hand, x stays")
        self.side, self.glove, self.detail, self.flare = side, glove, detail, flare
        o = J["hand" + s]
        mcp = np.array([J[f"{f}_01{s}"] for f in FOUR])
        x = norm(mcp[1:3].mean(0) - o)
        y = mcp[0] - mcp[3]
        y = norm(y - x * (x @ y))
        self.M, self.o = np.stack([x, y, np.cross(x, y) * (1 if side == "r" else -1)], 1), o
        self.P = {}
        for f in FINGERS:
            p = np.array([self.local(J[f"{f}_0{i}{s}"]) for i in (1, 2, 3)])
            a, b = norm(p[1] - p[0]), norm(p[2] - p[1])
            self.P[f] = np.r_[p, [p[2] + norm(b + .5 * (b - a)) * np.linalg.norm(p[2] - p[1]) * (.68 if f == "thumb" else .78)]]
        m = self.mcp = np.array([self.P[f][0] for f in FOUR])
        self.U = float(np.linalg.norm(m[1:3].mean(0)))                             # length of the palm
        gap = np.linalg.norm(np.diff(m, axis=0), axis=1)
        self.r = float(.44 * gap.mean() * thick)
        self.R = {f: self.r * TAPER * SIZE[i] + glove for i, f in enumerate(FOUR)}
        self.R["thumb"] = self.r * TAPER_THUMB + glove
        self.kw = (m[0, 1] + .7 * self.R["index"][0], m[3, 1] - .7 * self.R["pinky"][0])                    # sides of the palm at the knuckles
        half = self.half = (self.kw[0] - self.kw[1]) / 2                           # half the width of the palm: everything round grows with it, not with the length
        self.w = np.array(wrist or ((.66 if cuff else .72) * half + .5 * glove, .43 * half + .5 * glove), float)
        self.cuff, self.nails = cuff, (glove == 0 if nails is None else nails)
        self.stub = (.45 * self.U if stub is None else stub) if not cuff else 0
        a = norm(self.local(J["lowerarm" + s]) * -1) if "lowerarm" + s in J else np.array([1., 0, 0])        # the forearm need not lie in line with the hand
        a = norm(a if a[0] > .3 else np.array([1., 0, 0]))
        b = norm(np.array([0, 1., 0]) - a * a[1])
        self.fore = np.stack([a, b, np.cross(a, b)], 1)                            # columns: along the forearm, to the thumb side, to the back
        self.numbers = dict(roll=None, at=.78, lean=1.5, root=.48, slant=.28, weblow=.67, back=.10, first=.66)                       # what search() turns; found on one glove, a start for every other hand

    # ---- places
    def local(self, p):
        return (np.asarray(p, float) - self.o) @ self.M

    def world(self, p):
        return np.asarray(p, float) @ self.M.T + self.o

    def _oval(self, d, w, h, n=40, angles=None):
        """ring round the forearm, d metres from the wrist (negative = towards the elbow)"""
        t = np.linspace(0, 2 * np.pi, n, endpoint=False) if angles is None else np.radians(angles)
        return self.fore[:, 0] * d + np.cos(t)[:, None] * w * self.fore[:, 1] + np.sin(t)[:, None] * h * self.fore[:, 2]

    def _cuff(self, t, wall=0.):
        """oval of the cuff at t of its length: 0 = at the wrist"""
        k = 1.13 + (self.flare - 1.) * 1.13 * t
        return self.w[0] * k + wall, self.w[1] * (k + .06 * t) + wall

    def air(self):
        """least distance between neighbouring fingers beyond the web, metres"""
        out = []
        for a, b in zip(FOUR[:-1], FOUR[1:]):
            q = []
            for f in (a, b):
                p, r, t = self.P[f], self.R[f], np.linspace(.9, 3, 40)
                q.append((np.stack([np.interp(t, range(4), p[:, i]) for i in range(3)], 1), np.interp(t, range(4), r)))
            d = np.linalg.norm(q[0][0][:, None] - q[1][0][None], axis=2) - q[0][1][:, None] - q[1][1][None]
            out.append(float(d.min()))
        return out

    # ---- sculpt
    def field(self, step=None):
        """the distance field in the frame of the hand"""
        U, r, m, (ku, kl), D = self.U, self.R["index"][0], self.mcp, self.kw, self.detail
        step = step or r / 11
        every = np.concatenate(list(self.P.values()) + [self._oval(-max(self.cuff, self.stub) * 1.05, *(self._cuff(1.05, .006) if self.cuff else 1.3 * self.w))])
        pad = 1.9 * r
        F, G = Field(every.min(0) - pad, every.max(0) + pad, step), Field(every.min(0) - pad, every.max(0) + pad, step)
        W, H = self.w
        c = []
        for (x, y, z), h in ((( 0, W * .94, 0), H), ((0, -W * .94, 0), H), ((.55 * m[0, 0], .53 * W + .5 * ku, m[0, 2] / 2), 1.5 * r), ((.55 * m[3, 0], -.53 * W + .5 * kl, m[3, 2] / 2), 1.45 * r),
                             ((m[0, 0] + .75 * r, ku, m[0, 2]), 1.2 * r), ((m[1, 0] + .75 * r, m[1, 1], m[1, 2]), 1.2 * r), ((m[3, 0] + .8 * r, kl, m[3, 2]), 1.08 * r)):
            c += [(x, y, z + h), (x, y, z - h)]
        if self.stub:                                                              # one hull with the forearm: two bodies of the same width, joined with a fillet, make a swelling at the wrist
            c = np.r_[np.array(c), self._oval(-self.stub, W * 1.02, H * 1.08)]
        F.block(c, k=0, edge=.85 * r)
        a = (self.P["thumb"][0] + self.P["thumb"][1]) / 2
        B = self.half
        F.ball(a + [.07 * U, -.25 * B, .04 * B], (.50 * U, .45 * B, .40 * B), k=1.2 * r)                     # ball of the thumb
        a, b = self.P["thumb"], self.R["thumb"][0]                                 # the skin between thumb and index finger: without it a thumb across the palm hangs on nothing
        w = np.array([a[0], a[0] * .15 + a[1] * .85, m[0] * [.86, .9, 1], m[1] * [.6, .6, 1], [.15 * U, .3 * B, 0]])
        F.block(np.r_[w + [0, 0, .5 * r], w - [0, 0, .5 * r]], k=1.3 * r, edge=.35 * r)
        F.ball((.41 * U, .67 * m[3, 1], -.20 * B + m[3, 2] / 2), (.50 * U, .36 * B, .36 * B), k=.8 * r)     # edge of the hand
        F.ball((.76 * U, (ku + kl) / 2, -.87 * B), (.47 * U, .56 * B, .50 * B), k=1.05 * r, op="cut")       # hollow of the palm
        for f in FOUR:
            G.rod(self.P[f], self.R[f], k=.08 * r, bend=.27 * r)
            if self.glove == 0:                                                    # fingers are thicker at the joints than between them, and fuller under the tip
                p, q = self.P[f], self.R[f]
                G.ball(p[1], q[1] * 1.06, k=.12 * r).ball(p[3] - self._up(f, 2) * .12 * r - norm(p[3] - p[2]) * .30 * r, q[3] * 1.03, k=.15 * r)
        F.other(G, k=.6 * r)
        for i, f in enumerate(FOUR):                                               # knuckles
            q = self.R[f][0]
            F.ball(m[i] + [-.13 * q, 0, .67 * q], (1.27 * q, .87 * q, (.50 + .07 * D) * q), k=(.95 if self.glove else .60) * q)
        F.rod(self.P["thumb"], self.R["thumb"], k=1.2 * r, bend=.40 * r)
        if self.cuff:
            C = Field(F.lo, F.lo + (F.n - 1) * step, step)
            wall = max(.05 * self.cuff, 2.6 * step)
            C.block(np.r_[self._oval(.004, self.w[0] * 1.05, self.w[1] * 1.05), self._oval(-.3 * self.cuff, *self._cuff(.3)), self._oval(-self.cuff, *self._cuff(1.))], k=0, edge=.002)
            C.rod(np.r_[self._oval(-self.cuff * .97, *self._cuff(.97)), self._oval(-self.cuff * .97, *self._cuff(.97))[:1]], wall * 1.25, k=.003)               # hem
            C.block(np.r_[self._oval(-.36 * self.cuff, *self._cuff(.36, -wall * 1.4)), self._oval(-1.22 * self.cuff, *self._cuff(1.22, -wall * 1.4))], k=.002, edge=.001, op="cut")
            F.other(C, k=.0025)
            o = self._oval(-.002, self.w[0] * 1.08, self.w[1] * 1.08)
            F.rod(np.r_[o, o[:1]], .33 * r, k=.002)                                # a roll where leather meets canvas
        if D > 0:
            for f in FINGERS:                                                      # creases across the joints, only on the side of the palm
                for j in (1, 2):
                    p, q = self.P[f], self.R[f][j]
                    t = norm(p[j + 1] - p[j - 1])
                    s = norm(np.cross(self._up(f, j), t))
                    u = np.cross(t, s)
                    w = np.radians(np.linspace(200, 340, 15))
                    F.crease(F.onto(p[j] + (np.cos(w)[:, None] * s + np.sin(w)[:, None] * u) * q), .107 * r * D, .24 * r + step, fade=(.3, .3))
            if not self.glove:                                                     # the lines of the palm
                y = np.linspace(ku * .95, kl * .55, 15)
                for x0, x1, bow in ((.86, .60, .05), (.70, .30, .16)):
                    q = np.linspace(0, 1, 15)
                    l = F.cast(np.c_[(x0 + (x1 - x0) * q + bow * np.sin(np.pi * q)) * U, y, np.full(15, -1.2 * U)], (0, 0, 1))
                    if np.isfinite(l).all(1).sum() > 6:
                        F.crease(l, .05 * r * D, .3 * r + step, fade=(.25, .35))
        if self.nails:
            for f in FINGERS:
                p, q = self.P[f], self.R[f][3]
                t, u = norm(p[3] - p[2]), self._up(f, 2)
                s = np.cross(u, t)
                N = Field(F.lo, F.lo + (F.n - 1) * step, step)
                N.ball(p[3] - t * .10 * q + u * .42 * q, (.88 * q, .72 * q, .66 * q), k=0, turn=np.stack([t, s, u], 1))                                        # a plate that comes out of the finger
                N.plane(-u, -(p[3] + u * .62 * q) @ u, k=.03 * q)
                F.other(N, k=.05 * q)
        return F

    def _up(self, f, j):
        """back of a finger at bone j. The axis it bends about stays the same along the finger: with the back of the HAND as "up", rings turn over as soon as a finger bends past 90 degrees"""
        p = self.P[f]
        d0 = norm(p[1] - p[0])
        if f == "thumb":
            a = np.radians(41. if self.numbers["roll"] is None else self.numbers["roll"])      # the nail of the thumb looks half to the side
            out = norm(np.cross([0, 0, 1.], d0))
            up = np.cos(a) * np.array([0, 0, 1.]) + np.sin(a) * out
        else:
            up = np.array([0, 0, 1.])
        s = norm(np.cross(up, d0))
        t = norm(p[min(j + 1, 3)] - p[j])
        return norm(np.cross(t, norm(s - t * (s @ t))))

    def material(self, p, n=None):
        """names by place, points in the frame of the hand"""
        out = np.full(len(p), "leather" if self.glove else "skin", dtype="<U8")
        if self.cuff:
            out[(p @ self.fore[:, 0]) < -.008] = "canvas"
        if self.nails:
            for f in FINGERS:
                a, q = self.P[f], self.R[f][3]
                t, u = norm(a[3] - a[2]), self._up(f, 2)
                d = p - a[3]
                out[(d @ u > .60 * q) & (np.abs(d @ np.cross(u, t)) < .68 * q) & (d @ t > -.90 * q) & (d @ t < .80 * q)] = "nail"
        return out

    # ---- game mesh
    def _cage(self, F, open_):
        """20 points round the palm, 8 round each finger; neighbouring fingers share the web. Three rows at knuckle and middle joint, two at the last, seven in the thumb"""
        c, N, U, r, m = Cage(), self.numbers, self.U, self.R["index"][0], self.mcp
        M = "leather" if self.glove else "skin"
        rows, ways = [], []
        X, A = np.array([1., 0, 0]), self.fore[:, 0]
        ang = np.r_[np.linspace(40, 140, 9), 180, np.linspace(220, 320, 9), 0]
        col = np.linspace(1, -1, 9)

        def keep(q, way):
            rows.append(q); ways.append(way)
            return q
        # the web first: every palm ring runs from the wrist to it
        cen = np.array([p[0] + norm(p[1] - p[0]) * .5 * np.linalg.norm(p[1] - p[0]) for p in (self.P[f] for f in FOUR)])
        rr = np.array([self.R[f][0] for f in FOUR])
        top, low, mid = np.zeros((9, 3)), np.zeros((9, 3)), np.zeros((5, 3))
        for i in range(4):
            top[2 * i + 1] = cen[i] + [-.27 * rr[i], 0, 1.07 * rr[i]]
            low[2 * i + 1] = cen[i] + [-N["weblow"] * rr[i], 0, -1.02 * rr[i]]
        for i in range(1, 4):
            a, q = (cen[i - 1] + cen[i]) / 2, (rr[i - 1] + rr[i]) / 2
            top[2 * i], low[2 * i], mid[i] = a + [-.27 * q, 0, .73 * q], a + [-N["weblow"] * q, 0, -.70 * q], a + [.27 * q, 0, 0]
        for k, i, s in ((0, 0, 1), (8, 3, -1)):
            top[k], low[k] = cen[i] + [-.67 * rr[i], s * 1.0 * rr[i], .64 * rr[i]], cen[i] + [-(.4 + N["weblow"]) * rr[i], s * 1.0 * rr[i], -.62 * rr[i]]
            mid[k // 2] = cen[i] + [-.13 * rr[i], s * 1.05 * rr[i], 0]
        kx = np.interp(-col, [-1, -.33, .33, 1], m[:, 0])                          # knuckle line under each column
        kz = np.interp(-col, [-1, -.33, .33, 1], m[:, 2])

        def palm(share, wide, h):
            y = np.where(col > 0, col * (self.w[0] + (self.kw[0] - self.w[0]) * wide), -col * (-self.w[0] + (self.kw[1] + self.w[0]) * wide))
            x = kx * share - N["back"] * U * share * np.array([1, 1, 1, .5, 0, 0, 0, 0, 0])
            z = kz * share
            arch = h * (1 - .45 * np.abs(col) ** 3)
            return keep(c.points(np.r_[np.c_[x, y, z + arch], [[x[8], y[8] * 1.08, z[8]]], np.c_[x, y, z - arch][::-1], [[x[0], y[0] * 1.08, z[0]]]]), X)
        if self.cuff:
            L, wall = self.cuff, max(.05 * self.cuff, .003)
            q = [c.points(self._oval(-d * L, *self._cuff(d, w), angles=ang)) for d, w in ((.55, -2.2 * wall), (.93, -1.9 * wall), (1., .2 * wall), (.57, 0), (.12, .2 * wall))]
            c.hold |= set(np.concatenate(q).tolist())
            c.loft(q, "canvas"); c.cap(q[0], "canvas")                             # a floor, or one looks through the open cuff into the hand
            arm = q[-1]
        else:
            q = [keep(c.points(self._oval(-d, self.w[0] * 1.04, self.w[1] * 1.08, angles=ang)), A) for d in (self.stub, .14 * U)]
            c.loft(q, M)
            if not open_:
                c.cap(q[0], M)
            arm = q[-1]
        self.rim = q[0]
        w0, w1 = palm(0, 0, 1.12 * self.w[1]), palm(.18, .18, 1.06 * self.w[1])
        r2, r3 = palm(.49, .76, 1.55 * r), palm(.79, 1., 1.50 * r)
        top, low, mid = c.points(top), c.points(low), c.points(mid)
        web = np.r_[top, mid[4], low[::-1], mid[0]]
        keep(np.r_[web, mid[1:4]], X)
        c.bridge(arm, w0, M)
        c.bridge(w0, w1, M); c.bridge(w1, r2, M, skip=(18, 19)); c.bridge(r2, r3, M, skip=(18, 19)); c.bridge(r3, web, M)       # columns 18 and 19 stay open for the thumb

        def finger(f, first, stations):
            """stations: (bone, share of it, shift along it in radii, radius as a share, slant in radii)"""
            p, R, prev = self.P[f], self.R[f], first
            d = [norm(p[j + 1] - p[j]) for j in range(3)]
            for j, s, dx, k, slant in stations:
                t = norm(d[j] + d[j - 1]) if s == 0 and j else d[j]
                q = np.interp(j + s, range(4), R)
                u = self._up(f, j)
                u = norm(u - t * (u @ t)); e = np.cross(u, t)
                q_ = p[j] + (p[j + 1] - p[j]) * s + t * dx * q + k * q * (e * np.cos(ANGLES)[:, None] + u * np.sin(ANGLES)[:, None]) - t * np.cos(ANGLES)[:, None] * slant * N["lean"] * q
                a = keep(c.points(q_), t)
                c.bridge(prev, a, M); prev = a
            rows.append(np.array([c.dome(prev, np.mean([c.v[i] for i in prev], 0) + d[2] * .37 * R[3], M)])); ways.append(d[2])
        st = [(0, N["first"], 0, 1, 0), (1, 0, -.36, 1, 0), (1, 0, .04, 1, 0), (1, 0, .46, 1, 0), (2, 0, -.30, 1, 0), (2, 0, .30, 1, 0), (2, .80, 0, 1, 0), (2, 1, .62, .74, 0)]
        for i, f in enumerate(FOUR):
            finger(f, np.array([top[2 * i], top[2 * i + 1], top[2 * i + 2], mid[i + 1], low[2 * i + 2], low[2 * i + 1], low[2 * i], mid[i]]), st)
        # the edge of the hole for the thumb: a ring across the THUMB, slanted, because the web to the index finger reaches much further out than the side of the wrist
        hole = np.array([w1[0], r2[0], r3[0], r3[19], r3[18], r2[18], w1[18], w1[19]])
        p, R = self.P["thumb"], self.R["thumb"][0]
        d, L = norm(p[1] - p[0]), np.linalg.norm(p[1] - p[0])
        here = np.array([c.v[i] for i in hole])

        def edge():
            u, a = self._up("thumb", 0), ANGLES[:, None]
            return p[0] + d * L * (N["root"] - N["slant"] * np.cos(a)) + 1.08 * R * (np.cross(u, d) * np.cos(a) + u * np.sin(a))
        if N["roll"] is None:                                                      # turned so that every point of the ring has the shortest way to its place in the palm; a wrong turn wrings the skin
            tries = {}
            for q in range(-120, 121, 8):
                N["roll"] = float(q)
                tries[q] = ((edge() - here) ** 2).sum()
            N["roll"] = float(min(tries, key=tries.get))
        for i, q in zip(hole, edge()):
            c.v[i] = q
        keep(hole, d)
        finger("thumb", hole,
               [(0, N["at"], 0, 1, .45), (1, 0, -.28, 1, .34), (1, 0, .17, 1, .21), (2, 0, -.31, 1, .07), (2, 0, .25, 1, 0), (2, .80, 0, 1, 0), (2, 1, .62, .74, 0)])
        c.relax(F, rounds=24, spread=.35, along=c.planes(rows, ways))
        return c

    def search(self, F, tries=dict(roll=(-24, -12, 12, 24), root=(-.10, .10, .20), slant=(-.10, .08), at=(-.08, .08), lean=(-.7, .7), weblow=(-.35, .35), back=(-.06, .06), first=(-.10, .08))):
        """turns one number after the other and keeps what leaves the fewest faces that look inwards. Seconds, and it finds what the eye does not"""
        def score():
            c = self._cage(F, False)
            return 10 * c.inward(F) + 6 * c.folds() + c.inward(F, .45)
        best = first = score()
        for _ in range(2):
            before = best
            for k, steps in tries.items():
                here = good = self.numbers[k]
                for d in steps:
                    self.numbers[k] = here + d
                    q = score()
                    if q < best:
                        best, good = q, here + d
                self.numbers[k] = good
            if best == before or best == 0:
                break
        self.scores = (first, best)
        return self

    def low(self, F, name="hand", colour=COLOUR, search=True, rounds=0, open_=False):
        """the game mesh in the world, about 900 triangles (glove with cuff 1,030). rounds=1: four times as many from the same rows, for a hand seen large. open_: no floor at the wrist"""
        if search:
            self.search(F)
        c = self._cage(F, open_)
        self.faults = c.inward(F), c.folds()
        p = c.part(name, colour) if not rounds else c.rounded(rounds, F, name, colour)
        return self._out(p)

    def into(self, cage, F, search=True):
        """lays the game mesh into another Cage, in the world, open at the wrist -> the numbers of its 20 border points (0..8 over the back from the thumb's side to the little finger,
        9 its side, 10..18 below, 19 thumb's side). Bridge an arm that has 20 points round to it and the skin is one"""
        if search:
            self.search(F)
        c = self._cage(F, True)
        n = cage.points(self.world(np.array(c.v)))
        for f, m in zip(c.q, c.m):
            cage.face(*[n[i] for i in f], c.names[m])
        return n[self.rim]

    def sculpt(self, F, name="hand", colour=COLOUR):
        return self._out(F.part(name, self.material, colour))

    def _out(self, p):
        return Part(p.name, self.world(p.v), p.f if self.side == "r" else p.f[:, ::-1], None, p.mat, p.mats)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("out"); a.add_argument("--joints", help=".glb with joints or a skeleton"); a.add_argument("--high", help="write the dense sculpt here")
    a.add_argument("--glove", type=float, default=0., help="metres of leather"); a.add_argument("--cuff", type=float, default=0.); a.add_argument("--stub", type=float)
    a.add_argument("--thick", type=float, default=1.); a.add_argument("--length", type=float, default=.17, help="wrist to tip, only without --joints")
    a.add_argument("--rounds", type=int, default=0, help="1 = four times the triangles"); a.add_argument("--step", type=float)
    o = a.parse_args()
    J = standard(read_glb(o.joints)[1]) if o.joints else joints_from_numbers((.35, 0, .80), (.62, -.08, -.78), (.76, .10, .60), o.length)
    J = {k: v for k, v in J.items() if k[-2:] == "_l"}
    h = Hand(J, "l", glove=o.glove, cuff=o.cuff, stub=o.stub, thick=o.thick)
    F = h.field(o.step)
    lo = h.low(F, "hand_l", rounds=o.rounds)
    print(f"HAND palm {h.U * 100:.1f} cm, finger radius {h.R['index'][0] * 1000:.1f} mm, air between the fingers {', '.join(f'{x * 1000:.1f}' for x in h.air())} mm" + ("  TOO LITTLE: lower --thick or spread the joints" if min(h.air()) < .1 * h.r else ""))
    print(f"     {len(lo.f)} triangles, {h.faults[0]} faces look inwards, {h.faults[1]} folds (search: {h.scores[0]} -> {h.scores[1]}), numbers {({k: round(v, 2) for k, v in h.numbers.items()})}")
    both = {"joint_" + k: v for k, v in standard(J).items()}
    write_glb(o.out, [lo, lo.mirrored("hand_r")], both)
    if o.high:
        hi = h.sculpt(F, "hand_l")
        write_glb(o.high, [hi, hi.mirrored("hand_r")], both)


if __name__ == "__main__":
    main()
