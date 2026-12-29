"""Makes a painted material plate repeat without a visible seam, takes painted-in light out, and shows how it looks repeated.

    python tile.py wood.png out/wood_tile.png --preview out/wood_3x3.png
    python tile.py coat.png out/cloth.png --crop 300,820,420,420 --size 1024 --light 0.7      a swatch cut from a painting

--overlap   share of the edge that is blended over the opposite edge (default 0.2). Patterns with a grid (bricks, planks,
            ornaments) blur in the overlap; crop those on whole pattern steps instead and use --overlap 0.03.
--light     0..1, how much of the slow light and dark is taken out (default 0.6). Slow = wider than a sixth of the plate.
            1 also kills what should vary slowly, such as moss or wear.
Prints a seam value before and after: the jump across the edge divided by the strong jumps inside the picture (their
90th percentile). Up to 1 it hides, above 1.3 one sees it. It does not see a REPEAT that catches the eye (one bright stone, forty times):
for that look at the preview from as far away as the game does. Needs numpy, Pillow, scipy.
"""
import argparse, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd


def seam(a):
    """Worst of both directions."""
    g = a.mean(-1); r = []
    for x in (g, g.T): inside = np.abs(np.diff(x, axis=0)).mean(1); r.append(np.abs(x[0] - x[-1]).mean() / (np.percentile(inside, 90) + 1e-6))
    return max(r)


def wrap(a, share):
    """Lays the last strip over the first one with a soft edge; the picture gets smaller by the strip. Mixing two
    different pieces makes them flatter, so the contrast inside the strip is brought back to that of the rest."""
    for ax in (0, 1):
        a = np.moveaxis(a, ax, 0); n = max(2, int(len(a) * share)); t = np.linspace(0, 1, n)[:, None, None]; t = t * t * (3 - 2 * t)
        head, tail = a[:n], a[-n:]; mean = nd.gaussian_filter(head, (n / 4, n / 4, 0)) * t + nd.gaussian_filter(tail, (n / 4, n / 4, 0)) * (1 - t)
        mix = head * t + tail * (1 - t); mix = mean + (mix - mean) / np.sqrt(t * t + (1 - t) ** 2)
        a = np.moveaxis(np.concatenate([mix, a[n:-n]]), 0, ax)
    return a


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("picture"); ap.add_argument("out"); ap.add_argument("--crop", help="x,y,width,height in pixels"); ap.add_argument("--size", type=int, help="edge length of the result")
    ap.add_argument("--overlap", type=float, default=.2); ap.add_argument("--light", type=float, default=.6); ap.add_argument("--preview", help="3 x 3 repeats, reduced to 1200 pixels"); a = ap.parse_args()
    if not 0 < a.overlap < .5: ap.error("--overlap must lie between 0 and 0.5")
    im = Image.open(a.picture).convert("RGB")
    if a.crop:
        x, y, w, h = map(int, a.crop.split(","))
        if x < 0 or y < 0 or x + w > im.width or y + h > im.height: sys.exit(f"the crop leaves the picture ({im.width} x {im.height})")
        im = im.crop((x, y, x + w, y + h))
    p = np.asarray(im, np.float32); before = seam(p)
    if a.light > 0:
        l = np.log(p.mean(-1) + 4); slow = nd.gaussian_filter(l, min(p.shape[:2]) / 6); p = p * np.exp(-a.light * (slow - slow.mean()))[..., None]
    p = wrap(p, a.overlap); s = a.size or min(p.shape[:2]); im = Image.fromarray(np.clip(p, 0, 255).astype("u1"))
    if im.size != (s, s):
        if s > 1.5 * min(im.size): print(f"note: {im.width} x {im.height} pixels are enlarged to {s}; the plate will look soft beside sharp ones")
        # resize with the picture's own neighbours around it, otherwise the edge gets a line again
        t = Image.fromarray(np.tile(np.asarray(im), (3, 3, 1))); im = t.resize((s, s), Image.LANCZOS, box=(im.width, im.height, 2 * im.width, 2 * im.height))
    for f in (a.out, a.preview):
        if f: os.makedirs(os.path.dirname(os.path.abspath(f)), exist_ok=True)
    im.save(a.out); after = seam(np.asarray(im, np.float32)); print(f"{a.out}: {im.width} x {im.height}, seam {before:.1f} before, {after:.1f} after" + ("" if after < 1.3 else "  <- visible"))
    if a.preview: t = im.resize((400, 400), Image.LANCZOS); v = Image.new("RGB", (1200, 1200)); [v.paste(t, (i * 400, j * 400)) for i in range(3) for j in range(3)]; v.save(a.preview)


if __name__ == "__main__": main()
