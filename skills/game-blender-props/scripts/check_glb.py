"""check_glb.py: measures a finished .glb and says what is wrong with it, with the place in metres. No Blender needed.

    python check_glb.py model.glb --camera 50,15,36,1080 --footprint 1.2x.9
    python check_glb.py knight.glb --open sleeve,hem --no-ground
    python check_glb.py sword.glb --grip --no-ground --most 12000

ERROR = broken for every use (exit code 1), WARN = look at it, ok = measured and fine.
--camera ANGLE,DISTANCE,FOV,HEIGHT   the game camera: degrees down, metres to the piece, vertical field of view, pixels of the picture
--footprint WxD   place on the floor in metres     --below H   only what is lower than H counts for it (2.0: what a figure can touch)
--open A,B        meshes or materials that may have open rims (sleeves, cards of leaves, a bottom that stands on the floor), or: all
--names PARTS.glb the same triangles in the same order, but with one named mesh per part: faults are then reported by the name of the part
--pivot WHY       the origin lies beside the middle on purpose (a post round which a barrier turns, the hinge of a door): no warning, only the distance
--clean           a clean, smooth or flat style: a normal map without detail and nearly white colours are meant. Roughness has to vary all the same
--grip            thickness of the piece round its origin, for things that are held
--most N          upper limit for triangles

Folds are judged triangle by triangle: a four-sided face can look fine as a whole and still be folded in one half.
What it cannot see: whether the piece looks good, whether paint sits in the right place, double faces that fit exactly.
A piece of 85,000 triangles in 1,600 shells takes about a minute, nearly all of it for the floating shells (--no-floating leaves that out).
Needs numpy, scipy, Pillow."""
import argparse, io, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import atlas, blend, glbio, solids


def spot(p): return "(" + ", ".join(f"{x:.2f}" for x in np.asarray(p)) + ")"


def shells(tri, n):
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    e = np.concatenate([tri[:, :2], tri[:, 1:]])
    return connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), directed=False)[1][tri[:, 0]]


def point_tri(p, a, b, c):
    """smallest distance from each point (n) to a set of triangles (m)"""
    p = p[:, None]
    ab, ac, ap = b - a, c - a, p - a
    d1, d2 = (ab * ap).sum(-1), (ac * ap).sum(-1)
    aa, bb, cc = (ab * ab).sum(-1), (ab * ac).sum(-1), (ac * ac).sum(-1)
    dn = np.maximum(aa * cc - bb * bb, 1e-18)
    v, w = (cc * d1 - bb * d2) / dn, (aa * d2 - bb * d1) / dn
    q = a + ab * v[..., None] + ac * w[..., None]
    best = np.where((v >= 0) & (w >= 0) & (v + w <= 1), np.linalg.norm(p - q, axis=-1), np.inf)
    for s, e in ((a, b), (b, c), (c, a)):
        d = e - s
        t = np.clip(((p - s) * d).sum(-1) / np.maximum((d * d).sum(-1), 1e-18), 0, 1)
        best = np.minimum(best, np.linalg.norm(p - s - d * t[..., None], axis=-1))
    return best.min(1)


class Report:
    def __init__(s): s.bad = s.warned = 0
    def ok(s, t): print("  ok    " + t)
    def warn(s, t):
        s.warned += 1
        print("  WARN  " + t)
    def error(s, t):
        s.bad += 1
        print("  ERROR " + t)
    def say(s, good, t, other=None, hard=False):
        s.ok(t) if good else (s.error if hard else s.warn)(other or t)


