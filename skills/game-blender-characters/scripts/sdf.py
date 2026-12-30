"""sdf.py: soft bodies as distance fields. A library for your own sculpt script, no Blender, a round takes seconds.

    from sdf import Field
    F = Field((-.4, -.3, 0), (.4, .3, 1.2), step=.005)          # box of the part in metres; 5 mm for the block-out, 2 to 2.5 mm for the last round
    F.ball((0, 0, .5), (.22, .18, .25))                          # belly
    F.rod([(.12, 0, .35), (.14, -.02, .18), (.13, 0, .05)], [.07, .05, .045], k=.03)       # leg, joined with a fillet of 3 cm
    F.form(lo, hi, lambda x, y, z: ..., k=.01, op="cut")         # anything else that you can write as a distance
    F.mirror()                                                   # everything at x > 0 also on the other side
    part = F.part("body", "skin", (.8, .6, .5))                  # -> common.Part, closed skin, about step-sized faces

Rules that keep the result clean
  * a form is only as sharp as the step: a groove needs 3 cells. Small things (ears, teeth, buckles) get a Field of their own with a small step
  * k is the fillet in metres. 0 = hard crease. Two muscles want .01, arm to trunk .03, a horn in the skull .003
  * one Field per rig part. What must move apart later must not grow together here
  * every primitive only works in its own box, so order and number of forms cost little
Needs numpy, scipy."""
import sys

import numpy as np
from scipy import ndimage as ni
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import ConvexHull, cKDTree

sys.dont_write_bytecode = True
from common import Part, norm, quads_to_triangles_index, smoothstep, stop, triangles

FAR = .25
F32 = np.float32


def soft_min(a, b, k):
    """union with a fillet of k metres"""
    if k <= 0:
        return np.minimum(a, b)
    q = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b * (1 - q) + a * q - k * q * (1 - q)


def curve(points, n=24):
    """smooth curve through points in even steps. Columns beyond the third (radius, width ...) ride along without overshoot"""
    p = np.asarray(points, float)
    d = np.r_[0, np.cumsum(np.maximum(np.linalg.norm(np.diff(p[:, :3], axis=0), axis=1), 1e-9) ** .5)]
    t = np.linspace(0, d[-1], n * 8)
    if len(p) > 2:
        q = np.stack([(CubicSpline if i < 3 else PchipInterpolator)(d, p[:, i])(t) for i in range(p.shape[1])], 1)
    else:
        q = np.stack([np.interp(t, d, p[:, i]) for i in range(p.shape[1])], 1)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q[:, :3], axis=0), axis=1))]
    return np.stack([np.interp(np.linspace(0, s[-1], n), s, q[:, i]) for i in range(q.shape[1])], 1)


