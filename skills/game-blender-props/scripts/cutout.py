"""cutout.py: cuts painted leaves, tufts, rags or wings along their own outline, so that no square card with transparency is needed.

    python cutout.py leaves.png --points 9 --height .12 --bend .25 --out leaves_cut
    python cutout.py feather_sheet.png --cells 0,0,.5,1 .5,0,1,1 --points 14

Takes a picture with transparency, or one on an even background (--key). Finds every separate piece by itself (or takes --cells,
x0,y0,x1,y1 in parts of the picture). Each outline gets about --points corners and is then pushed out until at most --lose of
the paint is cut off. Leaves behind
    OUT.glb    one mesh per piece, standing on its foot at the origin, --height metres high (the tallest one; the others in proportion),
               folded along the middle by --bend, picture included, material opaque and two-sided
    OUT.json   corners and texture coordinates per piece, triangles, share of empty area
    OUT.png    the outlines drawn over the picture: look at it

Why: a transparent texel costs almost as much as a visible one, and cards pile up. Cut out, a leaf needs 9 to 16 triangles, and
the empty share fell from 50 to 23 % in our case. Colour must run on beyond the outline (this script does that), or a pale rim shows.
Needs numpy, scipy, Pillow, opencv-python."""
import argparse, json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import atlas, blend, glbio


