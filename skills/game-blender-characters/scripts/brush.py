"""brush.py PAINT.npz brush.json [--sculpt sculpt.glb] [--out PAINT2.npz]     brush strokes and damage on coats, capes, leather and other large plain surfaces, between project.py and colour.py

    python brush.py work/paint/paint.npz brush.json --sculpt work/sculpt.glb --out work/paint/brushed.npz
    python colour.py work/paint/brushed.npz colours.json tex/newt                     with "tone": 1, "fine": 1, "strokes": 0, "hue": 40 for every brushed substance
    python brush.py low.glb brush.json --sculpt sculpt.glb --tall 1.7 --out brushed.npz      without any painting: starts from the plain colours of the materials
    python brush.py work/paint/brushed.npz --judge wool [--picture tex/newt_BC.png] [--ao bake/newt_AO.png]      does it fall like cloth, or is it spotted? In numbers

For surfaces no painting shows well (backs, the sides of a skirt, what lies under a cape). Light and dark come only from the folds of the model: how far a place stands out of
its surroundings, averaged down the fall of the cloth. On that lie long narrow strokes that follow the fall. Strong contrast is kept for damage at hems and trims.
The strokes lie on the surface in space, not on the texture sheet: no seams, no direction that changes from island to island.
brush.json    {"substances": {"wool": {"depth": .12, "damage": .06, "damage_colour": "8a7a5c", "near": ["brass"]}}}      lengths are shares of the figure's height
  colour    clean colour as hex; left out = median of what the paintings show       keep  .2   how much of the painting's own light, dark and pattern stays (patterned cloth: 1)
  depth     .14  contrast of the strokes between valley and ridge (log brightness). Over .2 neighbouring strokes become islands
  glaze     .17  a soft wide light along the big folds under the strokes: this is what is seen from far away. More form from the game camera: raise this, not depth
  fold      .03  radius of the folds that count, .03 = 5 cm on 1.8 m            long  .055   half length of the strokes       wide  .007   half width
  along     regular expression of parts whose strokes run along the part (sleeves, trouser legs, straps) instead of down the fall
  damage    0    share of the surface where the outer layer is worn off (.03 to .08), at the hem and beside the substances in "near"; damage_colour, damage_size .008
  line      .25  thin dark line beside the substances in "near"                 seed  1
Everything that is not named keeps its texels bit for bit. Without --sculpt the folds come from the game mesh alone, and those are few.
--judge looks at the open surface (away from other substances and from damage; with --ao also without what lies hidden) at the size the player sees (--height, pixels of the whole figure, 110):
        how much does the brightness change over 2 % of the height along the fall, and how much across it? Folds change it across, spots in every direction.
        ratio under .5 = falls, over .65 = spotted, 1 = camouflage. One long leather coat of ours: .47 when it was accepted, .75 and .78 in the two rounds before that
        (its skirts alone: .25, .44, .55). Patterned cloth reads as spotted (a checked cape: 1.00), judge it before the pattern. It does not know the light of the engine: look from the game camera all the same.
Needs numpy, scipy, numba, opencv-python. 3 million texels: about a minute, 2 GB."""
import argparse
import json
import re
import sys

import cv2
import numpy as np
from scipy.spatial import cKDTree

sys.dont_write_bytecode = True
from colour import noise
from common import corner_mix, islands, merge, nb, norm, raster, read_glb, smoothstep, stop, vertex_normals
from project import lab, rgb

if nb is None:
    stop("brush.py needs the Python package numba")
F = np.float32
START = dict(colour=None, keep=.2, depth=.14, glaze=.17, fold=.03, long=.055, wide=.007, along=None, damage=0., damage_colour="8a6a48", damage_size=.008, near=[], line=.25, seed=1)
FINE = .0025                                           # distance of the points on which folds are measured, share of the height (4.5 mm on 1.8 m)