class Field:
    def __init__(self, lo, hi, step):
        self.lo, self.step = np.array(lo, float), float(step)
        self.n = np.ceil((np.array(hi, float) - self.lo) / step - 1e-6).astype(int) + 1
        if self.n.min() < 4 or np.prod(self.n.astype(float)) > 4e8:
            stop(f"a field of {self.n.tolist()} cells: choose another box or step (400 million cells are 1.6 GB)")
        self.f = np.full(tuple(self.n), FAR, F32)

    def form(self, lo, hi, distance, k=.01, op="add"):
        """a form of your own: distance(x, y, z) -> metres to its surface, negative inside, for arrays; lo, hi: the box in which it can matter.
        Lids cut by angle, a lip along a curve, a scale: whatever no ball, rod or block says. Unions are np.minimum, intersections np.maximum of distances"""
        s, x, y, z = self._box(np.asarray(lo, float), np.asarray(hi, float), 2 * k)
        if not self.f[s].size:
            stop(f"form: the box {lo} to {hi} lies outside this Field")
        d = np.asarray(distance(x, y, z), F32)
        return self._put(s, np.clip(np.broadcast_to(d, self.f[s].shape), -FAR, FAR), k, op)

    def lids(self, eye, ball, look=(0, -1, 0), upper=(34, 13), lower=(-24, 9), inner=60, outer=82, melt=.26, step_back=(1.13, 1.3, .83)):
        """both lids of the eye at `eye` (ball: its radius), melted into the face, with the opening cut by ANGLES on the ball: that is what makes lids that fit.
        upper, lower: degrees above and below the line of view at the middle of the opening, and how much the outer corner drops. A big outer drop = old, kind; both 0 = startled; upper below 20 = sleepy;
        an outer corner that rises (negative) = sly. inner, outer: degrees to the corners; the inner one lies nearer to the viewer, the nose is there.
        step_back: first the face steps back round the ball (half axes in ball radii), or a flat stylised face covers half of it; None = already done. melt: fillet to the cheek in ball radii: smaller leaves a trench round the eye.
        Call it before mirror(), for the eye at x > 0. The eyeball itself is a part of its own"""
        c, L = np.asarray(eye, float), norm(np.asarray(look, float))
        side = norm(np.cross(L, [0, 0, 1.]))                                       # towards the nose
        up = np.cross(side, L)
        if step_back is not None:
            self.ball(c - [0, 1.85 * ball, 0], np.asarray(step_back, float) * ball, k=.56 * ball, op="cut")
        s, x, y, z = self._box(c - 1.85 * ball, c + 1.85 * ball, 0)
        q = np.stack(np.broadcast_arrays(x - c[0], y - c[1], z - c[2]), -1).astype(float)
        r = np.maximum(np.linalg.norm(q, axis=-1), 1e-6)
        d = q / r[..., None]
        az, el = np.arctan2(d @ side, d @ L), np.arcsin(np.clip(d @ up, -1, 1))

        def edge(mid, drop):
            t = np.clip(az / np.radians(np.where(az > 0, inner, outer)), -1, 1) * np.pi / 2
            return np.radians(mid) * np.cos(t) ** .7 + np.radians(drop) * np.sin(az)
        beyond = np.maximum(el - edge(*upper), edge(*lower) - el) * r                 # metres outside of the opening
        beyond = np.maximum(beyond, np.maximum(az - np.radians(inner), -np.radians(outer) - az) * r)
        behind = -(q @ L)
        shell = np.maximum(np.maximum(r - 1.08 * ball, .70 * ball - r), -beyond)       # thick inwards, so that it always hangs on the skull
        self._put(s, np.maximum(shell, behind - .11 * ball).astype(F32), melt * ball, "add")
        return self._put(s, np.maximum(np.maximum(beyond, .85 * ball - r), behind).astype(F32), .055 * ball, "cut")

    # -- places
    def _box(self, lo, hi, margin):
        a = np.clip(np.floor((np.array(lo) - margin - self.lo) / self.step), 0, self.n).astype(int)
        b = np.clip(np.ceil((np.array(hi) + margin - self.lo) / self.step) + 1, 0, self.n).astype(int)
        s = tuple(slice(i, max(i, j)) for i, j in zip(a, b))
        g = [(self.lo[i] + np.arange(s[i].start, s[i].stop) * self.step).astype(F32) for i in range(3)]
        return s, g[0][:, None, None], g[1][None, :, None], g[2][None, None, :]

    def _put(self, s, d, k, op):
        a = self.f[s]
        if op == "add":
            r = soft_min(a, d, k)
        elif op == "cut":
            r = -soft_min(-a, d, k)
        elif op == "keep":
            r = -soft_min(-a, -d, k)
        else:
            stop(f"op is add, cut or keep, not {op}")
        self.f[s] = r.astype(F32)
        return self

    def at(self, p):
        """distance to the surface at points, negative inside"""
        p = np.asarray(p, float)
        q = ((p - self.lo) / self.step).reshape(-1, 3).T
        return ni.map_coordinates(self.f, q, order=1, mode="nearest").reshape(p.shape[:-1])

    def normal(self, p, e=None):
        e = e or 1.5 * self.step
        p = np.asarray(p, float)
        return norm(np.stack([self.at(p + np.eye(3)[i] * e) - self.at(p - np.eye(3)[i] * e) for i in range(3)], -1))

    def cast(self, start, direction, far=2., skip=0.):
        """from outside along a direction to the first surface, nan where nothing is met: throws a line traced on a painting on to the body"""
        o, d = np.broadcast_arrays(np.asarray(start, float), norm(direction))
        t = np.full(o.shape[:-1], float(skip))
        for _ in range(int(far / self.step) + 40):
            q = self.at(o + d * t[..., None])
            go = (np.abs(q) > .3 * self.step) & (t < far)
            if not go.any():
                break
            t = t + np.where(go, np.clip(q * .8, -2 * self.step, .04), 0)
        p = o + d * t[..., None]
        return np.where(((np.abs(self.at(p)) < 1.5 * self.step) & (t < far))[..., None], p, np.nan)

    def onto(self, p, off=0.):
        """moves points to the surface (off metres above it)"""
        p = np.array(p, float)
        for _ in range(6):
            p = p - self.normal(p) * (np.clip(self.at(p), -.05, .05) - off)[..., None]
        return p

    # -- forms
    def ball(self, middle, radius, k=.01, turn=None, op="add"):
        """ball or ellipsoid; turn = 3 x 3 rotation whose columns are the axes of the three radii"""
        c, r = np.array(middle, float), np.broadcast_to(np.array(radius, float), 3)
        m = np.eye(3) if turn is None else np.asarray(turn, float)
        e = np.sqrt(m ** 2 @ r ** 2)
        s, x, y, z = self._box(c - e, c + e, max(.04, 2 * k))
        p = [x - F32(c[0]), y - F32(c[1]), z - F32(c[2])]
        p = [p[0] * F32(m[0, i]) + p[1] * F32(m[1, i]) + p[2] * F32(m[2, i]) for i in range(3)]
        q = np.sqrt(sum((p[i] / F32(r[i])) ** 2 for i in range(3)))
        g = np.sqrt(sum((p[i] / F32(r[i] ** 2)) ** 2 for i in range(3)))
        d = np.where(q > .05, q * (q - 1) / np.maximum(g, 1e-6), -F32(r.min()))          # in the very middle the quotient is 0 / 0
        return self._put(s, np.clip(d, -FAR, FAR), k, op)

    def rod(self, points, radius, k=.01, smooth=0, bend=0., op="add"):
        """bent rod through points with a radius at each: limbs, fingers, tails, horns, folds. smooth > 0: a curve of so many pieces instead of straight ones;
        bend: fillet in the inner corner between two pieces"""
        p = np.asarray(points, float)
        r = np.broadcast_to(np.asarray(radius, float), len(p))
        if smooth:
            q = curve(np.c_[p, r], smooth)
            p, r = q[:, :3], q[:, 3]
        s, x, y, z = self._box((p - r[:, None]).min(0), (p + r[:, None]).max(0), max(.04, 2 * k))
        o = None
        for a, b, ra, rb in zip(p[:-1], p[1:], r[:-1], r[1:]):
            e = b - a
            w = [x - F32(a[0]), y - F32(a[1]), z - F32(a[2])]
            t = np.clip((w[0] * F32(e[0]) + w[1] * F32(e[1]) + w[2] * F32(e[2])) / F32(max(e @ e, 1e-12)), 0, 1)
            d = np.sqrt(sum((w[i] - F32(e[i]) * t) ** 2 for i in range(3))) - (F32(ra) + F32(rb - ra) * t)
            o = d if o is None else soft_min(o, d, bend)
        return self._put(s, o, k, op)

    def stack(self, rows, k=.01, power=2.3, op="add"):
        """trunk, limb, boot: rows (z, x0, x1, y0, y1) as measured: at height z the front painting shows x0..x1 and the side painting y0..y1.
        power 2 = oval, 4 = nearly a box"""
        t = np.array(sorted(rows), float)
        s, x, y, z = self._box(t[:, [1, 3, 0]].min(0), t[:, [2, 4, 0]].max(0), max(.04, 2 * k))
        zz = np.clip(z.ravel(), t[0, 0], t[-1, 0])
        x0, x1, y0, y1 = [ni.gaussian_filter1d(PchipInterpolator(t[:, 0], t[:, i])(zz), max(.006 / self.step, .5), mode="nearest").astype(F32) for i in range(1, 5)]
        a, b = np.maximum((x1 - x0) / 2, 1e-3), np.maximum((y1 - y0) / 2, 1e-3)
        u, v = np.abs(x - (x0 + x1) / 2) / a, np.abs(y - (y0 + y1) / 2) / b
        q = (u ** power + v ** power) ** (1 / power)
        g = np.sqrt((u ** (power - 1) / a) ** 2 + (v ** (power - 1) / b) ** 2) / np.maximum(q, 1e-3) ** (power - 1)
        d = np.clip((q - 1) / np.maximum(g, .5 / np.maximum(a, b)), -FAR, FAR)
        return self._put(s, -soft_min(-d, -np.maximum(z - F32(t[-1, 0]), F32(t[0, 0]) - z), .015), k, op)

    def block(self, points, k=.005, edge=.002, op="add"):
        """angular block: the convex hull of measured points, edges rounded by `edge`. Brows, cheek bones, knuckles, knee caps, toes: what the painting shows as planes"""
        p = np.asarray(points, float)
        e = ConvexHull(p, qhull_options="QJ").equations
        e = e[np.unique(np.round(e, 4), axis=0, return_index=True)[1]].astype(F32)
        s, x, y, z = self._box(p.min(0), p.max(0), max(.03, 2 * k))
        d = None
        for a, b, c, w in e:
            q = a * x + b * y + c * z + w
            d = q if d is None else -soft_min(-d, -q, edge)
        return self._put(s, d, k, op)

    def plane(self, normal, offset, k=.002, op="keep"):
        """keeps the side normal . p < offset (op='cut' removes it)"""
        n = norm(normal)
        s, x, y, z = self._box(self.lo, self.lo + self.n * self.step, 0)
        return self._put(s, F32(n[0]) * x + F32(n[1]) * y + F32(n[2]) * z - F32(offset), k, op)

    def other(self, field, k=.005, op="add"):
        """another Field with the same box and step"""
        if self.f.shape != field.f.shape or np.abs(self.lo - field.lo).max() > 1e-9:
            stop("two fields can only be joined when box and step are the same")
        return self._put((slice(None),) * 3, field.f, k, op)

    # -- surface
    def crease(self, line, depth, width, step=0., fade=(.2, .2)):
        """a cloth fold, wrinkle or panel line along a line that lies ON the surface (see cast, onto): sharp valley of `depth`, round shoulders of half `width`.
        step: one side of the line lies higher, like a wrap over the next one. fade: share of the length over which it begins and ends"""
        c = np.asarray(line, float)
        c = c[~np.isnan(c).any(1)]
        if len(c) < 4:
            stop("crease: fewer than 4 points of the line lie on the body; the line misses it")
        c = curve(ni.gaussian_filter1d(c, 1., axis=0, mode="nearest"), max(int(np.linalg.norm(np.diff(c, axis=0), axis=1).sum() / (.6 * self.step)), 12))
        t, n = norm(np.gradient(c, axis=0)), self.normal(c, .012)
        side = norm(np.cross(t, n))
        u = np.linspace(0, 1, len(c))
        amount = (smoothstep(u, 0, fade[0]) if fade[0] else 1.) * (1 - smoothstep(u, 1 - fade[1], 1) if fade[1] else 1.) * np.ones(len(c))
        s, x, y, z = self._box(c.min(0), c.max(0), width + .03)
        g = self.f[s]
        i = np.argwhere(np.abs(g) < .03)
        p = np.stack([x.ravel()[i[:, 0]], y.ravel()[i[:, 1]], z.ravel()[i[:, 2]]], 1).astype(float)
        d, j = cKDTree(c).query(p, distance_upper_bound=width * 1.5, workers=-1)
        ok = np.isfinite(d)
        i, p, j = i[ok], p[ok], j[ok]
        w = p - c[j]
        w = w - n[j] * (w * n[j]).sum(1)[:, None]                                  # along the surface only
        q = np.clip(1 - np.linalg.norm(w, axis=1) / width, 0, 1)
        lift = (-depth * q ** 1.9 + step * np.tanh((w * side[j]).sum(1) / (1.2 * self.step)) * q ** 1.4) * amount[j]
        g[i[:, 0], i[:, 1], i[:, 2]] -= lift.astype(F32)
        return self

    def _axis(self, view):
        """the grid axis a straight view looks along, and from which end"""
        a = int(np.argmax(np.abs(view.d)))
        if abs(view.d[a]) < .999:
            stop(f"relief and trim need straight views (0, 90, 180, -90 degrees), '{view.name}' has yaw {view.yaw}, pitch {view.pitch}")
        return a, view.d[a] > 0

    def relief(self, view, height, amount, size=.05, limit=None, floor=.35):
        """pushes a painted grey height map (0..1, white = near, same frame as the painting) into the skin, only its forms smaller than `size` metres.
        amount: metres from black to white. Volumes come from your measurements: the map does not know how far a knee stands out, and every form that
        is modelled AND in the map is there twice"""
        a, plus = self._axis(view)
        h = np.asarray(height, F32)
        cut = view.picture()[..., 3] > 127
        if h.shape != cut.shape:
            stop(f"height map {h.shape} and painting {cut.shape} differ in size: lay the map over the painting first (align by the outline)")
        sig = size / view.mpp
        w = ni.gaussian_filter(cut.astype(F32), sig)
        r = np.where(cut, h - ni.gaussian_filter(np.where(cut, h, 0), sig) / np.maximum(w, 1e-3), 0)
        r = ni.gaussian_filter(r, max(.6 * self.step / view.mpp, .3)) * amount
        r = np.clip(r, -(limit or amount), limit or amount)
        f = np.moveaxis(self.f, a, 0)
        f = f[::-1] if plus else f
        hit = f < 0
        first = np.where(hit.any(0), hit.argmax(0), 10 ** 6)                        # depth of the skin this view sees
        i = np.argwhere(np.abs(f) < 3 * self.step)
        i = i[np.abs(i[:, 0] - first[i[:, 1], i[:, 2]]) < 6]
        g = i.copy()
        if plus:
            g[:, 0] = f.shape[0] - 1 - g[:, 0]
        p = np.empty((len(i), 3))
        rest = [q for q in range(3) if q != a]
        p[:, a], p[:, rest[0]], p[:, rest[1]] = [self.lo[q] + g[:, m] * self.step for m, q in ((0, a), (1, rest[0]), (2, rest[1]))]
        x, y = view.pixel(p)
        lift = ni.map_coordinates(r, [y - .5, x - .5], order=1, mode="constant")
        lift *= smoothstep(self.normal(p, 3 * self.step) @ view.d, floor, .75)     # nothing on skin the painting only grazes, or it grows spikes
        f[i[:, 0], i[:, 1], i[:, 2]] -= lift.astype(F32)
        return self

    def trim(self, view, slack=0., k=.006):
        """cuts off what sticks out of the painted outline (slack metres may remain). Only for a part that no other part hides in this view"""
        a, _ = self._axis(view)
        cut = view.picture()[..., 3] > 127
        d = (ni.distance_transform_edt(~cut) - ni.distance_transform_edt(cut)) * view.mpp
        b = 0 if a == 1 else 1
        w, z = np.meshgrid(self.lo[b] + np.arange(self.n[b]) * self.step, self.lo[2] + np.arange(self.n[2]) * self.step, indexing="ij")
        p = np.zeros(w.shape + (3,))
        p[..., b], p[..., 2] = w, z
        x, y = view.pixel(p.reshape(-1, 3))
        d = ni.map_coordinates(d, [y - .5, x - .5], order=1, mode="nearest").reshape(w.shape).astype(F32) - F32(slack)
        self.f = (-soft_min(-self.f, -(d[None] if a == 0 else d[:, None]), k)).astype(F32)
        return self

    def smooth(self, sigma):
        self.f = ni.gaussian_filter(self.f, sigma / self.step)
        return self

    def mirror(self):
        """the half at x > 0 also at x < 0; the box grows to both sides"""
        n = int(round(-self.lo[0] / self.step))
        if n < 0 or abs(self.lo[0] + n * self.step) > 1e-6 * max(1, n):
            stop("mirror: the box has to contain x = 0, and its lower x has to be a multiple of the step")
        half = self.f[n:]
        self.f = np.concatenate([half[:0:-1], half])
        self.lo[0] = -(len(half) - 1) * self.step
        self.n = np.array(self.f.shape)
        return self

    def finer(self, step):
        """the same body on a finer grid: block-out at 5 mm, then the small forms at 2 to 2.5 mm. Blurred a little afterwards, or the coarse grid shows as ribs"""
        q = Field(self.lo, self.lo + (self.n - 1) * self.step, step)
        g = [np.clip((np.arange(m)) * step / self.step, 0, c - 1) for m, c in zip(q.n, self.n)]
        f = self.f
        for a in range(3):
            i = np.minimum(g[a].astype(int), f.shape[a] - 2)
            t = (g[a] - i).astype(F32).reshape([-1 if b == a else 1 for b in range(3)])
            f = np.take(f, i, a) * (1 - t) + np.take(f, i + 1, a) * t
        q.f = ni.gaussian_filter(f, .5 * self.step / step)
        return q

    # -- result
    def mesh(self, keep=.02):
        """closed skin as (points, quads). Pieces smaller than `keep` of the largest are dropped, and SAID: a form that lost contact otherwise vanishes silently"""
        f = np.pad(self.f, 1, constant_values=FAR)
        v, q = surface_nets(f, self.lo - self.step, self.step)
        if not len(q):
            stop("the field has no surface: nothing was added, or everything was cut away")
        e = np.r_[q[:, [0, 1]], q[:, [1, 2]], q[:, [2, 3]]]
        lab = connected_components(coo_matrix((np.ones(len(e), bool), (e[:, 0], e[:, 1])), (len(v),) * 2), directed=False)[1]
        c = np.bincount(lab)
        gone = np.flatnonzero(c < keep * c.max())
        for i in gone[np.argsort(-c[gone])][:5]:
            print(f"  WARNING dropped a loose piece of {c[i]} points at {v[lab == i].mean(0).round(3).tolist()} (did a form lose contact?)")
        ok = ~np.isin(lab, gone)
        if len(c) - len(gone) > 1:
            print(f"  note: {len(c) - len(gone)} separate pieces")
        new = np.cumsum(ok) - 1
        return v[ok], new[q[ok[q[:, 0]]]]

    def part(self, name, material, colour=(.6, .6, .6), sharpen=0):
        """-> common.Part. material: a name, or a function (points, normals) -> array of names; colour: (r, g, b) or {name: (r, g, b)}, 0..1 as you see it.
        sharpen: rounds of carve(), 6 to 12 give the knife-cut look with planes and edges"""
        v, q = self.mesh()
        if sharpen:
            v = carve(v, q, rounds=sharpen)
        f = triangles(q)
        if callable(material):
            n = self.normal(v[f].mean(1))
            names = np.asarray(material(v[f].mean(1), n)).astype(str)
            table, mat = np.unique(names, return_inverse=True)
        else:
            table, mat = [material], np.zeros(len(f), int)
        return Part(name, v, f, None, mat.ravel(), [(str(m), colour[str(m)] if isinstance(colour, dict) else colour) for m in table])


