"""pink.py MODEL.glb [...]     the last look before every bake: does the INSIDE of a face show anywhere, is a part inside out, do two layers of cloth fight for the same place?

    python pink.py low.glb                       exit 1 when something shows
    python pink.py poses/*.glb --limit 3         also after pose.py: what opens when she moves?
    python pink.py low.glb --only "coat|belt"    --layers "skirt|apron|belt"  which parts lie on each other as cloth (default: the usual words)

uvcheck.py and headcheck.py say "clean" to an apron whose front and back have changed places; look.py paints it pink, but only for somebody who looks from that side.
  PINK      from 14 sides, 1400 pixels: spots larger than --limit cm2 (1.5 for a figure of human size, it grows with the figure), the part they belong to, and where. Hairlines are left out
  INSIDE    a closed piece with negative volume: all its faces look inwards
  LAYERS    two parts that lie on each other nearer than --gap (5 mm on 1.7 m) plus the sagitta of their corners. A ring of 12 corners cuts 3 % of the radius off between
            two corners, one of 24 less than 1 %; at the same distance from the body they come through each other in turns: a torn edge with black holes. Too near is only reported, coming through each other counts as a fault

Not a fault: openings that are meant to be open (a cuff without a floor, the mouth of a sack). Misses: what no outside view shows, and wrong shading. Needs numpy, scipy, numba, opencv-python."""
import argparse
import re
import sys

sys.dont_write_bytecode = True
import cv2
import numpy as np
from scipy.spatial import cKDTree

from common import camera, inside_out, merge, norm, read_glb, shot, stop, vertex_normals

SIDES = [(y, 0) for y in range(0, 360, 45)] + [(y, 45) for y in (0, 45, 135, 180, 225, 315)]
CLOTH = r"skirt|apron|belt|bib|coat|cape|cloak|robe|vest|collar|scarf|tabard|sash|strap|shirt|sleeve|body|trouser|breeches"


def spots(parts, limit, px=1400):
    p = merge(parts)
    own = np.repeat(np.arange(len(parts)), [len(q.f) for q in parts])
    v = p.v.astype(float)
    g = norm(np.cross(v[p.f[:, 1]] - v[p.f[:, 0]], v[p.f[:, 2]] - v[p.f[:, 0]]))
    lo, hi = v.min(0), v.max(0)
    size, mid = 1.08 * float(np.linalg.norm(hi - lo)), (lo + hi) / 2
    cm2 = (size / px * 100) ** 2
    out = {}
    for yaw, pitch in SIDES:
        d, r, u = camera(yaw, pitch)
        tri = shot(p, yaw, pitch, mid, size, px)[0]
        m = np.zeros(tri.shape, np.uint8)
        on = tri >= 0
        m[on] = g[tri[on]] @ d < -.02
        k, lab, st, c = cv2.connectedComponentsWithStats(m, connectivity=8)
        for i in range(1, k):
            a = st[i, 4] * cm2
            if a < limit or min(st[i, 2], st[i, 3]) < 3:
                continue
            n, q = np.unique(own[tri[lab == i]], return_counts=True)
            at = mid + r * (c[i][0] - px / 2) * size / px - u * (c[i][1] - px / 2) * size / px
            name = parts[n[q.argmax()]].name
            out.setdefault(name, []).append((a, yaw, pitch, at))
    return out


def sample(p, step):
    """points spread over the triangles, with their normals"""
    x = p.v[p.f].astype(float)
    g = np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0])
    area = np.linalg.norm(g, axis=1) / 2
    n = np.maximum(np.ceil(area / step ** 2).astype(int), 1)
    i = np.repeat(np.arange(len(x)), n)
    k = np.concatenate([np.arange(q) for q in n]) + .5
    a, b = (k * .7548776662) % 1, (k * .5698402910) % 1
    a, b = np.where(a + b > 1, 1 - a, a), np.where(a + b > 1, 1 - b, b)
    return x[i, 0] + (x[i, 1] - x[i, 0]) * a[:, None] + (x[i, 2] - x[i, 0]) * b[:, None], norm(g)[i], area[i] / n[i], i


