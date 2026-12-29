"""recipes.py: colour, roughness, metal, relief and glow for every material of a prop, painted by rule instead of by hand.

A recipe says what a substance is and how it ages. The same recipe on every piece is what makes twenty props look like one
family, so keep the project's recipes in one file and pass it around. All sizes are metres, all colours sRGB hex.

    colour   base colour                          vary    how far single parts differ in lightness (.05 = 5 %)
    drift    broad clouds of light and dark within one part, .08 if missing. 0 for new, moulded, clean things: there it looks like grime
    rough    (smoothest, roughest)                metal   0 or 1, nothing in between (dirt and paint on metal are 0)
    relief   [(kind, size, depth), ...]           becomes the normal map and the light and dark of the strokes
    cavity   how much darker the low places are   strokes (size, amount): flat brush facets, for a painted style only
    wear     dict(colour, metal, rough, width, amount)    rubbed edges, width measured from the edge
    dirt     dict(colour, rough, amount)                  gathers where the occlusion is dark
    top      dict(colour, rough, metal, amount, size)     dust, snow or moss on faces that look up
    glow     dict(colour, strength)                       goes to the emissive map, the base underneath turns dark

Relief kinds: noise, dents, hammer (bowls that meet in ridges), flakes (split planes), grain (wood, along the longest side),
brushed (machined metal), weave (cloth), scratches."""
import numpy as np

RECIPES = dict(
    painted_metal=dict(colour="#3d7078", vary=.04, rough=(.36, .52), metal=0, relief=[("dents", .11, .0009), ("noise", .012, .00005)], cavity=.10,
        wear=dict(colour="#9a9c9e", metal=1, rough=.34, width=.0035, amount=.55),
        dirt=dict(colour="#3b332a", rough=.85, amount=.55)),
    steel=dict(colour="#8d9196", vary=.05, rough=(.28, .46), metal=1, relief=[("brushed", .004, .00004), ("dents", .06, .0003)], cavity=.12,
        wear=dict(colour="#c3c6c8", metal=1, rough=.24, width=.002, amount=.6),
        dirt=dict(colour="#2f2b27", rough=.8, amount=.6)),
    cast_iron=dict(colour="#4a4b4e", vary=.06, rough=(.50, .68), metal=1, relief=[("hammer", .022, .0009), ("noise", .006, .00025)], cavity=.22,
        wear=dict(colour="#8b8d90", metal=1, rough=.38, width=.004, amount=.6),
        dirt=dict(colour="#3d2a1d", rough=.9, amount=.7)),
    brass=dict(colour="#a98443", vary=.06, rough=(.32, .52), metal=1, relief=[("hammer", .018, .0005)], cavity=.22,
        wear=dict(colour="#d9bd7c", metal=1, rough=.26, width=.003, amount=.6),
        dirt=dict(colour="#3f4a37", rough=.8, amount=.7)),
    stone=dict(colour="#77787c", vary=.09, rough=(.78, .92), metal=0, relief=[("flakes", .075, .0030), ("noise", .012, .0010)], cavity=.30,
        wear=dict(colour="#a3a29c", metal=0, rough=.8, width=.010, amount=.65),
        dirt=dict(colour="#3f3d38", rough=.95, amount=.6)),
    concrete=dict(colour="#8b8a85", vary=.04, rough=(.82, .94), metal=0, relief=[("noise", .05, .0008), ("noise", .005, .0004)], cavity=.20,
        wear=dict(colour="#a9a7a0", metal=0, rough=.86, width=.006, amount=.4),
        dirt=dict(colour="#4b473f", rough=.95, amount=.6)),
    wood=dict(colour="#7d5f43", vary=.11, rough=(.68, .86), metal=0, relief=[("grain", .011, .0011), ("noise", .06, .0010)], cavity=.38,
        wear=dict(colour="#ab8f6c", metal=0, rough=.74, width=.006, amount=.6),
        dirt=dict(colour="#30261d", rough=.92, amount=.6)),
    plastic=dict(colour="#c9c5b8", vary=.02, rough=(.38, .50), metal=0, relief=[("noise", .003, .00003)], cavity=.05,
        wear=dict(colour="#dedbd0", metal=0, rough=.5, width=.0015, amount=.35),
        dirt=dict(colour="#5d564a", rough=.8, amount=.45)),
    # shiny and clean: toys, enamel, new paint, moulded parts. No wear, no dirt, no drift; one broad, shallow wave, because no moulded face is a mirror
    gloss=dict(colour="#dc3a2c", vary=.0, drift=0, rough=(.10, .36), metal=0, relief=[("noise", .30, .0007)], cavity=0),
    rubber=dict(colour="#2b2b2d", vary=.03, rough=(.72, .86), metal=0, relief=[("noise", .004, .0001)], cavity=.1,
        dirt=dict(colour="#5b5349", rough=.95, amount=.4)),
    leather=dict(colour="#5b3b2a", vary=.07, rough=(.50, .68), metal=0, relief=[("hammer", .006, .0002), ("noise", .04, .0008)], cavity=.25,
        wear=dict(colour="#8a6546", metal=0, rough=.48, width=.005, amount=.55),
        dirt=dict(colour="#241a14", rough=.85, amount=.5)),
    cloth=dict(colour="#7a3a35", vary=.04, rough=(.84, .95), metal=0, relief=[("weave", .003, .0003), ("noise", .08, .0015)], cavity=.18,
        wear=dict(colour="#a06a5f", metal=0, rough=.9, width=.006, amount=.4),
        dirt=dict(colour="#4a3b30", rough=.95, amount=.5)),
    glass=dict(colour="#1b2529", vary=.0, rough=(.06, .12), metal=0, relief=[], cavity=0,
        dirt=dict(colour="#4a4a44", rough=.6, amount=.35)),
    lamp=dict(colour="#e9d9a8", vary=.0, rough=(.35, .45), metal=0, relief=[], cavity=0,
        glow=dict(colour="#ffdf9a", strength=.85)),
)


