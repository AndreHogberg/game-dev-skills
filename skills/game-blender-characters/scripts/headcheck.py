"""headcheck.py MODEL.glb [...] [--parts "head|face|skull"] [--pic OUT.png]     can one look INTO the head, or right THROUGH it?

    python headcheck.py low.glb --pic head.png

Hair, hood and hat hide such holes in every picture from the front: a script that builds the face and ends behind the jaw leaves nothing between jaw and ear.
How: points inside the skull look out in 3,000 directions (not down into the neck). On every ray there must be an OUTER face, one that somebody coming from that side would see;
a game does not draw the inside of a face. Printed is the open area in cm2, and the direction of its largest spot (yaw 0 = front, 90 = the figure's left).
Under 1 cm2 in all is noise on a head of human size (the limit grows and shrinks with the head).
Not a fault: the eye holes of a skull, a hood without a head, a visor. Look at the picture: grey = outer faces, RED = only insides, blue = background; from the largest spot, both sides, behind.
Exit code 1 = open. Needs numpy, scipy, numba, opencv-python."""
import argparse
import re
import sys

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import ConvexHull, Delaunay, cKDTree

sys.dont_write_bytecode = True
from common import camera, merge, nb, read_glb, shot, stop

if nb is None:
    stop("this check needs the Python package numba")


@nb.njit(parallel=True, cache=True)
def _farthest(c, D, A, E1, E2):
    """for every direction: distance of the farthest face that looks away from c, -1 = none"""
    o = np.full(len(D), -1.)
    for i in nb.prange(len(D)):
        d0, d1, d2 = D[i]
        for t in range(len(A)):
            a, b, e, f, g, h = E1[t, 0], E1[t, 1], E1[t, 2], E2[t, 0], E2[t, 1], E2[t, 2]
            p0, p1, p2 = d1 * h - d2 * g, d2 * f - d0 * h, d0 * g - d1 * f
            k = a * p0 + b * p1 + e * p2
            if k > -1e-14:                                                           # this face looks towards c
                continue
            s0, s1, s2 = c[0] - A[t, 0], c[1] - A[t, 1], c[2] - A[t, 2]
            u = (s0 * p0 + s1 * p1 + s2 * p2) / k
            if u < -1e-4 or u > 1.0001:
                continue
            q0, q1, q2 = s1 * e - s2 * b, s2 * a - s0 * e, s0 * b - s1 * a
            v = (d0 * q0 + d1 * q1 + d2 * q2) / k
            if v < -1e-4 or u + v > 1.0001:
                continue
            r = (f * q0 + g * q1 + h * q2) / k
            if r > o[i]:
                o[i] = r
    return o


N = 4600
_i = np.arange(N) + .5
_z = 1 - 2 * _i / N
_a = np.pi * (1 + 5 ** .5) * _i
BALL = np.stack([np.sqrt(1 - _z * _z) * np.cos(_a), np.sqrt(1 - _z * _z) * np.sin(_a), _z], 1)
BALL = BALL[BALL[:, 2] > -.50]