# ------------------------------------------------------------------ the surface as points
def thin_out(P, N, cell, *values):
    """one point per cell; the two sides of thin cloth stay apart -> places, normals, means of the values"""
    k = np.floor((P - P.min(0)) / cell).astype(np.int64)
    axis = np.abs(N).argmax(1)
    side = axis * 2 + (np.take_along_axis(N, axis[:, None], 1)[:, 0] > 0)
    key = ((k[:, 0] << 42) + (k[:, 1] << 22) + k[:, 2]) * 8 + side
    _, inv, n = np.unique(key, return_inverse=True, return_counts=True)
    inv = inv.ravel()
    mean = lambda x: np.bincount(inv, x, len(n)) / n
    return np.stack([mean(P[:, i]) for i in range(3)], 1), norm(np.stack([mean(N[:, i]) for i in range(3)], 1)), [mean(v) for v in values]


def falls(P, N, part, sleeves):
    """direction of the brush: down along the surface; on parts in `sleeves` along the part; on flat tops (brims, shoulders seen from above) outwards from the middle"""
    down = np.array([0, 0, -1.]) + N * N[:, 2:]
    steep = np.linalg.norm(down, axis=1)
    out = np.zeros_like(P)
    for g in np.unique(part):
        m = part == g
        q = P[m] - np.median(P[m], 0)
        if g in sleeves:
            axis = np.linalg.svd(q[::max(1, len(q) // 3000)], full_matrices=False)[2][0]
            down[m] = axis * (1 if axis[2] < 0 else -1)
            steep[m] = 1
        q[:, 2] = 0
        out[m] = norm(q)
    t = smoothstep(steep, .08, .30)[:, None]
    d = down * t + out * (1 - t)
    return norm(d - N * (d * N).sum(1)[:, None])


def stands_out(Q, N, near, far, cell, seed=1):
    """metres by which a place stands out of the surface `near` round it, less the same against `far` round it (that takes the roundness of the body out)"""
    r, n = np.random.default_rng(seed), len(Q)

    def pick(radius):
        return r.permutation(n)[:max(int(n * 31 * (cell / radius) ** 2), min(n, 3000))]
    a, b = pick(near), pick(far)
    ta, tb = cKDTree(Q[a]), cKDTree(Q[b])
    h, broad = np.zeros(n), np.zeros(n)
    for i in range(0, n, 20000):
        s = slice(i, i + 20000)
        d, j = ta.query(Q[s], k=min(150, len(a)), workers=4)
        j = a[j]
        w = (np.einsum("ijk,ik->ij", N[j], N[s]) > .35) * np.exp(-(d / near) ** 2) + 1e-9
        h[s] = (((Q[s][:, None] - Q[j]) * N[s][:, None]).sum(2) * w).sum(1) / w.sum(1)
    for i in range(0, n, 20000):
        s = slice(i, i + 20000)
        d, j = tb.query(Q[s], k=min(150, len(b)), workers=4)
        j = b[j]
        w = (np.einsum("ijk,ik->ij", N[j], N[s]) > .2) * np.exp(-(d / far) ** 2) + 1e-9
        broad[s] = (h[j] * w).sum(1) / w.sum(1)
    return h - broad


class Fall:
    """averages a value along the fall, never across it"""

    def __init__(self, Q, N, D, cell):
        tree, self.step = cKDTree(Q), 2.4 * cell
        self.j, self.w = [], []
        for s in (1, -1):
            d, j = tree.query(Q + D * self.step * s, workers=4)
            self.j.append(j)
            self.w.append((d < 1.8 * cell) & ((N[j] * N).sum(1) > .3) & ((D[j] * D).sum(1) > .5))
        self.total = 1. + self.w[0] + self.w[1]

    def __call__(self, f, reach):
        """reach: metres (one sigma)"""
        for _ in range(int(np.ceil(1.5 * (reach / self.step) ** 2))):
            f = (f + f[self.j[0]] * self.w[0] + f[self.j[1]] * self.w[1]) / self.total
        return f


def ridges(Q, N, run, tall, scales, reach, cell):
    """-1.5 valley .. 1.5 ridge. Measured against the folds in the neighbourhood, so a gentle fold on the back counts as much as a deep one at the side"""
    r, n = np.random.default_rng(2), len(Q)
    p = r.permutation(n)[:max(n // 60, min(n, 3000))]
    tree, out = cKDTree(Q[p]), np.zeros(n)
    for near, far, weight in scales:
        f = stands_out(Q, N, near, far, cell)
        f = run(np.clip(f, *np.percentile(f, (2, 98))), reach)
        usual = np.zeros(n)
        for i in range(0, n, 20000):
            s = slice(i, i + 20000)
            d, j = tree.query(Q[s], k=min(60, len(p)), workers=4)
            w = np.exp(-(d / (.07 * tall)) ** 2) * (np.einsum("ijk,ik->ij", N[p[j]], N[s]) > 0) + 1e-9
            usual[s] = np.sqrt((f[p[j]] ** 2 * w).sum(1) / w.sum(1))
        out += weight * f / np.maximum(usual, .007 * near)              # under .7 % of its own size a fold is none: flat cloth stays flat
    return 1.5 * np.tanh(out / max(np.sqrt((out ** 2).mean()), .3) / 1.5)


# ------------------------------------------------------------------ the brush
@nb.njit(cache=True)
def _lay(P, N, rough, lo, dim, order, start, size, C, Nc, D, B, par, least, tone):
    """strokes one after the other over the texels. par: half length, half width, tone, cover, soft side (0 = crisp), taper of both ends, slant of the tip"""
    a0, a1 = np.empty(3, np.int64), np.empty(3, np.int64)
    for s in range(len(C)):
        L, W, tn, cover, soft, k1, k2, slant = par[s]
        for i in range(3):
            r = L * abs(D[s, i]) + 1.3 * W * abs(B[s, i]) + .3 * L * abs(Nc[s, i]) + .5 * size
            a0[i] = max(0, int((C[s, i] - r - lo[i]) / size))
            a1[i] = min(dim[i] - 1, int((C[s, i] + r - lo[i]) / size))
        for x in range(a0[0], a1[0] + 1):
            for y in range(a0[1], a1[1] + 1):
                for z in range(a0[2], a1[2] + 1):
                    c = (x * dim[1] + y) * dim[2] + z
                    for j in range(start[c], start[c + 1]):
                        i = order[j]
                        qx, qy, qz = P[i, 0] - C[s, 0], P[i, 1] - C[s, 1], P[i, 2] - C[s, 2]
                        b = qx * B[s, 0] + qy * B[s, 1] + qz * B[s, 2]
                        if abs(b) > 1.4 * W:
                            continue
                        if abs(qx * Nc[s, 0] + qy * Nc[s, 1] + qz * Nc[s, 2]) > .5 * L or N[i, 0] * Nc[s, 0] + N[i, 1] * Nc[s, 1] + N[i, 2] * Nc[s, 2] < .3:
                            continue                                    # another layer of cloth, or round the corner
                        a = (qx * D[s, 0] + qy * D[s, 1] + qz * D[s, 2] + slant * b) / L
                        if a <= -1 or a >= 1:
                            continue
                        w = W * min(1., (1 - a) * k1, (1 + a) * k2) * (1 + .12 * rough[i, 0]) + min(.22 * W, .6 * least) * rough[i, 1]
                        t = min(1., (w - abs(b)) / min(least, .5 * W))
                        if t <= 0:
                            continue
                        t = t * t * (3 - 2 * t) * cover
                        if soft > 0:
                            u = min(1., max(0., (b / W * soft + 1) / 1.3))
                            t *= u * u * (3 - 2 * u)
                        tone[i] += (tn - tone[i]) * t


def strokes(P, N, Q, Nq, D, light, tall, rule, cell):
    """-> tone of every texel. Large strokes first, smaller ones on them, thin lights on the ridges and thin darks in the valleys last"""
    r = np.random.default_rng(rule["seed"])
    side = np.cross(Nq, D)
    area, long, wide = cell ** 2 * len(Q) * .8, rule["long"] * tall, rule["wide"] * tall
    todo = []

    def add(i, L, W, tone, cover, soft, lean, taper):
        n = len(i)
        a = np.radians(np.clip(r.normal(size=n), -2, 2) * lean)          # a few degrees beside the fall, never more
        d = (D[i] * np.cos(a)[:, None] + side[i] * np.sin(a)[:, None]) * r.choice([-1, 1], n)[:, None]
        d = norm(d - Nq[i] * (d * Nq[i]).sum(1)[:, None])
        b = np.cross(Nq[i], d) * r.choice([-1, 1], n)[:, None]
        par = np.stack([L, W, tone, np.full(n, cover), np.where(r.random(n) < soft, r.uniform(.6, 1.2, n), 0.), r.uniform(*taper, n), r.uniform(*taper, n), r.uniform(-.4, .4, n)], 1)
        todo.append((Q[i], Nq[i], d, b, par))

    for layers, size, step, jitter, cover, soft in ((4.2, 1., .07, .012, .95, .6), (1.2, .6, .06, .014, .85, .5)):
        n = int(layers * area / (4 * long * wide * size ** 2 * .62)) + 1
        i = r.integers(0, len(Q), n)
        tone = np.round(light[i] / step) * step + jitter * r.normal(size=n)          # small steps: strokes of one plane melt together, here and there an edge stays
        add(i, long * size * r.uniform(.65, 1.35, n), wide * size * r.uniform(.65, 1.35, n), tone, cover, soft, 4., (1.05, 1.7))
    i = r.integers(0, len(Q), int(area / (long * wide) * .22) + 1)
    i = i[np.abs(light[i]) > .75 * np.abs(light).std()]
    n = len(i)
    if n:
        add(i, long * r.uniform(.3, .8, n), wide * r.uniform(.1, .22, n), light[i] + np.sign(light[i]) * r.uniform(.04, .09, n), .8, 0., 3., (1.02, 1.4))
    size = 6e-3 * tall
    lo = P.min(0) - 1e-4
    k = np.floor((P - lo) / size).astype(np.int64)
    dim = k.max(0) + 1
    key = (k[:, 0] * dim[1] + k[:, 1]) * dim[2] + k[:, 2]
    order = np.argsort(key, kind="stable")
    start = np.searchsorted(key[order], np.arange(dim.prod() + 1))
    rough = np.stack([noise(P / (.0024 * tall)), noise(P / (.0008 * tall) + 5)], 1).clip(-1.5, 1.5)
    tone = np.zeros(len(P))
    _lay(P.astype(float), N.astype(float), rough.astype(float), lo.astype(float), dim, order, start, size, *(np.concatenate(v) for v in zip(*todo)), 6e-4 * tall, tone)
    return tone, sum(len(t[0]) for t in todo)


def spread_to(P, N, Q, Nq, value, cell):
    """values at the points -> soft values at the texels"""
    d, j = cKDTree(Q).query(P, k=min(6, len(Q)), workers=4)
    w = (np.einsum("ijk,ik->ij", Nq[j], N) > .2) * np.exp(-(d / (1.2 * cell)) ** 2) + 1e-9 / (1 + d)
    return (value[j] * w).sum(1) / w.sum(1)


def damage(P, z_hem, d, rule, tall):
    """1 where the outer layer is gone, and the darker border round it; at the hem and beside trims, in patches with a crisp edge"""
    q = P / (rule["damage_size"] * tall)
    f = noise(q * [1, 1, .7] / 2 + 3) + .55 * noise(q / .7 + 9) + .22 * noise(q / .25) + 1.6 * z_hem + 1.2 * np.exp(-(d / (.012 * tall)) ** 2)
    k = np.quantile(f, 1 - rule["damage"])
    return smoothstep(f, k, k + .06) * .95, smoothstep(f, k - .15, k) * (1 - smoothstep(f, k, k + .06))


# ------------------------------------------------------------------ the numbers
def judge(P, N, part, value, open_, sleeves, tall, pixels):
    """how much the brightness changes along the fall and across it, on the open surface, seen at the size of the player's picture"""
    cell = FINE * tall
    Q, Nq, (v, g, o) = thin_out(P, N, cell, np.log(np.maximum(value, 2.)), part.astype(float), open_.astype(float))
    o = o > .5
    D = falls(Q, Nq, np.round(g).astype(int), sleeves)
    sigma = max(tall / pixels / 2, .8 * cell)                            # a pixel of the player averages this much
    d, j = cKDTree(Q).query(Q, k=min(60, len(Q)), workers=4)
    w = np.exp(-(d / sigma) ** 2 / 2) * (np.einsum("ijk,ik->ij", Nq[j], Nq) > .2)
    v = (v[j] * w).sum(1) / w.sum(1)
    tree, change = cKDTree(Q), []
    for way in (D, np.cross(Nq, D)):
        d, j = tree.query(Q + way * .02 * tall, workers=4)
        ok = (d < 2.5 * cell) & o & o[j]
        change.append(np.sqrt(((v[j] - v)[ok] ** 2).mean()) if ok.sum() > 200 else np.nan)
    return change[0], change[1], o.mean()


def from_model(path, size, tall):
    """what project.py would write, without paintings: every texel in the plain colour of its material"""
    parts = read_glb(path)[0]
    if any(p.uv is None for p in parts):
        stop(f"{path}: a part has no UVs")
    low = merge(parts)
    if low.uv.min() < -1e-3 or low.uv.max() > 1.001:
        stop(f"{path}: the UVs leave the sheet (0..1), pack them first")
    tri, _, bar = raster(low.uv[:, 0] * size, (1 - low.uv[:, 1]) * size, np.zeros(len(low.v)), low.f, size, size)
    at = np.flatnonzero(tri.ravel() >= 0)
    N = norm(corner_mix(vertex_normals(low.v, low.f), low.f, tri, bar)).astype(F)
    P = corner_mix(low.v, low.f, tri, bar).astype(F)
    tri = tri.ravel()[at]
    one = low.mat[tri].astype(np.uint8)
    owner = np.concatenate([np.full(len(p.f), i) for i, p in enumerate(parts)])
    info = dict(parts=[p.name for p in parts], substances=[m[0] for m in low.mats], tall=tall or float(np.ptp(low.v[:, 2])), colours=[m[1] for m in low.mats])
    return dict(size=size, at=at.astype(np.uint32), P=P, N=N, part=owner[tri].astype(np.uint8), island=islands(low.f, len(low.v))[tri].astype(np.uint16), one=one, two=one.copy(),
                share=np.ones(len(at), np.float16), lab=lab(np.array([m[1] for m in low.mats]))[one], seen=np.zeros(len(at), bool), uv=low.uv, info=json.dumps(info))


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("paint"); a.add_argument("rules", nargs="?"); a.add_argument("--sculpt"); a.add_argument("--out")
    a.add_argument("--judge", help="substances, with commas between them"); a.add_argument("--picture"); a.add_argument("--height", type=float, default=110); a.add_argument("--along", help="for --judge: as in brush.json")
    a.add_argument("--ao"); a.add_argument("--size", type=int, default=2048, help="texture size when starting from a .glb"); a.add_argument("--tall", type=float, help="height of the whole figure in metres, when the model is only a piece of it: all sizes hang on this")
    o = a.parse_args()
    if o.paint.lower().endswith(".glb"):
        if not o.out:
            stop("--out brushed.npz is needed when the start is a .glb")
        data = from_model(o.paint, o.size, o.tall)
    else:
        try:
            data = dict(np.load(o.paint))
        except (OSError, ValueError) as e:
            stop(f"{o.paint}: {e}. Run project.py first")
    info = json.loads(str(data["info"]))
    kinds, names, tall = info["substances"], info["parts"], o.tall or info["tall"]
    P, N, part, one = data["P"].astype(float), norm(data["N"].astype(float)), data["part"].astype(int), data["one"]
    group = lambda text: {i for i, n in enumerate(names) if text and re.search(text, n)}

    def number(k):
        if k not in kinds:
            stop(f"no substance is called '{k}', there are {kinds}")
        return kinds.index(k)

    if o.judge:
        S, at = int(data["size"]), data["at"].astype(np.int64)

        def sheet_of(file, how):
            img = cv2.imread(file, how)
            if img is None:
                stop(f"cannot read {file}")
            return img if img.shape[:2] == (S, S) else cv2.resize(img, (S, S), interpolation=cv2.INTER_AREA)
        value = lab(sheet_of(o.picture, cv2.IMREAD_COLOR)[..., ::-1].reshape(-1, 3)[at] / 255.)[:, 0] if o.picture else data["lab"][:, 0].astype(float)
        free = sheet_of(o.ao, cv2.IMREAD_GRAYSCALE).ravel()[at] > 140 if o.ao else np.ones(len(P), bool)
        if "worn" in data:
            free &= data["worn"] < .1
        print(f"{'substance':12s} {'along':>6s} {'across':>7s} {'ratio':>6s}     change of brightness over 2 % of the height, at {o.height:.0f} pixels")
        for k in o.judge.split(","):
            m = one == number(k)
            q = np.c_[P, N * .02 * tall]                                 # the lining is near too, but looks the other way
            far = cKDTree(q[~m][::11]).query(q[m], workers=4)[0] > .015 * tall if (~m).any() else np.ones(m.sum(), bool)
            if (far & free[m]).sum() < 2000:
                print(f"{k:12s} too small to judge"); continue
            a_, c_, share = judge(P[m], N[m], part[m], value[m], far & free[m], group(o.along), tall, o.height)
            word = "plain, hardly any form" if c_ < .06 else "falls" if a_ / c_ < .5 else "SPOTTED: look from the game camera" if a_ / c_ > .65 else "between, look from the game camera"
            print(f"{k:12s} {a_:6.3f} {c_:7.3f} {a_ / c_:6.2f}     {word} ({share * 100:.0f} % of it is open)")
        return
    if not o.rules:
        stop("a brush.json is needed (or --judge)")
    try:
        with open(o.rules, encoding="utf8") as h:
            book = json.load(h)["substances"]
    except (OSError, ValueError, KeyError) as e:
        stop(f"{o.rules}: {e!r}")
    sculpt = read_glb(o.sculpt)[0] if o.sculpt else []
    out, seen = data["lab"].astype(F), data["seen"].copy()
    worn = data["worn"] if "worn" in data else np.zeros(len(P), np.float16)          # where the damage lies: strong contrast on purpose, --judge leaves it out
    cell = FINE * tall
    for k, given in book.items():
        for q in given:
            if q not in START:
                stop(f"{o.rules}: {k} has the unknown word '{q}', known are {list(START)}")
        rule = dict(START, **given)
        m = np.flatnonzero(one == number(k))
        if len(m) < 500:
            print(f"{k}: only {len(m)} texels, left alone"); continue
        p, n = P[m], N[m]
        q, nq, g = p, n, part[m].astype(float)
        dense = [(i, s) for s in sculpt for i in [names.index(s.name.split("__")[0]) if s.name.split("__")[0] in names else -1] if i >= 0 and k in [x[0] for x in s.mats]]
        if dense:                                                       # folds are in the dense model; the game mesh only knows the largest
            q, nq, g = [], [], []
            for i, s in dense:
                f = s.f[s.mat == [x[0] for x in s.mats].index(k)]
                w = s.v[f]
                c = np.cross(w[:, 1] - w[:, 0], w[:, 2] - w[:, 0])
                many = np.clip(np.ceil(np.linalg.norm(c, axis=1) / 2 / cell ** 2 * 2), 1, 400).astype(int)          # large triangles give several points
                t = np.repeat(np.arange(len(f)), many)
                u = np.random.default_rng(0).random((len(t), 2))
                u = np.where(u.sum(1)[:, None] > 1, 1 - u, u)
                vn = vertex_normals(s.v, s.f)[f]
                mix = lambda x: x[t, 0] + (x[t, 1] - x[t, 0]) * u[:, :1] + (x[t, 2] - x[t, 0]) * u[:, 1:]
                q.append(mix(w)); nq.append(norm(mix(vn))); g.append(np.full(len(t), float(i)))
            q, nq, g = np.concatenate(q).astype(float), np.concatenate(nq), np.concatenate(g)
        Q, Nq, (g,) = thin_out(q, nq, cell, g)
        D = falls(Q, Nq, np.round(g).astype(int), group(rule["along"]))
        run = Fall(Q, Nq, D, cell)
        f = rule["fold"] * tall
        light = rule["depth"] * ridges(Q, Nq, run, tall, ((.55 * f, 1.1 * f, .6), (f, 2.1 * f, 1.)), .04 * tall, cell)
        tone, count = strokes(p, n, Q, Nq, D, light, tall, rule, cell)
        if rule["glaze"]:
            wide = run(rule["glaze"] * ridges(Q, Nq, run, tall, ((f, 2.1 * f, 1.),), .055 * tall, cell), .015 * tall)
            tone += spread_to(p, n, Q, Nq, wide, cell)
        near = np.isin(one, [number(x) for x in rule["near"]])
        d = cKDTree(P[near][::7]).query(p, workers=4)[0] if near.any() else np.full(len(p), 9.)
        sure = seen[m]
        base = lab(np.array([int(rule["colour"].lstrip("#")[t:t + 2], 16) / 255 for t in (0, 2, 4)])[None])[0] if rule["colour"] else np.median(out[m][sure] if sure.sum() > 500 else out[m], 0)
        c = base + rule["keep"] * (out[m] - base) * np.where(sure, 1., .3)[:, None]
        if rule["damage"]:
            bottom = np.zeros(len(p))
            for i in np.unique(part[m]):
                s = part[m] == i
                bottom[s] = 1 - smoothstep(p[s, 2] - p[s, 2].min(), .02 * tall, .12 * tall)
            gone, rim = damage(p, bottom, d, rule, tall)
            under = lab(np.array([int(rule["damage_colour"].lstrip("#")[t:t + 2], 16) / 255 for t in (0, 2, 4)])[None])[0]
            c = c + (under - c) * gone[:, None]
            tone = tone * (1 - .7 * gone) - .13 * rim
            worn[m] = np.maximum(gone, rim)
        if rule["near"]:
            tone = tone - rule["line"] * np.exp(-(d / (.0016 * tall)) ** 2)
        c[:, 0] = np.clip(c[:, 0] * np.exp(tone), 0, 100)
        out[m], seen[m] = c, True                                       # colour.py lays its fine part only where something was painted: now it is
        print(f"{k:12s} {len(m)} texels, folds from {'the sculpt' if dense else 'the game mesh'} ({len(Q)} points), {count} strokes, spread of the light {light.std():.3f} in the strokes, {tone.std():.3f} in all")
    target = o.out or o.paint
    data["lab"], data["seen"], data["worn"] = out.astype(data["lab"].dtype), seen, worn
    np.savez(target, **data)
    print(f"-> {target}\nnow colour.py, with \"tone\": 1, \"fine\": 1, \"strokes\": 0, \"hue\": 40 for: {', '.join(book)}")


if __name__ == "__main__":
    main()