def geometry(r, m, a):
    pos, tri, nrm, uv, part = m.joined()
    named = m
    if a.names:
        named = glbio.read(a.names)
        if sum(len(q.tri) for q in named.meshes) != len(tri): raise SystemExit(f"{a.names} has other triangles than the model, it cannot name its parts")
        part = np.concatenate([np.full(len(q.tri), i) for i, q in enumerate(named.meshes)])
    one = len({q.material for q in named.meshes}) == 1
    names = [q.name if one or not q.material else f"{q.name}, {q.material}" for q in named.meshes]
    if not np.isfinite(pos).all() or not np.isfinite(uv).all() or not np.isfinite(nrm).all():
        r.error("numbers that are not finite (damaged file?)")
        return None
    if tri.max() >= len(pos):
        r.error("a triangle points behind the end of the corner list (damaged file?)")
        return None
    lo, hi = pos[tri].reshape(-1, 3).min(0), pos[tri].reshape(-1, 3).max(0)
    print(f"  size  {np.round(hi - lo, 3).tolist()} m, from {spot(lo)} to {spot(hi)}, {len(tri)} triangles, {len(m.meshes)} meshes")
    span = max((hi - lo).max(), 1e-6)
    if a.most: r.say(len(tri) <= a.most, f"triangles {len(tri)} of {a.most}")
    if span > 100 or span < .02: r.warn(f"largest side {span:.3g} m: centimetres and metres mixed up?")
    f = np.cross(pos[tri[:, 1]] - pos[tri[:, 0]], pos[tri[:, 2]] - pos[tri[:, 0]])
    area = np.linalg.norm(f, axis=1) / 2
    e = np.stack([np.linalg.norm(pos[tri[:, i]] - pos[tri[:, i - 1]], axis=1) for i in range(3)], 1).max(1)
    thin = 2 * area / np.maximum(e, 1e-12)
    k = np.flatnonzero(thin < span * 1e-5)
    r.say(not len(k), "no triangle without area", f"{len(k)} triangles without area, first at {spot(pos[tri[k[0]]].mean(0)) if len(k) else ''}")
    given = np.linalg.norm(nrm, axis=1) > .5
    u = f / np.maximum(2 * area, 1e-18)[:, None]
    if not given.any(): r.warn("no normals in the file: every engine will invent its own")
    else:
        d = (u[:, None] * nrm[tri]).sum(-1).max(1)
        k = np.flatnonzero((d < -.1) & (area > span ** 2 * 1e-9))
        r.say(len(k) <= len(tri) * .001, "normals look the same way as their faces",
                f"{len(k)} faces look against their own normals, first at {spot(pos[tri[k[0]]].mean(0)) if len(k) else ''}")
    key = np.unique(np.round(pos / span, 5), axis=0, return_inverse=True)[1].reshape(-1)
    T = key[tri]
    good = (T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])
    sh = np.full(len(tri), -1)
    lab = np.unique(shells(T[good], key.max() + 1), return_inverse=True)[1].reshape(-1)
    sh[good] = lab
    ns = lab.max() + 1
    E = np.concatenate([T[good][:, [0, 1]], T[good][:, [1, 2]], T[good][:, [2, 0]]])
    owner = np.tile(np.flatnonzero(good), 3)
    code = E[:, 0].astype(np.int64) * (key.max() + 1) + E[:, 1]
    back = E[:, 1].astype(np.int64) * (key.max() + 1) + E[:, 0]
    uq, cn = np.unique(code, return_counts=True)
    j = np.clip(np.searchsorted(uq, back), 0, len(uq) - 1)
    free = uq[j] != back
    op = np.array([a.open == "all" or any(w and w in names[i] for w in a.open.split(",")) for i in range(len(names))])
    fl = free & ~op[part[owner]]
    P0 = np.zeros((key.max() + 1, 3))
    P0[key] = pos
    if fl.any():
        q = np.flatnonzero(fl)
        by = np.bincount(sh[owner[q]], minlength=ns)
        w = int(by.argmax())
        c = P0[E[q[sh[owner[q]] == w]].ravel()]
        r.warn(f"{len(q)} open edges in {int((by > 0).sum())} shells; most ({by[w]}) in '{names[part[owner[q[sh[owner[q]] == w][0]]]]}' round {spot(c.mean(0))}: fine on the floor or in a wall, a hole anywhere else (--open NAME if meant)")
    else:
        r.ok(f"open edges: {int(free.sum())}, all in parts that may have them" if free.any() else "no open edges")
    if (cn > 1).any():
        r.warn(f"{int((cn > 1).sum())} edges are used twice in the same direction: doubled or turned faces, first at {spot(P0[uq[cn > 1][0] // (key.max() + 1)])}")
    vol = np.bincount(sh[good], np.einsum("ij,ij->i", pos[tri[good][:, 0]] - np.array([0, 0, 0]), f[good]) / 6, ns)
    opened = np.bincount(sh[owner[free]], minlength=ns) > 0
    inv = np.flatnonzero((vol < -span ** 3 * 1e-9) & ~opened)
    at = lambda s: spot(pos[tri[sh == s]].reshape(-1, 3).mean(0))
    r.say(not len(inv), f"{ns} shells, none inside out",
            f"{len(inv)} closed shells are inside out (or are hollows), first '{names[part[np.flatnonzero(sh == inv[0])[0]]] if len(inv) else ''}' at {at(inv[0]) if len(inv) else ''}")
    if not a.no_ground:
        r.say(abs(lo[2]) < .02 or lo[2] < 0, f"stands on the floor, lowest point {lo[2]:.3f}",
                f"lowest point {lo[2]:.3f}: hovers over the floor (or --no-ground)")
        c = (lo + hi)[:2] / 2
        if a.pivot: r.ok(f"origin {np.linalg.norm(c):.2f} m beside the middle, meant: {a.pivot}")
        else: r.say(np.abs(c).max() < .25 * span, f"origin {np.abs(c).max():.2f} m beside the middle",
                f"origin lies {np.linalg.norm(c):.2f} m beside the middle of the piece: turning and placing will surprise (--pivot WHY if meant)")
    if a.footprint:
        w, d = (float(x) for x in a.footprint.lower().split("x"))
        q = pos[pos[:, 2] < a.below]
        s = np.ptp(q, axis=0) if len(q) else np.zeros(3)
        r.say(s[0] <= w + .005 and s[1] <= d + .005, f"footprint {s[0]:.2f} x {s[1]:.2f} m of {w} x {d}")
    if a.grip:
        q = pos[(np.abs(pos[:, 2]) < .05)]
        r.say(len(q) and np.ptp(q[:, :2], axis=0).max() <= .08,
                f"grip {np.round(np.ptp(q[:, :2], axis=0) * 100, 1).tolist() if len(q) else '-'} cm thick round the origin",
                f"round the origin the piece is {np.round(np.ptp(q[:, :2], axis=0) * 100, 1).tolist() if len(q) else 'not there'} cm thick; a hand closes round 3.5 to 6, at most 8")
    if not a.no_floating and ns > 1: floating(r, pos, tri, sh, ns, names, part, lo[2])
    return pos, tri, uv, part, names, area, sh


