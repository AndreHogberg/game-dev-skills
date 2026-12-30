"""uvcheck.py MODEL.glb [--strict head,face] [--size 4096] [--pic uv.png]     faults of the texture sheet that no picture of the clay shows. No Blender, a second or two.

folded     part of an island is upside down or has no area     -> one flat colour and black shade there, no repainting cures it (limits at 4096: 1500 texels on strict parts, 4000 elsewhere)
doubled    two places of the model lie on the same texels      -> scribbles on the face that belong to the ear (connected spot over 400 texels on strict parts, 1000 elsewhere)
stretched  texels much larger than in the rest of the part     -> smeared paint
Judged on triangles (a bent quad hides its fold) and by the size of the connected spot, because the share of the island misleads: .3 % of a large face is a
patch on the forehead that everybody sees, 2 % on the sole of a boot is nothing.
Parts that match --strict (regular expression, default head|face) are judged more strictly. Twins that share a place on purpose (mirrored gloves) are named, not blamed.
Ends with 1 when something is wrong, so a chain can stop before the expensive bake:   python uvcheck.py low.glb || exit 1
Needs numpy, numba, scipy, opencv-python."""
import argparse
import re
import sys

import numpy as np
from scipy.ndimage import label

sys.dont_write_bytecode = True
from common import islands, nb, read_glb, signed_area, stop

if nb is None:
    stop("uvcheck.py needs the Python package numba")


@nb.njit(cache=True)
def _twice(uv, f, n, cap):
    own = np.full((n, n), -1, np.int32)
    hit = np.empty((cap, 4), np.int32)
    k = 0
    size = np.zeros(len(f), np.int64)
    for t in range(len(f)):
        x0, y0 = uv[f[t, 0]]
        x1, y1 = uv[f[t, 1]]
        x2, y2 = uv[f[t, 2]]
        d = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(d) < 1e-9:
            continue
        for j in range(max(0, int(min(y0, y1, y2))), min(n - 1, int(max(y0, y1, y2)) + 1) + 1):
            for i in range(max(0, int(min(x0, x1, x2))), min(n - 1, int(max(x0, x1, x2)) + 1) + 1):
                px, py = i + .5, j + .5
                u = ((x1 - px) * (y2 - py) - (x2 - px) * (y1 - py)) / d
                v = ((x2 - px) * (y0 - py) - (x0 - px) * (y2 - py)) / d
                if u < .03 or v < .03 or 1 - u - v < .03:
                    continue
                size[t] += 1
                if own[j, i] >= 0 and k < cap:
                    hit[k, 0], hit[k, 1], hit[k, 2], hit[k, 3] = own[j, i], t, j, i
                    k += 1
                own[j, i] = t
    return hit[:k], size


