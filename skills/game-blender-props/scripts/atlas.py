"""atlas.py: packs flat charts into one square texture and turns triangles into texels. No Blender needed.

    uv, density = pack(parts, size=2048, pad=6)      # uv per triangle corner, 0..1, v down; density in pixels per metre
    tri, bary = raster(uv * size, size)              # which triangle lies under every texel, and where in it

Charts arrive in metres (Part.uv), so every part gets the same density times its own weight. Needs numpy only, so it also runs in
Blender's own Python."""
import numpy as np


def _tight(tri):
    """turns a chart, (m, 3, 2), so that its box is as small as possible -> turned corners (m * 3, 2). Tries the direction of every
    edge: a long strip then lies exactly along the pixels, which packs well and keeps fine lines clean"""
    q = tri.reshape(-1, 2)
    e = (np.roll(tri, -1, 1) - tri).reshape(-1, 2)
    length = np.linalg.norm(e, axis=1)
    e = e[np.argsort(-length)][:400]
    angles = np.unique(np.r_[0., np.round(np.degrees(np.arctan2(e[:, 1], e[:, 0])) % 90, 2)])
    best = None
    for a in np.radians(angles):
        c, s = np.cos(a), np.sin(a)
        r = q @ np.array([[c, -s], [s, c]])
        w, h = np.ptp(r, axis=0)
        if best is None or w * h < best[0] * .998: best = (w * h, r)
    return best[1]


def _skyline(rects, size):
    """places (w, h) from the bottom up; may turn a rectangle by 90 degrees -> [(x, y, turned)] or None when they do not fit"""
    # pieces of the skyline: x, y, width
    line = [[0, 0, size]]
    out = [None] * len(rects)
    for i in sorted(range(len(rects)), key=lambda i: -max(rects[i])):
        best = None
        for turned in (0, 1):
            w, h = rects[i][::-1] if turned else rects[i]
            for k in range(len(line)):
                x = line[k][0]
                if x + w > size: break
                y = 0
                j = k
                left = w
                while left > 0:
                    y = max(y, line[j][1])
                    left -= line[j][2]
                    j += 1
                if y + h <= size and (best is None or (y + h, x) < best[0]):
                    best = ((y + h, x), x, y, w, h, turned)
        if best is None: return None
        _, x, y, w, h, turned = best
        out[i] = (x, y, turned)
        new = []
        for a, b, c in line:
            if a + c <= x or a >= x + w:
                new.append([a, b, c])
                continue
            if a < x: new.append([a, b, x - a])
            if a + c > x + w: new.append([x + w, b, a + c - x - w])
        new.append([x, y + h, w])
        new.sort()
        line = []
        for s in new:
            if line and line[-1][1] == s[1]: line[-1][2] += s[2]
            else: line.append(s)
    return out


def pack(parts, size=2048, pad=6, most=None):
    """parts need .uv (m, 3, 2) in metres, .chart (m,), .weight, .share, .flipped. most = upper limit for the density in px per metre (nobody needs 3000)"""
    charts = []
    first = {}
    for i, p in enumerate(parts):
        if p.share is not None:
            if p.share in first:
                if len(parts[first[p.share]].tri) != len(p.tri):
                    raise ValueError(f"parts of the share '{p.share}' differ in their number of triangles: only true copies can share, give the odd one a word of its own or none")
                continue
            first[p.share] = i
        for c in np.unique(p.chart):
            k = np.flatnonzero(p.chart == c)
            q = _tight(p.uv[k] * p.weight)
            charts.append((i, k, q - q.min(0)))
    box = np.array([np.ptp(q, axis=0) for _, _, q in charts])
    area = (box[:, 0] * box[:, 1]).sum()
    lo, hi, best = 0., size / np.sqrt(area) * 1.05, None
    hi = min(hi, most) if most else hi
    s = hi
    for _ in range(24):
        place = _skyline([tuple((np.ceil(b * s) + pad).astype(int)) for b in box], size)
        if place: lo, best = s, (s, place)
        else: hi = s
        if best and (hi - lo) / hi < .004: break
        s = (lo + hi) / 2 if best else s * .9
    if best is None: raise ValueError("the charts do not fit: larger texture, fewer charts or smaller pad")
    s, place = best
    uv = [np.zeros((len(p.tri), 3, 2)) for p in parts]
    for (i, k, q), b, (x, y, turned) in zip(charts, box, place):
        r = q * s
        if turned: r = np.c_[b[1] * s - r[:, 1], r[:, 0]]
        # v runs down in the picture
        r = r + (x + pad / 2, y + pad / 2)
        uv[i][k] = (np.c_[r[:, 0], size - r[:, 1]] / size).reshape(-1, 3, 2)
    for i, p in enumerate(parts):
        if p.share is not None and first[p.share] != i:
            a = parts[first[p.share]]
            uv[i] = uv[first[p.share]][:, ::-1].copy() if p.flipped != a.flipped else uv[first[p.share]].copy()
    return uv, s


