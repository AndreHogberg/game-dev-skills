"""Finds the hot spot of a painted mouse cursor: the pixel that has to do the clicking, at every size the game will use.

  python cursor_tip.py arrow.png --test tip.png                 points to the top left (arrow, sword, hand that points there)
  python cursor_tip.py finger.png --towards up       python cursor_tip.py reticle.png --towards centre

Painted cursors never have their tip in the corner of the picture, and engines take the hot spot as a share of it, so a guess of 0,0 clicks beside
the tip by a few pixels, and more on big screens. --test draws the sizes enlarged with the hot spot marked. Needs: numpy, pillow."""
import argparse, sys
import numpy as np
from PIL import Image

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("image"); ap.add_argument("--towards", default="topleft", choices=("topleft", "up", "left", "centre")); ap.add_argument("--sizes", default="32,48,64,96"); ap.add_argument("--test")
o = ap.parse_args(); im = Image.open(o.image).convert("RGBA"); n = max(im.size); q = Image.new("RGBA", (n, n)); q.paste(im, (0, 0)); hs = []; tiles = []
if np.asarray(im)[..., 3].max() < 128: sys.exit("the picture is empty")
for s in map(int, o.sizes.split(",")):
    p = np.asarray(q.resize((s, s), Image.LANCZOS)); ys, xs = np.where(p[..., 3] >= 128)
    if o.towards == "centre": x, y = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
    else: d = {"topleft": xs + ys, "up": ys + abs(xs - np.median(xs)) * .01, "left": xs + abs(ys - np.median(ys)) * .01}[o.towards]; i = int(np.argmin(d)); x, y = xs[i], ys[i]
    hs.append(((x + .5) / s, (y + .5) / s)); print(f"  {s} px: pixel {x:g},{y:g} = {hs[-1][0]:.3f}, {hs[-1][1]:.3f}")
    z = max(1, 288 // s); t = Image.new("RGB", (s * z, s * z), (92, 100, 108)); b = Image.fromarray(p).resize((s * z, s * z), Image.NEAREST); t.paste(b, (0, 0), b); a = np.asarray(t).copy(); r = slice(int(y) * z, (int(y) + 1) * z); c = slice(int(x) * z, (int(x) + 1) * z); a[r, c] = (255, 40, 200); tiles.append(Image.fromarray(a))
print(f"hot spot {np.mean([h[0] for h in hs]):.3f}, {np.mean([h[1] for h in hs]):.3f} of the {n}x{n} square")
if o.test: S = Image.new("RGB", (sum(t.width + 8 for t in tiles), max(t.height for t in tiles))); x = 0; [S.paste(t, (sum(k.width + 8 for k in tiles[:i]), 0)) for i, t in enumerate(tiles)]; S.save(o.test); print("->", o.test)
