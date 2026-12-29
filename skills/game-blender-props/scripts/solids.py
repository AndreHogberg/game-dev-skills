"""solids.py: the hard parts a prop is built from. Each call returns one closed Part: a small game mesh with real
chamfers, its own flat texture charts (in metres, so texel density is known) and normals that keep big faces flat.

    from solids import box, round_box, plate, tube, pillow, lathe, drum, ball, sheet, rivet, Prop
    p = Prop("bench")
    p.add(box((1.6, .30, .05), chamfer=.006, wobble=1.5, seed=3).at((0, 0, .45)), "oak", name="seat")

Units are metres, z is up, the front looks towards -Y. All calls in one table: references/parts.md. Needs numpy and scipy."""
import heapq

import numpy as np
from scipy.spatial import HalfspaceIntersection

UP = np.array([0., 0., 1.])


def unit(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def turn(x=0., y=0., z=0.):
    """rotation matrix from degrees; x first, then y, then z"""
    a, b, c = np.radians((x, y, z))
    X = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
    Y = np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]])
    Z = np.array([[np.cos(c), -np.sin(c), 0], [np.sin(c), np.cos(c), 0], [0, 0, 1]])
    return Z @ Y @ X


# ---------------------------------------------------------------- charts and normals
def unfold(pos, tri, limit=62.):
    """cuts any faceted mesh into flat charts by laying neighbouring triangles down round their common edge. Nothing is stretched. limit = how far (degrees) a chart may turn away from its first face; a chamfer of 45 degrees stays with its face"""
    n = np.cross(pos[tri[:, 1]] - pos[tri[:, 0]], pos[tri[:, 2]] - pos[tri[:, 0]])
    area = np.linalg.norm(n, axis=1)
    n = n / np.maximum(area, 1e-15)[:, None]
    side = {}
    for i, t in enumerate(tri):
        for a in range(3): side[int(t[a]), int(t[(a + 1) % 3])] = i
    uv = np.zeros((len(tri), 3, 2))
    chart = np.full(len(tri), -1)
    c = 0
    cos = np.cos(np.radians(limit))

    def clash(new, others):
        """do two flat triangles share area? (separating line test on slightly smaller triangles)"""
        s = new + (new.mean(0) - new) * .02
        for o in others:
            for a, b in ((s, o), (o, s)):
                for k in range(3):
                    e = a[(k + 1) % 3] - a[k]
                    m = np.array([-e[1], e[0]])
                    if (b @ m).max() <= (a @ m).min() + 1e-12 or (b @ m).min() >= (a @ m).max() - 1e-12: break
                else: continue
                break
            else: return True
        return False

    for first in np.argsort(-area):
        if chart[first] >= 0: continue
        t = tri[first]
        x = unit(pos[t[1]] - pos[t[0]])
        y = np.cross(n[first], x)
        uv[first] = [[(pos[k] - pos[t[0]]) @ x, (pos[k] - pos[t[0]]) @ y] for k in t]
        chart[first] = c
        done = [first]
        todo = []

        def offer(i):
            """puts the edges of a laid triangle into the queue, the longest first: a long chamfer is then laid along its board and
            not round the corner, where it would stick out at an angle"""
            for a in range(3):
                p, q = int(tri[i, a]), int(tri[i, (a + 1) % 3])
                j = side.get((q, p))
                if j is not None and chart[j] < 0 and n[j] @ n[first] >= cos:
                    heapq.heappush(todo, (-np.linalg.norm(pos[q] - pos[p]), len(done), a, i, j))

        offer(first)
        while todo:
            L, _, a, i, j = heapq.heappop(todo)
            L = -L
            if chart[j] >= 0 or L < 1e-9: continue
            p, q = int(tri[i, a]), int(tri[i, (a + 1) % 3])
            k = next(m for m in range(3) if int(tri[j, m]) not in (p, q))
            r = pos[tri[j, k]]
            P, Q = uv[i, a], uv[i, (a + 1) % 3]
            e = pos[q] - pos[p]
            s = (r - pos[p]) @ e / L
            h = np.linalg.norm((r - pos[p]) - e / L * s)
            d = (Q - P) / L
            put = P + d * s - np.array([-d[1], d[0]]) * h
            new = np.array([put if m == k else P if int(tri[j, m]) == p else Q for m in range(3)])
            if clash(new, uv[done]): continue
            uv[j] = new
            chart[j] = c
            done.append(j)
            offer(j)
        c += 1
    return uv, chart


def corner_normals(pos, tri, crease=50.):
    """normals per corner, weighted by area: large faces stay flat and the chamfer takes all of the bend"""
    f = np.cross(pos[tri[:, 1]] - pos[tri[:, 0]], pos[tri[:, 2]] - pos[tri[:, 0]])
    u = unit(f)
    key = np.unique(np.round(pos, 6), axis=0, return_inverse=True)[1].reshape(-1)
    at = [[] for _ in range(key.max() + 1)]
    out = np.zeros((len(tri), 3, 3))
    cos = np.cos(np.radians(crease))
    for i, t in enumerate(tri):
        for v in t: at[key[v]].append(i)
    for i, t in enumerate(tri):
        for a, v in enumerate(t):
            k = np.array(at[key[v]])
            k = k[u[k] @ u[i] > cos]
            out[i, a] = f[k].sum(0) if len(k) else u[i]
    return unit(out)


