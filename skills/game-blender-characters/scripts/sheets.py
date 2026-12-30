"""sheets.py: cloth, leather and hair as exact surfaces. A library for your sculpt script, no Blender.

One function P(u, v) gives the dense sculpt AND the game mesh, so the edge of every hem lies on a real edge and nothing ever pokes through.

    from sheets import sheet, closed_sheet, drape, strand, along
    cape = drape(top, hem, folds=9, depth=.02)                    # top and hem: lines of points (n,3), both from the same side to the other
    high, low = sheet("cape", cape, thickness=.012, outer="wool", inner="lining", outside_from=(0, 0, .8), size=(60, 90), game=(14, 9))
    high, low = closed_sheet("skirt", skirt, .010, outer="cloth", inner="lining", game=(30, 7))      # recipe "keep"
    high, low = strand("hair", path, width=[.02, .03, .001], thickness=.012, up=(0, -.2, 1), material="hair")

sheet()     thick cloth with both sides and a closed rim, UVs of the game mesh laid out flat in metres
closed_sheet()  the same without a slit, for what goes all the way round: skirt, sleeve, tunic. Folds that run round a body have to be PERIODIC: cos(2 pi n u + ...), n whole.
            With free ends the cloth has a kink where u = 0 meets u = 1; in the sculpt a hair line, in the game mesh the two sides change places there, a hand wide
drape()     cloth between a line of grip and a hem, with folds that open towards the hem
strand()    one lock of hair, feather, blade of grass: flat below, one broad facet above, pointed
along()     where a point of the sheet lies: use the same function to put rivets, trims and buttons ON it, then they never float
A function of your own should not clip u or v inside: where it stands still there is no normal. At a border that is mended, in the middle it is an error.
Needs numpy, scipy."""
import sys

import numpy as np

sys.dont_write_bytecode = True
from cage import Cage
from common import Part, norm, solid, stop, triangles, upright
from sdf import curve


def _positions(n):
    return np.linspace(0, 1, int(n)) if np.isscalar(n) else np.asarray(n, float)


def _outward(p, n, outside_from):
    """does the normal look away from the inside (a point, or a line given as two points)? Judged over the whole sheet: a single place can sit in a fold and turn
    the cloth inside out"""
    c = np.asarray(outside_from, float)
    if c.ndim == 2:
        e = c[1] - c[0]
        t = ((p - c[0]) @ e / (e @ e))[..., None]
        c = c[0] + e * t
    return ((p - c) * n).sum() >= 0


def _faces(m, n):
    i = np.arange((m - 1) * (n - 1))
    a, b = i // (n - 1), i % (n - 1)
    return np.stack([a * n + b, (a + 1) * n + b, (a + 1) * n + b + 1, a * n + b + 1], 1), a, b


def _sides(fn, u, v, thickness, outside_from, relief=None):
    """outer and inner points of the sheet at the grid u x v; -> outer, inner, turned"""
    uu, vv = np.meshgrid(u, v, indexing="ij")
    p, e = fn(uu, vv), 1e-3
    slope = lambda a, b: np.cross(fn(np.clip(a + e, 0, 1), b) - fn(np.clip(a - e, 0, 1), b), fn(a, np.clip(b + e, 0, 1)) - fn(a, np.clip(b - e, 0, 1)))
    n = slope(uu, vv)
    dead = np.linalg.norm(n, axis=-1) < 1e-12
    if dead.any():                                                                  # a pole, a pointed corner, or a function that clips u or v: take the normal a little further in
        n[dead] = slope(np.clip(uu, .03, .97), np.clip(vv, .03, .97))[dead]
        dead = np.linalg.norm(n, axis=-1) < 1e-12
    if dead.any():
        k = np.argwhere(dead)[0]
        stop(f"sheets: the surface stands still at u = {uu[tuple(k)]:.3f}, v = {vv[tuple(k)]:.3f} ({dead.mean() * 100:.0f} % of it), so it has no normal there. Does your function clip u or v?")
    n = norm(n)
    turned = not _outward(p, n, outside_from)
    n = -n if turned else n
    t = (thickness(uu, vv) if callable(thickness) else np.full(uu.shape, float(thickness)))[..., None] / 2
    h = relief(uu, vv, p)[..., None] if relief is not None else 0.
    return p + n * (t + h), p - n * t, turned


