"""cage.py: game meshes laid by hand, ring by ring, and then pulled on to the sculpt. A library, no Blender.
For what no automatic remesh gets right: rows of points exactly at the joints of thin things (fingers, tails, tentacles, sleeves), a hole for a limb, a border that must fit another part.

    from cage import Cage, ring
    c = Cage()
    rows = [c.points(ring(p, side, up, r, r, 8)) for p, side, up, r in stations]     # one closed ring of 8 points per station
    c.loft(rows, "skin")                                                             # faces between them
    c.cap(rows[0], "skin"); c.dome(rows[-1], tip, "skin")
    along = c.planes(rows, directions)                                               # rings may shrink and slide, but stay in their planes
    c.relax(F, along=along)                                                          # F = the sdf.Field of the sculpt
    print(c.inward(F))                                                               # faces that look into the body: 0 is the aim, let a loop search for it
    low = c.part("tail", {"skin": (.8, .6, .5)})                                     # -> common.Part, all faces outwards

Why the planes: without them every ring creeps to where the skin is smallest, the rows leave the joints and fold there.
Give the result to lowmesh.py as `keep` (it gets UVs, its points are not touched). Needs numpy, scipy."""
import sys

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

sys.dont_write_bytecode = True
from common import Part, norm, triangles


def ring(middle, side, up, a, b, n, start=None):
    """n points round `middle`, a wide along `side`, b high along `up`; n may be a list of angles in degrees (0 = side, 90 = up)"""
    w = np.radians(np.asarray(n, float) if np.ndim(n) else np.arange(n) * 360. / n + (180. / n if start is None else start))[:, None]
    return np.asarray(middle, float) + np.asarray(side) * a * np.cos(w) + np.asarray(up) * b * np.sin(w)