def floating(r, pos, tri, sh, ns, names, part, floor):
    if ns > 3000:
        r.warn(f"{ns} shells: search for floating pieces left out")
        return
    gap = max(.002, .0007 * np.ptp(pos, axis=0).max())
    g = np.random.default_rng(1)
    S, V, box = [], [], []
    for s in range(ns):
        t = pos[tri[sh == s]]
        k = g.integers(0, len(t), min(400, 40 + 4 * len(t)))
        b = g.dirichlet((1, 1, 1), len(k))
        S.append(np.concatenate([np.einsum("nk,nkc->nc", b, t[k]), t.reshape(-1, 3)[:: max(1, len(t) * 3 // 300)]]))
        V.append(t)
        box.append((t.reshape(-1, 3).min(0), t.reshape(-1, 3).max(0)))
    up = list(range(ns))
    pairs = []

    def root(i):
        while up[i] != i:
            up[i] = up[up[i]]
            i = up[i]
        return i
    L, H = np.array([b[0] for b in box]), np.array([b[1] for b in box])
    for i in range(ns):
        for j in np.flatnonzero(((L[i] <= H + .03) & (H[i] >= L - .03)).all(1)):
            if j <= i or root(i) == root(j): continue
            d = np.inf
            for x, y in ((i, j), (j, i)):
                p = S[x][((S[x] > L[y] - .03) & (S[x] < H[y] + .03)).all(1)]
                if not len(p): continue
                t = V[y]
                t = t[(t.min(1) < p.max(0) + .03).all(1) & (t.max(1) > p.min(0) - .03).all(1)]
                for c in range(0, len(p), 60):
                    if len(t): d = min(d, point_tri(p[c:c + 60], t[:, 0], t[:, 1], t[:, 2]).min())
                    if d <= gap: break
                if d <= gap: break
                if solids.inside(p, (V[y].reshape(-1, 3), np.arange(len(V[y]) * 3).reshape(-1, 3))).any():
                    d = 0.
                    break
            pairs.append((d, i, j))
            if d <= gap: up[root(j)] = root(i)
    G = np.array([root(i) for i in range(ns)])
    ground = {q for q in set(G) if L[G == q][:, 2].min() < floor + .01} or {max(set(G), key=lambda q: (G == q).sum())}
    lost = sorted(set(G) - ground, key=lambda q: -np.ptp(np.r_[L[G == q], H[G == q]], axis=0).max())
    if not lost:
        r.ok(f"every shell touches its neighbour within {gap * 1000:.0f} mm, {len(ground)} group{'s' * (len(ground) > 1)} on the floor")
        return
    for q in lost[:6]:
        k = np.flatnonzero(G == q)
        n = min((d for d, i, j in pairs if (G[i] == q) != (G[j] == q)), default=np.inf)
        r.warn(f"floats: {len(k)} shell{'s' * (len(k) > 1)} of '{names[part[np.flatnonzero(sh == k[0])[0]]]}' at {spot((L[k].min(0) + H[k].max(0)) / 2)}, " + (f"{n * 1000:.0f} mm from the next" if np.isfinite(n) else "nothing within 30 mm"))
    if len(lost) > 6: r.warn(f"... and {len(lost) - 6} more floating groups")


def charts(r, geo, size, a):
    pos, tri, uv, part, names, area, sh = geo
    q = uv[tri]
    two = ((q[:, 1, 0] - q[:, 0, 0]) * (q[:, 2, 1] - q[:, 0, 1]) - (q[:, 2, 0] - q[:, 0, 0]) * (q[:, 1, 1] - q[:, 0, 1]))
    flat = np.abs(two) / 2
    k = np.flatnonzero((flat < 1e-11) & (area > 1e-7))
    r.say(not len(k), "every triangle has a place in the texture",
            f"{len(k)} triangles have no place in the texture, first at {spot(pos[tri[k[0]]].mean(0)) if len(k) else ''}")
    out = (q.min((1, 2)) < -1e-4) | (q.max((1, 2)) > 1 + 1e-4)
    r.say(not out.any(), "all texture coordinates inside 0..1", f"{int(out.sum())} triangles reach outside 0..1 (fine for tiling sheets only)")
    # a mirrored half lies exactly on its twin: meant, no fold
    key = np.unique(np.c_[np.round(pos, 5), np.round(uv, 6)], axis=0, return_inverse=True)[1].reshape(-1)
    T = key[tri]
    ch = shells(T, key.max() + 1)
    ch = np.unique(ch, return_inverse=True)[1].reshape(-1)
    nc = ch.max() + 1
    pos2 = np.bincount(ch, np.maximum(two, 0), nc)
    neg2 = np.bincount(ch, np.maximum(-two, 0), nc)
    tw = np.unique(np.sort(np.round(q * 8192).astype(np.int64) @ np.array([1, 1 << 20]), axis=1), axis=0, return_inverse=True)[1].reshape(-1)
    up, dn = np.bincount(tw, two > 0) > 0, np.bincount(tw, two < 0) > 0
    single = ~(up & dn)[tw]
    # in texels, not only in per cent: .3 % of a large chart is a visible patch
    minor = np.where(pos2 > neg2, np.bincount(ch, np.maximum(-two, 0) * single, nc), np.bincount(ch, np.maximum(two, 0) * single, nc))
    size_ = np.bincount(ch, area, nc)
    share = minor / np.maximum(pos2 + neg2, 1e-18)
    px = minor * size * size / 2
    bad = np.flatnonzero((px > 100) | ((share > .02) & (px > 4)))
    w = bad[(minor[bad]).argmax()] if len(bad) else 0
    r.say(not len(bad), f"{nc} charts, none folded",
            f"{len(bad)} of {nc} charts are folded over themselves; worst '{names[part[np.flatnonzero(ch == w)[0]]]}' round {spot(pos[tri[ch == w]].reshape(-1, 3).mean(0))}, {px[w]:.0f} texels ({100 * share[w]:.1f} % of {size_[w] * 1e4:.0f} cm2) lie face down")
    ok = (area > 1e-9) & (flat > 0) & ~out
    d = np.sqrt(flat[ok] / area[ok]) * size
    o = np.argsort(d)
    cum = np.cumsum(area[ok][o]) / area[ok].sum()
    med, five, top = (d[o][np.searchsorted(cum, x)] for x in (.5, .05, .95))
    print(f"  size  texture {size}: {med:.0f} px per metre in the middle, 5 % of the surface below {five:.0f}, 5 % above {top:.0f}")
    if top / max(five, 1e-9) > 6:
        j = np.flatnonzero(ok)[o[0]]
        r.warn(f"texture density differs {top / five:.0f}-fold; thinnest at {spot(pos[tri[j]].mean(0))}")
    if a.camera:
        ang, dist, fov, h = (float(x) for x in a.camera.split(","))
        screen = h / (2 * dist * np.tan(np.radians(fov / 2)))
        print(f"  size  the camera shows {screen:.0f} px per metre: {np.ptp(pos, axis=0).max() * screen:.0f} px for the largest side, {med / screen:.1f} texels per pixel")
        r.say(med / screen >= 1.4, "sharp enough at game size",
                f"only {med / screen:.1f} texels per pixel: will look soft (1.5 to 3 is a good range)")
        r.say(med / screen <= 8, "texture not larger than needed",
                f"{med / screen:.1f} texels per pixel: the texture could be half as large unless there are close-ups")
    e1, e2 = pos[tri[:, 1]] - pos[tri[:, 0]], pos[tri[:, 2]] - pos[tri[:, 0]]
    L = np.maximum(np.linalg.norm(e1, axis=1), 1e-12)
    X = np.stack([L, np.zeros(len(L))], 1)
    Y = np.stack([(e2 * e1).sum(1) / L, 2 * area / L], 1)
    u1, u2 = q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]
    dt = np.maximum(X[:, 0] * Y[:, 1], 1e-15)[:, None]
    Ja = u1 * Y[:, 1:] / dt
    Jb = (u2 * X[:, :1] - u1 * Y[:, :1]) / dt
    aa, bb, ab = (Ja ** 2).sum(1), (Jb ** 2).sum(1), (Ja * Jb).sum(1)
    root = np.sqrt(np.maximum((aa - bb) ** 2 / 4 + ab ** 2, 0))
    st = np.sqrt((aa + bb) / 2 + root) / np.maximum(np.sqrt(np.maximum((aa + bb) / 2 - root, 0)), 1e-12)
    bad = ok & (st > 2.5)
    s = area[bad].sum() / area.sum()
    # by part, the largest surface first: a number without a place helps nobody
    by = sorted(set(part[bad]), key=lambda i: -area[bad & (part == i)].sum())
    where = "; ".join(f"'{names[i]}' {1e4 * area[k].sum():.0f} cm2 round {spot(np.average(pos[tri[k]].mean(1), axis=0, weights=area[k]))}, up to {min(st[k].max(), 99):.0f} : 1"
            for i in by[:4] for k in [bad & (part == i)])
    r.say(s < .03, f"stretched more than 2.5 : 1: {100 * s:.1f} % of the surface" + (f", most in {where}" if len(by) else ""),
            f"stretched more than 2.5 : 1: {100 * s:.1f} % of the surface; {where}{f' and {len(by) - 4} more' if len(by) > 4 else ''}: look there. A plain colour hides it, grain and paint do not")
    S = min(size, 2048)
    wrap = q - np.floor(q.mean(1, keepdims=True))
    idx, _, count = atlas.raster(wrap * S, S)
    both = count > 1
    share = both.sum() / max((idx >= 0).sum(), 1)
    print(f"  size  {100 * (idx >= 0).mean():.0f} % of the texture used, {100 * share:.1f} % of that by more than one triangle (copies and mirrored halves share on purpose)")


def pictures(r, m):
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    found = {}
    size = 0
    for k, n in m.slots.items():
        if n not in m.images:
            r.warn(f"{k}: picture '{n}' is not in the file")
            continue
        data = m.images[n][0]
        if data[:4] == b"\x89PNG" and not blend.png_ok(data):
            r.error(f"{k}: check sums of '{n}' are wrong, the file is damaged")
            continue
        try: found[k] = np.asarray(Image.open(io.BytesIO(data)).convert("RGB"), np.float32) / 255
        except Exception as e:
            r.error(f"{k}: '{n}' cannot be opened ({e})")
            continue
        h, w = found[k].shape[:2]
        size = max(size, h, w)
        if h & (h - 1) or w & (w - 1): r.warn(f"{k}: {w} x {h} is no power of two")
    if not found:
        r.warn("no pictures in the file")
        return 2048, None
    print("  size  pictures: " + ", ".join(f"{k} {v.shape[1]}x{v.shape[0]}" for k, v in found.items()))
    return size, found


def paint(r, found, geo, size, a):
    pos, tri, uv, *_ = geo
    S = 1024
    q = uv[tri]
    idx, _, _ = atlas.raster((q - np.floor(q.mean(1, keepdims=True))) * S, S)
    m = idx >= 0
    pick = lambda im: im[np.minimum(((np.nonzero(m)[0] + .5) / S * im.shape[0]).astype(int),
            im.shape[0] - 1), np.minimum(((np.nonzero(m)[1] + .5) / S * im.shape[1]).astype(int), im.shape[1] - 1)]
    if not m.any(): return
    metal = pick(found["ORM"])[:, 2] if "ORM" in found else np.zeros(m.sum())
    if "BC" in found:
        c = pick(found["BC"])
        g = c @ np.array([.2126, .7152, .0722])
        dark, white = (g < .10).mean(), (g > .94).mean()
        r.say(dark < .15, f"base colour: {100 * dark:.0f} % darker than 10 % grey, middle {100 * np.median(g):.0f} %",
                f"base colour: {100 * dark:.0f} % darker than 10 % grey: no light can shape it any more")
        r.say(white < .05 or a.clean, f"base colour: {100 * white:.0f} % nearly white",
                f"base colour: {100 * white:.0f} % nearly white: light cannot shape it either (--clean if the style is like that)")
    if "ORM" in found:
        o = pick(found["ORM"])
        half = ((metal > .2) & (metal < .8)).mean()
        r.say(half < .08, f"metal is yes or no nearly everywhere ({100 * half:.1f} % in between)",
                f"{100 * half:.0f} % of the surface is half metal: looks like plastic, allowed only as a thin border")
        ro = o[:, 1]
        print(f"  size  roughness {np.percentile(ro, 5):.2f} .. {np.percentile(ro, 95):.2f}, occlusion {np.percentile(o[:, 0], 5):.2f} .. {np.percentile(o[:, 0], 95):.2f}, metal {100 * (metal > .5).mean():.0f} %")
        r.say(np.ptp(np.percentile(ro, (5, 95))) > .06, "roughness varies", "roughness is one flat value: the surface will look like plastic")
        r.say(o[:, 0].std() > .01, "occlusion present", "occlusion is flat: was it baked?")
    if "N" in found:
        n = pick(found["N"]) * 2 - 1
        l = np.linalg.norm(n, axis=1)
        r.say(abs(np.median(l) - 1) < .05 and np.median(n[:, 2]) > .5, "normal map has the right length and looks outwards",
                f"normal map: length {np.median(l):.2f}, blue {np.median(n[:, 2]):.2f}: not a tangent normal map, or read as colour")
        tilt = np.abs(n[:, :2]).mean()
        if a.clean and tilt <= .004: r.ok("normal map is flat, as a clean style wants it")
        else: r.say(tilt > .004, f"normal map holds detail ({tilt:.3f})", "normal map is flat (--clean if the style is like that)")


def main(argv=None, stop=True):
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument("files", nargs="+")
    q.add_argument("--camera")
    q.add_argument("--footprint")
    q.add_argument("--below", type=float, default=1e9)
    q.add_argument("--open", default="")
    q.add_argument("--names")
    q.add_argument("--grip", action="store_true")
    q.add_argument("--clean", action="store_true")
    q.add_argument("--pivot")
    q.add_argument("--no-ground", action="store_true")
    q.add_argument("--no-floating", action="store_true")
    q.add_argument("--most", type=int)
    a = q.parse_args(blend.signed(argv))
    bad = 0
    for f in a.files:
        r = Report()
        print(f)
        try: m = glbio.read(f)
        except (OSError, ValueError, KeyError) as e:
            r.error(str(e))
            bad += 1
            continue
        size, found = pictures(r, m)
        geo = geometry(r, m, a)
        if geo is not None:
            if all(x.uv is None for x in m.meshes): r.warn("no texture coordinates")
            else:
                charts(r, geo, size, a)
                if found: paint(r, found, geo, size, a)
        print(f"  {'BROKEN' if r.bad else 'usable'}: {r.bad} errors, {r.warned} warnings")
        bad += r.bad
    if stop: sys.exit(1 if bad else 0)
    return bad


if __name__ == "__main__": main()