def check(parts, n=4096, strict="head|face"):
    """-> faults, notes (lines of text)"""
    bad, note = [], []
    scale = (n / 4096) ** 2
    v = np.concatenate([p.v for p in parts]).astype(float)
    f = np.concatenate([p.f + b for p, b in zip(parts, np.cumsum([0] + [len(p.v) for p in parts]))])
    uv = np.concatenate([p.uv for p in parts]).astype(float)
    part = np.repeat(np.arange(len(parts)), [len(p.f) for p in parts])
    isl = islands(f, len(uv))
    k = isl.max() + 1
    a, real = signed_area(uv, f), np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1) / 2
    solid = real > 1e-12
    total = np.maximum(np.bincount(isl, real, k), 1e-12)
    way = np.sign(np.bincount(isl, np.sign(a) * real, k))
    density = np.bincount(isl, np.abs(a), k) / total
    fold = solid & ((a * way[isl] <= 0) | (np.abs(a) < .03 * density[isl] * real))
    where = v[f].mean(1)
    typical = np.array([np.sum(np.abs(a[part == i])) / max(real[part == i].sum(), 1e-12) for i in range(len(parts))])
    hard = np.array([bool(re.search(strict, p.name)) for p in parts])
    spots = []
    for i in range(k):
        m = isl == i
        s = (fold & m)
        if s.any():
            texel = real[s].sum() * typical[part[m][0]] * n * n                      # what the folded place should have taken
            spots.append((texel, s, part[m][0], real[s].sum() / total[i]))
    for texel, s, o, share in sorted(spots, key=lambda q: -q[0]):
        limit = (1500 if hard[o] else 4000) * scale
        text = f"{parts[o].name}: {texel:.0f} texels folded ({share:.1%} of its island), round {np.average(where[s], 0, real[s]).round(2).tolist()}"
        if texel > limit:
            bad.append("folded    " + text)
        elif texel > limit / 4 and len(note) < 4:
            note.append("small fold " + text)
    hit, size = _twice(uv * n, f, n, 6000000)
    if len(hit):
        cell = np.zeros((n, n), np.uint8)
        cell[hit[:, 2], hit[:, 3]] = 1
        lab = label(cell, np.ones((3, 3)))[0][hit[:, 2], hit[:, 3]]
        area = np.bincount(isl, size, k)
        for g in np.argsort(-np.bincount(lab))[:12]:
            h = hit[lab == g]
            if not len(h) or g == 0:
                continue
            x, y = h[0, 0], h[0, 1]
            limit = (400 if hard[part[x]] or hard[part[y]] else 1000) * scale
            if len(h) <= limit:
                break
            ix, iy = isl[x], isl[y]
            both = np.isin(isl[hit[:, :2]], (ix, iy)).all(1).sum()
            text = f"{len(h)} texels: {parts[part[x]].name} round {where[h[:, 0]].mean(0).round(2).tolist()} and {parts[part[y]].name} round {where[h[:, 1]].mean(0).round(2).tolist()}"
            if ix != iy and both > .6 * max(area[ix], area[iy]):
                line = f"{parts[part[x]].name} and {parts[part[y]].name} share a whole island, on purpose?"
                if line not in note:
                    note.append(line)
            else:
                bad.append("doubled   " + text)
    for o, p in enumerate(parts):
        m = (part == o) & solid & ~fold
        r = np.abs(a[m]) / real[m] / max(typical[o], 1e-15)
        thin = r < 1 / 9                                                             # texels more than three times as long as usual
        if real[m][thin].sum() > .02 * real[m].sum():
            note.append(f"stretched {p.name}: {real[m][thin].sum() / real[m].sum():.1%} of its surface has texels more than 3 times too large, round {np.average(where[m][thin], 0, real[m][thin]).round(2).tolist()}")
    if uv.min() < -1e-3 or uv.max() > 1.001:
        bad.append(f"outside   UVs run from {uv.min():.2f} to {uv.max():.2f}, the sheet from 0 to 1")
    use = np.abs(a).sum() * 100
    note.append(f"{k} islands, {use:.0f} % of the sheet used, {np.sqrt(np.median(typical)) * n / 100:.1f} texels per cm at {n}: " + ", ".join(f"{p.name} {np.sqrt(typical[i]) * n / 100:.0f}" for i, p in enumerate(parts)))
    return bad, note


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("model"); a.add_argument("--strict", default="head|face"); a.add_argument("--size", type=int, default=4096); a.add_argument("--pic")
    o = a.parse_args()
    parts = read_glb(o.model)[0]
    without = [p.name for p in parts if p.uv is None]
    if without:
        stop(f"no UVs on: {', '.join(without)}")
    bad, note = check(parts, o.size, o.strict.replace(",", "|"))
    if o.pic:
        import cv2
        img = np.full((1400, 1400, 3), 34, np.uint8)
        r = np.random.default_rng(3)
        for p in parts:
            c = tuple(int(x) for x in r.integers(90, 235, 3))
            q = (np.c_[p.uv[:, 0], 1 - p.uv[:, 1]] * 1400 * 16).astype(np.int32)
            cv2.fillPoly(img, list(q[p.f]), tuple(x // 3 for x in c), cv2.LINE_8, 4)
            cv2.polylines(img, list(q[p.f]), True, c, 1, cv2.LINE_AA, 4)
        cv2.imwrite(o.pic, img)
    print("UV", o.model, "FAULT" if bad else "clean")
    for x in bad + note:
        print("   ", x)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