# ---------------------------------------------------------------- the part
class Part:
    def __init__(s, pos, tri, uv=None, chart=None, rest=None, crease=50., limit=62., bevel=None):
        s.pos = np.asarray(pos, float)
        s.tri = np.asarray(tri, int)
        a = np.linalg.norm(np.cross(s.pos[s.tri[:, 1]] - s.pos[s.tri[:, 0]], s.pos[s.tri[:, 2]] - s.pos[s.tri[:, 0]]), axis=1)
        ok = a > 1e-10
        s.tri = s.tri[ok]
        if uv is None: s.uv, s.chart = unfold(s.pos, s.tri, limit)
        else:
            s.uv = np.asarray(uv, float)[ok]
            s.chart = np.asarray(chart, int)[ok]
        # rest = place before turning and bending: noise and wood grain live here and move with the part
        s.crease = crease
        s.rest = s.pos.copy() if rest is None else np.asarray(rest, float)
        s.bevel = np.zeros(len(s.tri), bool) if bevel is None else np.asarray(bevel)[ok]
        s.nrm = corner_normals(s.pos, s.tri, crease)
        s.solid = s.pos.copy(), s.tri.copy()
        s.flipped = False

    def _copy(s):
        import copy
        return copy.deepcopy(s)

    def at(s, where=(0, 0, 0), rot=(0, 0, 0), scale=1.):
        """a copy, turned (degrees round x, then y, then z), scaled and moved"""
        o = s._copy()
        R = turn(*rot)
        k = np.broadcast_to(np.asarray(scale, float), 3)
        f = lambda v: (v * k) @ R.T + np.asarray(where, float)
        o.pos = f(s.pos)
        o.nrm = unit((s.nrm / k) @ R.T)
        o.solid = f(s.solid[0]), s.solid[1]
        if np.prod(k) < 0: o.flip()
        return o

    def mirror(s, axis="x"):
        k = np.ones(3)
        k["xyz".index(axis)] = -1
        return s.at(scale=k)

    def flip(s):
        for n in ("tri", "uv", "nrm"): setattr(s, n, getattr(s, n)[:, ::-1])
        s.uv = s.uv * (-1, 1)
        s.solid = s.solid[0], s.solid[1][:, ::-1]
        s.flipped = not s.flipped
        return s

    def warp(s, fn, again=False):
        """bends the part: fn takes (n, 3) points and gives (n, 3) points. Needs enough edges where it bends. The texture coordinates stay those of the
        straight part, which is right for a bend and wrong for a swelling: a part that gets longer or wider is stretched there. again=True unfolds
        the bent part anew instead (good for faceted parts, many small charts on round ones)"""
        o = s._copy()
        o.pos = np.asarray(fn(s.pos), float)
        o.solid = np.asarray(fn(s.solid[0]), float), s.solid[1]
        o.nrm = corner_normals(o.pos, o.tri, s.crease)
        if again: o.uv, o.chart = unfold(o.pos, o.tri)
        return o

    def without(s, *sides):
        """leaves out faces that look towards '-z', '+y' ... (a bottom on the ground, a back in a wall)"""
        o = s._copy()
        n = unit(np.cross(o.pos[o.tri[:, 1]] - o.pos[o.tri[:, 0]], o.pos[o.tri[:, 2]] - o.pos[o.tri[:, 0]]))
        keep = np.ones(len(n), bool)
        for d in sides: keep &= n[:, "xyz".index(d[1])] * (1 if d[0] == "+" else -1) < .95
        return o.keep(keep)

    def keep(s, m):
        for n in ("tri", "uv", "nrm", "chart", "bevel"): setattr(s, n, getattr(s, n)[m])
        return s


# ---------------------------------------------------------------- shapes
def polytope(normals, dists, crease=50., limit=62., small=None):
    """convex body out of planes n.p <= d (the origin must lie inside): the cheapest way to a crisp stone or plank"""
    N = unit(np.asarray(normals, float))
    D = np.asarray(dists, float)
    if (D <= 0).any(): raise ValueError("polytope: the origin has to lie inside all planes")
    V = HalfspaceIntersection(np.c_[N, -D], np.zeros(3)).intersections
    V = V[np.isfinite(V).all(1)]
    span = np.ptp(V, axis=0).max()
    V = V[np.unique(np.round(V / span, 6), axis=0, return_index=True)[1]]
    T, B = [], []
    for i, (n, d) in enumerate(zip(N, D)):
        k = np.flatnonzero(np.abs(V @ n - d) < span * 2e-6)
        if len(k) < 3: continue
        x = unit(np.cross(n, UP if abs(n[2]) < .9 else np.array([1., 0, 0])))
        y = np.cross(n, x)
        q = V[k] - V[k].mean(0)
        k = k[np.argsort(np.arctan2(q @ y, q @ x))]
        T += [(k[0], k[j], k[j + 1]) for j in range(1, len(k) - 1)]
        B += [bool(small is not None and small[i])] * (len(k) - 2)
    return Part(V, T, crease=crease, limit=limit, bevel=B)


