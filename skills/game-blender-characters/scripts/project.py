"""project.py GAMEMESH.glb views.json OUT [--sculpt sculpt.glb]     carries the paintings on to the texture sheet of the game mesh. Second to last step, colour.py follows.

    python project.py low.glb work/views.json work/paint --sculpt sculpt.glb --size 2048
    python project.py low.glb work/views.json work/paint --sculpt sculpt.glb --size 4096 --rules colours.json --delight .6

A painting only knows what its camera saw. So every texel asks: do I look towards this camera, is nothing in front of me, is there no edge of an upper layer close by,
does the painting show MY substance here? The best view wins (no even mixing: two paintings never agree, a mix of them is a blur). What no view saw is taken from the mirrored
place or the nearest seen place of the same substance, and marked as unseen.
--sculpt   the dense model: tells the substance (material) of every texel, much finer than the triangles of the game mesh
--delight  0..1: how much of the painted light (bright from above, dark below) is taken out again. The engine lights the figure a second time; .5 to .7 is a good start
--margin   distance to the edge of an upper layer in which a painting is not believed, in metres (default .3 % of the height). Larger where model and painting agree less
--no-match keep the different brightness of the paintings; normally every view is shifted to the colours of the strongest one, substance by substance
--rules    colours.json (see colour.py). Read here: "views": ["front"] = take this substance only from these paintings, "paint": 0 = from none.
           Under "parts" the same for whole parts: {"parts": {"head": {"views": ["front"]}}}: a face made of two paintings has two noses
views.json may hold "weight" per view (default: front 1.6, back 1.3, others 1), "paint": false for a view that is only for measuring, and
"points": [[column, row, x, y, z], ...]: landmarks (eye corner, buckle ...). The painting is bent locally until they fit; for faces 6 to 12 of them are worth more than anything else.
Writes OUT/projected.png, OUT/source.png (which view gave the texel: red front, green back, blue others, black = none, so filled) and OUT/paint.npz for colour.py.
Needs numpy, scipy, numba, opencv-python. 2048: about 1.5 GB and a minute; 4096: about 5 GB."""
import argparse
import json
import os
import sys
import time

import cv2
import numpy as np
from scipy import ndimage as ni
from scipy.spatial import cKDTree

sys.dont_write_bytecode = True
from common import corner_mix, islands, load_views, merge, norm, raster, read_glb, smoothstep, stop, vertex_normals

T0 = time.time()
F = np.float32


def say(*a):
    print(f"{time.time() - T0:5.0f}s", *a, flush=True)


def lab(rgb):
    return cv2.cvtColor(np.asarray(rgb, F).reshape(-1, 1, 3), cv2.COLOR_RGB2LAB)[:, 0]


def rgb(q):
    return np.clip(cv2.cvtColor(np.asarray(q, F).reshape(-1, 1, 3), cv2.COLOR_LAB2RGB)[:, 0], 0, 1)


def pull(img, x, y):
    """bilinear, any number of places (OpenCV takes at most 32767 in a row)"""
    n = 30000
    return np.concatenate([cv2.remap(img, x[i:i + n].astype(F)[None] - .5, y[i:i + n].astype(F)[None] - .5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)[0] for i in range(0, len(x), n)])


def spread(img, mask):
    """fills everything outside the mask with the nearest colour inside, so that no dark lines appear at seams when the texture gets smaller"""
    i = ni.distance_transform_edt(~mask, return_distances=False, return_indices=True)
    return img[i[0], i[1]]


