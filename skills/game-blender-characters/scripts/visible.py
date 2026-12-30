"""visible.py MODEL.glb --what iris [--camera 50,15,36,1080]     how much of the eyes (or a badge, a weapon grip ...) does the player see from the game camera, and what covers it?

    python visible.py sculpt.glb --what iris --camera 50,15,36,1080
    python visible.py sculpt.glb --what iris --camera 50,15,36,1080 --bow 8 --hide "^cap" --pic eyes.png

--what     regular expression, material or part name. Use a model that still has its materials (the sculpt, or the game mesh before the textures)
--camera   the game's: degrees down, metres to the figure, vertical field of view, height of the picture in pixels
--bow      extra degrees, because a running or aiming figure bends its head forward (5 to 8)
--hide     the same count without these parts, for a guess of your own
--open     regular expression: parts through which one can see (lids that are only a rim, glasses)
"covered by" names what lies ON TOP. Under the hat often lies the brow, and then taking the hat away wins nothing. So the last line says what one would GAIN by removing each part, one at a time;
"nothing alone" = two things cover the same place, and the cause is usually the head itself.
Reading it: 100 % = as much as with nothing in front of it. An eye that is meant to be noticed wants 25 % and more in the directions from -40 to 40, and two pixels in height.
Below 10 % the player sees a face without eyes. Cures in the order that cost least: brow higher or further back, eyes 1 to 4 % of the figure's height further forward,
the brim shorter or tilted back 10 to 15 degrees, last of all a glow. Needs numpy, numba, opencv-python."""
import argparse
import re
import sys

import cv2
import numpy as np

sys.dont_write_bytecode = True
from common import GAME, Part, camera, game_camera, merge, read_glb, shot, stop


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("model"); a.add_argument("--what", required=True); a.add_argument("--camera", default=GAME); a.add_argument("--bow", type=float, default=0)
    a.add_argument("--yaws", default="0,20,-20,40,-40,60,-60", help="write --yaws=-90,0,90 when the first one is negative"); a.add_argument("--hide"); a.add_argument("--open"); a.add_argument("--pic")
    o = a.parse_args()
    down, k = game_camera(o.camera)
    parts = read_glb(o.model)[0]
    if o.open:
        parts = [p for p in parts if not re.search(o.open, p.name)]
    tall = max(p.v[:, 2].max() for p in parts) - min(p.v[:, 2].min() for p in parts)
    label, where, base = [], [], 0
    for p in parts:
        hit = np.array([bool(re.search(o.what, m[0])) for m in p.mats])[p.mat] | bool(re.search(o.what, p.name))
        where.append(hit)
    if not sum(h.sum() for h in where):
        stop(f"nothing is called '{o.what}'. Materials: {sorted({m[0] for p in parts for m in p.mats})}, parts: {[p.name for p in parts]}")
    points = np.concatenate([p.v[p.f[h].ravel()] for p, h in zip(parts, where) if h.any()])
    middle, size = (points.min(0) + points.max(0)) / 2, max(1.5 * float(np.linalg.norm(np.ptp(points, axis=0))), .05 * tall)
    px = 900
    pixel = size / px                                                                # metres
    real = 1 / k                                                                     # metres per pixel of the player's screen

    def seen(yaw, keep):
        q = [(p, h) for p, h in zip(parts, where) if keep(p)]
        alone = [Part(p.name, p.v, p.f[h]) for p, h in q if h.any()]
        if not alone:
            stop("--hide hides the thing itself")
        whole = merge([Part(p.name, p.v, p.f) for p, _ in q])
        hits = np.concatenate([h for _, h in q])
        owner = np.concatenate([np.full(len(p.f), i) for i, (p, _) in enumerate(q)])
        pitch = down + o.bow
        t0 = shot(merge(alone), yaw, pitch, middle, size, px)[0] >= 0
        t = shot(whole, yaw, pitch, middle, size, px)[0]
        good = t0 & (t >= 0) & hits[np.maximum(t, 0)]
        cover = np.bincount(owner[t[t0 & ~good & (t >= 0)]], minlength=len(q)) / max(t0.sum(), 1)
        spots = cv2.connectedComponentsWithStats(good.astype(np.uint8))[2][1:]        # both eyes are two spots: the higher one counts
        return good.sum() / max(t0.sum(), 1), spots[:, 3].max() * pixel / real if len(spots) else 0., [(q[i][0].name, cover[i]) for i in np.argsort(-cover) if cover[i] > .03], (whole, owner, hits)

    yaws = [float(x) for x in o.yaws.split(",")]
    print(f"'{o.what}' from {down:.0f}" + (f" + {o.bow:.0f}" if o.bow else "") + f" degrees above, {k:.0f} pixels per metre")
    result = []
    for y in yaws:
        s, high, cover, _ = seen(y, lambda p: True)
        result.append(s)
        line = f"  yaw {y:4.0f}: {s * 100:5.1f} % seen, {high:4.1f} px high"
        if o.hide:
            line += f"   without '{o.hide}': {seen(y, lambda p: not re.search(o.hide, p.name))[0] * 100:5.1f} %"
        print(line + ("   covered by " + ", ".join(f"{n} {c * 100:.0f} %" for n, c in cover[:4]) if cover else ""))
    front = [s for s, y in zip(result, yaws) if abs(y) <= 40]
    mean = np.mean(front or result)
    print(f"  mean within 40 degrees: {mean * 100:.0f} %")
    turns = [y for y in yaws if abs(y) <= 40] or yaws
    gain = {}
    for name in sorted({n for y in turns for n, _ in seen(y, lambda p: True)[2]}):      # only what covers anything at all
        if not any(h.any() for p, h in zip(parts, where) if p.name == name):
            gain[name] = np.mean([seen(y, lambda p: p.name != name)[0] for y in turns]) - mean
    big = [f"{n} +{g * 100:.0f}" for n, g in sorted(gain.items(), key=lambda q: -q[1]) if g > .01]
    print("  to gain by removing one part: " + (", ".join(big) if big else "nothing alone") + (" (percentage points)" if big else ""))
    if o.pic:
        from common import vertex_normals
        from look import label as write
        from look import render
        whole = merge(parts)
        n = vertex_normals(whole.v, whole.f)
        out = [write(render(whole, n, y, down + o.bow, middle, max(size * 3, .3 * tall), 420, mode="flat")[0], f"yaw {y:.0f}") for y in yaws[:5]]
        if not cv2.imwrite(o.pic, np.concatenate(out, 1)[..., ::-1]):
            stop(f"cannot write {o.pic}")


if __name__ == "__main__":
    main()
