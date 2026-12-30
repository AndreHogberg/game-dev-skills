"""crowd.py OUT.png FIGURE.glb [pose2.glb ...] [--others A.glb B.glb]     a small crowd at the size the player gets, moving in four directions, on your floors and in plain black

    python crowd.py crowd.png low.glb                                                       with the first volumes, before anything is painted
    python crowd.py crowd.png new.glb --others ghoul.glb hound.glb --camera 50,15,36,1080 --floors 8b7b69,54566a
    python crowd.py crowd.png new.glb --against old.glb                                      the old version above, the new one below

Draw this picture FIRST and after every change. One figure from the front, standing still and large, hides what a player looks at most: backs, from above, in motion, several at once.
Several .glb of the same figure are dealt out to the copies: export a few frames of the run, the attack and the idle once a rig exists. Until then --lean tips the figure forward.
--camera  the game's: degrees down, metres to the figure, VERTICAL field of view in degrees, height of the picture in pixels. One pixel here = one pixel on the player's screen
--lean    degrees the whole figure bends forward (12)        --count    number of copies (6)            --zoom 2   the same pixels, larger
--floors  colours of the ground, hex, lightest and darkest of the game      --others  what else runs about there; the picture has to answer: which of them is which?
Read it at 100 %, first the black column: can you name every figure from all four sides? Then the colours: what is the first thing you see from behind?
Printed per direction: brightness of the figure (0..100) and how much of it is lighter or darker than the floor by more than 15.
THIS NUMBER COUNTS BRIGHTNESS ONLY. IT KNOWS NOTHING OF COLOUR OR MEANING: a dark brown net got the best number of four and read as long hair. Use it for old against new (a monster that
vanished from behind went from 38 to 54 %), decide by the picture. To compare with: a friendly round figure in blue, cream and straw had 36 to 63 % on grass and sand, three villagers 64 to 80 %.
No perspective, one sun, simple shadows: outlines and contrast are right, the mood is not. Colours come from the maps inside the .glb, or NAME_BC.png beside it, or the materials.
Needs numpy, numba, opencv-python. About 15 seconds."""
import argparse
import os
import sys

import cv2
import numpy as np

sys.dont_write_bytecode = True
from common import GAME, camera, corner_mix, game_camera, merge, norm, raster, read_glb, stop, vertex_normals

SUN = norm(np.array([-.45, -.35, .82]))
WAYS = ((0, "towards us"), (90, "to the right"), (180, "away"), (270, "to the left"))


def load(path):
    parts, _, inside = read_glb(path)
    p = merge(parts)
    beside = path[:-4] + "_BC.png"
    img = cv2.imread(beside) if os.path.exists(beside) else cv2.imdecode(np.frombuffer(inside["color"], np.uint8), 1) if "color" in inside else None
    if img is not None and any(q.uv is None for q in parts):
        img = None
    if img is not None and max(img.shape) > 1024:                                    # as small as the engine would take it at this distance
        img = cv2.resize(img, (1024, 1024), interpolation=cv2.INTER_AREA)
    v = p.v.astype(float)
    v[:, :2] -= (v[:, :2].min(0) + v[:, :2].max(0)) / 2 if abs(v[:, :2]).max() > 50 else 0
    return dict(name=os.path.basename(path)[:-4], v=v - [0, 0, v[:, 2].min()], f=p.f, n=vertex_normals(p.v, p.f), uv=p.uv, img=None if img is None else img[..., ::-1].astype(np.float32) / 255,
                flat=np.array([c for _, c in p.mats])[p.mat], tall=float(np.ptp(v[:, 2])))


def placed(fig, yaw, lean, at):
    a, b = np.radians(yaw), np.radians(lean)
    tip = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]])            # the head goes towards -y, forward
    turn = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    m = turn @ tip
    v = fig["v"] @ m.T
    if lean:
        v[:, 2] -= v[:, 2].min()
    return v + [*at, 0], fig["n"] @ m.T