def surface_nets(f, lo, step):
    """one point per cell that the surface crosses, one quad per grid edge that it crosses; closed as long as the border of f is positive"""
    s = f < 0
    c = np.zeros(tuple(np.array(f.shape) - 1), np.int8)
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1):
                c += s[i:s.shape[0] - 1 + i, j:s.shape[1] - 1 + j, k:s.shape[2] - 1 + k]
    cell = np.argwhere((c > 0) & (c < 8))
    del c
    number = np.full(tuple(np.array(f.shape) - 1), -1, np.int32)
    number[tuple(cell.T)] = np.arange(len(cell))
    p, w = np.zeros((len(cell), 3)), np.zeros(len(cell))
    corner = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    for a in corner:
        for axis in range(3):
            if a[axis]:
                continue
            b = np.array(a)
            b[axis] = 1
            fa, fb = f[tuple((cell + a).T)].astype(float), f[tuple((cell + b).T)].astype(float)
            x = (fa < 0) != (fb < 0)
            t = np.where(x, fa / np.where(x, fa - fb, 1), 0)
            p[x] += (np.array(a) + np.eye(3)[axis] * t[:, None])[x]
            w[x] += 1
    v = (cell + p / w[:, None]) * step + lo
    quads = []
    for axis in range(3):
        o = [q for q in range(3) if q != axis]
        a = [slice(None)] * 3
        b = [slice(None)] * 3
        a[axis], b[axis] = slice(0, -1), slice(1, None)
        x = s[tuple(a)] != s[tuple(b)]
        e = np.argwhere(x)
        e = e[(e[:, o[0]] > 0) & (e[:, o[1]] > 0) & (e[:, o[0]] < f.shape[o[0]] - 1) & (e[:, o[1]] < f.shape[o[1]] - 1)]
        q = np.empty((len(e), 4), np.int64)
        for i, (g, h) in enumerate(((1, 1), (0, 1), (0, 0), (1, 0))):
            m = e.copy()
            m[:, o[0]] -= g
            m[:, o[1]] -= h
            q[:, i] = number[tuple(m.T)]
        turn = s[tuple(e.T)] == (axis == 1)
        q[turn] = q[turn][:, ::-1]
        quads.append(q)
    return v, np.concatenate(quads)


