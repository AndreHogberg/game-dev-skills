"""Turns a painted black-and-white picture into an effect texture that one shader can colour, burn away and light up.

  python pack_fx_texture.py puffs.png puffs_fx.png --grid 4 --cell 512          a sheet of 4 x 4 pictures
  python pack_fx_texture.py splat.png splat_fx.png                              one picture
  python pack_fx_texture.py brush.png brush_fx.png --outline brush.json         and where the paint of a stroke begins and ends

Input: white or grey paint on pure black, no alpha needed (light and shadow are the grey values). Output RGBA, to be read as LINEAR data:
  R  painted light and shadow: the shader mixes a dark and a light colour with it, so one texture serves every colour
  G  order of erosion, 0 goes first, 1 last, spread evenly: "alpha * smoothstep(e - soft, e, G)" eats the shape from its edge inwards along noise; e runs 0..1 over life
  B  the hottest parts: add them as a white core
  A  silhouette, soft by one or two pixels
--edge  how much the erosion follows the distance from the edge (1) instead of noise (0). 0.5 for sprites, 0.75 for splats, 0.25 for thin rune rings
--lo --hi  grey value at which paint begins and is solid. A generated "black" is often 5 to 10 of 255: raise --lo if the picture gets a grey box
Needs numpy, scipy, pillow."""
import argparse, json
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.fft import fft2, fftfreq, ifft2

def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def even(n, m=None):
    """Same order, evenly spread over 0..1: without it an erosion crawls at first and then jumps."""
    v = n[m] if m is not None else n.ravel(); r = np.empty(v.size); r[np.argsort(v, kind="stable")] = np.linspace(0, 1, v.size)
    if m is None: return r.reshape(n.shape)
    o = np.zeros(n.shape); o[m] = r; return o
def cloud(h, w, scale, seed):
    f = np.hypot(fftfreq(h)[:, None], fftfreq(w)[None]); f0 = 1 / scale; amp = np.where(f > 0, 1 / (f + f0 * .5) ** 1.9, 0) * (f > f0 * .4); return even(ifft2(fft2(np.random.default_rng(seed).standard_normal((h, w))) * amp).real)
def pack(l, seed, a):
    al = ss(a.lo, a.hi, l); m = al > .5
    if m.sum() < 8: return np.zeros((*l.shape, 4), np.float32)
    d = nd.distance_transform_edt(m); d /= max(d.max(), 1); s = min(l.shape); n = cloud(*l.shape, s / 5, 100 + seed) * .7 + cloud(*l.shape, s / 18, 200 + seed) * .3
    e = np.where(m, .06 + .94 * even(a.edge * d ** .6 + (1 - a.edge) * n + .18 * l, m), 0); g = np.where(m, .5 * e + .5 * nd.gaussian_filter(e, 1.2), 0); return np.dstack([l, g, ss(*a.core, l) * al, al])
def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); A = p.add_argument; A("source"); A("out"); A("--grid", type=int, default=1); A("--cell", type=int, default=0, help="pixels per picture, default as in the source"); A("--pad", type=int, default=14, help="empty border per picture, against bleeding in small mips")
    A("--edge", type=float, default=.55); A("--lo", type=float, default=.035); A("--hi", type=float, default=.15); A("--core", type=float, nargs=2, default=(.72, .97)); A("--outline", help="json: upper and lower edge of the paint at 17 places from left to right, as shares of the height"); a = p.parse_args()
    im = Image.open(a.source).convert("L"); W, H = im.size; c = a.cell or W // a.grid; ch = c if a.grid > 1 or a.cell else H; o = np.zeros((ch * a.grid, c * a.grid, 4), np.float32); empty = 0
    for r in range(a.grid):
        for k in range(a.grid):
            q = im.crop((round(k * W / a.grid), round(r * H / a.grid), round((k + 1) * W / a.grid), round((r + 1) * H / a.grid))).resize((c - 2 * a.pad, ch - 2 * a.pad), Image.LANCZOS); t = pack(np.pad(np.asarray(q, np.float32) / 255, a.pad), r * a.grid + k, a); empty += t.max() == 0; o[r * ch:(r + 1) * ch, k * c:(k + 1) * c] = t
    Image.fromarray((np.clip(o, 0, 1) * 255 + .5).astype(np.uint8)).save(a.out); al = o[..., 3]; border = np.concatenate([al[0], al[-1], al[:, 0], al[:, -1]]).max(); print(f"{a.out}: {o.shape[1]} x {o.shape[0]}, paint covers {(al > .5).mean():.0%}, {empty} empty pictures" + ("" if border < .02 else "; WARNING: paint touches the border, it will show a hard edge"))
    if a.outline:
        m = al > .43; h, w = m.shape; t, u = [], []
        for k in range(17): x = int(k / 16 * (w - 1)); y = np.where(m[:, max(0, x - w // 50):x + w // 50 + 1].mean(1) > .35)[0]; t.append(y[0] if len(y) else np.nan); u.append(y[-1] + 1 if len(y) else np.nan)
        x = np.arange(17); f = lambda q: (np.interp(x, x[~np.isnan(q)], np.array(q)[~np.isnan(q)]) / h).round(4).tolist(); t, u = np.array(t, float), np.array(u, float); json.dump(dict(top=f(t), bottom=f(u)), open(a.outline, "w")); print(a.outline, "written")
if __name__ == "__main__": main()