def _closed(outer, inner, turned):
    """both sides and the rim as quads that look outwards; -> points, quads, side of every quad (0 outer, 1 inner, 2 rim), rim points in order"""
    m, n = outer.shape[:2]
    f, a, b = _faces(m, n)
    k = m * n
    rim = np.r_[np.arange(n), np.arange(2, m + 1) * n - 1, np.arange(n - 2, -1, -1) + (m - 1) * n, np.arange(m - 2, 0, -1) * n]
    nxt = np.roll(rim, -1)
    top, bottom = (f[:, ::-1], f + k) if turned else (f, f[:, ::-1] + k)
    edge = np.stack([rim, nxt, nxt + k, rim + k], 1)
    edge = edge[:, ::-1] if turned else edge
    return np.r_[outer.reshape(-1, 3), inner.reshape(-1, 3)], [top, bottom, edge], rim


def _flat(p):
    """a grid of points laid out flat in metres: every row as long as it is, centred; good for cloth that is not crumpled"""
    du = np.linalg.norm(np.diff(p, axis=0), axis=-1)
    dv = np.linalg.norm(np.diff(p, axis=1), axis=-1)
    x = np.concatenate([np.zeros((1, p.shape[1])), np.cumsum(du, 0)])
    y = np.concatenate([np.zeros((p.shape[0], 1)), np.cumsum(dv, 1)], 1)
    x = x - x[-1:] / 2
    y = np.repeat(y.mean(0)[None], p.shape[0], 0)
    return np.stack([x, -y], -1)


def sheet(name, fn, thickness, outer, inner=None, outside_from=(0, 0, 0), size=(80, 80), game=(12, 8), relief=None, colours=None):
    """-> (sculpt, game mesh) as common.Part.
    fn(u, v) -> points (..., 3) for arrays u, v in 0..1; u runs round the body, v from the grip to the hem
    thickness  metres, or a function of (u, v). Under 1 cm on a figure of human size the two sides of the game mesh show white slits and cut each other in motion
    outer, inner  names of the materials; a lining of its own colour is what makes a cape readable from above
    outside_from  a point inside the body, or two points of an axis inside it
    size, game    rows of the sculpt and of the game mesh, numbers or lists of positions 0..1 (put more of them where folds are)
    relief(u, v, p) -> metres on top of the outer side, sculpt only"""
    inner = inner or outer
    out = []
    for level, (nu, nv) in enumerate((size, game)):
        u, v = _positions(nu), _positions(nv)
        o, i, turned = _sides(fn, u, v, thickness, outside_from, relief if level == 0 else None)
        p, quads, rim = _closed(o, i, turned)
        names = [outer] + ([inner] if inner != outer else [])
        table = [(m, (colours or {}).get(m, (.6, .6, .6))) for m in names]
        side = [np.zeros(len(quads[0]), int), np.full(len(quads[1]), len(names) - 1), np.zeros(len(quads[2]), int)]
        if level == 0:
            f = np.concatenate(quads)
            q = np.repeat(np.concatenate(side), 2)
            t = np.empty((len(f) * 2, 3), np.int64)
            t[0::2], t[1::2] = f[:, [0, 1, 2]], f[:, [0, 2, 3]]
            out.append(Part(name, p, t, None, q, table))
            continue
        # game mesh: every side has its own points, so that it is an island of its own on the texture
        k = o.shape[0] * o.shape[1]
        a, b = _flat(o), _flat(i)
        gap = .02
        a = a - a.reshape(-1, 2).min(0)
        b = b - b.reshape(-1, 2).min(0) + [a[..., 0].max() + gap, 0]
        q = p[rim]
        s = np.r_[0, np.cumsum(np.linalg.norm(np.roll(q, -1, 0) - q, axis=1))]
        w = float(np.linalg.norm(p[rim] - p[rim + k], axis=1).mean())
        m = len(rim)
        rv = np.r_[p[rim], p[rim[:1]], p[rim + k], p[rim[:1] + k]]
        fold = max(a[..., 0].max() + b[..., 0].max(), 1e-3)                        # the rim as rows of strips under the two sides
        row = np.floor(s / fold)
        y0 = min(a[..., 1].min(), b[..., 1].min()) - gap
        ruv, rf, base, rp = [], [], 0, []
        for r in np.unique(row):
            c = np.flatnonzero(row == r)
            c = np.r_[c, c[-1] + 1] if c[-1] < m else c
            if len(c) < 2:
                continue
            x = s[c] - s[c[0]]
            y = y0 - r * (w + gap)
            rp += [rv[c], rv[c + m + 1]]
            ruv += [np.c_[x, np.full(len(c), y)], np.c_[x, np.full(len(c), y - w)]]
            j = np.arange(len(c) - 1)
            g = np.stack([j, j + 1, j + 1 + len(c), j + len(c)], 1) + base
            rf.append(g[:, ::-1] if turned else g)
            base += 2 * len(c)
        v3 = np.concatenate([p] + rp)
        uv = np.concatenate([a.reshape(-1, 2), b.reshape(-1, 2)] + ruv)
        f = np.concatenate([quads[0], quads[1]] + [g + 2 * k for g in rf])
        mat = np.r_[side[0], side[1], np.zeros(sum(len(g) for g in rf), int)]
        out.append(Part(name, v3, triangles(f), upright(uv, triangles(f)), np.repeat(mat, 2), table))
    return tuple(out)


