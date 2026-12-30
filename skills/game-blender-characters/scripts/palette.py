"""palette.py: the short way to colour. One tiny texture for the whole village, no sculpt, no unwrapping, no bake.

    python palette.py farmer.glb baker.glb porter.glb --out final/village

Every material colour of all files becomes one COLUMN of a small picture, dark at the bottom, light at the top. Every corner of every triangle is laid on to the column of its colour,
at the height of its light: open sky above it, light from above, darker where another body is near and close to the ground. So folds of form are shaded although there is no baked map.
Writes final/village_BC.png and final/village_<name>.glb: the same parts and joints, all with the same single material (the engine can draw the crowd in one go).
Change a colour: paint over its column, or run it again. A second village: another picture, the same models.

--shade .55     how dark the darkest corner gets (1 = no shading)      --reach .35   how far bodies darken each other, metres
In the engine: filter linear, NO mipmaps, no compression (neighbouring columns run into each other otherwise). uvcheck.py has nothing to say here: every triangle is only a line on the picture, on purpose.
Light lives in the corners: a large flat triangle cannot show a shadow in its middle. Give such places a row of points, or leave them plain. Needs numpy, numba, opencv-python."""
import argparse
import os
import sys

import cv2
import numpy as np

sys.dont_write_bytecode = True
from common import Part, merge, nb, norm, read_glb, smoothstep, stop, vertex_normals, write_glb
from project import lab, rgb

if nb is None:
    stop("palette.py needs the Python package numba")


@nb.njit(parallel=True, cache=False)
def open_sky(P, N, A, E, F, D, reach, floor):
    """share of the sky over each point that nothing within `reach` covers"""
    out = np.empty(len(P))
    for i in nb.prange(len(P)):
        free = 0.
        n = N[i]
        s = -1. if n[2] < -.99999 else 1. / (1. + n[2])
        t = np.array([1 - n[0] * n[0] * s, -n[0] * n[1] * s, -n[0]]) if n[2] > -.99999 else np.array([0., -1., 0.])
        b = np.array([n[1] * t[2] - n[2] * t[1], n[2] * t[0] - n[0] * t[2], n[0] * t[1] - n[1] * t[0]])
        o = P[i] + n * .003
        for k in range(len(D)):
            d = t * D[k, 0] + b * D[k, 1] + n * D[k, 2]
            best = reach
            if d[2] < -1e-6:
                best = min(best, (floor - o[2]) / d[2])
            for j in range(len(A)):
                px, py, pz = d[1] * F[j, 2] - d[2] * F[j, 1], d[2] * F[j, 0] - d[0] * F[j, 2], d[0] * F[j, 1] - d[1] * F[j, 0]
                det = E[j, 0] * px + E[j, 1] * py + E[j, 2] * pz
                if abs(det) < 1e-14:
                    continue
                x, y, z = o[0] - A[j, 0], o[1] - A[j, 1], o[2] - A[j, 2]
                u = (x * px + y * py + z * pz) / det
                if u < 0 or u > 1:
                    continue
                qx, qy, qz = y * E[j, 2] - z * E[j, 1], z * E[j, 0] - x * E[j, 2], x * E[j, 1] - y * E[j, 0]
                v = (d[0] * qx + d[1] * qy + d[2] * qz) / det
                if v < 0 or u + v > 1:
                    continue
                w = (F[j, 0] * qx + F[j, 1] * qy + F[j, 2] * qz) / det
                if 0 < w < best:
                    best = w
            free += max(best, 0.) / reach
        out[i] = free / len(D)
    return out


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("models", nargs="+"); a.add_argument("--out", required=True, help="beginning of the names: final/village")
    a.add_argument("--shade", type=float, default=.55); a.add_argument("--reach", type=float, default=.35); a.add_argument("--rays", type=int, default=64)
    o = a.parse_args()
    files = [(os.path.splitext(os.path.basename(f))[0], *read_glb(f)) for f in o.models]
    colours = {}
    for name, parts, _, _ in files:
        for p in parts:
            for m, c in p.mats:
                c = tuple(round(float(x), 3) for x in c)
                if colours.setdefault(m, c) != c:
                    stop(f"{name}: '{m}' has the colour {c}, in an earlier file {colours[m]}. One name, one colour, or call it something else")
    names = list(colours)
    wide = 8
    side = 64
    while side // wide < len(names):
        side *= 2
    if side > 512:
        stop(f"{len(names)} colours: that is no palette any more")
    t = np.linspace(0, 1, side)[:, None]                                           # 0 dark .. 1 light; the clean colour lies at 3/4
    pic = np.zeros((side, side, 3), np.float32)
    for k, m in enumerate(names):
        c = lab(np.array(colours[m])[None])[0]
        q = np.repeat(c[None], side, 0)
        f = np.where(t < .75, o.shade + (1 - o.shade) * t / .75, 1 + (t - .75) / .25 * .14)[:, 0]
        q[:, 0] = np.minimum(q[:, 0] * f, 98)
        q[:, 1] += 5 * np.clip(.75 - t[:, 0], 0, 1) * min(1, np.hypot(*c[1:]) / 25)     # shadows a little warmer; grey and white stay what they are
        pic[:, k * wide:(k + 1) * wide] = np.clip(rgb(q), 0, 1)[:, None]
    os.makedirs(os.path.dirname(os.path.abspath(o.out)), exist_ok=True)
    bc = o.out + "_BC.png"
    cv2.imwrite(bc, (pic[::-1, :, ::-1] * 255).round().astype(np.uint8))
    g = (np.arange(o.rays) + .5) / o.rays
    w = np.arange(o.rays) * 2.399963
    D = np.stack([np.sqrt(g) * np.cos(w), np.sqrt(g) * np.sin(w), np.sqrt(1 - g)], 1)   # more rays where the light counts most
    for name, parts, points, _ in files:
        p = merge(parts)
        A, E, F = (x.astype(np.float64) for x in (p.v[p.f[:, 0]], p.v[p.f[:, 1]] - p.v[p.f[:, 0]], p.v[p.f[:, 2]] - p.v[p.f[:, 0]]))
        out, seen = [], []
        for q in parts:
            n = vertex_normals(q.v, q.f).astype(np.float64)
            sky = open_sky(q.v.astype(np.float64), n, A, E, F, D, o.reach, float(p.v[:, 2].min()))
            light = sky ** .8 * (.86 + .14 * n[:, 2]) + .10 * smoothstep(n[:, 2], .2, 1.)
            corner = np.stack([q.f.ravel(), np.repeat(q.mat, 3)], 1)
            u, j = np.unique(corner, axis=0, return_inverse=True)                   # a point between two colours becomes two
            at = np.array([names.index(m) for m, _ in q.mats])[u[:, 1]]
            y = np.clip(light[u[:, 0]] * .86, .02, .98)
            seen.append(y)
            uv = np.stack([(at + .5) * wide / side, (.5 + y * (side - 1)) / side], 1)
            out.append(Part(q.name, q.v[u[:, 0]], j.reshape(-1, 3), uv, None, [("village", (.6, .6, .6))], n[u[:, 0]]))
        write_glb(f"{o.out}_{name}.glb", out, points, {"color": bc})
        print(f"{o.out}_{name}.glb: {sum(len(q.f) for q in out)} triangles, {len(out)} parts, {len({m for q in parts for m, _ in q.mats})} colours, light from {np.percentile(np.concatenate(seen), 2):.2f} to {np.percentile(np.concatenate(seen), 98):.2f} of the column")
    print(f"{bc}: {side} x {side}, {len(names)} colours: {', '.join(names)}")


if __name__ == "__main__":
    main()