def box(size, chamfer=.005, wobble=0., cuts=0, cut=.02, seed=0):
    """plank, panel, block, cut stone. wobble = degrees by which the faces are out of true, cuts = flat pieces knocked off edges and corners (cut = how deep, metres). 44 triangles without cuts"""
    g = np.random.default_rng(seed)
    h = np.asarray(size, float) / 2
    c = min(chamfer, h.min() * .9)
    N, D, S = [], [], []
    F = [(a, s) for a in range(3) for s in (-1, 1)]
    nf = []
    for a, s in F:
        n = np.zeros(3)
        n[a] = s
        n = unit(n + np.where(np.arange(3) == a, 0, np.tan(np.radians(g.normal(0, wobble, 3) if wobble else np.zeros(3)))))
        nf.append(n)
        N.append(n)
        D.append(h[a])
        S.append(False)
    if c > 0:
        for i in range(6):
            for j in range(i + 1, 6):
                (a, s), (b, t) = F[i], F[j]
                if a == b: continue
                w = c * (g.uniform(.7, 1.35) if wobble else 1.)
                n = nf[i] + nf[j]
                m = np.linalg.norm(n)
                N.append(n / m)
                D.append((h[a] + h[b] - w) / m)
                S.append(True)
        for s in np.array(np.meshgrid((-1, 1), (-1, 1), (-1, 1))).T.reshape(-1, 3):
            n = sum(nf[2 * a + (s[a] > 0)] for a in range(3))
            m = np.linalg.norm(n)
            N.append(n / m)
            D.append((h.sum() - 2 * c) / m)
            S.append(True)
    for _ in range(cuts):
        s = np.where(g.random(3) < .5, -1, 1)
        w = g.uniform(.3, 1, 3)
        w[g.integers(3)] *= g.uniform(0, .5)
        n = unit(s * w)
        N.append(n)
        D.append(max(np.abs(n) @ h - cut * g.uniform(.7, 2.), h.min() * .3))
        S.append(True)
    return polytope(N, D, small=S)


def round_box(size, edge=.02, steps=2):
    """box with soft edges and corners, for toys, cushions, soap, phones: 108 triangles with steps=1, 300 with 2, 588 with 3. One chart per side"""
    h = np.asarray(size, float) / 2
    e = min(edge, h.min() * .999)
    t = np.radians(np.linspace(0, 45, steps + 1))
    k = 2 * steps + 2
    side, lean = np.r_[-np.ones(steps + 1), np.ones(steps + 1)], np.r_[-t[::-1], t]
    g = np.arange(k * k).reshape(k, k)
    q = np.stack([g[:-1, :-1], g[1:, :-1], g[1:, 1:], g[:-1, 1:]], -1).reshape(-1, 4)
    P, T, U, C = [], [], [], []
    for n, (a, s) in enumerate((a, s) for a in range(3) for s in (-1, 1)):
        x, y = ((a + 1) % 3, (a + 2) % 3) if s > 0 else ((a + 2) % 3, (a + 1) % 3)
        A, B = np.meshgrid(np.arange(k), np.arange(k), indexing="ij")
        A, B = A.ravel(), B.ravel()
        d = np.zeros((k * k, 3))
        d[:, a], d[:, x], d[:, y] = s, np.tan(lean[A]), np.tan(lean[B])
        m = np.zeros((k * k, 3))
        m[:, a], m[:, x], m[:, y] = s * (h[a] - e), side[A] * (h[x] - e), side[B] * (h[y] - e)
        w = np.c_[side[A] * (h[x] - e) + lean[A] * e, side[B] * (h[y] - e) + lean[B] * e]
        f = np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]]
        P.append(m + unit(d) * e)
        T.append(f + n * k * k)
        U.append(w[f])
        C.append(np.full(len(f), n))
    p, j = np.unique(np.round(np.concatenate(P), 7), axis=0, return_inverse=True)
    return Part(p, j.reshape(-1)[np.concatenate(T)], np.concatenate(U), np.concatenate(C), crease=60)


def rounded(w, h, r, steps=4, x=0., z=0.):
    """outline of a rounded rectangle round (x, z), for plate, its holes, and as section of tube or pillow"""
    out = []
    for cx, cz, a in ((w / 2 - r, h / 2 - r, 0), (r - w / 2, h / 2 - r, 90), (r - w / 2, r - h / 2, 180), (w / 2 - r, r - h / 2, 270)):
        out += [(x + cx + r * np.cos(t), z + cz + r * np.sin(t)) for t in np.radians(np.linspace(a, a + 90, steps + 1))]
    return out