def closed_sheet(name, fn, thickness, outer, inner=None, outside_from=((0, 0, 0), (0, 0, 2)), size=(360, 90), game=(28, 7), lining_from=0., colours=None):
    """like sheet(), but closed round the body -> (sculpt, game mesh); the game mesh has no UVs yet, lowmesh.py makes them with "keep".
    fn(u, v): u is the share of the way round and has to work outside 0..1 too, so build it from cos(2 pi u) and sin(2 pi u).
    game: corners round, rows down (or a list of positions). lining_from: the inside begins at this v; above it nobody can look, and it would only cost triangles"""
    inner = inner or outer
    v, e = np.linspace(0, 1, 9), 1e-3
    o = np.zeros(9)
    a, b = fn(o, v), fn(o + 1, v)
    if np.abs(a - b).max() > 1e-5:
        stop(f"closed_sheet {name}: u = 0 and u = 1 are {np.abs(a - b).max() * 1000:.1f} mm apart, the cloth does not close")
    bend = np.degrees(np.arccos(np.clip((norm(fn(o + e, v) - a) * norm(b - fn(o + 1 - e, v))).sum(1), -1, 1))).max()
    if bend > 4:
        print(f"WARNING closed_sheet {name}: a kink of {bend:.0f} degrees where u = 0 meets u = 1. Folds round a body have to be periodic, or the game mesh turns inside out there")
    out, colours = [], colours or {}
    for level, (nu, nv) in enumerate((size, game)):
        v = _positions(nv)
        uu, vv = np.meshgrid(np.arange(int(nu)) / int(nu), v, indexing="ij")
        p = fn(uu, vv)
        n = norm(np.cross(fn(uu + e, vv) - fn(uu - e, vv), fn(uu, np.clip(vv + e, 0, 1)) - fn(uu, np.clip(vv - e, 0, 1))))
        n = n if _outward(p, n, outside_from) else -n
        c = Cage()
        a, b = p + n * thickness / 2, p - n * thickness / 2
        rings = [c.points(a[:, k]) for k in range(len(v))]
        c.loft(rings, outer)
        back = [c.points(b[:, k]) for k in range(len(v)) if v[k] >= lining_from][::-1]
        c.bridge(rings[-1], back[0], outer)
        c.loft(back, inner)
        if lining_from <= 0:
            c.bridge(back[-1], rings[0], outer)                                    # closed above too; otherwise the upper edge is open and has to be covered (belt)
        out.append(c.part(name, colours))
    return tuple(out)


def drape(top, hem, folds=8, depth=.02, bulge=0., uneven=.35, seed=1, start=.15):
    """-> fn(u, v) for sheet(): cloth that hangs from the line `top` and ends in the line `hem`.
    folds: number of waves at the hem; depth: how far they stand out there; they close towards the top, as real cloth does where it is held.
    bulge: how far the cloth leaves the straight line in the middle. A layer has to leave the body towards its hem by 5 to 10 cm (figure of 1.8 m), or the figure is a sack"""
    top, hem = curve(top, 200), curve(hem, 200)
    r = np.random.default_rng(seed)
    x = np.cumsum(1 + uneven * r.uniform(-1, 1, folds * 2 + 1))
    x = (x - x[0]) / (x[-1] - x[0])                                               # turning points of the waves, unevenly spaced
    size = 1 + uneven * r.uniform(-1, 1, folds * 2 + 1)
    s = np.linspace(0, 1, 200)
    mid = (top + hem) / 2
    centre = mid.mean(0)

    def fn(u, v):
        u, v = np.asarray(u, float), np.asarray(v, float)
        a, b = [np.stack([np.interp(u, s, q[:, i]) for i in range(3)], -1) for q in (top, hem)]
        p = a * (1 - v[..., None]) + b * v[..., None]
        out = p - centre
        out[..., 2] = 0
        out = norm(out)
        wave = np.cos(np.interp(u, x, np.arange(len(x))) * np.pi) * np.interp(u, x, size)
        grow = np.clip((v - start) / (1 - start), 0, 1) ** .8
        return p + out * (depth * wave * grow + bulge * np.sin(np.pi * v))[..., None]
    return fn


