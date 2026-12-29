"""Can a figure be told from the ground? Measures the outline of a figure in pictures of the game, for one or several settings of light.

  python outline.py shots/before shots/after                       two settings, same places: a table and one sheet each, worst first
  python outline.py shots/before --flat ffffff --out review

Every folder is one setting. For every place it holds two pictures of the same moment and camera:
  p00.png      as in the game
  p00_m.png    the same with the figure in one flat, unlit colour: the mask. Magenta (ff00ff) is a good one; --flat says which.
Along the outline the mean colour of a narrow band inside is compared with that of a band outside (distance in CIE Lab).
  readable = share of the outline with a distance of at least --limit (28).
28 was found by eye on one game: with a median of 24, most of it lightness, a dark figure on dark blue ground was judged as "nearly gone".
The shadow of the figure counts as ground: a light figure gains by it, a dark one loses.
Compare settings with it; take the absolute number only as a hint. It knows nothing about movement, outlines drawn by the game, or how pretty it is.
Needs numpy, scipy, Pillow."""
import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ni

sys.dont_write_bytecode = True
from lookcommon import lab, picture, place, stop


def mask_of(game, flat, colour, tolerance, at):
    """The part of the flat picture that has the flat colour and is not like that in the game picture; the piece nearest to `at` wins."""
    w = (np.linalg.norm(flat.astype(float) - colour, axis=-1) < tolerance) & (np.abs(flat.astype(int) - game).max(-1) > 30)
    if not w.any():
        return w
    y, x = np.nonzero(w); cut = slice(max(0, y.min() - 4), y.max() + 5), slice(max(0, x.min() - 4), x.max() + 5); w[cut] = ni.binary_fill_holes(ni.binary_closing(w[cut], iterations=2))
    l, n = ni.label(w)
    if not n:
        return w
    size = ni.sum(w, l, range(1, n + 1)); mid = ni.center_of_mass(w, l, range(1, n + 1)); h, b = w.shape
    far = [math.hypot(m[1] / b - at[0], (m[0] - at[1] * h) / b) for m in mid]
    return l == 1 + int(np.argmax([s / (1 + 20 * f) for s, f in zip(size, far)]))


def measure(game, w, limit, band):
    y, x = np.nonzero(w); high = int(np.ptp(y)) + 1; k = band or max(2, round(high / 25)); m = 6 * k                   # only the figure and its surroundings, or large pictures take minutes
    cut = slice(max(0, y.min() - m), y.max() + m + 1), slice(max(0, x.min() - m), x.max() + m + 1); L, w = lab(game[cut]), w[cut]
    edge = w & ~ni.binary_erosion(w); near = ni.binary_dilation(edge, iterations=k); out = near & ~ni.binary_dilation(w); inn = near & w
    def mean(m):
        s = k * .6; return np.stack([ni.gaussian_filter(L[..., i] * m, s) for i in range(3)], -1) / np.maximum(ni.gaussian_filter(m.astype(np.float32), s), 1e-4)[..., None]
    d = np.linalg.norm(mean(inn) - mean(out), axis=-1)[edge]
    return dict(readable=float((d >= limit).mean()), median=float(np.median(d)), figure_L=float(L[..., 0][w].mean()), ground_L=float(L[..., 0][out].mean()),
                ground_a=float(L[..., 1][out].mean()), ground_b=float(L[..., 2][out].mean()), height_px=high, band_px=k)