class Cage:
    def __init__(self):
        self.v, self.q, self.m, self.names, self.hold = [], [], [], [], set()      # hold: numbers of points that never move

    def mat(self, name):
        if name not in self.names:
            self.names.append(name)
        return self.names.index(name)

    def points(self, p):
        """adds points -> their numbers"""
        n = len(self.v)
        self.v += list(np.asarray(p, float).reshape(-1, 3))
        return np.arange(n, len(self.v))

    def face(self, a, b, c, d, mat):
        self.q.append([a, b, c, d]); self.m.append(self.mat(mat))

    def bridge(self, a, b, mat, closed=True, skip=()):
        """quads between two rows of the same length; skip = columns left open, the hole for a limb"""
        for i in range(len(a) if closed else len(a) - 1):
            if i not in skip:
                j = (i + 1) % len(a)
                self.face(a[i], a[j], b[j], b[i], mat)

    def loft(self, rings, mat):
        """mat = one name, or one per gap"""
        for i in range(len(rings) - 1):
            self.bridge(rings[i], rings[i + 1], mat if isinstance(mat, str) else mat[i])

    def cap(self, r, mat):
        """closes an even ring with rows of quads"""
        for i in range(len(r) // 2 - 1):
            self.face(r[i], r[i + 1], r[len(r) - 2 - i], r[len(r) - 1 - i], mat)

    def dome(self, r, tip, mat):
        """closes a ring with triangles to one point: a finger that ends in flat quads looks sawn off"""
        k = self.points(tip)[0]
        for i in range(len(r)):
            self.face(r[i], r[(i + 1) % len(r)], k, k, mat)
        return k

    def array(self):
        return np.array(self.v), np.array(self.q), np.array(self.m)

    def planes(self, rows, directions):
        """for relax(along=): every point of a row keeps its place along that row's direction"""
        a = np.full((len(self.v), 3), np.nan)
        for r, d in zip(rows, directions):
            a[np.asarray(r)] = d
        return a

    def relax(self, field, rounds=20, spread=.5, off=0., only=None, along=None):
        """the points spread evenly and sit down on the field (off metres above it). only = numbers of the points that may move.
        along: (n,3), the direction in which a point must not slide; nan = free"""
        v, q, _ = self.array()
        e = np.unique(np.sort(np.concatenate([q[:, [i, (i + 1) % 4]] for i in range(4)]), 1), axis=0)
        e = e[e[:, 0] != e[:, 1]]
        deg = np.maximum(np.bincount(e.ravel(), minlength=len(v)), 1)[:, None]
        free = np.zeros(len(v), bool)
        free[np.arange(len(v)) if only is None else np.asarray(sorted(only))] = True
        free[sorted(self.hold)] = False
        first, a = v.copy(), 0. if along is None else np.nan_to_num(along)
        t = None
        for k in range(rounds):
            if k in (rounds // 3, rounds * 2 // 3):                               # thin places (the web of a thumb): a point may have been drawn to the far side. Fetch it back along its own normal
                if t is None:
                    t = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
                    t = outwards(v, t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])])
                n = np.zeros_like(v)
                g = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
                for i in range(3):
                    np.add.at(n, t[:, i], g)
                n = norm(n)
                bad = np.flatnonzero(free & (np.linalg.norm(n, axis=1) > .5) & ((n * field.normal(v)).sum(1) < -.2))
                if len(bad):
                    far = 12 * field.step
                    hit = field.cast(v[bad] + n[bad] * far, -n[bad], far=1.8 * far)
                    ok = np.isfinite(hit).all(1)
                    v[bad[ok]] = hit[ok]
            s = np.zeros_like(v)
            np.add.at(s, e[:, 0], v[e[:, 1]]); np.add.at(s, e[:, 1], v[e[:, 0]])
            d = (s / deg - v) * spread
            w = v + d - a * (d * a).sum(1)[:, None] if along is not None else v + d
            w[free] = field.onto(w[free], off)
            if along is not None:                                                  # back into its own cross-section
                w = w - a * ((w - first) * a).sum(1)[:, None]
            v = np.where(free[:, None], w, v)
        self.v = list(v)
        return self

    def inward(self, field, least=0.):
        """number of triangles that look into the sculpt instead of out of it: a score for a search over the numbers of a cage"""
        p = self.part("x", None)
        x = p.v[p.f].astype(float)
        n = np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0])
        near = np.abs(field.at(x.mean(1))) < .012                                  # the inside of a cuff has no sculpt to compare with
        return int(((norm(n) * field.normal(x.mean(1))).sum(1) < least)[near].sum())

    def folds(self, least=0.):
        """number of edges where the skin turns back on itself (neighbouring faces that look away from each other). inward() is blind to a flap whose two sides both look outwards"""
        p = self.part("x", None)
        x = p.v[p.f].astype(float)
        n = norm(np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]))
        e = np.sort(np.concatenate([p.f[:, [0, 1]], p.f[:, [1, 2]], p.f[:, [2, 0]]]), 1)
        k = np.tile(np.arange(len(p.f)), 3)
        o = np.lexsort((e[:, 1], e[:, 0]))
        same = (e[o][1:] == e[o][:-1]).all(1)
        return int(((n[k[o][1:][same]] * n[k[o][:-1][same]]).sum(1) < least).sum())

    def rounded(self, rounds=2, field=None, name="part", colour=(.6, .6, .6)):
        """a dense, smooth twin (Catmull-Clark): the sculpt of something that was only laid by hand, or a finer mesh from the same rings"""
        v, q, m = self.array()
        v, q, src = smooth_surface(v, q, rounds)
        c = Cage()
        c.v, c.q, c.m, c.names = list(v if field is None else field.onto(v)), q, m[src], self.names
        return c.part(name, colour)

    def part(self, name, colour):
        """-> common.Part; colour: (r, g, b) or {material: (r, g, b)}"""
        v, q, m = self.array()
        x = v[q]                                                                  # every quad is cut along its shorter diagonal
        turn = np.linalg.norm(x[:, 0] - x[:, 2], axis=1) > np.linalg.norm(x[:, 1] - x[:, 3], axis=1) + 1e-9
        q = np.where(turn[:, None], q[:, [1, 2, 3, 0]], q)
        t = np.empty((len(q) * 2, 3), int)
        t[0::2], t[1::2] = q[:, [0, 1, 2]], q[:, [0, 2, 3]]
        m = np.repeat(m, 2)
        ok = (t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])
        t, m = t[ok], m[ok]
        used, t = np.unique(t, return_inverse=True)                               # points in the middle of a hole belong to nothing
        v, t = v[used], t.reshape(-1, 3)
        return Part(name, v, outwards(v, t), None, m, [(n, colour[n] if isinstance(colour, dict) else colour or (.6, .6, .6)) for n in self.names])


