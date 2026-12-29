"""Do the painted views of one figure or object agree with each other, and can it be built from them?

    python turnaround_check.py art/hero                        one set: front/back/left/right.png (any of them may be missing)
    python turnaround_check.py art/hero art/villain --sheet check.png
    python turnaround_check.py art/cast/* --json check.json    many sets, a table at the end

A set is a folder with pictures named front, back, left, right (png, jpg, webp), best painted on ONE flat colour or with
real transparency. A smooth backdrop (vignette, halo, floor shadow) is modelled and taken away first; a view in which the
figure still cannot be told from the backdrop is named and left out, because its numbers would be invented.
"left" is the figure's own left side. Lengths are in % of the figure's height, so picture size does not matter.

What it measures      flat background, cropped edges, height per view, outline front/back and left/right (mirrored on
                      each other), where the same colour band sits in each view, daylight under arms and between legs,
                      symmetry, lean of the side views.
What it cannot see    a back view that is only the front again (it gets the best numbers of all), a wrong number of
                      fingers, a badge in two places, a hidden joint, a cloth that has no edge.
                      So look at the sheet as well: red = only the first picture has it, blue = only the second.
How exact             height and outline about 1 % on a flat colour, up to 3 % where a floor shadow had to be taken away.
                      The colour bands compare the mean colour of each row, and a face, a visor or an arm that only one
                      view shows moves them: faultless made-up sets read 2 to 4 %. Up to 5 % means nothing, above it means
                      "measure this belt or hem yourself on the yellow lines of the sheet".

Needs numpy, Pillow, scipy. Writes nothing except the files you name.
"""
import argparse, glob, json, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

VIEWS, EXT, H = ("front", "back", "left", "right"), (".png", ".jpg", ".jpeg", ".webp"), 600   # H: working height of a figure
LIMIT = dict(background=6.0, height=3.0, outline=82.0, band=5.0, armpit=8.0, legs=8.0, margin=0.5, lean=6.0)