def letters(file, height, middle=(0., 0.)):
    """what letters.py has drawn -> [(name, outline, holes)] for plate. height = that of a capital in metres, middle = (x, z) of the whole word"""
    import json
    with open(file, encoding="utf-8") as f: d = json.load(f)
    L = []
    for q in d["loops"]:
        L.append(np.asarray(q, float) * height)
    P = np.concatenate(L)
    L = [q - ((P[:, 0].min() + P[:, 0].max()) / 2, height / 2) + middle for q in L]

    def within(p, q):
        a, b = q, np.roll(q, -1, 0)
        m = (a[:, 1] > p[1]) != (b[:, 1] > p[1])
        return (p[0] < a[m, 0] + (p[1] - a[m, 1]) / (b[m, 1] - a[m, 1]) * (b[m, 0] - a[m, 0])).sum() % 2 == 1
    # a loop inside another one is its hole
    home = [next((j for j, o in enumerate(L) if j != i and abs(_area(o)) > abs(_area(q)) and within(q[0], o)), None) for i, q in enumerate(L)]
    return [(f"letter{n}", L[i], [q for q, h in zip(L, home) if h == i]) for n, i in enumerate(i for i, h in enumerate(home) if h is None)]


def _inset(p, c):
    """moves an outline (counter-clockwise) inwards by c"""
    a, b = unit(p - np.roll(p, 1, 0)), unit(np.roll(p, -1, 0) - p)
    na, nb = np.c_[-a[:, 1], a[:, 0]], np.c_[-b[:, 1], b[:, 0]]
    m = unit(na + nb)
    k = np.clip((m * na).sum(1), .35, 1)
    return p + m * (c / k)[:, None]


def _area(p): return .5 * float((p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]).sum())


def triangulate(outer, holes=()):
    """ear clipping with holes -> triangles as numbers into the points of outer followed by those of the holes"""
    P = [tuple(map(float, q)) for q in outer]
    loop = list(range(len(P)))
    H = []
    for h in holes:
        o = len(P)
        P += [tuple(map(float, q)) for q in h]
        H.append(list(range(o, len(P))))
    P = np.array(P)
    cr = lambda a, b, c: (P[b, 0] - P[a, 0]) * (P[c, 1] - P[a, 1]) - (P[b, 1] - P[a, 1]) * (P[c, 0] - P[a, 0])

    def crosses(a, b, c, d):
        return a not in (c, d) and b not in (c, d) and cr(a, b, c) * cr(a, b, d) < -1e-18 and cr(c, d, a) * cr(c, d, b) < -1e-18
    for h in sorted(H, key=lambda h: -P[h][:, 0].max()):
        i = max(h, key=lambda k: P[k, 0])
        rest = [q for q in H if q is not h]
        for j in sorted(range(len(loop)), key=lambda j: np.hypot(*(P[loop[j]] - P[i]))):
            if not any(crosses(i, loop[j], q[k], q[(k + 1) % len(q)]) for q in [loop, h, *rest] for k in range(len(q))):
                break
        k = h.index(i)
        loop = loop[:j + 1] + h[k:] + h[:k + 1] + loop[j:]
    T = []
    while len(loop) > 3:
        best = None
        for j in range(len(loop)):
            a, b, c = loop[j - 1], loop[j], loop[(j + 1) % len(loop)]
            if cr(a, b, c) <= 1e-15: continue
            o = np.array([q for q in set(loop) if q not in (a, b, c)], int)
            X = P[o]
            inside = np.ones(len(o), bool)
            for u, v in ((a, b), (b, c), (c, a)):
                inside &= (P[v, 0] - P[u, 0]) * (X[:, 1] - P[u, 1]) - (P[v, 1] - P[u, 1]) * (X[:, 0] - P[u, 0]) > -1e-12
            if inside.any(): continue
            # the fattest ear first: fewer slivers
            e = [np.hypot(*(P[u] - P[v])) for u, v in ((a, b), (b, c), (c, a))]
            q = cr(a, b, c) / (max(e) ** 2 + 1e-18)
            if best is None or q > best[0]: best = (q, j)
        if best is None: raise ValueError("triangulate: the outline crosses itself or a hole touches it")
        j = best[1]
        T.append((loop[j - 1], loop[j], loop[(j + 1) % len(loop)]))
        loop.pop(j)
    return np.array(T + [tuple(loop)])