def lin(c):
    c = np.asarray(c, np.float32)
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4).astype(np.float32)


def srgb(c):
    c = np.clip(np.asarray(c, np.float32), 0, 1)
    return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055).astype(np.float32)


def colour(h):
    h = h.lstrip("#")
    return lin([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def step(x, lo, hi):
    t = np.clip((x - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- noise in space: no seams, whatever the charts look like
def _hash(i, j, k, s):
    n = (i.astype(np.int64) * 374761393 + j.astype(np.int64) * 668265263 + k.astype(np.int64) * 1274126177 + int(s) * 974711) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1103515245) & 0xffffffff
    n = ((n ^ (n >> 16)) * 668265263) & 0xffffffff
    return (((n ^ (n >> 15)) & 0xffffff) / 16777216.).astype(np.float32)


# the grid of the noise lies askew, otherwise its squares show on every upright face
TILT = np.array([[.80, -.36, .48], [.60, .48, -.64], [0., .80, .60]], np.float32)


def noise(p, size, seed=0):
    """smooth, -1..1; size = one bump, one number or one per axis (then the grid stays upright, for grain)"""
    q = p @ TILT / np.float32(size) if np.ndim(size) == 0 else p / np.asarray(size, np.float32)
    f = np.floor(q)
    i = f.astype(np.int32)
    t = (q - f).astype(np.float32)
    t = t * t * t * (t * (t * 6 - 15) + 10)
    o = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                o = o + (t[:, 0] if a else 1 - t[:, 0]) * (t[:, 1] if b else 1 - t[:, 1]) * (t[:, 2] if c else 1 - t[:, 2]) * _hash(i[:, 0] + a,
                        i[:, 1] + b, i[:, 2] + c, seed)
    return o * 2 - 1


def cells(p, size, seed=0):
    """irregular cells -> distance to the nearest centre (0..about .9), value of the cell 0..1, vector to the centre"""
    q = p / np.asarray(size, np.float32)
    f = np.floor(q - .5).astype(np.int32)
    best = np.full(len(q), 9., np.float32)
    val = np.zeros(len(q), np.float32)
    vec = np.zeros_like(q, np.float32)
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                g = f + (a, b, c)
                r = np.stack([_hash(g[:, 0], g[:, 1], g[:, 2], seed + n) for n in (1, 2, 3)], 1)
                v = g + .5 + (r - .5) * .62 - q
                d = (v * v).sum(1)
                m = d < best
                best[m] = d[m]
                val[m] = r[m, 0]
                vec[m] = v[m]
    return np.sqrt(best), val, vec


def height(kind, p, size, seed, long):
    """relief in units of its depth, about -1..0 or -1..1. p = rest position, long = axis of the grain"""
    s = np.full(3, size, np.float32)
    if kind == "noise": return noise(p, size, seed) * .7 + noise(p, size * .47, seed + 7) * .3
    if kind == "dents": return -step(noise(p, size, seed), .18, .95)
    if kind == "hammer":
        return cells(p + noise(p, size * 1.5, seed + 5)[:, None] * size * .12, s, seed)[0] ** 2 - .8
    if kind == "flakes":
        d, v, w = cells(p + noise(p, size * 1.1, seed + 5)[:, None] * size * .18, s, seed)
        return (v - .5) * .9 + (w[:, 0] * (v - .5) + w[:, 2] * (.5 - v)) * 1.1
    if kind == "grain":
        k = s.copy()
        k[long] = size * 14
        q = p + noise(p, k * 5, seed + 3)[:, None] * size * .9
        return np.abs(noise(q, k, seed)) * 1.1 - .55 + noise(q, k * (.35, .35, .35), seed + 9) * .35
    if kind == "brushed":
        k = s * .35
        k[long] = size * 45
        return noise(p, k, seed)
    if kind == "weave":
        a, b = [i for i in range(3) if i != 1] if long != 1 else (0, 1)
        x, y = p[:, a] * np.pi / size, p[:, b] * np.pi / size
        return np.where((np.floor(x / np.pi) + np.floor(y / np.pi)) % 2 == 0, np.abs(np.sin(x)), np.abs(np.sin(y))) - .5
    if kind == "scratches":
        k = s * .5
        k[long] = size * 25
        return -step(1 - np.abs(noise(p, k, seed)) * 14, 0, 1) * step(noise(p, size * 6, seed + 1), .1, .5)
    raise ValueError(f"unknown relief '{kind}'")


# ---------------------------------------------------------------- the painter
def paint(parts, tri_part, base, ju, jv, texel, ao, recipes=RECIPES, reflection=0.):
    """one flat list of texels. tri_part = number of the part; base = dict(pos, rest, nrm, edge = metres to the nearest sharp edge); ju, jv = how the rest position moves per metre along the texture; texel = metres. -> colour (linear), orm, normal (OpenGL), glow (linear)"""
    n = len(tri_part)
    C = np.zeros((n, 3), np.float32)
    O = np.ones((n, 3), np.float32)
    N = np.zeros((n, 3), np.float32)
    N[:, 2] = 1
    E = np.zeros((n, 3), np.float32)
    order = np.argsort(tri_part, kind="stable")
    cut = np.searchsorted(tri_part[order], np.arange(len(parts) + 1))
    zmin = min(p.pos[:, 2].min() for p in parts)
    for i, part in enumerate(parts):
        k = order[cut[i]:cut[i + 1]]
        if not len(k): continue
        if part.material not in recipes:
            raise KeyError(f"part '{part.name}' wants the material '{part.material}', the recipes have: {', '.join(recipes)}")
        r = recipes[part.material]
        g = np.random.default_rng(part.seed * 7919 + 13)
        shift = g.uniform(-50, 50, 3).astype(np.float32)
        p = base["rest"][k].astype(np.float32) + shift
        long = int(np.argmax(np.ptp(part.rest, axis=0)))
        seed = part.seed % 100000
        h = np.zeros(len(k), np.float32)
        du, dv = h.copy(), h.copy()
        deep = 0.
        for kind, size, depth in r.get("relief", ()):
            a = height(kind, p, size, seed, long)
            e = max(texel, size * .02)
            h += a * depth
            deep += depth
            du += (height(kind, p + ju[k] * e, size, seed, long) - a) * depth / e
            dv += (height(kind, p + jv[k] * e, size, seed, long) - a) * depth / e
        # broad, quiet drift: nothing old or hand-made is one even colour
        rel = h / deep if deep else h
        c = np.repeat(colour(part.extra.get("colour", r["colour"]))[None], len(k), 0)
        c = c * (1 + g.normal(0, 1) * r.get("vary", 0) + part.tone) ** 2.2
        soft = noise(p, .35, seed + 40) * .5 + noise(p, .09, seed + 41) * .5
        c = c * (1 + soft * r.get("drift", .08))[:, None]
        if r.get("strokes"):
            size, amount = r["strokes"]
            v = cells(p + noise(p, size * 2, seed + 50)[:, None] * size * .3, size, seed + 51)[1]
            c = c * (1 + (v - .5) * 2 * amount)[:, None]
        c = c * (1 + np.clip(rel, -1, 1) * r.get("cavity", 0))[:, None]
        lo, hi = r["rough"]
        ro = np.clip(lo + (hi - lo) * (.5 - rel * .35 + soft * .5), lo * .85, 1)
        me = np.full(len(k), float(r["metal"]), np.float32)
        a = ao[k]
        pic = part.extra.get("picture")
        glow = np.zeros((len(k), 3), np.float32)
        if pic is not None:  # a label or a screen: dict(image=array 0..1 sRGB (h, w, 3 or 4), box=(x0, z0, x1, z1) in the part's own axes, glow=0..1)
            im = np.asarray(pic["image"], np.float32)
            x0, z0, x1, z1 = pic["box"]
            q = base["rest"][k]
            x = (q[:, 0] - x0) / (x1 - x0)
            y = (z1 - q[:, 2]) / (z1 - z0)
            m = (x >= 0) & (x < 1) & (y >= 0) & (y < 1) & (base["nrm"][k] @ np.asarray(pic.get("look", (0, -1, 0)), np.float32) > .5)
            fx, fy = np.clip(x * im.shape[1] - .5, 0, im.shape[1] - 1.001), np.clip(y * im.shape[0] - .5, 0, im.shape[0] - 1.001)
            ix, iy = fx.astype(int), fy.astype(int)
            u, w = (fx - ix)[:, None], (fy - iy)[:, None]
            X, Y = np.minimum(ix + 1, im.shape[1] - 1), np.minimum(iy + 1, im.shape[0] - 1)
            s = (im[iy, ix] * (1 - u) + im[iy, X] * u) * (1 - w) + (im[Y, ix] * (1 - u) + im[Y, X] * u) * w
            al = (s[:, 3:4] if s.shape[1] == 4 else 1.) * m[:, None]
            col = lin(s[:, :3])
            c = c * (1 - al) + col * al
            me = me * (1 - np.ravel(al * np.ones((len(k), 1))))
            glow = col * al * pic.get("glow", 0.)
            c = c * (1 - .75 * al * min(pic.get("glow", 0.), 1.))
        w = r.get("wear")
        if w:
            d = base["edge"][k]
            b = noise(p, w["width"] * 5, seed + 60) * .6 + noise(p, w["width"] * 1.4, seed + 61) * .4
            big = noise(p, max(w["width"] * 22, .06), seed + 62)
            m = step(1 - d / w["width"] / (1 + .7 * big) + b * .8, .45, .90) * step(big * 1.2 + b * .3 + w["amount"], .50, .85) * np.clip(a * 1.4, 0,
                    1)
            c = c * (1 - m[:, None]) + colour(w["colour"]) * m[:, None]
            ro = ro * (1 - m) + w["rough"] * m
            me = me * (1 - m) + w["metal"] * m
            glow *= (1 - m)[:, None]
        w = r.get("dirt")
        if w:
            low = np.clip(1 - (base["pos"][k, 2] - zmin) / .25, 0, 1) ** 2 * .5
            m = np.clip((step(1 - a, .22, .85) + low * step(soft, -.4, .5)) * w["amount"] * (1 + soft * .8), 0, .92)
            c = c * (1 - m[:, None]) + colour(w["colour"]) * m[:, None]
            ro = ro * (1 - m) + w["rough"] * m
            me = me * (1 - m)
            glow *= (1 - m * .6)[:, None]
        w = r.get("top")
        if w:
            m = step(base["nrm"][k, 2] + noise(p, w["size"], seed + 70) * .5 + (w["amount"] - .5), .75, 1.0) * np.clip(a * 1.3, 0, 1)
            c = c * (1 - m[:, None]) + colour(w["colour"]) * m[:, None]
            ro = ro * (1 - m) + w["rough"] * m
            me = me * (1 - m) + w.get("metal", 0) * m
        w = r.get("glow")
        if w:
            f = 1 - .25 * step(1 - a, .1, .8)
            glow = colour(w["colour"])[None] * (w["strength"] * f)[:, None] + glow
            c = c * .25
        # a painted colour already holds the white reflection that the renderer adds once more
        if reflection: c = np.maximum(c - reflection * (1 - me)[:, None], c * .35)
        C[k] = c
        O[k, 1] = ro
        O[k, 2] = np.round(me) if abs(float(r["metal"])) in (0, 1) and not r.get("wear") else me
        E[k] = glow
        q = np.stack([-du, -dv, np.ones(len(k), np.float32)], 1)
        N[k] = q / np.linalg.norm(q, axis=1, keepdims=True)
    O[:, 0] = ao
    return C, O, N, E
