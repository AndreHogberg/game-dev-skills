"""Shared by points.py, way.py and blender_pictures.py: a way as a line with a width, places along it, the camera of somebody who moves on it, and the
projection into the picture. Needs numpy only, because the Python inside Blender has neither scipy nor Pillow.

  "way": {"line": [[x, y], [x, y, z], ...], "width": 14, "closed": true}          metres; z may be left out; closed = the end leads into the start

The ground is a map: x to the right, y up, z towards the sky. Headings are degrees from +x towards +y, so left turns count up.
Write your engine's ground like that, or left and right are swapped in every answer: Unreal (x, -y) / 100, Godot (x, -z), Unity (x, z), Blender (x, y)."""
import math
import sys

import numpy as np


def stop(text):
    sys.exit("ERROR: " + text)


class Way:
    def __init__(self, q):
        if not isinstance(q, dict) or len(q.get("line", [])) < 2 or not q.get("width"):
            stop('a way needs {"line": [[x, y], ...], "width": metres, "closed": true or false}')
        p = np.array([[*map(float, v[:3]), 0.][:3] for v in q["line"]]); self.width = float(q["width"]); self.closed = bool(q.get("closed"))
        if self.closed and np.hypot(*(p[0] - p[-1])[:2]) > 1e-6:
            p = np.r_[p, p[:1]]
        p = p[np.r_[True, np.hypot(*np.diff(p[:, :2], axis=0).T) > 1e-6]]; d = np.hypot(*np.diff(p[:, :2], axis=0).T); s = np.r_[0, np.cumsum(d)]
        self.length = float(s[-1]); n = max(8, int(math.ceil(self.length / min(.5, self.width / 8)))); self.s = np.linspace(0, self.length, n + 1); self.step = self.length / n
        self.p = np.stack([np.interp(self.s, s, p[:, i]) for i in range(3)], -1)
        # heading over a stretch of a quarter width on both sides: a corner drawn with two lines becomes a short bend, and the sides do not jump
        k = max(1, round(self.width / 4 / self.step)); i = np.arange(n + 1)
        a, b = ((i - k) % n, (i + k) % n) if self.closed else (np.maximum(i - k, 0), np.minimum(i + k, n))
        e = self.p[b] - self.p[a]; self.h = np.unwrap(np.arctan2(e[:, 1], e[:, 0]))

    def there(self, s):
        """is there any way at this distance (an open way ends)"""
        s = np.asarray(s, float); return np.ones(s.shape, bool) if self.closed else (s >= 0) & (s <= self.length)

    def at(self, s, side=0.):
        """x, y, z and heading (radians) at s metres along the way, `side` metres to the left of its middle"""
        s = np.asarray(s, float); s = s % self.length if self.closed else np.clip(s, 0, self.length); h = np.interp(s, self.s, self.h)
        x, y, z = (np.interp(s, self.s, self.p[:, i]) for i in range(3)); return x - np.sin(h) * side, y + np.cos(h) * side, z, h

    def nearest(self, x, y):
        """distance along the way of the place nearest to x, y"""
        return float(self.s[int(np.argmin(np.hypot(self.p[:, 0] - x, self.p[:, 1] - y)))])

    def bends(self, least=20., wide=8.):
        """[{start, end, turn}]: stretches with a radius under `wide` widths that turn by `least` degrees or more; turn > 0 = left"""
        n = len(self.s) - 1; k = np.diff(self.h) / self.step; on = np.where(np.abs(k) > 1 / (wide * self.width), np.sign(k), 0); first = 0
        if self.closed and on[0] and on[0] == on[-1] and (on != on[0]).any():
            first = int(np.argmax(on != on[0]))                                                        # do not cut a bend that lies over the start in two
        out = []; i = 0
        while i < n:
            g = on[(first + i) % n]; j = i
            while j < n and on[(first + j) % n] == g:
                j += 1
            turn = math.degrees(sum(k[(first + m) % n] for m in range(i, j)) * self.step)
            if g and abs(turn) >= least:
                a = (first + i) % n * self.step; out.append(dict(start=a, end=a + (j - i) * self.step, turn=turn))
            i = j
        return sorted(out, key=lambda b: b["start"])


def chase(text):
    """'BACK,UP,PITCH' -> three numbers: metres behind the figure, metres above the ground, degrees (down = negative). First person: 0,1.7,0"""
    v = [float(x) for x in text.split(",")]
    if len(v) == 2:
        v.append(0.)
    if len(v) != 3:
        stop("--chase wants BACK,UP,PITCH, for example 9.5,4.6,-9; in first person 0,1.7,0")
    return v


def camera(view, how=None):
    """view = {eye: [x,y,z], heading, pitch}  or a place {x, y, heading} plus how = (back, up, pitch). Returns eye, heading, pitch in radians"""
    if "eye" in view:
        return np.array(view["eye"], float), math.radians(view["heading"]), math.radians(view.get("pitch", 0))
    if how is None or "heading" not in view:
        stop(f"view {view.get('name', '?')}: needs eye + heading + pitch, or x + y + heading together with --chase")
    h = math.radians(view["heading"]); return np.array([view["x"] - math.cos(h) * how[0], view["y"] - math.sin(h) * how[0], view.get("z", 0) + how[1]]), h, math.radians(how[2])


def project(P, eye, heading, pitch, fov, W, H):
    """places (n, 3) -> column, row in the picture and the distance along the view; fov = vertical, degrees. Behind the lens: far outside of the picture"""
    c = math.cos(pitch); f = np.array([math.cos(heading) * c, math.sin(heading) * c, math.sin(pitch)]); r = np.array([math.sin(heading), -math.cos(heading), 0]); u = np.cross(r, f)
    X = np.asarray(P, float) - eye; z = X @ f; k = H / 2 / math.tan(math.radians(fov) / 2); ok = z > .1; z1 = np.where(ok, z, 1.)
    return np.where(ok, W / 2 + k * (X @ r) / z1, -1e6), np.where(ok, H / 2 - k * (X @ u) / z1, -1e6), z