def plate(outline, thickness, chamfer=.002, holes=(), back=True):
    """sheet metal, sign, panel, cut-out letter: outline in the x-z plane (metres), front at y = 0 looking to -Y, the body goes back to y = thickness. Holes get walls as well"""
    outline = np.asarray(outline, float)
    outline = outline if _area(outline) > 0 else outline[::-1]
    loops = [outline] + [np.asarray(h, float) if _area(np.asarray(h, float)) < 0 else np.asarray(h, float)[::-1] for h in holes]
    P, T, U, C, B = [], [], [], [], []
    n = 0
    c = 0

    def add(p, t, uv, chart, bevel=False):
        nonlocal n
        P.append(p)
        T.append(np.asarray(t) + n)
        U.append(uv)
        C.append(np.full(len(t), chart))
        B.append(np.full(len(t), bevel))
        n += len(p)
    inner = [_inset(l, chamfer) for l in loops] if chamfer else loops
    flat = np.concatenate(inner)
    t = triangulate(inner[0], inner[1:])
    y = lambda q, d: np.c_[q[:, 0], np.full(len(q), d), q[:, 1]]
    add(y(flat, 0.), t, flat[t], 0)  # front: x right, z up, seen from -Y this is counter-clockwise
    if chamfer:
        for l, i in zip(loops, inner):
            m = len(l)
            k = np.arange(m)
            j = (k + 1) % m
            f = np.r_[np.c_[k, k + m, j + m], np.c_[k, j + m, j]][:, [0, 1, 2]]
            q = np.concatenate([i, l])
            f = f if _area(outline) > 0 else f
            add(np.r_[y(i, 0.), y(l, chamfer)], f, q[f], 0, True)
    c = 1
    if back:
        t2 = triangulate(outline, loops[1:])[:, ::-1]
        flat2 = np.concatenate(loops)
        add(y(flat2, thickness), t2, (flat2 * (-1, 1))[t2], c)
        c += 1
    for l in loops:
        m = len(l)
        e = np.linalg.norm(np.roll(l, -1, 0) - l, axis=1)
        d = unit(np.roll(l, -1, 0) - l)
        longest = max(8 * thickness, .25 * e.sum())
        s = 0.
        c += 1
        for k in range(m):
            j = (k + 1) % m
            if k and (d[k] @ d[k - 1] < .8 or s + e[k] > longest):
                c += 1
                s = 0.
            a, b = l[k], l[j]
            q = np.array([(a[0], chamfer, a[1]), (b[0], chamfer, b[1]), (b[0], thickness, b[1]), (a[0], thickness, a[1])])
            w = np.array([(s, 0), (s + e[k], 0), (s + e[k], thickness - chamfer), (s, thickness - chamfer)])
            f = np.array([(0, 2, 1), (0, 3, 2)])
            add(q, f, (w * (1, -1))[f], c)
            s += e[k]
    p = np.concatenate(P)
    t = np.concatenate(T)
    u = np.concatenate(U)
    q, k = np.unique(np.round(p, 7), axis=0, return_inverse=True)
    return Part(q, k.reshape(-1)[t], u, np.concatenate(C), bevel=np.concatenate(B))


def tube(path, radius, sides=8, caps=True, bevel=0., up=None, section=None, closed=False):
    """bar, pipe, shaft, rope, handle, moulding along a path. radius = number or one per point; section = own cross-section [(x, y)] of size 1 instead of a circle (counter-clockwise). up = where the first side looks"""
    K = np.asarray(path, float)
    n = len(K)
    r = np.broadcast_to(np.asarray(radius, float), n).copy()
    T = np.gradient(K, axis=0) if not closed else np.roll(K, -1, 0) - np.roll(K, 1, 0)
    T = unit(T)
    u = np.asarray(up if up is not None else (UP if abs(T[0][2]) < .9 else (0, -1, 0)), float)
    U = []
    for i in range(n):
        u = unit(u - T[i] * (u @ T[i]))
        U.append(u)
    U = np.array(U)
    W = np.cross(T, U)
    S = np.asarray(section, float) if section is not None else np.stack([np.cos(np.arange(sides) * 2 * np.pi / sides),
            np.sin(np.arange(sides) * 2 * np.pi / sides)], 1)
    m = len(S)
    if bevel and caps and not closed:
        K = np.r_[[K[0] + T[0] * 0], [K[0] + T[0] * bevel], K[1:-1], [K[-1] - T[-1] * bevel], [K[-1]]]
        r = np.r_[r[0] - bevel, r[0], r[1:-1], r[-1], r[-1] - bevel]
        U, W, T = (np.r_[q[:1], q[:1], q[1:-1], q[-1:], q[-1:]] for q in (U, W, T))
        n = len(K)
    P = (K[:, None] + (U[:, None] * S[None, :, :1] + W[:, None] * S[None, :, 1:]) * r[:, None, None]).reshape(-1, 3)
    arc = np.r_[0, np.cumsum(np.linalg.norm(np.roll(S, -1, 0) - S, axis=1))]
    along = np.r_[0, np.cumsum(np.linalg.norm(np.diff(K, axis=0), axis=1))]
    f, uv, ch, bv = [], [], [], []
    rings = n if closed else n - 1
    total = along[-1] + (np.linalg.norm(K[0] - K[-1]) if closed else 0)
    long = max(total / max(1, round(total / (arc[-1] * r.mean() * 6))), 1e-9)
    piece = [int((along[i] + (along[i + 1] if i + 1 < n else total)) / 2 / long) for i in range(rings)]
    round_ = (arc / arc[-1] - .5) * 2 * np.pi
    for c in sorted(set(piece)):
        own = [i for i in range(rings) if piece[i] == c]
        rows = [*own, (own[-1] + 1) % n]
        way = [np.hypot(np.linalg.norm(K[y] - K[x]), (r[y] - r[x]) * np.linalg.norm(S, axis=1).mean()) for x, y in zip(rows, rows[1:])]
        far, turned, mean = _fan(r[rows] * arc[-1] / (2 * np.pi), np.maximum(way, 1e-9))

        def lay(side, row):
            t = round_[side]
            if not turned: return t * mean, far[row]
            return far[row] * np.sin(t * abs(turned)), far[row] * np.cos(t * abs(turned)) * np.sign(turned)
        for e, i in enumerate(own):
            j = (i + 1) % n
            for k in range(m):
                # the seam lies opposite of nothing: turn it out of sight with up
                l = (k + 1) % m
                q = [i * m + k, i * m + l, j * m + l, j * m + k]
                w = np.array([lay(k, e), lay(k + 1, e), lay(k + 1, e + 1), lay(k, e + 1)])
                for t in ((0, 1, 2), (0, 2, 3)):
                    f.append([q[x] for x in t])
                    uv.append(w[list(t)])
                    ch.append(c)
                    bv.append(bool(bevel) and i in (0, n - 2))
    if caps and not closed:
        base = max(ch) + 1
        t = triangulate(S) if section is not None else np.array([(0, k, k + 1) for k in range(1, m - 1)])
        for e, (o, rr) in enumerate(((0, r[0]), ((n - 1) * m, r[-1]))):
            for q in t:
                q = q if e else q[::-1]
                f.append([o + x for x in q])
                uv.append(S[q] * rr * ((1, 1) if e else (-1, 1)))
                ch.append(base + e)
                bv.append(False)
    rest = np.stack([np.repeat(along, m), np.tile(S[:, 0], n) * np.repeat(r, m), np.tile(S[:, 1], n) * np.repeat(r, m)], 1)
    return Part(P, f, uv, ch, rest=rest, bevel=bv)