def sheet(rows, title, path, size):
    c = min(5, max(1, len(rows))); S = Image.new("RGB", (c * size, math.ceil(len(rows) / c) * size + 22)); D = ImageDraw.Draw(S); D.text((8, 5), title, fill=(255, 220, 120))
    for i, (name, a, w, q) in enumerate(rows):
        cy, cx = (int(v.mean()) for v in np.nonzero(w)); a = np.pad(a, ((size, size), (size, size), (0, 0))); half = size // 2
        o = (i % c * size, i // c * size + 22); S.paste(Image.fromarray(a[cy + size - half:cy + size + half, cx + size - half:cx + size + half]), o)
        D.text((o[0] + 6, o[1] + 4), f"{name}  {q['readable']:.0%}  d{q['median']:.0f}  figure {q['figure_L']:.0f} ground {q['ground_L']:.0f}", fill=(255, 220, 120))
    S.save(path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folders", nargs="+"); ap.add_argument("--flat", default="ff00ff"); ap.add_argument("--tolerance", type=float, default=110)
    ap.add_argument("--limit", type=float, default=28); ap.add_argument("--band", type=int, default=0, help="pixels on each side of the outline; default: height of the figure / 25")
    ap.add_argument("--at", help="where the figure stands, per cent of the picture from left and top; default the middle, 50,50. A camera behind the figure has it lower, for example 50,69"); ap.add_argument("--suffix", default="_m"); ap.add_argument("--out", default=".")
    ap.add_argument("--size", type=int, default=300, help="edge of one crop on the sheet, 1:1 pixels")
    a = ap.parse_args(); colour = np.array([int(a.flat[i:i + 2], 16) for i in (0, 2, 4)], float); at = place(a.at or "50,50"); out = Path(a.out); out.mkdir(parents=True, exist_ok=True); per = {}
    told = False
    for f in map(Path, a.folders):
        if not f.is_dir():
            stop(f"not a folder: {f}")
        rows = []
        for g in sorted(f.glob("*.png")):
            m = g.with_name(g.stem + a.suffix + ".png")
            if g.stem.endswith(a.suffix) or not m.exists():
                continue
            game, flat = picture(g), picture(m)
            if game.shape != flat.shape:
                stop(f"{g.name} and its mask differ in size")
            w = mask_of(game, flat, colour, a.tolerance, at)
            if w.sum() < 50:
                print(f"WARN  {f.name}/{g.name}: no figure found in the mask picture (hidden behind something, or --flat/--tolerance do not fit)"); continue
            y, x = np.nonzero(w); c = (x.mean() / w.shape[1], y.mean() / w.shape[0])
            if not told and math.hypot(c[0] - at[0], c[1] - at[1]) > .1:
                told = True; print(f"WARN  {f.name}/{g.name}: the figure found stands at {c[0] * 100:.0f},{c[1] * 100:.0f} and not at {a.at or 'the middle'}. If that is your figure, give --at {c[0] * 100:.0f},{c[1] * 100:.0f}; if not, the mask caught something else")
            rows.append((g.stem, game, w, measure(game, w, a.limit, a.band)))
        if not rows:
            stop(f"{f}: no pair name.png + name{a.suffix}.png with a figure")
        rows.sort(key=lambda r: r[3]["readable"]); s = np.array([r[3]["readable"] for r in rows]); av = lambda k: np.mean([r[3][k] for r in rows]); per[f.name] = {r[0]: r[3] for r in rows}
        print(f"{f.name:20} {len(rows):3} places   readable outline: mean {s.mean():4.0%}  worst {s.min():4.0%} ({rows[0][0]})   figure L {av('figure_L'):.0f}  ground L {av('ground_L'):.0f} a {av('ground_a'):+.0f} b {av('ground_b'):+.0f}   figure {av('height_px'):.0f} px high")
        sheet(rows, f"{f.name}   worst first, 1:1   readable: mean {s.mean():.0%}, worst {s.min():.0%}", out / f"outline_{f.name}.png", a.size)
        (out / f"outline_{f.name}.json").write_text(json.dumps(per[f.name], indent=1), encoding="utf-8")
    if len(per) > 1:
        same = sorted(set.intersection(*(set(v) for v in per.values()))); names = list(per); first = names[0]
        print(f"\nplace by place against {first} ({len(same)} places in common)")
        for n in names[1:]:
            d = np.array([per[n][p]["readable"] - per[first][p]["readable"] for p in same])
            if len(d):
                print(f"  {n:20} better at {int((d > .02).sum())}, worse at {int((d < -.02).sum())}, mean change {d.mean():+.0%}, lowest change {d.min():+.0%} at {same[int(np.argmin(d))]}")


if __name__ == "__main__":
    main()
