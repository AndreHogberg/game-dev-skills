"""Finds the corners of a painted frame or button, builds a compact version whose edges can repeat, and shows it at many sizes.

  python nineslice.py frame.png --find                                   which margins (left, top, right, bottom) hold the ornaments
  python nineslice.py button.png --margin 86,76,86,76 --test test.png       the piece at small, long, tall and huge sizes
  python nineslice.py frame.png --margin 262,262,262,262 --compact panel.png --edge 200     corners + short repeating edges, for big panels

A stretched edge smears brush strokes, scratches and rivets; a repeated one does not. A gradient or a slow wave is the other way round: stretched it stays
smooth, repeated it shows a step at each joint. So two numbers are printed for each edge: its fine detail (over about 4: repeat it, or accept only small sizes)
and, if there is hardly any detail, its slow change (stretch it). Input: RGBA. Needs: numpy, pillow."""
import argparse, sys
import numpy as np
from PIL import Image


def premul(a): b = a.copy(); b[..., :3] *= b[..., 3:]; return b


def resize(a, w, h):
    p = premul(a); p = np.clip(np.dstack([np.asarray(Image.fromarray(p[..., i]).resize((max(1, w), max(1, h)), Image.LANCZOS)) for i in range(4)]), 0, 1); p[..., :3] = np.where(p[..., 3:] > .004, p[..., :3] / np.maximum(p[..., 3:], .004), 0); return np.clip(p, 0, 1)