def pieces(t, n):
    """number of the connected piece of every triangle"""
    e = np.r_[t[:, [0, 1]], t[:, [1, 2]]]
    return np.unique(connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n)), directed=False)[1][t[:, 0]], return_inverse=True)[1].ravel()


def volume(v, t):
    """signed volume of every connected piece -> (volumes, piece of every triangle). Negative = the piece is inside out"""
    v, k = np.asarray(v, float), pieces(t, len(v))
    m = np.maximum(np.bincount(k), 1)
    x = v[t].mean(1)
    c = np.stack([np.bincount(k, x[:, i]) / m for i in range(3)], 1)[k]
    return np.bincount(k, (np.cross(v[t[:, 0]] - c, v[t[:, 1]] - c) * (v[t[:, 2]] - c)).sum(1) / 6), k


def outwards(v, t):
    """turns triangles until neighbours agree, then every connected piece outwards"""
    t = t.copy()
    d = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
    if len(np.unique(d, axis=0)) < len(d):                                         # one edge twice in the same direction: two neighbours disagree
        side = {}
        for i, f in enumerate(t.tolist()):
            for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])):
                side.setdefault((min(a, b), max(a, b)), []).append((i, a < b))
        nb = [[] for _ in t]
        for l in side.values():
            if len(l) == 2:
                (i, x), (j, y) = l
                nb[i].append((j, x == y)); nb[j].append((i, x == y))
        turn, seen = np.zeros(len(t), bool), np.zeros(len(t), bool)
        for s in range(len(t)):
            todo = [] if seen[s] else [s]
            seen[s] = True
            while todo:
                i = todo.pop()
                for j, odd in nb[i]:
                    if not seen[j]:
                        seen[j], turn[j] = True, turn[i] ^ odd
                        todo.append(j)
        t[turn] = t[turn][:, ::-1]
    vol, k = volume(v, t)
    t[vol[k] < 0] = t[vol[k] < 0][:, ::-1]
    return t


def smooth_surface(v, q, rounds=2):
    """Catmull-Clark on points and quads -> points, quads, and which old quad every new one came from"""
    src = np.arange(len(q))
    for _ in range(rounds):
        e = np.sort(np.concatenate([q[:, [i, (i + 1) % 4]] for i in range(4)]), 1)
        u, inv, cnt = np.unique(e, axis=0, return_inverse=True, return_counts=True)
        inv = inv.ravel().reshape(4, -1).T
        fp, ep = v[q].mean(1), v[u].mean(1)
        s = np.zeros_like(ep)
        for i in range(4):
            np.add.at(s, inv[:, i], fp)
        inner = cnt == 2
        n = np.maximum(np.bincount(q.ravel(), minlength=len(v)), 1)[:, None]
        F, R, b, k = np.zeros_like(v), np.zeros_like(v), np.zeros_like(v), np.zeros(len(v))
        for i in range(4):
            np.add.at(F, q[:, i], fp)
        for i in range(2):
            np.add.at(R, u[:, i], ep)
            np.add.at(b, u[~inner][:, i], ep[~inner]); np.add.at(k, u[~inner][:, i], 1)
        nv = (F / n + 2 * R / np.maximum(np.bincount(u.ravel(), minlength=len(v)), 1)[:, None] + (n - 3) * v) / n
        edge = k > 0                                                              # the rim of an open mesh follows only the rim
        nv[edge] = .5 * v[edge] + .5 * b[edge] / k[edge][:, None]
        a, c = len(v), len(v) + len(ep)
        v = np.concatenate([nv, np.where(inner[:, None], (v[u].sum(1) + s) / 4, ep), fp])
        f = np.arange(len(q)) + c
        q = np.concatenate([np.stack([q[:, i], inv[:, i] + a, f, inv[:, i - 1] + a], 1) for i in range(4)])
        src = np.tile(src, 4)
    return v, q, src


__all__ = ["Cage", "ring", "outwards", "volume", "pieces", "smooth_surface", "triangles"]