def pillow(section, path, edge=.03, steps=3, up=(0, 0, 1)):
    """block with a cross-section of its own [(up, side)] in metres, led along a path, both ends rounded: barrier, bumper, sofa arm, loaf, beam"""
    S = np.asarray(section, float)
    S = S if _area(S) > 0 else S[::-1]
    K = np.asarray(path, float)
    small = np.ptp(S, axis=0).min() / 2
    e = _quarter(min(edge, small * .95), steps)
    a, b = unit(K[1] - K[0]), unit(K[-1] - K[-2])
    k = [1 - q / small for q, _ in e]
    return tube([K[0] + a * h for _, h in e] + list(K[1:-1]) + [K[-1] - b * h for _, h in e[::-1]], k + [1.] * (len(K) - 2) + k[::-1], section=S, up=up)


def _fan(r, l):
    """how a turned strip lies flattest: as a piece of a ring, like the paper round a cone. r = radius of every row, l = way between the rows.
    -> distance of every row from the centre of that ring, how much of the angle is left (0 = straight strip, 1 = flat disc, minus = narrow end on top)"""
    way = np.r_[0, np.cumsum(l)]
    m = np.r_[l, 0] + np.r_[0, l]
    mean, half = np.average(r, weights=m), np.average(way, weights=m)
    lean = np.average((r - mean) * (way - half), weights=m) / max(np.average((way - half) ** 2, weights=m), 1e-18)
    best = None
    for k in np.clip(lean, -1, 1) * np.linspace(1, 0, 11):
        if abs(k) < .02: k = 0.
        far = way if not k else np.maximum((mean / k + way - half) * np.sign(k), 0)
        wide = np.full(len(r), mean) if not k else far * abs(k)
        bad = np.average(np.abs(np.log(np.maximum(wide, mean * .02) / np.maximum(r, mean * .02))), weights=m * (r + mean * .05))
        if best is None or bad < best[0] - 1e-6: best = (bad, far, k, mean)
    return best[1:]