def find(a, tol):
    """Goes from the middle outwards as long as every line still looks like the lines in the middle. Looks at a blurred copy, so scratches do not count as ornaments, and only at the outer sixth, because a painted face is never even and may be stretched."""
    n = max(1, min(a.shape[:2]) // 24); small = resize(a, a.shape[1] // n, a.shape[0] // n); p = premul(resize(small, a.shape[1], a.shape[0]))
    def side(ax):
        q = np.moveaxis(p, ax, 0); e = max(2, q.shape[1] // 6); q = np.concatenate([q[:, :e], q[:, -e:]], 1); n = len(q); w = max(4, n // 24); mid = np.median(q[n // 2 - w:n // 2 + w], 0); d = np.abs(q - mid).max(-1); d = np.sort(d, 1)[:, -max(2, d.shape[1] // 40):].mean(1); d = np.convolve(d, np.ones(5) / 5, "same"); lo = hi = n // 2
        while lo > 0 and d[lo - 1] < tol: lo -= 1
        while hi < n - 1 and d[hi + 1] < tol: hi += 1
        return lo, n - 1 - hi
    (l, r), (t, b) = side(1), side(0); return l, t, r, b


def rough(a, m):
    """How much each edge changes along its length, 0..255, as (fine detail, slow change). Slow is what a cubic curve and up to four waves can follow; the outer tenths are left out, a rounded corner may reach into them."""
    h, w = a.shape[:2]; l, t, r, b = m; p = premul(a) * 255; out = {}
    for k, q in dict(left=p[t:h - b, :l], top=p[:t, l:w - r].swapaxes(0, 1), right=p[t:h - b, w - r:], bottom=p[h - b:, l:w - r].swapaxes(0, 1)).items():
        q = q[len(q) // 10:len(q) - len(q) // 10]; n = len(q)
        if n < 24 or not q.size: out[k] = (float(q.std(0).max(-1).mean()) if q.size else 0., 0.); continue
        x = np.linspace(-1, 1, n); B = np.stack([x ** i for i in range(4)] + [g(np.pi * i * x) for i in range(1, 5) for g in (np.cos, np.sin)], 1); slow = (B @ np.linalg.lstsq(B, q.reshape(n, -1), rcond=None)[0]).reshape(q.shape)
        out[k] = tuple(float(v.std(0).max(-1).mean()) for v in (q - slow, slow))
    return out


def draw(a, m, W, H, k, tile):
    """The piece as an engine would draw it: corners at scale k, edges and middle stretched or repeated. Too small a box shrinks the corners."""
    h, w = a.shape[:2]; l, t, r, b = m; k = min(k, W / (l + r), H / (t + b)) if l + r and t + b else k; X = [0, round(l * k), W - round(r * k), W]; Y = [0, round(t * k), H - round(b * k), H]; U = [0, l, w - r, w]; V = [0, t, h - b, h]; o = np.zeros((H, W, 4), np.float32)
    for j in range(3):
        for i in range(3):
            dw, dh = X[i + 1] - X[i], Y[j + 1] - Y[j]; src = a[V[j]:V[j + 1], U[i]:U[i + 1]]
            if dw < 1 or dh < 1 or not src.size: continue
            nx = max(1, round(dw / (src.shape[1] * k))) if tile and i == 1 else 1; ny = max(1, round(dh / (src.shape[0] * k))) if tile and j == 1 else 1
            o[Y[j]:Y[j + 1], X[i]:X[i + 1]] = resize(np.tile(resize(src, max(1, round(dw / nx)), max(1, round(dh / ny))), (ny, nx, 1)), dw, dh)
    return o


def compact(a, m, edge, fade):
    """Corners plus one short piece of each edge, cross-faded so that it can be repeated."""
    h, w = a.shape[:2]; l, t, r, b = m
    if l + r + edge + fade > w or t + b + edge + fade > h: sys.exit(f"no room for a repeating piece of {edge} + {fade} px between the corners")
    def seg(q, ax, lo, n):
        q = np.moveaxis(q, ax, 0); at = lo + (n - edge - fade) // 2; s = q[at:at + edge + fade]; k = np.linspace(0, 1, fade)[:, None, None]; o = s[:edge].copy(); o[:fade] = s[:fade] * k + s[edge:edge + fade] * (1 - k); return np.moveaxis(o, 0, ax)
    o = np.zeros((t + b + edge, l + r + edge, 4), np.float32); p = premul(a); e = l + edge; f = t + edge
    o[:t, :l], o[:t, e:], o[f:, :l], o[f:, e:] = p[:t, :l], p[:t, w - r:], p[h - b:, :l], p[h - b:, w - r:]
    o[:t, l:e], o[f:, l:e] = seg(p[:t], 1, l, w - l - r), seg(p[h - b:], 1, l, w - l - r); o[t:f, :l], o[t:f, e:] = seg(p[:, :l], 0, t, h - t - b), seg(p[:, w - r:], 0, t, h - t - b)
    o[..., :3] = np.where(o[..., 3:] > .004, o[..., :3] / np.maximum(o[..., 3:], .004), 0); return np.clip(o, 0, 1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("image"); ap.add_argument("--find", action="store_true"); ap.add_argument("--tol", type=float, default=.2, help="lower finds finer ornaments; on chipped, painted edges the result is an upper limit"); ap.add_argument("--margin"); ap.add_argument("--test"); ap.add_argument("--sizes", default="120x48,300x64,900x64,260x400,760x480"); ap.add_argument("--scale", type=float, default=.5, help="size of a corner on screen / in the picture (0.5 = painted at 2 px per unit)"); ap.add_argument("--tile", action="store_true"); ap.add_argument("--compact"); ap.add_argument("--edge", type=int, default=200); ap.add_argument("--fade", type=int, default=24)
    o = ap.parse_args(); a = np.asarray(Image.open(o.image).convert("RGBA"), np.float32) / 255; h, w = a.shape[:2]; print(f"{o.image}: {w}x{h}")
    if a[..., 3].min() > .99: print("  careful: no transparent pixels at all, was it cut off its background?")
    m = tuple(map(int, o.margin.split(","))) if o.margin else None
    if o.find or not m:
        f = find(a, o.tol); print("  margins that hold everything that is not plain edge (left, top, right, bottom):", ",".join(map(str, f)), f"= {f[0] / w:.3f}, {f[1] / h:.3f}, {f[2] / w:.3f}, {f[3] / h:.3f} of the size"); m = m or f
        if f[0] + f[2] > .92 * w or f[1] + f[3] > .92 * h: print("  careful: hardly any plain edge is left, probably an ornament in the middle or a painted face. Give --margin by hand")
    print("  detail along the edges (0..255):", ", ".join(f"{k} {v:.1f} " + ("REPEAT" if v > 4 else f"stretch, gradient of {s:.0f}" if s > 4 else "stretch") for k, (v, s) in rough(a, m).items()))
    if o.compact: c = compact(a, m, o.edge, o.fade); Image.fromarray((c * 255 + .5).astype(np.uint8), "RGBA").save(o.compact); print(f"  {o.compact}: {c.shape[1]}x{c.shape[0]}, corners {m}, edge {o.edge}"); a = c; o.tile = True
    if o.test:
        sz = [tuple(map(int, s.split("x"))) for s in o.sizes.split(",")]; W = max(s[0] for s in sz) + 40; H = sum(s[1] for s in sz) + 24 * (len(sz) + 1); S = Image.new("RGB", (W, H), (96, 98, 104)); y = 24
        for q in sz: im = Image.fromarray((draw(a, m, *q, o.scale, o.tile) * 255 + .5).astype(np.uint8), "RGBA"); S.paste(im, (20, y), im); y += q[1] + 24
        S.save(o.test); print("  drawn at", o.sizes, "->", o.test)


if __name__ == "__main__": main()
