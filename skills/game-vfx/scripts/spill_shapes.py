"""Draws splashes that do not look stamped: thrown in one direction, a jet, a smear, loose drops, a round splash. White and grey paint on black, ready for pack_fx_texture.py.

  python spill_shapes.py out_folder [--size 1024] [--seed 7] [--kinds fling,fling,jet,smear,drops,drops,splash]

Up in the picture is the way the blow went, the origin lies at the lower end: turn the decal along the blow by only +-15 degrees. Four round stars turned at random still look like one stamp.
Works for blood, slime, paint, oil, mud, coolant, juice. Three flat tones and a wet light suit painted styles; for a realistic look keep the shapes and take only the alpha. Needs numpy, scipy, pillow."""
import argparse, os
import numpy as np
from PIL import Image
from scipy.fft import fft2, fftfreq, ifft2
from scipy.ndimage import gaussian_filter
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def cloud(n, scale, r, blur): f = np.hypot(fftfreq(n)[:, None], fftfreq(n)[None]); amp = np.where(f > 0, 1 / (f + .5 / scale) ** 3.2, 0) * (f > .4 / scale); c = gaussian_filter(ifft2(fft2(r.standard_normal((n, n))) * amp).real, blur); return c / (np.abs(c).max() + 1e-9) * .5
KIND = dict(fling=(.42, .085, 13, .95), jet=(.20, .060, 9, 1.15), smear=(.10, .075, 5, 1.1))   # spread in radians, size of the core, streaks, how far they fly
def draw(kind, seed, n):
    r = np.random.default_rng(seed); y, x = np.mgrid[:n, :n].astype(np.float32); x = (x / n - .5) * 2.05; y = (.5 - y / n) * 2.05; w1, w2 = cloud(n, n * .30, r, n / 60), cloud(n, n * .10, r, n / 110); px, py = x + w1 * .12 + w2 * .03, y + w2 * .045 - w1 * .06; f = np.zeros((n, n), np.float32); O = np.array([0., -.66 if kind in KIND else 0.])
    def drop(cx, cy, a, b, ang, k=1.): s, c = np.sin(ang), np.cos(ang); dx, dy = px - cx, py - cy; u, v = dx * s + dy * c, dx * c - dy * s; np.add(f, k * np.exp(-1.6 * ((u / a) ** 2 + (v / b) ** 2)), out=f)   # a along ang (0 = up), b across; drops near each other run together
    def streak(o, ang, length, r0, bulb):
        d = np.array([np.sin(ang), np.cos(ang)]); bend = r.normal(0, .10)
        for t in np.linspace(0, 1, max(6, int(length / .035))): p = o + d * length * t + np.array([d[1], -d[0]]) * bend * t * t * length; q = r0 * (1 - t) ** 2.4 + .0015 + bulb * np.exp(-((t - 1) / .13) ** 2); drop(*p, .030 + q * .9, q, ang, .85)   # the neck gets so thin that it tears off
    if kind == "drops":
        for _ in range(34): a = r.uniform(0, 2 * np.pi); d = r.uniform(0, .8) ** .8; s = .018 + .075 * r.random() ** 2.6; drop(d * np.sin(a) * .8, d * np.cos(a), s * r.uniform(1.1, 2.), s, r.normal(0, .5))
    elif kind == "splash":
        for _ in range(10): drop(r.normal(0, .13), r.normal(0, .13), r.uniform(.10, .19), r.uniform(.09, .16), r.uniform(0, 3))
        for i in range(17): a = i / 17 * 2 * np.pi + r.normal(0, .12); streak(np.array([np.sin(a), np.cos(a)]) * .16, a, r.uniform(.25, .75), r.uniform(.02, .05), r.uniform(.01, .04))
    else:
        cone, core, ns, far = KIND[kind]
        for _ in range(9): c = O + np.array([r.normal(0, .085), r.normal(0, .06)]); s = core * r.uniform(.55, 1.05); drop(*c, s * r.uniform(1, 1.5), s, r.normal(0, .5))
        for _ in range(ns): streak(O + np.array([r.normal(0, .05), r.uniform(0, .10)]), r.normal(0, cone), far * r.uniform(.35, 1.), r.uniform(.026, .060), r.uniform(.012, .040))
        for t in np.linspace(0, 1, 26) if kind == "smear" else (): drop(O[0] + r.normal(0, .02) + .10 * np.sin(t * 2.4 + seed), O[1] + 1.15 * t, .07, .085 * (1 - .55 * t), 0, .8)
        for _ in range(58): a = r.normal(0, cone * 1.15); d = r.uniform(.22, 1.55); s = .009 + .036 * r.random() ** 2.4 * (1.65 - d); drop(O[0] + d * np.sin(a), O[1] + d * np.cos(a), s * r.uniform(1.5, 4.2), s, a)
    al = ss(.40, .46, gaussian_filter(f, 1.2)); h = gaussian_filter(np.clip(f, 0, 1.6), 7 * n / 1024); gy, gx = np.gradient(h); lit = np.clip((gx + gy) * 34 * n / 1024, -1, 1); l = .50 + .20 * ss(.30, .42, ss(.45, 1.1, h) + w2 * .5) + .16 * ss(.12, .20, lit) - .16 * ss(.12, .22, -lit); m = ss(1., .94, np.maximum(np.abs(x), np.abs(y))); return np.clip((l + .35 * ss(.52, .60, lit) * ss(.5, .8, h)) * al * m, 0, 1)
if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); A = p.add_argument; A("out"); A("--size", type=int, default=1024); A("--seed", type=int, default=7); A("--kinds", default="fling,fling,jet,smear,drops,drops,splash"); a = p.parse_args(); os.makedirs(a.out, exist_ok=True)
    for i, k in enumerate(a.kinds.split(",")):
        if k not in (*KIND, "drops", "splash"): raise SystemExit(f"no kind '{k}': fling jet smear drops splash")
        f = os.path.join(a.out, f"{k}{i}.png"); Image.fromarray((draw(k, a.seed + i * 13, a.size) * 255).astype(np.uint8)).save(f); print(f)