def lathe(profile, sides=16, crease=35., turn_by=0.):
    """turned body round z: profile = [(radius, z)] from bottom to top along the outside. Wheel hub, bottle, knob, column, bowl (go down again inside)"""
    R = np.asarray(profile, float)
    n = len(R)
    a = np.radians(turn_by) + np.arange(sides + 1) * 2 * np.pi / sides
    P = np.stack([np.outer(R[:, 0], np.cos(a[:-1])), np.outer(R[:, 0], np.sin(a[:-1])), np.repeat(R[:, 1:], sides, 1)], -1).reshape(-1, 3)
    d = np.diff(R, axis=0)
    L = np.linalg.norm(d, axis=1)
    rows = [i for i in range(n - 1) if L[i] > 1e-9]
    bend = lambda i, j: d[i] @ d[j] / (L[i] * L[j]) < np.cos(np.radians(45))
    flat = {i: abs(d[i, 1]) < .45 * abs(d[i, 0]) for i in rows}

    def runs(same):
        out = []
        for i in rows:
            if out and same(out[-1][-1], i) and not bend(out[-1][-1], i): out[-1].append(i)
            else: out.append([i])
        return out
    # a disc is laid down flat; a narrow rim is no disc: it is rolled off as a strip, together with the wall beside it
    for q in runs(lambda i, j: flat[i] == flat[j]):
        k = [q[0], *(i + 1 for i in q)]
        if flat[q[0]] and R[k, 0].min() > .55 * R[k, 0].max():
            for i in q: flat[i] = False
    f, uv, ch = [], [], []
    c = 0
    for q in runs(lambda i, j: flat[i] == flat[j]):
        k = [q[0], *(i + 1 for i in q)]
        far, turned, mean = _fan(R[k, 0], L[q])
        # long strips are cut, so that they pack: at most about twice as long as wide, four pieces at most
        cuts = 1 if flat[q[0]] else int(np.clip(round(2 * np.pi * mean / (1.7 * L[q].sum())), 1, min(4, sides)))
        for part in np.array_split(np.arange(sides), cuts):
            half = (a[part[0]] + a[part[-1] + 1]) / 2
            for j, i in enumerate(q):
                def lay(side, row):
                    t = a[side] - half
                    if not turned: return t * mean, far[row]
                    return far[row] * np.sin(t * abs(turned)), far[row] * np.cos(t * abs(turned)) * np.sign(turned)
                for e in part:
                    l = (e + 1) % sides
                    p = [i * sides + e, i * sides + l, (i + 1) * sides + l, (i + 1) * sides + e]
                    w = np.array([lay(e, j), lay(e + 1, j), lay(e + 1, j + 1), lay(e, j + 1)])
                    for t in ((0, 1, 2), (0, 2, 3)):
                        f.append([p[x] for x in t])
                        uv.append(w[list(t)])
                        ch.append(c)
            c += 1
    return Part(P, f, uv, ch, crease=crease)


def _quarter(edge, steps):
    """a rounded edge: [(what it takes off the radius, way from the end)] from the end inwards"""
    t = np.linspace(0, np.pi / 2, steps + 1)
    return [(edge * (1 - np.sin(x)), edge * (1 - np.cos(x))) for x in t]


def drum(radius, height, edge=.02, sides=24, steps=3):
    """round block with soft edges, standing on z = 0: button, pill, cushion, wheel, column piece"""
    e = _quarter(edge, steps)
    return lathe([(0, 0)] + [(radius - q, h) for q, h in e] + [(radius - q, height - h) for q, h in e[::-1]] + [(0, height)], sides, crease=50)


def ball(radius, sides=20, rows=10, cut=-1.):
    """ball round the origin. cut = where it is sliced off below, -1 (whole) .. 0 (half); the slice is open: let it sink into something"""
    t = np.linspace(np.arcsin(cut), np.pi / 2, rows + 1)
    return lathe([(np.cos(x) * radius, np.sin(x) * radius) for x in t], sides, crease=60)


def rivet(radius, height, sides=8):
    return lathe([(radius, 0), (radius * .92, height * .45), (radius * .55, height * .9), (0, height)], sides, crease=75).without("-z")


def sheet(fn, nu, nv, thickness, crease=70.):
    """cloth, awning, bent plate: fn(u, v) with u, v = arrays 0..1 -> points, as np.c_[x, y, z] or as (x, y, z). Gets a back and a rim, so it needs no two-sided material and no transparency"""
    u, v = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), indexing="ij")
    A = fn(u.ravel(), v.ravel())
    if isinstance(A, (tuple, list)) and len(A) == 3: A = np.stack(np.broadcast_arrays(*A, u.ravel())[:3], -1)
    A = np.asarray(A, float)
    if A.shape != (u.size, 3): raise ValueError(f"sheet: fn has to give {u.size} points as np.c_[x, y, z], it gave the shape {A.shape}")
    A = A.reshape(nu + 1, nv + 1, 3)
    du, dv = np.gradient(A, axis=0), np.gradient(A, axis=1)
    N = unit(np.cross(du, dv))
    Lu = np.linalg.norm(np.diff(A, axis=0), axis=2).sum(0).mean()
    Lv = np.linalg.norm(np.diff(A, axis=1), axis=2).sum(1).mean()
    m = (nu + 1) * (nv + 1)
    P = np.r_[A.reshape(-1, 3), (A - N * thickness).reshape(-1, 3)]
    W = np.stack([u * Lu, v * Lv], -1).reshape(-1, 2)
    f, uv, ch = [], [], []
    at = lambda i, j: i * (nv + 1) + j
    for i in range(nu):
        for j in range(nv):
            q = [at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)]
            for t in ((0, 1, 2), (0, 2, 3)):
                k = [q[x] for x in t]
                f.append(k)
                uv.append(W[k])
                ch.append(0)
                k = [q[x] + m for x in t[::-1]]
                f.append(k)
                uv.append(W[np.array(k) - m] * (-1, 1))
                ch.append(1)
    edge = [at(i, 0) for i in range(nu)] + [at(nu, j) for j in range(nv)] + [at(i, nv) for i in range(nu, 0, -1)] + [at(0, j) for j in range(nv, 0,
            -1)]
    s = 0.
    corner = {0, nu, nu + nv, 2 * nu + nv}
    c = 1
    for k, a in enumerate(edge):
        b = edge[(k + 1) % len(edge)]
        e = np.linalg.norm(P[b] - P[a])
        if k in corner:
            c += 1
            s = 0.
        w = np.array([(s, 0), (s + e, 0), (s + e, thickness), (s, thickness)]) * (1, -1)
        q = [a, b, b + m, a + m]
        for t in ((0, 2, 1), (0, 3, 2)):
            f.append([q[x] for x in t])
            uv.append(w[list(t)])
            ch.append(c)
        s += e
    return Part(P, f, uv, ch, crease=crease, rest=np.c_[np.tile(W, (2, 1)), np.r_[np.zeros(m), np.full(m, -thickness)]])