def layers(parts, gap, tall):
    """pairs that lie on each other too near"""
    out = []
    S = {}
    for p in parts:
        q, n, a, i = sample(p, .006 * tall)
        N = vertex_normals(p.v, p.f)[p.f].astype(float)                            # how much a face bends: angle between the normals of its corners
        x = p.v[p.f].astype(float)
        sag = np.zeros(len(p.f))
        for j in range(3):
            l = np.linalg.norm(x[:, j] - x[:, j - 1], axis=1)
            sag = np.maximum(sag, l * np.minimum(np.arccos(np.clip((N[:, j] * N[:, j - 1]).sum(1), -1, 1)), .4) / 8)       # hard edges are no corners of a ring
        S[p.name] = (q, n, a, sag[i])
    names = list(S)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if len(S[a][0]) > len(S[b][0]):
                a_, b_ = b, a
            else:
                a_, b_ = a, b
            (p, n, area, sa), (q, m, _, sb) = S[a_], S[b_]
            d, j = cKDTree(q).query(p, distance_upper_bound=.03 * tall)
            ok = np.isfinite(d)
            if not ok.any():
                continue
            k = j[ok]
            w = p[ok] - q[k]
            same = (n[ok] * m[k]).sum(1) > .85                                     # both look the same way: they lie on each other and do not merely touch
            sign = (w * m[k]).sum(1)
            off = np.abs(sign)
            flat = np.linalg.norm(w - m[k] * (w * m[k]).sum(1)[:, None], axis=1) < .009 * tall
            need = gap + np.maximum(sa[ok], sb[k])
            bad = same & flat & (off < need)
            cm2 = float(area[ok][bad].sum() * 1e4)
            if cm2 > 4 * tall ** 2 and cm2 > .04 * float(area.sum() * 1e4):
                z = p[ok][bad]
                turns = min((sign[bad] > 0).mean(), (sign[bad] < 0).mean())        # now above, now below
                out.append((cm2, a_, b_, float(np.median(off[bad])), float(np.median(need[bad] - gap)), z[np.argmin(np.linalg.norm(z - np.median(z, 0), axis=1))], turns))
    return sorted(out, key=lambda t: -t[0])


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("models", nargs="+"); a.add_argument("--limit", type=float, default=1.5); a.add_argument("--gap", type=float, default=.005)
    a.add_argument("--only", help="regular expression of part names"); a.add_argument("--layers", default=CLOTH, help="regular expression; '' switches this check off")
    o = a.parse_args()
    bad = 0
    for f in o.models:
        parts = [p for p in read_glb(f)[0] if not o.only or re.search(o.only, p.name)]
        if not parts:
            stop(f"{f}: no part matches --only {o.only}")
        tall = float(np.ptp(np.concatenate([p.v[:, 2] for p in parts]))) / 1.7
        n = 0
        for name, s in spots(parts, o.limit * tall ** 2).items():
            q = max(s, key=lambda t: t[0])
            print(f"PINK   {name}: {q[0]:.1f} cm2 seen from {q[1]},{q[2]}, about {', '.join(f'{x:.2f}' for x in q[3])}" + (f"; also from {len(s) - 1} other sides" if len(s) > 1 else ""))
            n += 1
        for p in parts:
            for vol, at in inside_out(p):
                print(f"INSIDE {p.name}: a closed piece of {vol * 1e6:.0f} cm3 at {', '.join(f'{x:.2f}' for x in at)} is inside out: turn its faces round")
                n += 1
        if o.layers:
            for cm2, x, y, off, sag, at, turns in layers([p for p in parts if re.search(o.layers, p.name, re.I)], o.gap * tall, tall):
                print(f"LAYERS {x} and {y}: {off * 1000:.1f} mm apart over {cm2:.0f} cm2, want {o.gap * tall * 1000:.1f} + {sag * 1000:.1f} mm for the corners, about {', '.join(f'{x:.2f}' for x in at)}"
                      + (f". THEY COME THROUGH EACH OTHER ({turns * 100:.0f} % the wrong way round)" if turns > .06 else ""))
                n += turns > .06
        print(f"PINK   {f}: " + (f"{n} faults" if n else "nothing shows its inside"))
        bad += n
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