def noise(w, h, cell, seed):
    q = np.random.default_rng(seed).random((h // cell + 3, w // cell + 3)).astype(np.float32) - .5
    return cv2.resize(q, (w, h), interpolation=cv2.INTER_LINEAR)


def lightness(rgb):
    y = (np.asarray(rgb, float) ** 2.2) @ [.2126, .7152, .0722]
    return np.where(y > .008856, 116 * np.cbrt(y) - 16, 903.3 * y)


def scene(copies, others, yaw, floor, k, pitch, lean, wide, ss=3):
    """floor None = black outlines. -> picture 0..1, mask of the main figures"""
    tall = copies[0]["tall"]
    n = max(len(copies), 1)
    step = wide / n
    spots = [((i - (n - 1) / 2) * step, .32 * tall if i % 2 == 0 else -.38 * tall) for i in range(n)]
    away = -.38 * tall - 1.05 * max([tall] + [o["tall"] for o in others])
    crew = [(c, s, True) for c, s in zip(copies, spots)] + [(o, ((i - (len(others) - 1) / 2) * wide / max(len(others), 1), away), False) for i, o in enumerate(others)]
    d, r, u = camera(0, pitch)
    far = .32 * tall * u[1] + 1.12 * tall * max(u[2], .35) + .25 * tall
    near = ((away if others else -.38 * tall) * u[1]) - .45 * tall
    w, h, kk = int((wide + 1.2 * tall) * k) * ss, int((far - near) * k) * ss, k * ss
    x_, y_ = lambda p: w / 2 + p @ r * kk, lambda p: (far - p @ u) * kk
    if floor is None:
        img = np.full((h, w, 3), .8, np.float32)
    else:
        img = np.array(floor, np.float32) * (1 + noise(w, h, 40 * ss, 1) * .1 + noise(w, h, 6 * ss, 2) * .05)[..., None]
    z, mine, posed = np.full((h, w), -1e9, np.float32), np.zeros((h, w), np.float32), []
    for i, (fig, at, main_) in enumerate(crew):
        posed.append((fig, *placed(fig, yaw + i * 37 % 26 - 13, lean if main_ else 0, at), main_))
    if floor is not None:
        s = np.zeros((h, w), np.float32)
        for fig, v, _, _ in posed:
            q = v - SUN * (v[:, 2:] / SUN[2])
            s = np.maximum(s, raster(x_(q), y_(q), np.zeros(len(q)), fig["f"], w, h)[0] >= 0)
        img *= (1 - .55 * cv2.GaussianBlur(s.astype(np.float32), (0, 0), 1.2 * ss))[..., None]
    for fig, v, nn, main_ in posed:
        t, q, bar = raster(x_(v), y_(v), v @ d, fig["f"], w, h)
        m = (t >= 0) & (q > z)
        z[m] = q[m]
        mine[m] = main_
        if floor is None:
            img[m] = 0
            continue
        full = t >= 0
        nm = np.zeros((h, w, 3), np.float32); nm[full] = norm(corner_mix(nn, fig["f"], t, bar))
        col = np.zeros((h, w, 3), np.float32)
        if fig["img"] is None:
            col[full] = fig["flat"][t[full]]
        else:
            uv = corner_mix(fig["uv"], fig["f"], t, bar)
            H, W = fig["img"].shape[:2]
            col[full] = fig["img"][np.clip((1 - uv[:, 1]) * H, 0, H - 1).astype(int), np.clip(uv[:, 0] * W, 0, W - 1).astype(int)]
        e, a, dark = np.where(full, q, 0).astype(np.float32), full.astype(np.float32), 0
        for s in (3 * ss, 8 * ss):                                                 # what lies deeper than its surroundings gets darker
            b = cv2.GaussianBlur(e, (0, 0), s) / np.maximum(cv2.GaussianBlur(a, (0, 0), s), 1e-3)
            dark = dark + np.clip((b - e) / (s / kk * 1.2), 0, 1) * .3
        light = np.clip(nm[m] @ SUN, 0, 1)[:, None] * [1.25, 1.12, .95] + (.42 + .22 * nm[m][:, 2:]) * [.85, .92, 1.08]
        img[m] = np.clip(col[m] ** 2.2 * light * (1 - dark[m])[:, None], 0, 1) ** (1 / 2.2)
    size = (w // ss, h // ss)
    return cv2.resize(np.clip(img, 0, 1), size, interpolation=cv2.INTER_AREA), cv2.resize(mine, size, interpolation=cv2.INTER_AREA) > .6


def sheet(figs, others, o, floors, title=""):
    copies = [figs[i % len(figs)] for i in range(o.count)]
    down, k = game_camera(o.camera)
    wide = o.count * .8 * figs[0]["tall"]
    rows = []
    for yaw, name in WAYS:
        row, text = [], []
        for c, floor in floors + [(None, None)]:
            img, m = scene(copies, others, yaw, floor, k, down, o.lean, wide)
            row.append(img)
            if floor is not None and m.any():
                l = lightness(img[m])
                text.append(f"on {c}: {np.median(l):.0f}, stands out in brightness {100 * np.mean(np.abs(l - lightness(floor)) > 15):.0f} %")
        row = np.hstack(row)
        row = cv2.resize(row, None, fx=o.zoom, fy=o.zoom, interpolation=cv2.INTER_NEAREST) if o.zoom > 1 else row
        row = (row * 255).astype(np.uint8).copy()
        for c, w in (((0, 0, 0), 3), ((255, 255, 255), 1)):
            cv2.putText(row, title + name, (6, 16), 0, .5, c, w, cv2.LINE_AA)
        rows.append(row)
        print(f"  {title}{name:13s} " + "   ".join(text))
    return np.vstack(rows)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("out"); a.add_argument("figure", nargs="+"); a.add_argument("--others", nargs="*", default=[]); a.add_argument("--against", nargs="*", default=[])
    a.add_argument("--camera", default=GAME); a.add_argument("--lean", type=float, default=12)
    a.add_argument("--count", type=int, default=6); a.add_argument("--zoom", type=int, default=1); a.add_argument("--floors", default="8b7b69,54566a")
    o = a.parse_args()
    if not o.out.lower().endswith((".png", ".jpg")):
        stop(f"the first name is the picture to write, for example crowd.png (got {o.out})")
    floors = [(c, tuple(int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))) for c in o.floors.replace("#", "").split(",")]
    figs, others, old = [[load(p) for p in q] for q in (o.figure, o.others, o.against)]
    img = sheet(figs, others, o, floors, "new: " if old else "")
    if old:
        top = sheet(old, others, o, floors, "old: ")
        w = max(top.shape[1], img.shape[1])
        fit = lambda q: np.hstack([q, np.zeros((len(q), w - q.shape[1], 3), np.uint8)])
        img = np.vstack([fit(top), np.full((8, w, 3), (220, 60, 60), np.uint8), fit(img)])
    if not cv2.imwrite(o.out, img[..., ::-1]):
        stop(f"cannot write {o.out}")
    print(f"{o.out}: {img.shape[1]} x {img.shape[0]}, look at it at 100 % ({game_camera(o.camera)[1]:.0f} pixels per metre)")


if __name__ == "__main__":
    main()
