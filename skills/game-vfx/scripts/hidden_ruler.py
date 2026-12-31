"""Measures whether effects hide what a player must see: fighters, warnings, the own figure.

  python hidden_ruler.py shots.json [--limit 0.34] [--seconds 0.35]

Take pairs of pictures of the SAME moment, once with and once without effects (hold the game: time step almost zero, camera shake off, temporal anti-aliasing off, hide the effects, wait 3 to 4 frames, second shot).
Ten pairs a second are enough. Keep dx and dy at 0: a shake between the two shots looks like a hidden figure.
shots.json: [{"t": 12.3, "with": "a.png", "without": "b.png", "subjects": [{"id": "own hero", "box": [x0, y0, x1, y1]}, {"id": "far one", "box": [...], "control": true}]}, ...]
"control" marks somebody with no effect near: they must come out at about 0.9 or more, otherwise the pictures do not fit and the numbers mean nothing.
Result per subject: how much of its drawing survives (1 all, 0 nothing), and every stretch below --limit that lasts longer than --seconds.
How: both pictures softened a little (grain!), then block by block the drawing with effects is fitted to the one without; slope times likeness. A tint or a light is not hiding, paint over it is.
It does not see: whether the eye is drawn away by something bright elsewhere. Needs numpy, scipy, pillow."""
import argparse, collections, json, os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
def load(p, soft): return np.stack([gaussian_filter(c, soft) for c in np.moveaxis(np.asarray(Image.open(p).convert("RGB"), np.float32), -1, 0)], -1)
def seen(a, b, box, cell=8):
    """share of the picture b that is still there in a, inside the ellipse of the box; None where b has no drawing at all"""
    x0, y0, x1, y1 = (int(v) for v in box); H, W = b.shape[:2]; x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H); mx, my, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, max((x1 - x0) / 2, 1), max((y1 - y0) / 2, 1); s = w = 0.
    for y in range(y0, y1 - cell + 1, cell):
        for x in range(x0, x1 - cell + 1, cell):
            if ((x + cell / 2 - mx) / rx) ** 2 + ((y + cell / 2 - my) / ry) ** 2 > 1: continue
            p, q = a[y:y + cell, x:x + cell], b[y:y + cell, x:x + cell]; p, q = p - p.mean((0, 1)), q - q.mean((0, 1)); bb = (q * q).sum()
            if bb < cell * cell * 18: continue
            ab = (p * q).sum(); like = np.clip((ab / np.sqrt(max((p * p).sum() * bb, 1e-6)) - .15) / .35, 0, 1); g = np.sqrt(bb); s += g * np.clip(ab / bb, 0, 1) * like * like * (3 - 2 * like); w += g
    return s / w if w else None
def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); A = p.add_argument; A("shots"); A("--limit", type=float, default=.34); A("--seconds", type=float, default=.35); A("--soft", type=float, default=2., help="blur in pixels, for 720p; more for bigger pictures"); a = p.parse_args(); S = sorted(json.load(open(a.shots)), key=lambda s: s["t"]); root = os.path.dirname(os.path.abspath(a.shots)); all_, run, bad, control = collections.defaultdict(list), {}, [], []
    def close(i, t):
        if i in run: f, low, at = run.pop(i); (t - f >= a.seconds - 1e-6) and bad.append((f, i, t - f, low, at))
    if len(S) < 2: sys.exit("at least two moments are needed")
    for s in S:
        x, y = (load(os.path.join(root, s[k]), a.soft) for k in ("with", "without"))
        if x.shape != y.shape: sys.exit(f"{s['with']} and {s['without']} differ in size")
        here = set()
        for u in s["subjects"]:
            v = seen(x, y, u["box"])
            if v is None: continue
            if u.get("control"): control.append(v); continue
            i = u["id"]; here.add(i); all_[i].append(v)
            if v >= a.limit: close(i, s["t"])
            else: f, low, at = run.get(i, (s["t"], 2., 0.)); run[i] = (f, v, s["t"]) if v < low else (f, low, at)
        for i in [i for i in run if i not in here]: close(i, s["t"])
    for i in list(run): close(i, S[-1]["t"])
    for i, v in sorted(all_.items()): print(f"{i:24} seen {np.mean(v):.2f} on average, least {min(v):.2f}, {len(v)} pictures")
    print("control: " + (f"{np.mean(control):.2f} (should be 0.9 or more{'' if np.mean(control) >= .9 else ': the two pictures of a pair do not show the same moment, or something still moves in them'})" if control else "none given, so nobody knows how good these numbers are"))
    for f, i, d, low, at in sorted(bad): print(f"HIDDEN {i} for {d:.2f} s from {f:.2f}, least {low:.2f} at {at:.2f}")
    print(f"{len(bad)} moments longer than {a.seconds} s"); sys.exit(1 if bad else 0)
if __name__ == "__main__": main()