def substances(P, N, part, names, sculpt, low, tri, table):
    """two likeliest substances of every texel and the share of the first: soft borders instead of steps"""
    one, two, share = np.zeros(len(P), np.uint8), np.zeros(len(P), np.uint8), np.ones(len(P), F)
    for k, name in enumerate(names):
        m = np.flatnonzero(part == k)
        s = [q for q in sculpt if q.name.split("__")[0] == name] if sculpt else []
        if not len(m):
            continue
        if not s:
            if sculpt:
                say(f"note: the sculpt has no part '{name}', its substances come from the triangles of the game mesh")
            one[m] = two[m] = table[low.mat[tri[m]]]
            continue
        s = merge(s)
        v = s.v.astype(float)
        ids = np.array([NUMBER[a] for a, _ in s.mats])[s.mat]
        face = norm(np.cross(v[s.f[:, 1]] - v[s.f[:, 0]], v[s.f[:, 2]] - v[s.f[:, 0]]))
        tree = cKDTree(v[s.f].mean(1))
        for c in range(0, len(m), 400000):
            q = m[c:c + 400000]
            d, i = tree.query(P[q], k=10, workers=4)
            w = (np.einsum("nki,ni->nk", face[i], N[q]) > .1) / (d + d[:, :1] * .5 + 1e-5)           # thin cloth: the lining is as near as the outside, but looks the other way
            votes = np.zeros((len(q), len(NUMBER)), F)
            for j in range(w.shape[1]):
                votes[np.arange(len(q)), ids[i[:, j]]] += w[:, j]
            lost = np.flatnonzero(w.sum(1) == 0)                                                       # a coarse face that cuts through a fold may lie right on the lining: search further
            for e in range(0, len(lost), 50000):
                g = lost[e:e + 50000]
                k2 = tree.query(P[q[g]], k=min(400, len(face)), workers=4)[1]
                same = np.einsum("nki,ni->nk", face[k2], N[q[g]]) > .1
                votes[g, ids[k2[np.arange(len(g)), same.argmax(1)]]] = 1                               # none at all looks our way: argmax gives the nearest
            o = np.argsort(-votes, 1)[:, :2] if votes.shape[1] > 1 else np.zeros((len(q), 2), int)
            a, b = votes[np.arange(len(q)), o[:, 0]], votes[np.arange(len(q)), o[:, 1]]
            one[q], two[q], share[q] = o[:, 0], np.where(b > 0, o[:, 1], o[:, 0]), a / np.maximum(a + b, 1e-9)
    return one, two, share


