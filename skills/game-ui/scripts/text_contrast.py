"""Measures whether a text over a moving picture can be read, in real screenshots, and says how strong a band behind it has to be:
black under light letters, white under dark ones.

  python text_contrast.py shots/*.png --box 0.25,0.76,0.5,0.05 --text ede3cc            subtitles (box = x, y, width, height; shares of the picture or pixels)
  python text_contrast.py menu.png --box 80,300,420,60 --text a99d8d --need 4.5

In the box every pixel that is not the text (nor its edge) counts as ground. Two numbers per picture: contrast against the typical ground and
against the worst tenth of it, because a line is lost where it crosses the brightest stone, not on average. --need: 4.5 for text up to about
24 px at 1080p, 3 for big or bold titles (the usual web values, a sensible floor for games too). Give the box of the line itself, not of the
whole area. An outline or shadow around the letters helps beyond what is measured here; it does not replace the band on bright, busy ground.
Needs: numpy, pillow."""
import argparse, glob, sys
import numpy as np
from PIL import Image


def lin(c): return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def enc(c): return np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 0) ** (1 / 2.4) - .055)
def lum(rgb): c = lin(rgb); return c[..., 0] * .2126 + c[..., 1] * .7152 + c[..., 2] * .0722
def ratio(a, b): return (max(a, b) + .05) / (min(a, b) + .05)


def grow(m, n):
    for _ in range(n): q = m.copy(); q[1:] |= m[:-1]; q[:-1] |= m[1:]; q[:, 1:] |= m[:, :-1]; q[:, :-1] |= m[:, 1:]; m = q
    return m


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("images", nargs="+"); ap.add_argument("--box", required=True); ap.add_argument("--text", required=True, help="colour of the letters, hex"); ap.add_argument("--need", type=float, default=4.5); ap.add_argument("--near", type=float, default=.22, help="how close to the text colour a pixel has to be to count as text")
    o = ap.parse_args(); fs = [f for p in o.images for f in (sorted(glob.glob(p)) or [p])]; T = np.array([int(o.text[i:i + 2], 16) / 255 for i in (0, 2, 4)]); Lt = float(lum(T[None])[0]); low = 0
    for f in fs:
        a = np.asarray(Image.open(f).convert("RGB"), np.float64) / 255; H, W = a.shape[:2]; b = list(map(float, o.box.split(","))); b = [b[0] * W, b[1] * H, b[2] * W, b[3] * H] if max(b) <= 1 else b; x, y, w, h = map(round, b); r = a[max(0, y):y + h, max(0, x):x + w]
        if not r.size: sys.exit(f"{f}: the box {o.box} is outside the picture ({W}x{H})")
        text = np.abs(r - T).max(-1) < o.near; same = text.mean() > .5; ground = np.ones_like(text) if same else ~grow(text, max(1, round(H / 540)))
        if ground.sum() < 50: sys.exit(f"{f}: hardly anything but letters in the box, make it a little larger")
        L = lum(r[ground]); typ = float(np.median(L)); worst = float(np.percentile(L, 90 if Lt > typ else 10)); c, cw = ratio(Lt, typ), ratio(Lt, worst); ok = cw >= o.need; low += not ok; note = "  (the ground has nearly the colour of the text)" if same else "" if text.any() else "  (no letters found in the box: is a text up, is the colour right?)"
        if not ok and Lt <= typ:        # dark letters
            for k in np.linspace(0, .98, 50):
                if ratio(Lt, float(lin(1 - (1 - np.array(enc(np.array(worst)))) * (1 - k)))) >= o.need: note += f"  a white band of {k:.0%} would do"; break
            else: note += "  no band is enough, the text itself is too light"
        elif not ok:
            for k in np.linspace(0, .98, 50):
                if ratio(Lt, float(lin(np.array(enc(np.array(worst)) * (1 - k))))) >= o.need: note += f"  a black band of {k:.0%} would do"; break
            else: note += "  no band is enough, the text itself is too dark"
        print(f"{'ok ' if ok else 'LOW'} {cw:5.1f} at the worst place, {c:5.1f} typical  {f}{note}")
    print(f"{len(fs)} pictures, {low} below {o.need}"); sys.exit(1 if low else 0)


if __name__ == "__main__": main()