def check(parts, names):
    """-> dict(area cm2, spot cm2, yaw, pitch, middle, radius, how) or None when there is no closed skull at all"""
    whole = merge(parts)
    v, f = whole.v.astype(float), whole.f
    head = [p for p in parts if re.search(names, p.name) and not re.search("hair|horn|eye|beard|hood|helm|hat|teeth", p.name)]
    if head:
        q, how = np.concatenate([p.v for p in head]).astype(float), "/".join(p.name for p in head)
    else:
        q, how = v[v[:, 2] > v[:, 2].max() - .13 * np.ptp(v[:, 2])], "top of the figure, no part is called like that"
    if len(q) < 20:
        return None
    lo, hi = q.min(0), q.max(0)
    g = np.stack(np.meshgrid(*[np.linspace(a, b, 26) for a, b in zip(lo, hi)], indexing="ij"), -1).reshape(-1, 3)
    g = g[Delaunay(q[ConvexHull(q).vertices]).find_simplex(g) >= 0]
    far = cKDTree(v).query(g)[0]
    near = np.linalg.norm(v[f].mean(1) - (lo + hi) / 2, axis=1) < 4 * np.ptp(q, axis=0).max()
    A = v[f[near, 0]]
    E1, E2 = v[f[near, 1]] - A, v[f[near, 2]] - A
    eyes = []                                                                        # points as far from every surface as possible, that are really inside
    for i in np.argsort(-far)[:900]:
        if any(np.linalg.norm(g[i] - c[0]) < .55 * c[1] for c in eyes) or (eyes and far[i] < .35 * eyes[0][1]):
            continue
        r = _farthest(g[i], BALL, A, E1, E2)
        if (r >= 0).mean() >= .88:                                                   # a place under the brim of a hat is not inside a skull
            eyes.append((g[i], max(far[i], .1 * np.ptp(q, axis=0).max()), r))
        if len(eyes) == 6:
            break
    best = None
    for c, R, r in eyes:
        gap = r < 0
        mid = min(float(np.median(r[~gap])), 2.2 * R)
        unit = 4 * np.pi / N * mid ** 2 * 1e4
        m, big = np.array([0, -1., 0]), 0.
        if gap.any():
            D = BALL[gap]
            p = np.array(list(cKDTree(D).query_pairs(.075)) or np.empty((0, 2), int)).reshape(-1, 2)
            lab = connected_components(coo_matrix((np.ones(len(p)), (p[:, 0], p[:, 1])), (len(D),) * 2), directed=False)[1]
            k = np.bincount(lab)
            m, big = D[lab == k.argmax()].mean(0), k.max() * unit
        x = dict(area=gap.sum() * unit, spot=big, yaw=float(np.degrees(np.arctan2(m[0], -m[1]))) % 360, pitch=float(np.degrees(np.arctan2(m[2], np.hypot(m[0], m[1])))), middle=c, radius=mid, how=how,
                 limit=(mid / .10) ** 2)
        if best is None or x["area"] > best["area"]:
            best = x
    return best


def picture(parts, b):
    import cv2
    p = merge(parts)
    v = p.v.astype(float)
    n = np.cross(v[p.f[:, 1]] - v[p.f[:, 0]], v[p.f[:, 2]] - v[p.f[:, 0]])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-15)
    row = []
    for yaw, pitch in ((b["yaw"], b["pitch"]), (90, 5), (270, 5), (140, 15), (220, 15)):
        d = camera(yaw, pitch)[0]
        front = np.flatnonzero(n @ d > 0)
        q = type(p)(p.name, p.v, p.f[front])
        t = shot(q, yaw, pitch, b["middle"], 4.2 * b["radius"], 300)[0]
        every = shot(p, yaw, pitch, b["middle"], 4.2 * b["radius"], 300)[0]
        img = np.full((300, 300, 3), (.0, .35, .8))
        img[every >= 0] = (.9, 0, .2)
        img[t >= 0] = (.22 + .68 * (n[front] @ d)[t[t >= 0]])[:, None]
        row.append(cv2.putText((img * 255).astype(np.uint8), f"{yaw:.0f},{pitch:.0f}", (6, 18), 0, .5, (255, 255, 0), 1, cv2.LINE_AA))
    return np.hstack(row)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("models", nargs="+"); a.add_argument("--parts", default="head|face|skull"); a.add_argument("--pic")
    o = a.parse_args()
    bad, rows = False, []
    for m in o.models:
        parts = read_glb(m)[0]
        b = check(parts, o.parts)
        if b is None:
            print(f"HEAD {m}: no closed skull found, not judged (give the name of the part with --parts)")
            bad = True
            continue
        opened = b["area"] >= b["limit"]
        bad |= opened
        print(f"HEAD {m}: " + (f"OPEN {b['area']:.1f} cm2, largest spot {b['spot']:.1f} cm2 seen from yaw {b['yaw']:.0f} pitch {b['pitch']:.0f}" if opened else f"closed ({b['area']:.1f} cm2 of {b['limit']:.1f} allowed)") + f"   [{b['how']}]")
        rows.append(picture(parts, b))
    if o.pic and rows:
        import cv2
        if not cv2.imwrite(o.pic, np.vstack(rows)[..., ::-1]):
            stop(f"cannot write {o.pic}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