def cut(mask, points, lose):
    """mask of one piece -> outline (n, 2) in pixels, share of paint that is lost, empty share"""
    import cv2
    m = mask.astype(np.uint8)
    r = max(1, round(min(m.shape) / 300))
    fat = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
    c = max(cv2.findContours(fat, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)
    eps = 1.
    q = cv2.approxPolyDP(c, eps, True)
    while len(q) > points:
        eps *= 1.12
        q = cv2.approxPolyDP(c, eps, True)
    q = q[:, 0].astype(float)
    lost = 1.
    for _ in range(60):
        z = np.zeros_like(m)
        cv2.fillPoly(z, [np.round(q * 16).astype(np.int32)], 1, cv2.LINE_8, 4)
        out = (m > 0) & (z == 0)
        lost = out.sum() / m.sum()
        if lost <= lose: break
        y, x = np.nonzero(out)
        L = np.c_[x, y].astype(float)
        L = L[:: max(1, len(L) // 4000)]
        A, B = q.copy(), np.roll(q, -1, 0)
        d = B - A
        t = np.clip(((L[:, None] - A) * d).sum(-1) / np.maximum((d ** 2).sum(-1), 1e-9), 0, 1)
        far = np.linalg.norm(L[:, None] - A - d * t[..., None], axis=-1)
        k = far.argmin(1)
        n = np.c_[d[:, 1], -d[:, 0]] / np.maximum(np.linalg.norm(d, axis=1, keepdims=True),
                1e-9) * np.sign((A[:, 0] * B[:, 1] - B[:, 0] * A[:, 1]).sum())
        # push out the sides where paint was cut off
        for i in np.unique(k):
            s = min(2. * r, far[k == i, i].max())
            q[i] += n[i] * s
            q[(i + 1) % len(q)] += n[i] * s
    q = np.clip(q, 0, (m.shape[1] - 1, m.shape[0] - 1))
    return q, float(lost), float(1 - m.sum() / max(cv2.contourArea(q.astype(np.float32)), 1))


def fill(q, inner):
    """triangles over an outline with some points inside"""
    import cv2
    from scipy.spatial import Delaunay
    # counter-clockwise when y runs up
    c = q.astype(np.float32).reshape(-1, 1, 2)
    inner = np.array([p for p in inner if cv2.pointPolygonTest(c, (float(p[0]), float(p[1])), True) > 2]).reshape(-1, 2)
    X = np.concatenate([q, inner])
    T = Delaunay(X).simplices
    T = T[[cv2.pointPolygonTest(c, tuple(map(float, X[t].mean(0))), False) > 0 for t in T]]
    a = X[T]
    s = (a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 2, 0] - a[:, 0, 0]) * (a[:, 1, 1] - a[:, 0, 1])
    T = T[np.abs(s) > .5]
    s = s[np.abs(s) > .5]
    T[s > 0] = T[s > 0][:, ::-1]
    return X, T


def main():
    import cv2
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument("picture")
    q.add_argument("--cells", nargs="*")
    q.add_argument("--points", type=int, default=10)
    q.add_argument("--lose", type=float, default=.006)
    q.add_argument("--height", type=float, default=.3)
    q.add_argument("--bend", type=float, default=.2, help="how far the sides rise, in parts of the width")
    q.add_argument("--threshold", type=float, default=.33)
    q.add_argument("--key", action="store_true", help="the background is one even colour (taken from the corners)")
    q.add_argument("--smallest", type=float, default=.002, help="pieces under this share of the picture are ignored")
    q.add_argument("--out")
    a = q.parse_args()
    im = cv2.imread(a.picture, cv2.IMREAD_UNCHANGED)
    out = a.out or os.path.splitext(os.path.basename(a.picture))[0] + "_cut"
    if im is None: raise SystemExit(f"cannot read {a.picture}")
    im = cv2.cvtColor(im, cv2.COLOR_GRAY2BGR) if im.ndim == 2 else im
    im = (im / (65535. if im.dtype == np.uint16 else 255.)).astype(np.float32)
    H, W = im.shape[:2]
    if a.key or im.shape[2] == 3:
        if not a.key:
            raise SystemExit("the picture has no transparency: pass --key if it stands on one even colour")
        e = max(2, H // 100)
        b = np.median(np.concatenate([im[:e, :e, :3], im[:e, -e:, :3], im[-e:, :e, :3], im[-e:, -e:, :3]]).reshape(-1, 3), 0)
        alpha = np.clip(np.linalg.norm(im[..., :3] - b, axis=2) / .18, 0, 1)
    else: alpha = im[..., 3]
    m = (alpha > a.threshold).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    boxes = [tuple(float(v) for v in c.split(",")) for c in a.cells] if a.cells else [None]
    found = []
    for c in boxes:
        z = m.copy()
        if c:
            z[:] = 0
            s = np.s_[int(c[1] * H):int(c[3] * H), int(c[0] * W):int(c[2] * W)]
            z[s] = m[s]
        n, lab, st, _ = cv2.connectedComponentsWithStats(z)
        k = [i for i in range(1, n) if st[i, 4] >= a.smallest * W * H]
        k = [max(k, key=lambda i: st[i, 4])] if c and k else k
        found += [(lab == i, st[i]) for i in k]
    if not found: raise SystemExit("no piece found: lower --threshold or --smallest, or give --cells")
    found.sort(key=lambda f: (round(f[1][1] / H * 4), f[1][0]))
    tallest = max(f[1][3] for f in found)
    px = a.height / tallest
    meshes, info = [], []
    show = im[..., :3] * alpha[..., None] + .35 * (1 - alpha[..., None])
    show = (show * 255).astype(np.uint8).copy()
    for i, (mask, st) in enumerate(found):
        line, lost, empty = cut(mask, a.points, a.lose)
        y, x = np.nonzero(mask)
        foot = np.array([x[y > y.max() - max(2, st[3] * .04)].mean(), y.max()])
        mid = np.array([x.mean(), y.mean()])
        ax = mid - foot
        ax /= max(np.linalg.norm(ax), 1e-9)
        L = ((np.c_[x, y] - foot) @ ax).max()
        X, T = fill(line, [foot + ax * L * f for f in (.35, .68)])
        s = (X - foot) @ np.array([-ax[1], ax[0]])
        h = a.bend * np.abs(s)
        P = np.c_[(X[:, 0] - foot[0]) * px, -h * px, (foot[1] - X[:, 1]) * px]
        f = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
        N = np.zeros_like(P)
        [np.add.at(N, T[:, j], f) for j in range(3)]
        N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
        uv = X / (W, H)
        meshes.append(glbio.Mesh(f"piece{i}", P, T, N, uv, None, "cutout"))
        info.append(dict(name=f"piece{i}", triangles=len(T), empty=round(empty, 3), lost=round(lost, 4), size=[round(float(v), 4)
                for v in np.ptp(P, axis=0)], points=P.round(5).tolist(), uv=uv.round(5).tolist(), tri=T.tolist()))
        for t in T:
            cv2.polylines(show, [np.round(X[t]).astype(np.int32)], True, (255, 255, 0), 1, cv2.LINE_AA)
        cv2.circle(show, tuple(np.round(foot).astype(int).tolist()), 4, (0, 0, 255), -1)
        cv2.putText(show, str(i), tuple(np.round(mid).astype(int).tolist()), cv2.FONT_HERSHEY_SIMPLEX, .6, (0, 0, 255), 2)
    r, c = atlas.nearest(alpha > .9)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    blend.write_png(out + "_BC.png", np.round(im[r, c][..., 2::-1] * 255).astype(np.uint8))
    glbio.write(out + ".glb", meshes, {"BC": out + "_BC.png"}, "cutout", double_sided=True)
    json.dump(info, open(out + ".json", "w"))
    cv2.imwrite(out + ".png", show)
    n = [q["triangles"] for q in info]
    print(f"{len(info)} pieces, {min(n)} to {max(n)} triangles, empty area {100 * np.mean([q['empty'] for q in info]):.0f} %, most paint cut off {100 * max(q['lost'] for q in info):.1f} %\nwritten: {out}.glb, .json, _BC.png; look at {out}.png")


if __name__ == "__main__": main()