def along(fn, u, v, off=0., outside_from=(0, 0, 0)):
    """points on the sheet and its outward normals there: for trims, rivets, buttons"""
    u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
    e = 1e-3
    p = fn(u, v)
    n = norm(np.cross(fn(np.clip(u + e, 0, 1), v) - fn(np.clip(u - e, 0, 1), v), fn(u, np.clip(v + e, 0, 1)) - fn(u, np.clip(v - e, 0, 1))))
    n = n if _outward(p, n, outside_from) else -n
    return p + n * off, n


def strand(name, path, width, thickness, up, material="hair", crest=.72, grooves=2, size=(60, 24), game=(8, 5), colour=(.3, .2, .15)):
    """-> (sculpt, game mesh) of one lock: big locks first, one per wave of the painting, tips of different length and free.
    path: points from root to tip, 4 to 8, as an S; width: half width at each of them, last one nearly 0; up: outward direction, one vector or one per point
    crest: where across the lock the highest line runs (.5 = middle; off the middle looks combed, not machined). grooves: fine lines, sculpt only
    The UV of the game mesh is (along, across) in metres, so strokes painted in rows follow the hair. One sign for the normal of the whole lock: judged row by row
    a lock that bends away turns inside out half way"""
    path = np.asarray(path, float)
    w = np.broadcast_to(np.asarray(width, float), len(path))
    n0 = np.broadcast_to(np.asarray(up, float), path.shape)
    if len(path) < 3:
        stop("strand: at least 3 points from root to tip")
    out = []
    for level, (rows, cross) in enumerate((size, game)):
        q = curve(np.c_[path, w], rows)
        c, hw = q[:, :3], np.maximum(q[:, 3], 4e-4)
        t = norm(np.gradient(c, axis=0))
        s = np.linspace(0, 1, rows)
        n = np.stack([np.interp(s, np.linspace(0, 1, len(path)), n0[:, i]) for i in range(3)], 1)
        n = norm(n - t * (n * t).sum(1)[:, None])
        b = np.cross(t, n)
        th = thickness * np.minimum(1, hw / max(w.max(), 1e-6) * 1.4) * np.minimum(1, s * 6 + .35)
        x = np.linspace(-1, 1, cross)
        k = 2 * crest - 1
        h = np.where(x < k, (x + 1) / (k + 1), (1 - x) / (1 - k)) ** .8
        if level == 0:
            h = h - .10 * grooves / 2 * np.abs(np.sin((x + 1) * np.pi * (grooves + .5) / 1.)) ** 4 * (np.abs(x) < .92)
        top = c[:, None] + b[:, None] * (hw[:, None] * x)[..., None] + n[:, None] * (th[:, None] * h)[..., None]
        low = c[:, None] + b[:, None] * (hw[:, None] * x)[..., None] - n[:, None] * (th[:, None] * .12 * (1 - x ** 2))[..., None]
        f, _, _ = _faces(rows, cross)
        m = rows * cross
        v = np.r_[top.reshape(-1, 3), low.reshape(-1, 3)]
        root = np.stack([np.arange(cross - 1), np.arange(1, cross), np.arange(1, cross) + m, np.arange(cross - 1) + m], 1)
        tip = root[:, ::-1] + (rows - 1) * cross
        g = np.concatenate([f, f[:, ::-1] + m, root, tip])                          # the long sides need no wall: top and bottom meet there
        a, bb, cc = v[f[0, 0]], v[f[0, 1]], v[f[0, 2]]
        turned = np.cross(bb - a, cc - a) @ n[0] < 0
        if level == 0:
            out.append(Part(name, v, solid(v, g[:, ::-1] if turned else g), None, None, [(material, colour)]))
            continue
        length = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
        uv = np.stack([np.repeat(length[:, None], cross, 1), hw[:, None] * x], -1).reshape(-1, 2)
        gap = 2.2 * w.max()
        uv, caps, quads = [uv, uv + [0, -gap]], [], [f, f[:, ::-1] + m]
        for e, row in enumerate((0, rows - 1)):                                    # the two small ends get points and a place of their own
            i = row * cross + np.arange(cross)
            caps += [v[i], v[i + m]]
            at = [e * 2.2 * hw[row] + hw[row], -2 * gap]
            uv += [np.c_[hw[row] * x, th[row] * h] + at, np.c_[hw[row] * x, -th[row] * .12 * (1 - x ** 2)] + at]
            o = 2 * m + 2 * cross * e
            q = np.stack([np.arange(cross - 1), np.arange(1, cross), np.arange(1, cross) + cross, np.arange(cross - 1) + cross], 1) + o
            quads.append(q[:, ::-1] if e else q)
        q = np.concatenate(quads)
        v = np.concatenate([v] + caps)
        q = solid(v, q[:, ::-1] if turned else q)
        out.append(Part(name, v, q, upright(np.concatenate(uv), q), None, [(material, colour)]))
    return tuple(out)