def lab(rgb):
    """sRGB 0..255 to CIE Lab, so that a distance means roughly the same everywhere."""
    c = np.asarray(rgb, np.float32) / 255
    c = np.where(c > .04045, ((c + .055) / 1.055) ** 2.4, c / 12.92)
    x = c @ np.array([[.4124, .2126, .0193], [.3576, .7152, .1192], [.1805, .0722, .9505]], np.float32) / np.array([.9505, 1, 1.089], np.float32)
    f = np.where(x > .008856, np.cbrt(x), 7.787 * x + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


class NoFigure(ValueError): """The figure cannot be told from the backdrop; anything measured on it would be invented."""


def on_edge(L, m):
    """Share of the outline of m where the colour really changes. A true outline has nearly 1, an invented one far less."""
    inner, outer = nd.binary_erosion(m, iterations=2), ~nd.binary_dilation(m, iterations=2); line = m & ~nd.binary_erosion(m, border_value=1)
    mean = lambda z: np.stack([nd.uniform_filter(L[..., c] * z, 9) for c in range(3)], -1) / np.maximum(nd.uniform_filter(z.astype(np.float32), 9), 1e-4)[..., None]
    return float((np.linalg.norm(mean(inner) - mean(outer), axis=-1)[line] > 6).mean()) if line.any() else 0.


def from_the_rim(L):
    """Everything one reaches from the rim without crossing an edge or painted grain; which pixels are calm; how rough the rim is
    (0 to 0.7 for smooth and slightly grainy backdrops, 1.5 and more for a scene with things in it)."""
    h, w = L.shape[:2]; g = np.sqrt(sum(nd.gaussian_gradient_magnitude(L[..., c], 1.2) ** 2 for c in range(3)))
    rim = np.ones((h, w), bool); e = max(3, round(.02 * min(h, w))); rim[e:-e, e:-e] = False
    rough = float(np.percentile(g[rim], 75)); calm = g < np.clip(3 * rough, .9, 2.5)
    q, _ = nd.label(nd.binary_erosion(calm, iterations=2, border_value=1)); touch = np.unique(q[rim & (q > 0)])
    back = nd.binary_dilation(np.isin(q, touch) & (q > 0), iterations=2) & calm
    return back, calm, rough


def smooth_backdrop(L, tol):
    """For a backdrop that is not one colour (vignette, halo round a lamp, floor shadow). Returns the figure's mask, the
    backdrop's colour at each pixel, and how rough the rim is."""
    h, w = L.shape[:2]; back, calm, rough = from_the_rim(L)
    # The backdrop's colour, carried on under the figure: near the figure from its neighbours (follows a halo), and once as a
    # smooth surface over the whole picture (follows a vignette, also between the legs, where no neighbour is known).
    z = max(1, min(h, w) // 250); sm, k = L[::z, ::z], back[::z, ::z].astype(np.float32); yy, xx = np.mgrid[0:h, 0:w]; x, y = xx / w - .5, yy / h - .5
    near = None
    for t in (40, 14, 5, 2):
        n = nd.gaussian_filter(k, t); v = np.stack([nd.gaussian_filter(sm[..., c] * k, t) for c in range(3)], -1) / np.maximum(n, 1e-6)[..., None]
        q = np.clip(n / .15, 0, 1)[..., None]; near = v if near is None else near * (1 - q) + v * q
    bg = np.stack([np.asarray(Image.fromarray(near[..., c].astype(np.float32)).resize((w, h), Image.BILINEAR)) for c in range(3)], -1)
    T = np.stack([x ** i * y ** j for i in range(5) for j in range(5 - i)], -1); use = back[::z, ::z]; A, b = T[::z, ::z], sm
    for _ in range(4): c, *_ = np.linalg.lstsq(A[use], b[use], rcond=None); d = np.linalg.norm(A @ c - b, axis=-1); use = back[::z, ::z] & (d < max(1.5, 2 * np.median(d[use])))
    d = np.linalg.norm(L - bg, axis=-1); far = np.linalg.norm(L - T @ c, axis=-1)
    m = ~back & ((d > .5 * tol) | (nd.distance_transform_edt(~back) > 5))
    q, n = nd.label(~m)                                              # closed gaps (arm on the hip): calm and in the backdrop's colour
    for i, s in enumerate(nd.find_objects(q), 1):
        if s is not None and not (q[s] == i)[np.ix_(*[[0, -1]] * 2)].any() and (q[s] == i).sum() < 1e-3 * m.sum(): m[s] |= q[s] == i
    gap, n = nd.label(nd.binary_opening(m & calm & (np.minimum(d, far) < .6 * tol), iterations=5)); area = nd.sum(gap > 0, gap, range(1, n + 1)) if n else []
    for i in 1 + np.flatnonzero(np.asarray(area) > 2e-3 * m.sum()):
        z = nd.binary_dilation(gap == i, iterations=3)
        if on_edge(L, z) > .6: m &= ~z; bg = np.where(z[..., None], T @ c, bg)      # else: a part of the figure in the backdrop's colour
    # A floor shadow with a firm edge is still there. Unlike a shoe it has the backdrop's hue, is darker, and is reached from the
    # backdrop in small steps of colour, never over an edge.
    rows = np.flatnonzero(m.any(1))
    if len(rows):
        top = max(0, rows[-1] - round(.09 * (rows[-1] - rows[0]))); Z, B, M = L[top:], bg[top:], m[top:]; e = Z - B
        ok = (e[..., 0] < 1) & (np.hypot(e[..., 1], e[..., 2]) < 4 + .15 * np.linalg.norm(B[..., 1:], axis=-1) - .1 * e[..., 0]); free = ~M
        for _ in range(3):
            for ax, step in ((0, 1), (1, 1), (1, -1), (0, -1)):
                z, f, o = (np.moveaxis(q, ax, 0)[::step] for q in (Z, free, ok)); f = f.copy(); jump = np.linalg.norm(np.diff(z, axis=0), axis=-1)
                for y in range(1, len(f)): f[y] |= f[y - 1] & o[y] & (jump[y - 1] < 3.5)
                free = np.moveaxis(f[::step], 0, ax)
        M = M & ~free; M &= ~(ok & ~nd.binary_opening(M, np.ones((max(3, round(.018 * h)), 1), bool)))         # its dark core: a flat strip between the shoes
        m[top:] = M; q, n = nd.label(m)
        if n > 1:                                                    # and a scrap of it that lies alone at the feet
            size = nd.sum(m, q, range(1, n + 1)); big = int(np.argmax(size)); foot = nd.find_objects(q)[big][0].stop
            for i, s in enumerate(nd.find_objects(q)):
                z = q[s] == i + 1
                if i != big and s[0].start > foot - .06 * h and size[i] < .03 * size[big] and np.hypot(*(L[s] - bg[s])[z].mean(0)[1:]) < 5: m[s] &= ~z
    return m, bg, rough


def cut_out(im, tol):
    """Tells the figure from the backdrop. Returns mask, backdrop colour (Lab), and whether the result can be trusted."""
    a = im.convert("RGBA"); al = np.asarray(a)[..., 3]; h, w = al.shape
    if (al < 128).mean() > .05: return dict(mask=al > 127, back=None, spread=0., how="transparent", why="")
    L = lab(np.asarray(im.convert("RGB"))); e = max(2, round(.015 * min(h, w)))
    edge = np.concatenate([L[:e].reshape(-1, 3), L[:, :e].reshape(-1, 3), L[:, -e:].reshape(-1, 3), L[-e:].reshape(-1, 3)])
    bg = np.median(edge, 0); spread = float(np.percentile(np.linalg.norm(edge - bg, axis=-1), 95)); r = None
    for how in ("flat", "smooth"):
        if how == "flat":
            if spread > LIMIT["background"]: continue
            back = np.broadcast_to(bg, L.shape); d = np.linalg.norm(L - bg, axis=-1); m = nd.binary_opening(d > tol, iterations=1)
        else: m, back, rough = smooth_backdrop(L, tol); m = nd.binary_opening(m, iterations=1); d = np.linalg.norm(L - back, axis=-1)
        q, n = nd.label(m)
        if not n: r = r or dict(mask=m, back=back, spread=spread, how=how, why="nothing stands out from the backdrop"); continue
        size = nd.sum(m, q, range(1, n + 1)); m = np.isin(q, 1 + np.flatnonzero(size > .002 * size.max()))
        if how == "flat":                                            # holes: real daylight is as flat as the background, a grey patch on the figure is not
            holes, n = nd.label(~m); rim = set(np.unique(np.r_[holes[0], holes[-1], holes[:, 0], holes[:, -1]]))
            for i, s in enumerate(nd.find_objects(holes), 1):
                if i in rim or s is None: continue
                z = holes[s] == i
                if z.sum() < 2e-4 * m.sum() or np.median(d[s][z]) > .6 * tol: m[s] |= z
            reach, calm, _ = from_the_rim(L); q, n = nd.label(nd.binary_opening(~reach & ~m, iterations=3))      # a grey helmet on a grey backdrop: its grain or edge gives it away
            for i, s in enumerate(nd.find_objects(q), 1):
                z = q[s] == i
                if z.sum() > 2e-3 * m.sum() and calm[s][z].mean() < .5: m |= nd.binary_dilation(q == i, iterations=2) & ~reach
        crisp = on_edge(L, m)
        rimshare = float(np.concatenate([m[0], m[-1], m[:, 0], m[:, -1]]).mean()); why = ""; solid = nd.binary_opening(m, iterations=max(1, h // 300)).sum() / m.sum()
        if how == "smooth" and rough > 1.5: why = "the backdrop is a scene, not a smooth surface"
        elif crisp < .75: why = f"{100 - 100 * crisp:.0f}% of the outline found lies on no visible edge"
        elif m.mean() > .8 or (how == "smooth" and rimshare > .02): why = "what was found runs into the edge of the picture"
        elif solid < .85 or size.max() < .5 * size.sum(): why = "only scraps stand out from the backdrop"     # real figures: 0.98 and more
        r = dict(mask=m, back=back, spread=spread, how=how, why=why, crisp=crisp)
        if not why: break
    return r


def load(path, tol):
    """One picture: outline, colours, and what is wrong with the picture itself."""
    im = Image.open(path); k = min(1.0, 1200 / im.height); im = im.convert("RGBA").resize((max(8, round(im.width * k)), round(im.height * k)), Image.LANCZOS)
    c = cut_out(im, tol); m, back = c["mask"], c["back"]
    flat = Image.new("RGBA", im.size, (128, 128, 128, 255)); flat.alpha_composite(im); im = flat.convert("RGB"); L = lab(np.asarray(im)); h, w = m.shape
    if c["why"]: raise NoFigure(c["why"])
    ys, xs = np.flatnonzero(m.any(1)), np.flatnonzero(m.any(0)); y0, y1, x0, x1 = ys[0], ys[-1] + 1, xs[0], xs[-1] + 1
    out = dict(path=path, picture=(im.width, im.height), height=100 * (y1 - y0) / h, spread=c["spread"], how=c["how"], shadow=0., margin=100 * min(y0, h - y1, x0, w - x1) / h)
    if back is not None:                                             # darker beside the feet than the backdrop is higher up in the same columns
        z = nd.binary_erosion(~m, iterations=4); feet = slice(max(0, y1 - round(.05 * (y1 - y0))), min(h, y1 + round(.02 * (y1 - y0)))); base = np.median(L[..., 0][z & (np.arange(h)[:, None] > y0) & (np.arange(h)[:, None] < y0 + .8 * (y1 - y0))]) if z.any() else 0
        side = (np.arange(w) > x0 - .25 * (x1 - x0)) & (np.arange(w) < x1 + .25 * (x1 - x0)); q = z[feet] & side; l = L[..., 0][feet]
        rim = np.median(np.r_[L[feet][:, :max(3, w // 60), 0].ravel(), L[feet][:, -max(3, w // 60):, 0].ravel()]); out["shadow"] = 100 * float((l[q] < min(base, rim) - 2.5).mean()) if q.any() else 0.
    s = H / (y1 - y0); W = max(4, round((x1 - x0) * s)); box = (int(x0), int(y0), int(x1), int(y1))
    out["mask"] = np.asarray(Image.fromarray((m * 255).astype("u1")).resize((W, H), Image.BILINEAR, box=box)) > 127
    out["rgb"] = np.asarray(im.resize((W, H), Image.LANCZOS, box=box)); out["lab"] = lab(out["rgb"])
    return out


def axis(m):
    """Middle of the figure: median column of the upper half, which arms and capes disturb least."""
    c = np.nonzero(m[: H // 2])[1]; return float(np.median(c)) if len(c) else m.shape[1] / 2


def lay(v, mirror=False, width=None, shift=0.):
    """Outline and colours on a common canvas, middle on middle."""
    m, c = (v["mask"][:, ::-1], v["lab"][:, ::-1]) if mirror else (v["mask"], v["lab"])
    W = width or 2 * H; o = round(W / 2 - axis(m) + shift); M = np.zeros((H, W), bool); C = np.zeros((H, W, 3), np.float32)
    a, b = max(0, o), min(W, o + m.shape[1]); M[:, a:b], C[:, a:b] = m[:, a - o:b - o], c[:, a - o:b - o]
    return M, C


def overlap(p, q, mirror=True):
    """Best agreement of two outlines in %, after a small sideways search, and how the colours agree there."""
    A, CA = lay(p); best = None
    for s in range(-40, 41, 4):
        B, CB = lay(q, mirror, shift=s); i = 100 * (A & B).sum() / (A | B).sum()
        if best is None or i > best[0]: best = (float(i), A, B, CA, CB)
    return best


def bands(p, q):
    """The same stretch of colour and width, how far up or down is it in the other view? % of the height, + = lower in q."""
    def prof(v):
        m, c = v["mask"], v["lab"]; n = np.maximum(m.sum(1), 1)[:, None]
        return nd.gaussian_filter1d((c * m[..., None]).sum(1) / n, 2, axis=0)
    a, b = prof(p)[::3], prof(q)[::3]; n = len(a); cost = np.linalg.norm(a[:, None] - b[None], axis=-1); r = n // 6
    D = np.full((n + 1, n + 1), 1e9); D[0, 0] = 0
    for i in range(1, n + 1):
        for j in range(max(1, i - r), min(n, i + r) + 1):
            D[i, j] = cost[i - 1, j - 1] + min(D[i - 1, j - 1], D[i - 1, j] + 1.2, D[i, j - 1] + 1.2)
    i = j = n; path = []
    while i and j:
        path.append((i, j)); k = np.argmin([D[i - 1, j - 1], D[i - 1, j] + 1.2, D[i, j - 1] + 1.2]); i, j = (i - 1, j - 1) if k == 0 else (i - 1, j) if k == 1 else (i, j - 1)
    s = np.array([(j - i) * 100 / n for i, j in path]); t = np.array([100 * i / n for i, _ in path])
    rows = [(f"{lo}-{lo + 20}% from the top", float(np.median(s[(t >= lo) & (t < lo + 20)]))) for lo in range(0, 100, 20) if ((t >= lo) & (t < lo + 20)).any()]
    return float(np.percentile(np.abs(s), 90)), rows


def runs(row, least=3):
    e = np.flatnonzero(np.diff(np.r_[0, row.astype(np.int8), 0])); r = [(a, b) for a, b in zip(e[::2], e[1::2]) if b - a >= least]
    out = []
    for a, b in r:
        if out and a - out[-1][1] < least: out[-1] = (out[-1][0], b)
        else: out.append((a, b))
    return out


def daylight(m):
    """Widest strip of background between arm and body on each side, and the share of the height with air between the
    legs. The width tells a good pose from a poor one, the length of the strip does not."""
    x = axis(m); arm = [0, 0]; leg = 0
    for y in range(round(.18 * H), round(.62 * H)):
        r = runs(m[y]); mid = [i for i, (a, b) in enumerate(r) if a <= x <= b]
        if mid:
            i = mid[0]
            if i > 0: arm[0] = max(arm[0], r[i][0] - r[i - 1][1])
            if i < len(r) - 1: arm[1] = max(arm[1], r[i + 1][0] - r[i][1])
    for y in range(round(.55 * H), round(.97 * H)): leg += len(runs(m[y])) > 1 and not m[y, int(np.clip(x, 0, m.shape[1] - 1))]
    return 100 * float(arm[0]) / H, 100 * float(arm[1]) / H, 100 * leg / H


def lean(m):
    """Side view: how far the head stands in front of or behind the middle of the feet."""
    c = lambda a, b: np.nonzero(m[round(a * H):round(b * H)])[1].mean()
    return float(100 * (c(.02, .12) - c(.94, 1.)) / H)


def check(folder, a):
    v, lost = {}, {}
    for n in VIEWS:
        f = next((os.path.join(folder, n + e) for e in EXT if os.path.exists(os.path.join(folder, n + e))), None)
        if f:
            try: v[n] = load(f, a.tolerance)
            except NoFigure as e: lost[n] = str(e)
    if not v and not lost: raise ValueError(f"{folder}: no picture called front, back, left or right")
    r, bad = dict(set=folder, views=sorted(v), not_measured=lost), []
    for n, why in lost.items(): bad.append(f"{n}: NOT MEASURED, the figure cannot be told from the backdrop ({why}). Every number here is without this view. Order it on one flat colour, or cut it out by hand and save it with transparency")
    if not v: r.update(points=bad, _pics=[], _v={}); return r
    for n, p in v.items():
        if p["how"] == "smooth": bad.append(f"{n}: the backdrop is not one flat colour ({p['spread']:.1f}, wanted under {LIMIT['background']:.0f}); it was modelled and taken away, look at the outline on the sheet before you believe the numbers")
        if p["margin"] < LIMIT["margin"]: bad.append(f"{n}: the figure touches or nearly touches the edge ({max(0, p['margin']):.1f}% air)")
        if p["shadow"] > 10: bad.append(f"{n}: something dark on the floor beside the feet, a shadow becomes geometry")
    hs = {n: p["height"] for n, p in v.items()}; r["height"] = {n: round(x, 1) for n, x in hs.items()}
    base = hs.get("front", next(iter(hs.values()))); r["height_off"] = round(max(abs(100 * x / base - 100) for x in hs.values()), 1) if len(hs) > 1 else None
    if (r["height_off"] or 0) > LIMIT["height"]: bad.append("the figure is not drawn equally tall: " + ", ".join(f"{n} {x:.0f}%" for n, x in hs.items()) + " of the picture; scale before you compare")
    r["pairs"], pics = {}, []
    for p, q, need in (("front", "back", True), ("left", "right", True)):
        if p in v and q in v:
            i, A, B, *_ = overlap(v[p], v[q]); r["pairs"][f"{p}/{q}"] = round(i, 1); pics.append((f"{p} / {q} mirrored: {i:.0f}%", A, B))
            if i < LIMIT["outline"]: bad.append(f"{p} and {q} (mirrored) share only {i:.0f}% of their outline, wanted {LIMIT['outline']:.0f}%; decide which one wins")
    r["band_shift"] = {}
    for q in ("back", "left", "right"):
        if "front" in v and q in v:
            worst, rows = bands(v["front"], v[q]); r["band_shift"][q] = round(worst, 1); r.setdefault("bands", {})[q] = [(t, round(x, 1)) for t, x in rows]
            if worst > LIMIT["band"]:                                     # below that it is the error of the method
                t, x = max(rows, key=lambda z: abs(z[1])); bad.append(f"{q}: colour bands sit up to {worst:.0f}% of the height away from the front view" + (f", most at {t} ({x:+.0f}%, + is lower)" if abs(x) >= 1 else ""))
    if "front" in v:
        f = v["front"]; s, *_ = overlap(f, f); r["symmetry"] = round(s, 1)
        if not a.object:
            l, rr, g = daylight(f["mask"]); r["daylight"] = dict(arm_gap_picture_left=round(l, 1), arm_gap_picture_right=round(rr, 1), legs=round(g, 1))
            if min(l, rr) < LIMIT["armpit"]: bad.append(f"front: the arms are too close to the body, the widest gap is {l:.0f}% and {rr:.0f}% of the height, wanted {LIMIT['armpit']:.0f}%")
            if g < LIMIT["legs"]: bad.append(f"front: too little daylight between the legs ({g:.0f}%, wanted {LIMIT['legs']:.0f}%); fine for a robe that you build as a robe")
    if not a.object and "left" in v and "right" in v:
        l, q = lean(v["left"]["mask"]), -lean(v["right"]["mask"]); r["lean"] = dict(left=round(l, 1), right_mirrored=round(q, 1))
        if abs(l - q) > LIMIT["lean"]: bad.append(f"left and right lean differently: head to feet {l:+.0f}% against {q:+.0f}%")
    r["points"] = bad; r["_pics"], r["_v"] = pics, v
    return r


def sheet(rs, out):
    rows = []
    for r in rs:
        tiles = []
        for n in VIEWS:
            if n not in r["_v"]:
                f = r["not_measured"].get(n) and next(os.path.join(r["set"], n + e) for e in EXT if os.path.exists(os.path.join(r["set"], n + e)))
                if f: t = Image.open(f).convert("RGB"); t = t.resize((max(60, round(t.width * H / t.height)), H)); ImageDraw.Draw(t).line([(0, 0), t.size], fill=(230, 60, 50), width=4); tiles.append((n + ": NOT MEASURED", t))
                continue
            p = r["_v"][n]; q = p["rgb"].copy(); q[~p["mask"]] = q[~p["mask"]] // 2; t = Image.fromarray(q); d = ImageDraw.Draw(t)       # what was taken for backdrop is darker
            for k in range(0, 100, 10): d.line([(0, k * H // 100), (t.width, k * H // 100)], fill=(255, 220, 0) if k % 50 == 0 else (120, 120, 60))
            tiles.append((n, t))
        for title, A, B in r["_pics"]:
            c = np.full((*A.shape, 3), 40, "u1"); c[A & B] = 150; c[A & ~B] = (230, 60, 50); c[B & ~A] = (60, 120, 240)
            x = np.flatnonzero((A | B).any(0)); tiles.append((title, Image.fromarray(c[:, x[0]:x[-1] + 1])))
        im = Image.new("RGB", (sum(t.width + 14 for _, t in tiles) + 14, H + 34), (70, 70, 70)); d = ImageDraw.Draw(im); x = 14
        for title, t in tiles: im.paste(t, (x, 26)); d.text((x, 8), title, fill=(255, 255, 255)); x += t.width + 14
        d.text((14, 0), os.path.basename(os.path.normpath(r["set"])), fill=(255, 220, 0)); rows.append(im)
    s = Image.new("RGB", (max(i.width for i in rows), sum(i.height for i in rows)), (70, 70, 70)); y = 0
    for i in rows: s.paste(i, (0, y)); y += i.height
    s.save(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sets", nargs="+", help="folders with front/back/left/right pictures")
    ap.add_argument("--sheet", help="write a picture with all views (what was taken for backdrop is darkened) and the outlines laid on each other"); ap.add_argument("--json", help="write all numbers")
    ap.add_argument("--object", action="store_true", help="no arms and legs: a building, a vehicle, a prop, a weapon")
    ap.add_argument("--tolerance", type=float, default=9, help="colour distance (Lab) from which a pixel belongs to the figure; default 9")
    a = ap.parse_args(); rs = []
    for s in [x for p in a.sets for x in (sorted(glob.glob(p)) or [p])]:
        if not os.path.isdir(s): print(f"{s}: not a folder, skipped"); continue
        try: r = check(s, a)
        except (ValueError, OSError) as e: print(e); continue
        rs.append(r); print(f"\n{s}: views {', '.join(r['views']) or 'none'}" + (f"; NOT MEASURED {', '.join(r['not_measured'])}" if r["not_measured"] else ""))
        print("   " + "; ".join(f"{k} {r[k]}" for k in ("height_off", "pairs", "band_shift", "symmetry", "daylight", "lean") if r.get(k) not in (None, {})))
        for b in r["points"] or ["no objection from the numbers; now look at it"]: print("   - " + b)
    if not rs: sys.exit("nothing to check")
    if a.sheet: sheet(rs, a.sheet); print(f"\nsheet: {a.sheet}")
    lost = sum(len(r["not_measured"]) for r in rs)
    if a.json: json.dump([{k: x for k, x in r.items() if k[0] != "_"} for r in rs], open(a.json, "w", encoding="utf8"), indent=1); print(f"numbers: {a.json}")
    if lost: sys.exit(f"\n{lost} view{'s' * (lost > 1)} could not be measured, see NOT MEASURED above")


if __name__ == "__main__": main()
