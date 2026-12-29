"""Shows a set of icons at the size they really have on screen, and names the ones that will not read.

  python icon_check.py icons/ sheet.png --sizes 32,40,48,72 --ground 1c1a1e

Sheet: one block per size in colour, then the smallest size without colour (what is left is what a glance or a colour-blind player gets),
then the smallest size enlarged four times. Numbers, at the smallest size, sorted by how badly they need a look:
  size      share of the square that the object fills on its longer side (icons that float small in their square look like a mistake)
  contrast  how far the object as a whole stands off the ground, 1 = not at all
  rim       the same for its outermost one and a half pixels: a dark outline holds a white egg on light paper. Under 1.8 in both, it sinks into the ground
  detail    how much of the picture is lost at this size (over about 0.20 it is too finely drawn)
  twins     pairs that look alike without colour, with their likeness (1 = same)
The numbers only choose what to look at first; the eye decides. Needs: numpy, pillow."""
import argparse, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def lin(c): return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def lum(rgb): c = lin(rgb); return c[..., 0] * .2126 + c[..., 1] * .7152 + c[..., 2] * .0722


def at(im, n, ground):
    p = np.asarray(im, np.float32) / 255; p = p.copy(); p[..., :3] *= p[..., 3:]; p = np.clip(np.dstack([np.asarray(Image.fromarray(p[..., i]).resize((n, n), Image.LANCZOS)) for i in range(4)]), 0, 1)
    return p[..., :3] + ground * (1 - p[..., 3:]), p[..., 3]


def stands(v, ground): return float((np.mean(np.maximum(v, ground)) + .05) / (np.mean(np.minimum(v, ground)) + .05)) if v.size else 1.


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("folder"); ap.add_argument("out"); ap.add_argument("--sizes", default="32,40,48,72"); ap.add_argument("--ground", default="1c1a1e", help="colour under the icons, hex"); ap.add_argument("--cols", type=int, default=12); ap.add_argument("--twins", type=float, default=.80)
    o = ap.parse_args(); fs = sorted(f for f in Path(o.folder).glob("*.png") if not f.name.startswith("_"))
    if not fs: sys.exit(f"no png files in {o.folder}")
    g = np.array([int(o.ground[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32); sizes = sorted(map(int, o.sizes.split(","))); ims = []
    for f in fs:
        im = Image.open(f).convert("RGBA")
        if im.width != im.height: n = max(im.size); q = Image.new("RGBA", (n, n)); q.paste(im, ((n - im.width) // 2, (n - im.height) // 2)); im = q
        ims.append(im)
    n0 = sizes[0]; rows = -(-len(fs) // o.cols); pad = 6; blocks = [(n, False, 1) for n in sizes] + [(n0, True, 1), (n0, False, 4)]; W = max(o.cols * (n * z + pad) + pad for n, _, z in blocks); H = sum(rows * (n * z + pad) + 22 for n, _, z in blocks)
    S = Image.new("RGB", (W, H), tuple(int(x * 255) for x in g)); d = ImageDraw.Draw(S); y = 0; ink = (200, 190, 170) if lum(g[None])[0] < .18 else (60, 50, 40)
    for n, grey, z in blocks:
        d.text((pad, y + 4), f"{n} px" + (" without colour" if grey else "") + (f", enlarged {z}x" if z > 1 else ""), fill=ink); y += 20
        for i, im in enumerate(ims):
            c, _ = at(im, n, g); c = np.clip(c, 0, 1)
            if grey: v = lum(c); c = np.repeat(np.where(v <= .0031308, v * 12.92, 1.055 * v ** (1 / 2.4) - .055)[..., None], 3, 2)
            t = Image.fromarray((c * 255 + .5).astype(np.uint8)); t = t.resize((n * z, n * z), Image.NEAREST) if z > 1 else t; S.paste(t, (pad + i % o.cols * (n * z + pad), y + i // o.cols * (n * z + pad)))
        y += rows * (n * z + pad) + 2
    S.save(o.out); info = []; greys = []; lg = float(lum(g[None])[0])
    for f, im in zip(fs, ims):
        c, a = at(im, n0, g); big, ab = at(im, 256, g); back = np.dstack([np.asarray(Image.fromarray(np.clip(c, 0, 1)[..., i]).resize((256, 256), Image.BICUBIC)) for i in range(3)]); lost = float((np.abs(back - big).mean(-1) * (ab > .3)).sum() / max(1, (ab > .3).sum()))
        ys, xs = np.where(a > .3); fill = max(np.ptp(ys) + 1, np.ptp(xs) + 1) / n0 if len(ys) else 0; v = lum(np.clip(c, 0, 1)); on = v[a > .5]; full = float((a > .9).mean()) > .97
        solid = np.pad(ab > .5, 1); band = 2 * round(256 / n0 * 1.5) + 1; core = np.asarray(Image.fromarray(solid.astype(np.uint8) * 255).filter(ImageFilter.MinFilter(band)))[1:-1, 1:-1] > 0; solid = solid[1:-1, 1:-1]
        off, rim = stands(on, lg), stands(lum(np.clip(big, 0, 1))[solid & ~core], lg); info.append((f.stem, fill, off, lost, full, rim)); q = v ** .5; q = q - q.mean(); greys.append(q / (np.linalg.norm(q) + 1e-6))
    def bad(i): return (i[1] < .75 and not i[4]) * (1 + .75 - i[1]) + (max(i[2], i[5]) < 1.8) * (2.8 - i[2]) + (i[3] > .20) * (1 + i[3])
    show = [i for i in sorted(info, key=bad, reverse=True) if bad(i) > 0]; print(f"{len(fs)} icons -> {o.out}; look at first:" if show else f"{len(fs)} icons -> {o.out}; no number stands out")
    for s, fill, off, lost, full, rim in show: print(f"  {s}: size {fill:.2f}{' SMALL' if fill < .75 and not full else ''}, contrast {off:.1f}, rim {rim:.1f}{' SINKS' if max(off, rim) < 1.8 else ''}, detail {lost:.2f}{' FINE' if lost > .20 else ''}")
    G = np.stack([x.ravel() for x in greys]); C = G @ G.T; pairs = sorted(((C[i, j], fs[i].stem, fs[j].stem) for i in range(len(fs)) for j in range(i) if C[i, j] > o.twins), reverse=True)[:12]
    for c, a, b in pairs: print(f"  twins {c:.2f}: {a} / {b}")


if __name__ == "__main__": main()