def bend(view, points, P, reach):
    """landmarks: how far the painting shows a point from where the frame expects it, faded out with the distance"""
    q = np.asarray(points, float)
    c, r = view.pixel(q[:, 2:])
    off = q[:, :2] - np.c_[c, r]
    x, y = view.pixel(P)
    at = np.c_[c, r]
    K = np.exp(-((at[:, None] - at[None]) ** 2).sum(-1) / (2 * reach ** 2)) + 1e-3 * np.eye(len(q))
    k = np.linalg.solve(K, off)
    o = np.zeros((len(P), 2))
    for i in range(len(q)):
        o += np.exp(-((x - c[i]) ** 2 + (y - r[i]) ** 2) / (2 * reach ** 2))[:, None] * k[i]
    return x + o[:, 0], y + o[:, 1], np.linalg.norm(off, axis=1)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("model"); a.add_argument("views"); a.add_argument("out"); a.add_argument("--sculpt"); a.add_argument("--size", type=int, default=2048)
    a.add_argument("--margin", type=float); a.add_argument("--delight", type=float, default=0.); a.add_argument("--no-match", action="store_true"); a.add_argument("--rules")
    o = a.parse_args()
    parts = read_glb(o.model)[0]
    if any(p.uv is None for p in parts):
        stop("a part has no UVs: run lowmesh.py first")
    sculpt = read_glb(o.sculpt)[0] if o.sculpt else None
    low = merge(parts)
    names = [p.name for p in parts]
    owner = np.concatenate([np.full(len(p.f), i) for i, p in enumerate(parts)])
    global NUMBER
    kinds = list(dict.fromkeys(m for p in (sculpt or parts) for m in p.mats))
    NUMBER = {}
    for n, c in kinds + list(low.mats):
        NUMBER.setdefault(n, len(NUMBER))
    colour_of = {n: c for n, c in reversed(kinds + list(low.mats))}
    kinds = list(NUMBER)
    rules = dict(substances={}, parts={})
    if o.rules:
        with open(o.rules, encoding="utf8") as h:
            rules.update(json.load(h))
        for k in rules["substances"]:
            if k not in NUMBER:
                stop(f"{o.rules}: no substance is called '{k}', there are {kinds}")
        for k in rules["parts"]:
            if k not in names:
                stop(f"{o.rules}: no part is called '{k}', there are {names}")
    S = o.size
    tri, _, bar = raster(low.uv[:, 0] * S, (1 - low.uv[:, 1]) * S, np.zeros(len(low.v)), low.f, S, S)
    at = np.flatnonzero(tri.ravel() >= 0)
    P = corner_mix(low.v, low.f, tri, bar).astype(F)
    N = norm(corner_mix(vertex_normals(low.v, low.f), low.f, tri, bar)).astype(F)
    tri = tri.ravel()[at]
    part = owner[tri].astype(np.uint8)
    island = islands(low.f, len(low.v))[tri].astype(np.uint16)
    one, two, share = substances(P, N, part, names, sculpt, low, tri, np.array([NUMBER[m[0]] for m in low.mats]))
    tall = float(np.ptp(low.v[:, 2]))
    margin = o.margin or .003 * tall
    say(f"{len(at)} texels, {len(names)} parts, {len(kinds)} substances, margin {margin * 1000:.0f} mm")

    views = [v for v in load_views(o.views).values() if v.paint]
    with open(o.views, encoding="utf8") as h:
        raw = json.load(h)["views"]
    for v in views:
        v.weight = float(raw[v.name].get("weight", 1.6 if abs(v.yaw) < 1 else 1.3 if abs(abs(v.yaw) - 180) < 1 else 1.))
        v.points = raw[v.name].get("points")
    views.sort(key=lambda v: -v.weight)
    eye = merge([type(p)(p.name, p.v, p.f, None, p.mat, p.mats) for p in (sculpt or parts)])                      # what the camera of a painting looks at
    eye_n = vertex_normals(eye.v, eye.f)
    eye_id = np.array([NUMBER[m[0]] for m in eye.mats])[eye.mat]
    colour, best, source, master = np.zeros((len(at), 3), F), np.zeros(len(at), F), np.full(len(at), -1, np.int8), {}
    total = np.zeros(len(at), F)
    for number, v in enumerate(views):
        pic = v.picture()
        inside = pic[..., 3] > 200
        h, w = inside.shape
        inside = cv2.erode(inside.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0                                   # the outermost pixels are half background
        img = spread(pic[..., :3], inside).astype(F) / 255
        x, y = v.pixel(P)
        if v.points:
            x, y, off = bend(v, v.points, P, .06 * tall / v.mpp)
            say(f"{v.name}: {len(off)} landmarks, the frame alone missed them by {np.mean(off):.0f} px, at most {off.max():.0f}")
        # what the model shows this camera: depth, substance, normal
        X, Y = v.pixel(eye.v)
        t, depth, b = raster(X, Y, eye.v @ v.d, eye.f, w, h)
        seen = t >= 0
        kind = np.where(seen, eye_id[np.maximum(t, 0)], 255).astype(np.uint8)
        r = max(int(round(margin / v.mpp)), 1)
        pure = (cv2.erode(kind, np.ones((2 * r + 1,) * 2, np.uint8)) == cv2.dilate(kind, np.ones((2 * r + 1,) * 2, np.uint8))) & inside & seen
        L = lab(img).reshape(h, w, 3)
        look = np.full((h, w, 3), 0, F)
        look[seen] = norm(corner_mix(eye_n, eye.f, t, b)) @ np.c_[v.r, v.u, v.d]
        typical, wide, slope = {}, {}, {}
        for k in range(len(kinds)):
            m = pure & (kind == k)
            if m.sum() < 60:
                continue
            q, n = L[m], look[m]
            typical[k] = np.median(q, 0)
            wide[k] = float(np.percentile(np.linalg.norm(q - typical[k], axis=1), 90))
            if o.delight and m.sum() > 1500:
                A = np.c_[np.ones(len(n)), n[:, :2]]                                                                 # brightness against how far the surface looks sideways and up
                keep = np.ones(len(n), bool)
                for _ in range(3):
                    c = np.linalg.lstsq(A[keep], q[keep, 0], rcond=None)[0]
                    e = np.abs(q[:, 0] - A @ c)
                    keep = e < 2 * np.median(e) + 1e-3
                slope[k] = c[1:]
        # who sees what
        c = N @ v.d
        weight = smoothstep(c, .30, .70)
        weight[pull(inside.astype(F), x, y) < .5] = 0
        z = P @ v.d
        cx, cy, cz = N @ v.r, N @ v.u, np.maximum(c, .2)
        i0, j0 = v.pixel(P)                                                                                          # the model is asked at its own place, the painting at the bent one
        todo = weight > 0
        for k in range(9):
            q = np.flatnonzero(todo)
            if not len(q):
                break
            ang = k * np.pi / 4
            dx, dy = (0, 0) if k == 8 else (np.cos(ang) * margin, np.sin(ang) * margin)
            i, j = np.clip((i0[q] + dx / v.mpp).astype(int), 0, w - 1), np.clip((j0[q] - dy / v.mpp).astype(int), 0, h - 1)
            plane = z[q] - (dx * cx[q] + dy * cy[q]) / cz[q]                                                         # depth this place would have if the surface simply went on
            todo[q[depth[j, i] > plane + .0035 * tall]] = False                                                      # something lies in front of it, here or right beside it
        weight[~todo] = 0
        for key, table, ids in (("substances", rules["substances"], one), ("parts", rules["parts"], part)):
            for k, r_ in table.items():
                if ("views" in r_ and v.name not in r_["views"]) or r_.get("paint", 1) == 0:
                    weight[ids == (NUMBER[k] if key == "substances" else names.index(k))] = 0
        q = np.flatnonzero(weight > 0)
        c = lab(pull(img, x[q], y[q]))
        # is this my substance? near a border the painting may show the neighbour
        clean = pull(pure.astype(F), i0[q], j0[q]) > .5
        refused = np.zeros(len(q), bool)
        for k in np.unique(one[q]):
            if k not in typical or len(typical) < 2:
                continue
            m = (one[q] == k) & ~clean
            own = np.linalg.norm(c[m] - typical[k], axis=1)
            other = np.min([np.linalg.norm(c[m] - t_, axis=1) for j, t_ in typical.items() if j != k], axis=0)
            refused[np.flatnonzero(m)[(own > wide[k]) & (other < .7 * own)]] = True
        weight[q[refused]] = 0
        for k, s in slope.items():
            m = one[q] == k
            n = np.c_[N[q[m]] @ v.r, N[q[m]] @ v.u]
            c[m, 0] -= o.delight * (n @ s).astype(F)
        if not o.no_match:
            for k, t_ in typical.items():
                if k not in master:
                    master[k] = t_
                elif (pure & (kind == k)).sum() > 400:
                    c[one[q] == k] += (master[k] - t_).astype(F)
        g = (weight[q] * v.weight) ** 4
        total[q] += g
        colour[q] += (c - colour[q]) * (g / np.maximum(total[q], 1e-9))[:, None]
        win = g > best[q]
        best[q[win]] = g[win]
        source[q[win & (g > 0)]] = number
        say(f"{v.name}: gives {(source == number).mean() * 100:.0f} % of the sheet, {refused.mean() * 100:.1f} % refused as the neighbour's colour")
    seen = total > (.15 ** 4)
    # nobody saw it: mirrored place or nearest place of the same substance
    rng = np.random.default_rng(1)
    for k in np.unique(one):
        for g in np.unique(part[one == k]):
            m = np.flatnonzero((one == k) & (part == g) & ~seen)
            if not len(m):
                continue
            s = np.flatnonzero((one == k) & (part == g) & seen)
            s = s if len(s) > 30 else np.flatnonzero((one == k) & seen)
            if len(s) < 30:
                colour[m] = lab(np.array(colour_of[kinds[k]])[None])
                continue
            s = rng.choice(s, min(len(s), 80000), replace=False)
            tree = cKDTree(P[s])
            d, i = tree.query(P[m], k=8, workers=4)
            d2, i2 = tree.query(P[m] * [-1, 1, 1], k=8, workers=4)
            use = d2[:, 0] < .5 * d[:, 0]
            d[use], i[use] = d2[use], i2[use]
            w = 1 / (d + 1e-4) ** 2
            colour[m] = (colour[s][i] * w[..., None]).sum(1) / w.sum(1)[:, None]
    os.makedirs(o.out, exist_ok=True)
    flat = np.zeros((S * S, 3), np.uint8)
    flat[at] = np.round(rgb(colour) * 255)
    mask = np.zeros(S * S, bool)
    mask[at] = True
    cv2.imwrite(f"{o.out}/projected.png", spread(flat.reshape(S, S, 3), mask.reshape(S, S))[..., ::-1])
    tint = np.array([(220, 60, 50) if abs(v.yaw) < 1 else (60, 190, 80) if abs(abs(v.yaw) - 180) < 1 else (60, 110, 230) for v in views] + [(15, 15, 15)], np.uint8)
    flat[at] = tint[np.where(seen, source, len(views))]
    cv2.imwrite(f"{o.out}/source.png", spread(flat.reshape(S, S, 3), mask.reshape(S, S))[..., ::-1])
    np.savez(f"{o.out}/paint.npz", size=S, at=at.astype(np.uint32), P=P, N=N.astype(np.float16), part=part, island=island, one=one, two=two, share=share.astype(np.float16), lab=colour.astype(np.float16), seen=seen,
             uv=low.uv, info=json.dumps(dict(parts=names, substances=kinds, tall=tall, colours=[colour_of[k] for k in kinds])))
    say(f"{seen.mean() * 100:.0f} % of the sheet comes from the paintings, the rest is filled -> {o.out}")
    for k, n in enumerate(kinds):
        m = one == k
        if m.any():
            print(f"      {n:12s} {m.mean() * 100:5.1f} % of the sheet, {seen[m].mean() * 100:3.0f} % of it painted")


if __name__ == "__main__":
    main()