def carve(v, quads, rounds=8, sigma=.35, move=12):
    """turns soft waves into planes with edges: the normals of the faces are averaged only with neighbours that look nearly the same way, then the points follow.
    Good for carved, stylised or armoured looks; leave it out for smooth skin"""
    v = np.array(v, float)
    f = triangles(quads)
    e = np.sort(np.r_[f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]], 1)
    face = np.tile(np.arange(len(f)), 3)
    o = np.lexsort((e[:, 1], e[:, 0]))
    e, face = e[o], face[o]
    m = (e[1:] == e[:-1]).all(1)
    a, b = np.r_[face[1:][m], face[:-1][m]], np.r_[face[:-1][m], face[1:][m]]

    def normals():
        g = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
        s = np.linalg.norm(g, axis=1)
        return g / np.maximum(s, 1e-15)[:, None], s

    n, s = normals()
    for _ in range(rounds):
        w = np.exp(-((n[a] - n[b]) ** 2).sum(1) / (2 * sigma ** 2)) * s[b]
        n = norm(n * s[:, None] + np.stack([np.bincount(a, w * n[b, i], len(f)) for i in range(3)], 1))
    c = np.bincount(f.ravel(), minlength=len(v))
    for _ in range(move):
        d = v[f].mean(1)
        off = np.stack([((d - v[f[:, i]]) * n).sum(1) for i in range(3)], 1)
        v += np.stack([np.bincount(f.ravel(), (off[:, :, None] * n[:, None, :]).reshape(-1, 3)[:, i], len(v)) for i in range(3)], 1) / np.maximum(c, 1)[:, None] * .9
    return v


__all__ = ["Field", "carve", "curve", "soft_min", "surface_nets", "quads_to_triangles_index"]
