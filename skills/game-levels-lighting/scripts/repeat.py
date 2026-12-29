"""Does the floor repeat? Looks for marks that come again after a fixed step, in a picture taken straight from above.

  python repeat.py floor_from_above.png --ppm 80              tells the step in metres
  python repeat.py floor_from_above.png --box 10,20,90,80     only this part, per cent: left, top, right, bottom. Leave out buildings and figures.
  python repeat.py floor_from_above.png --coarse              only large marks (stains, patches); for paving, where the stones repeat on purpose

Prints the strongest steps with their strength: how much of the picture lies on itself again after that step (0 nothing .. 1 all of it), and the
strength that pure chance reaches in a picture of this size. LOOK HERE = clearly above chance and above --limit: go to the picture and compare the two places.
For a road, a corridor or a side scroller it does not see what comes again ALONG the way: give it a picture of the verge or wall, rolled out straight.
A slanting camera breaks the measure. What the eye finds is a rare, striking mark; one that comes twice in a big picture is weaker than chance here. Needs numpy, scipy, Pillow."""
import argparse
import sys

import numpy as np
from scipy import ndimage as ni

sys.dont_write_bytecode = True
from lookcommon import lab, picture, stop


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("picture"); ap.add_argument("--ppm", type=float, default=0, help="pixels per metre"); ap.add_argument("--box", default="0,0,100,100"); ap.add_argument("--coarse", action="store_true"); ap.add_argument("--limit", type=float, default=.15)
    ap.add_argument("--least", type=float, default=.08, help="smallest step, share of the picture's longer side")
    a = ap.parse_args(); im = picture(a.picture); h, w = im.shape[:2]; b = [float(v) / 100 for v in a.box.split(",")]; im = im[int(b[1] * h):int(b[3] * h), int(b[0] * w):int(b[2] * w)]
    f = max(1, round(max(im.shape[:2]) / 900)); H, W = im.shape[0] // f, im.shape[1] // f; L = lab(im[:H * f, :W * f].reshape(H, f, W, f, 3).mean((1, 3))); n = max(H, W)
    lo, hi = (n / 70, n / 16) if a.coarse else (n / 400, n / 40); L = np.stack([ni.gaussian_filter(L[..., i], lo) - ni.gaussian_filter(L[..., i], hi) for i in range(3)], -1); L -= L.mean((0, 1)); power = float(L.var((0, 1)).sum())
    if power < .01:
        stop("the picture is flat, nothing to measure")
    fft = lambda v: np.abs(np.fft.rfft2(v, (2 * H, 2 * W))) ** 2; back = lambda v: np.fft.fftshift(np.fft.irfft2(v, (2 * H, 2 * W)))
    over = np.maximum(back(fft(np.ones((H, W)))), 1); c = back(sum(fft(L[..., i]) for i in range(3))) / over / power; y, x = np.mgrid[-H:H, -W:W]; r = np.hypot(x, y)
    chance = 5 * np.sqrt((c[r < a.least * n] ** 2).sum() / over)                          # five times the spread that marks of this size give by themselves
    c = np.where((r > a.least * n) & (over > H * W * .2) & ((y > 0) | (y == 0) & (x > 0)), c, -1); found = 0
    print(f"{a.picture}: {W * f} x {H * f} px looked at")
    for _ in range(4):
        v = float(c.max())
        if v <= 0:
            break
        i = np.unravel_index(int(np.argmin(np.where(c > .93 * v, r, np.inf))), c.shape)                      # the shortest among the strongest: two steps are as strong as one
        i = np.unravel_index(int(np.argmax(np.where(np.hypot(x - x[i], y - y[i]) < .02 * n, c, -1))), c.shape); v = float(c[i])
        bad = v > max(a.limit, float(chance[i])); found += bad; d = np.hypot(x[i], y[i]) * f
        print(f"  strength {v:.2f} (chance {chance[i]:.2f})   step {int(x[i]) * f}, {int(y[i]) * f} px" + (f" = {d / a.ppm:.2f} m" if a.ppm else "") + ("   LOOK HERE" if bad else "")); c = np.where(np.hypot(x - x[i], y - y[i]) < .05 * n, -1, c)
    print("  repeats" if found else "  no repetition found above chance")


if __name__ == "__main__":
    main()