def raster(px, size):
    """px = (m, 3, 2) corners in pixels -> number of the triangle per texel (-1 = empty), weights of its first two corners, how many triangles claim the texel"""
    idx = np.full((size, size), -1, np.int32)
    bar = np.zeros((size, size, 2), np.float32)
    count = np.zeros((size, size), np.uint8)
    for t, q in enumerate(np.asarray(px, float)):
        (ax, ay), (bx, by), (cx, cy) = q
        d = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
        if abs(d) < 1e-9: continue
        x0, y0 = np.maximum(np.floor(q.min(0) - .5).astype(int), 0)
        x1, y1 = np.minimum(np.ceil(q.max(0) + .5).astype(int), size)
        if x1 <= x0 or y1 <= y0: continue
        x = np.arange(x0, x1) + .5
        y = (np.arange(y0, y1) + .5)[:, None]
        u = ((bx - x) * (cy - y) - (cx - x) * (by - y)) / d
        v = ((cx - x) * (ay - y) - (ax - x) * (cy - y)) / d
        m = (u >= -1e-7) & (v >= -1e-7) & (u + v <= 1 + 1e-7)
        s = np.s_[y0:y1, x0:x1]
        core = (u > 1e-4) & (v > 1e-4) & (u + v < 1 - 1e-4)
        idx[s][m] = t
        bar[s][m] = np.stack([np.broadcast_to(u, m.shape)[m], np.broadcast_to(v, m.shape)[m]], 1)
        count[s] += core
    return idx, bar, count


def nearest(filled):
    """for every texel the row and column of the nearest filled one (jump flooding, right to about a pixel). Use: r, c = nearest(mask); picture = picture[r, c]"""
    h, w = filled.shape
    R, C = np.mgrid[0:h, 0:w].astype(np.int32)
    far = -10 * (h + w)
    r, c = np.where(filled, R, far), np.where(filled, C, far)
    step = 1
    if not filled.any(): return R, C
    while step * 2 < max(h, w): step *= 2
    while step:
        for dy in (-step, 0, step):
            for dx in (-step, 0, step):
                if not (dx or dy): continue
                to = np.s_[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)]
                fr = np.s_[max(0, -dy):h + min(0, -dy), max(0, -dx):w + min(0, -dx)]
                a, b = r[fr], c[fr]
                m = (a - R[to]).astype(np.int64) ** 2 + (b - C[to]).astype(np.int64) ** 2 < (r[to] - R[to]).astype(np.int64) ** 2 + (c[to] - C[to]).astype(np.int64) ** 2
                r[to] = np.where(m, a, r[to])
                c[to] = np.where(m, b, c[to])
        step //= 2
    return r, c


def spread(picture, filled):
    """every empty texel takes the nearest painted one, so that no background bleeds in at the seams or in small mip levels"""
    r, c = nearest(filled)
    return picture[r, c]
