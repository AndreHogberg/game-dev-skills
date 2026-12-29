"""Cuts a painted sheet of small interface parts (icons, gems, cursors, buttons) off its flat background.

  python cut_sheet.py sheet.png out --grid 4x3 --names gem,gem_off,coin,coins,box,box_on,knob,key,arrow,lock,skull,seal --size 128
  python cut_sheet.py sheet.png out --auto                 finds the parts by itself, numbered in reading order
  python cut_sheet.py button.png out --names button --whole     one piece, cropped to its outline, not squared

The background is un-mixed, not masked: soft edges stay soft and carry no green or pink fringe. Works on flat green, magenta or
blue (found by itself from the border). An empty name in --names skips a cell. Writes <name>.png (straight alpha) and _preview.png on
three grounds. Needs: numpy, pillow, scipy."""
import argparse, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi


def load(path): return np.asarray(Image.open(path).convert("RGB"), np.float32) / 255


def excess(rgb, kind):
    """How much more of the key colour a pixel has than a neutral one: 0 for the object, about 1 for the background."""
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    return {"green": g - np.maximum(r, b), "blue": b - np.maximum(r, g), "magenta": np.minimum(r, b) - g}[kind]


def find_key(rgb):
    n = max(2, min(rgb.shape[:2]) // 80)
    rim = np.concatenate([rgb[:n].reshape(-1, 3), rgb[-n:].reshape(-1, 3), rgb[:, :n].reshape(-1, 3), rgb[:, -n:].reshape(-1, 3)])
    med = np.median(rim, 0)
    kind = max(("green", "blue", "magenta"), key=lambda k: excess(med, k))
    if excess(med, kind) < .45:
        sys.exit(f"the border is {tuple(int(x * 255) for x in med)}: not a flat green, blue or magenta background. Have it painted again on one, or cut it with a background remover")
    return kind


def bleed(rgb, a):
    """Puts the colour of the nearest solid pixel under the transparent ones, so that scaling and mip maps never drag in a dark or green rim."""
    if not (a >= .5).any(): return rgb
    idx = ndi.distance_transform_edt(a < .5, return_distances=False, return_indices=True)
    k = np.clip(a * 2 - .2, 0, 1)[..., None]
    return rgb * k + rgb[idx[0], idx[1]] * (1 - k)


def key(rgb, kind=None):
    """RGB on a flat background -> RGBA with straight alpha."""
    kind = kind or find_key(rgb); d = excess(rgb, kind); full = max(float(np.median(d[d > .8 * d.max()])), .2); bg = np.median(rgb[d > .8 * d.max()], 0)
    a = np.clip(1 - np.maximum(0, d - .03) / (full * .9), 0, 1); a = np.where(a < .06, 0, a)
    f = np.clip((rgb - (1 - a[..., None]) * bg) / np.maximum(a[..., None], .06), 0, 1)
    spill = np.maximum(excess(f, kind), 0)  # what is left of the key colour in the object itself
    for i in {"green": (1,), "blue": (2,), "magenta": (0, 2)}[kind]: f[..., i] -= spill
    # Further than some pixels from the background nothing can be a blend with it: a little of the key colour there is the object's own (a crimson gem on magenta) and stays as painted
    far = ndi.distance_transform_edt(d < .8 * full); own = (np.clip((far - 6) / 6, 0, 1) * np.clip((.35 - d / full) / .1, 0, 1))[..., None]
    f = f * (1 - own) + rgb * own; a = a * (1 - own[..., 0]) + own[..., 0]
    deep = far > 12
    if deep.any() and (lost := float(((a < .9) & deep).sum() / deep.sum())) > .02:
        print(f"  careful: {lost:.0%} of the inside turned transparent, because the object itself has much {kind} in it (or a soft glow). Have it painted on another background colour")
    return np.dstack([bleed(f, a), a])


def scale(img, w, h):
    """Resizes with premultiplied colour, the only way without fringes."""
    p = img.copy(); p[..., :3] *= p[..., 3:]
    p = np.clip(np.dstack([np.asarray(Image.fromarray(p[..., i]).resize((max(1, int(w)), max(1, int(h))), Image.LANCZOS)) for i in range(4)]), 0, 1)
    return np.dstack([bleed(np.clip(p[..., :3] / np.maximum(p[..., 3:], 1e-3), 0, 1), p[..., 3]), p[..., 3]])


def crop(img, t=.3):
    ys, xs = np.where(img[..., 3] > t)
    return img[ys.min():ys.max() + 1, xs.min():xs.max() + 1] if len(ys) else None


def square(img, n, fill, ref=None):
    """Centred in a square of n pixels; the longer side takes fill of it (ref: longest side of the whole set, to keep relative sizes)."""
    h, w = img.shape[:2]; s = n * fill / (ref or max(h, w)); b = scale(img, round(w * s), round(h * s)); o = np.zeros((n, n, 4), np.float32)
    y, x = (n - b.shape[0]) // 2, (n - b.shape[1]) // 2; o[y:y + b.shape[0], x:x + b.shape[1]] = b
    return np.dstack([bleed(o[..., :3], o[..., 3]), o[..., 3]])


def save(img, path): Image.fromarray((np.clip(img, 0, 1) * 255 + .5).astype(np.uint8), "RGBA").save(path)


def cells(img, cols, rows):
    H, W = img.shape[:2]; a = img[..., 3]
    for c in range(1, cols):
        if (x := a[:, W * c // cols]).max() > .3: print(f"  careful: something crosses the line between columns {c} and {c + 1} (at y {int(x.argmax())}); use --auto or have the sheet painted with more room")
    for r in range(1, rows):
        if (x := a[H * r // rows]).max() > .3: print(f"  careful: something crosses the line between rows {r} and {r + 1} (at x {int(x.argmax())})")
    return [img[H * r // rows:H * (r + 1) // rows, W * c // cols:W * (c + 1) // cols] for r in range(rows) for c in range(cols)]


def parts(img, gap):
    """Everything that stands by itself, in reading order. Pieces closer than gap pixels count as one."""
    m = ndi.binary_dilation(img[..., 3] > .3, iterations=max(1, gap // 2)); lab, n = ndi.label(m); found = []
    for i, s in enumerate(ndi.find_objects(lab), 1):
        p = img[s] * np.dstack([np.ones(lab[s].shape + (3,)), lab[s] == i]); c = crop(p)
        if c is not None and c.shape[0] * c.shape[1] > img.shape[0] * img.shape[1] * .0008: found.append(((s[0].start + s[0].stop) / 2, s[1].start, s[0].stop - s[0].start, c))
    found.sort(key=lambda f: f[0]); rows = []
    for f in found:
        if rows and f[0] - rows[-1][0][0] < .5 * max(f[2], rows[-1][0][2]): rows[-1].append(f)
        else: rows.append([f])
    return [f[3] for r in rows for f in sorted(r, key=lambda f: f[1])]


def preview(done, path, n=112):
    """All parts on a dark, a middle and a bright ground: a fringe shows on at least one of them."""
    S = Image.new("RGB", (max(1, len(done)) * n, 3 * n + 14), (20, 20, 22)); d = ImageDraw.Draw(S)
    for j, g in enumerate(((18, 18, 22), (120, 118, 112), (232, 228, 218))):
        d.rectangle([0, j * n, S.width, j * n + n], fill=g)
        for i, (name, a) in enumerate(done):
            h, w = a.shape[:2]; k = (n - 12) / max(h, w); im = Image.fromarray((scale(a, max(1, w * k), max(1, h * k)) * 255).astype(np.uint8), "RGBA"); S.paste(im, (i * n + (n - im.width) // 2, j * n + (n - im.height) // 2), im)
            if j == 2: d.text((i * n + 3, 3 * n + 1), name[:18], fill=(230, 220, 200))
    S.save(path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sheet"); ap.add_argument("out"); ap.add_argument("--grid", help="columns x rows, e.g. 4x3"); ap.add_argument("--auto", action="store_true"); ap.add_argument("--whole", action="store_true", help="crop only, keep the size and the proportions")
    ap.add_argument("--names", default=""); ap.add_argument("--size", type=int, default=256); ap.add_argument("--fill", type=float, default=.96); ap.add_argument("--same-scale", action="store_true", help="keep the parts in proportion to each other"); ap.add_argument("--gap", type=int, default=12); ap.add_argument("--key", choices=("green", "blue", "magenta"))
    o = ap.parse_args(); out = Path(o.out); out.mkdir(parents=True, exist_ok=True); img = key(load(o.sheet), o.key)
    if o.grid: c, r = map(int, o.grid.lower().split("x")); ps = cells(img, c, r)
    elif o.auto: ps = parts(img, o.gap)
    else: ps = [img]
    names = o.names.split(",") if o.names else [f"part_{i + 1:02d}" for i in range(len(ps))]
    if len(names) != len(ps): sys.exit(f"{len(ps)} parts but {len(names)} names: {o.names}")
    got = [(n.strip(), crop(p)) for n, p in zip(names, ps) if n.strip()]; empty = [n for n, p in got if p is None]; got = [(n, p) for n, p in got if p is not None]
    ref = max(max(p.shape[:2]) for _, p in got) if o.same_scale and got else None
    done = [(n, p if o.whole else square(p, o.size, o.fill, ref)) for n, p in got]
    for n, p in done: save(p, out / f"{n}.png")
    preview(done, out / "_preview.png"); small = [f"{n} ({max(p.shape[:2])} px)" for n, p in got if not o.whole and max(p.shape[:2]) < o.size]
    print(f"{len(done)} parts -> {out}"); [print(f"  {n}: {p.shape[1]}x{p.shape[0]}") for n, p in done if o.whole]
    if small: print("  careful: enlarged, the sheet has too few pixels for", ", ".join(small))
    if empty: sys.exit("nothing found for: " + ", ".join(empty))


if __name__ == "__main__": main()