# ---------------------------------------------------------------- putting it together
def inside(points, solid):
    """which points lie inside a closed mesh (winding number, holds for hollow and bent bodies too)"""
    V, T = solid
    lo, hi = V.min(0), V.max(0)
    out = np.zeros(len(points), bool)
    k = np.flatnonzero(((points > lo) & (points < hi)).all(1))
    A = V[T]
    for i in range(0, len(k), 4000):
        p = points[k[i:i + 4000]][:, None]
        a, b, c = A[None, :, 0] - p, A[None, :, 1] - p, A[None, :, 2] - p
        la, lb, lc = (np.linalg.norm(q, axis=2) for q in (a, b, c))
        num = (a * np.cross(b, c)).sum(2)
        den = la * lb * lc + (a * b).sum(2) * lc + (b * c).sum(2) * la + (c * a).sum(2) * lb
        out[k[i:i + 4000]] = np.abs(np.arctan2(num, den).sum(1)) > np.pi
    return out


class Prop:
    """a list of parts with materials. After build() the scripts atlas, bake, recipes and glbio do the rest"""
    def __init__(s, name): s.name, s.parts, s.sockets = name, [], {}

    def add(s, part, material, name=None, tone=0., weight=1., share=None, seed=None, **extra):
        """tone = lighter or darker than its neighbours (-1..1, small numbers), weight = share of texel density (1 = full, .5 = half; the back, the underside), share = a word: parts with the same word are copies and use the same place in the texture. extra goes to the material recipe (for example picture=...)"""
        part = part._copy()
        part.material, part.name, part.tone, part.weight, part.share, part.extra = material, name or f"{material}{len(s.parts)}", tone, weight, share, extra
        part.seed = len(s.parts) if seed is None else seed
        s.parts.append(part)
        return part

    def socket(s, name, where): s.sockets[name] = [round(float(x), 4) for x in where]

    def cull(s, below=None, margin=.0015):
        """drops triangles that lie completely inside another part, or below the ground. Copies of one share have to stay alike: they keep what is hidden inside
        others, and lose their underside only if it lies below the ground in all of them. -> number of dropped triangles"""
        gone = 0
        under = lambda p: (p.pos[p.tri][:, :, 2] < below).all(1) if below is not None else np.zeros(len(p.tri), bool)
        low = {}
        for p in s.parts:
            if p.share is None: continue
            u, v = under(p), low.get(p.share)
            low[p.share] = u if v is None else v & u if len(v) == len(u) else np.zeros(len(v), bool)
        box_ = [(p.solid[0].min(0), p.solid[0].max(0)) for p in s.parts]
        for i, p in enumerate(s.parts):
            c = p.pos[p.tri]
            m = c.mean(1, keepdims=True)
            q = (c + (m - c) * .02)
            n = unit(np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]))[:, None]
            q = np.concatenate([q, m], 1) + n * margin
            hid = under(p) if p.share is None else low[p.share].copy() if len(low[p.share]) == len(c) else np.zeros(len(c), bool)
            if p.share is None:
                for j, o in enumerate(s.parts):
                    if i == j or (box_[i][0] > box_[j][1]).any() or (box_[i][1] < box_[j][0]).any(): continue
                    k = np.flatnonzero(~hid)
                    if len(k): hid[k] |= inside(q[k].reshape(-1, 3), o.solid).reshape(-1, 4).all(1)
            gone += int(hid.sum())
            p.keep(~hid)
        s.parts = [p for p in s.parts if len(p.tri)]
        return gone

    def move(s, by):
        """shifts everything, for example to put the pivot where it belongs"""
        by = np.asarray(by, float)
        for p in s.parts:
            p.pos = p.pos + by
            p.solid = p.solid[0] + by, p.solid[1]
        s.sockets = {k: [round(float(a + b), 4) for a, b in zip(v, by)] for k, v in s.sockets.items()}

    def bounds(s):
        P = np.concatenate([p.pos[p.tri].reshape(-1, 3) for p in s.parts])
        return P.min(0), P.max(0)
