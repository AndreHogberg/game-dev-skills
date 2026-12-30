"""overlap.py MODEL.glb views.json [--out check.png] [--fix]     lays the model over every painting and says how well the outlines agree.

    python overlap.py sculpt.glb work/views.json --out check.png

Per view: painting | clay in the same frame | overlay.   red = painted, but the model has nothing there; blue = the model sticks out; yellow line = its outline.
"as framed"  overlap (intersection / union) with the frame in views.json
"best fit"   the same after the painting as a whole was moved and scaled; when it is much better, the frame is wrong and not the model. --fix writes that frame to views.json
Measure against the untouched paintings only. A picture that was bent on to the model compares the model with itself and always says 95 % and more.
Good: 90 % and more in the main view, 85 in the others; the rest is where the paintings contradict each other. Outlines say nothing about faces, folds and depth: look too.
Needs numpy, numba, scipy, opencv-python."""
import argparse
import json
import sys

import cv2
import numpy as np
from scipy.optimize import minimize

sys.dont_write_bytecode = True
from common import load_views, merge, read_glb, shot, stop, vertex_normals
from look import label, render


def iou(a, b):
    return float(np.minimum(a, b).sum() / max(np.maximum(a, b).sum(), 1e-6))


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("model"); a.add_argument("views"); a.add_argument("--out", default="check.png"); a.add_argument("--fix", action="store_true")
    a.add_argument("--px", type=int, default=800)
    o = a.parse_args()
    p = merge(read_glb(o.model)[0])
    n = vertex_normals(p.v, p.f)
    lo, hi = p.v.min(0), p.v.max(0)
    mid, size = (lo + hi) / 2, 1.2 * float((hi - lo).max())
    views, rows, frames, told = load_views(o.views), [], {}, []
    for v in views.values():
        pic = v.picture()
        m = (shot(p, v.yaw, v.pitch, mid, size, o.px)[0] >= 0).astype(np.float32)
        k = o.px * v.mpp / size
        col, row = [float(q[0]) for q in v.pixel(mid[None])]
        frame = lambda t: np.array([[k * t[0], 0, o.px / 2 - k * t[0] * col + t[1]], [0, k * t[0], o.px / 2 - k * t[0] * row + t[2]]], np.float32)
        alpha = pic[..., 3].astype(np.float32) / 255
        lay = lambda t, img, s=1.: cv2.warpAffine(img, frame(t) * s, (int(o.px * s),) * 2, flags=cv2.INTER_AREA if k * s < 1 else cv2.INTER_LINEAR)
        now = iou(lay((1, 0, 0), alpha), m)
        s = .5
        small = cv2.resize(m, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
        soft = cv2.GaussianBlur(alpha, (0, 0), max(.5 / (k * s), .1))
        r = min((minimize(lambda t: 1 - iou(lay((t[0], t[1] * 10, t[2] * 10), soft, s), small), [z, 0, 0], method="Nelder-Mead",
                          options=dict(initial_simplex=[[z, 0, 0], [z * 1.02, 0, 0], [z, .6, 0], [z, 0, .6]], maxiter=160)) for z in (1., .97, 1.03)), key=lambda q: q.fun)
        t = (r.x[0], r.x[1] * 10, r.x[2] * 10)
        best = iou(lay(t, alpha), m)
        use = t if o.fix else (1, 0, 0)
        # the point `mid` has to appear at the column and row that the fit found
        x, h = mid @ v.r, mid @ v.u
        c2, r2 = col - t[1] / (k * t[0]), row - t[2] / (k * t[0])
        frames[v.name] = dict(mpp=v.mpp * float(t[0]), cx=float(c2 - x / (v.mpp * t[0])), floor=float(r2 + h / (v.mpp * t[0])))
        q = pic[..., :3].astype(np.float32) / 255 * alpha[..., None]
        w = lay(use, np.dstack([q, alpha]))
        A = w[..., 3] > .5
        M = m > .5
        paint = w[..., :3] + (1 - w[..., 3:]) * .3
        clay, _ = render(p, n, v.yaw, v.pitch, mid, size, o.px)
        over = paint * .5 + paint.mean(2, keepdims=True) * .5
        over[A & ~M] = over[A & ~M] * .3 + np.array([.7, 0, 0])
        over[M & ~A] = over[M & ~A] * .3 + np.array([0, .25, .7])
        over[cv2.morphologyEx(M.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0] = (1, .9, 0)
        rows.append(np.concatenate([label(paint, f"{v.name}  {(best if o.fix else now) * 100:.1f} %"), label(clay, "model"), label(over, "red: missing, blue: too much")], 1))
        d, e = -t[1] / (k * t[0]), -t[2] / (k * t[0])
        line = f"{v.name:6s} as framed {now * 100:5.1f} %   best fit {best * 100:5.1f} % (for that the painting must be scaled by {t[0]:.3f}, its axis moved by {d:+.0f} px, its floor by {e:+.0f} px)"
        out = [("red", A & ~M), ("blue", M & ~A)]
        places = []
        for name, z in out:
            c, _, st, ce = cv2.connectedComponentsWithStats(cv2.morphologyEx(z.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)))
            for i in sorted(range(1, c), key=lambda i: -st[i, 4])[:2]:
                if st[i, 4] > .0004 * M.sum():
                    places.append((st[i, 4], f"{name} {st[i, 4] / M.sum() * 100:.1f} % at height {float(mid @ v.u) + (o.px / 2 - ce[i][1]) * size / o.px:.2f} m, {(ce[i][0] - o.px / 2) * size / o.px + float(mid @ v.r):+.2f} m sideways"))
        told.append(line + "".join("\n         " + q[1] for q in sorted(places, reverse=True)[:3]))
    print("\n".join(told))
    if not cv2.imwrite(o.out, np.concatenate(rows)[..., ::-1]):
        stop(f"cannot write {o.out}")
    print("picture:", o.out)
    if o.fix:
        with open(o.views, encoding="utf8") as h:
            j = json.load(h)
        for name, f in frames.items():
            if j["views"][name].get("rows"):
                print(f"{name}: has a table of rows, its frame was left alone")
                continue
            j["views"][name].update(f)
        with open(o.views, "w", encoding="utf8") as h:
            json.dump(j, h, indent=1)
        print("frames written to", o.views)


if __name__ == "__main__":
    main()
