"""measure.py: turns the paintings of a figure into measuring tools.

    python measure.py --height 1.6 --front front.png --left left.png --back back.png [--right right.png] [--out work]

Writes into --out
  cut_<view>.png     the figure without its flat background
  views.json         scale, axis and floor of every painting, read by all other scripts. Correct it by hand where you know better (cx = column of the axis)
  rows_<view>.csv    outline in metres every 2 % of the height: left edge, right edge, width
  grid_<view>.png    the painting with a pixel grid. For exact points: --crop front,300,80,420   (view, column, row, size) writes an enlarged piece with a fine grid.
                     Read coordinates only from such a piece: by eye from the whole picture they were wrong by up to 30 pixels
and prints where the paintings contradict each other (they are painted one after another, so they always do somewhere).
The lowest painted pixel counts as the floor (z = 0). For something that hangs above it (a coat alone, a flying figure) correct "floor" in views.json by hand, or all paint lands too low.
The paintings: straight on, no perspective, whole figure, one flat background colour. left = the figure's OWN left side.
Needs numpy, scipy, opencv-python."""
import argparse
import csv
import json
import os
import sys

import cv2
import numpy as np
from scipy import ndimage as ni

sys.dont_write_bytecode = True
from common import stop

YAW = dict(front=0, left=90, back=180, right=-90)


def cutout(img, limit=9):
    """mask of the figure on a flat background; the background may have a soft gradient"""
    f = cv2.GaussianBlur(img, (0, 0), 1.).astype(np.float32)
    h, w = f.shape[:2]
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    x, y = x / w, y / h
    edge = np.zeros((h, w), bool)
    k = max(h, w) // 50 + 2
    edge[2:k] = edge[-k:-2] = 1
    edge[:, 2:k] = edge[:, -k:-2] = 1
    a = np.stack([np.ones_like(x), x, y, x * x, y * y, x * y], -1)
    off = np.zeros((h, w), np.float32)
    for c in range(3):
        g = edge & (np.abs(f[..., c] - np.median(f[..., c][edge])) < 25)            # a foot on the edge of the picture does not count
        q = np.linalg.lstsq(a[g], f[..., c][g], rcond=None)[0]
        off = np.maximum(off, np.abs(f[..., c] - a @ q))
    back = off < limit
    lab, n = ni.label(back)
    size = np.bincount(lab.ravel(), minlength=n + 1)
    touch = np.unique(np.r_[lab[3], lab[-4], lab[:, 3], lab[:, -4]])
    keep = np.zeros(n + 1, bool)
    keep[touch] = 1
    keep |= size > h * w * 2e-4                                                    # background seen through a gap (arm and hip)
    keep[0] = 0
    m = ni.binary_opening(~keep[lab], iterations=1)
    lab, n = ni.label(m)
    size = np.bincount(lab.ravel())
    size[0] = 0
    if n == 0 or size.max() < h * w * .005:
        stop("no figure found: is the background one flat colour that the figure does not have?")
    return np.isin(lab, np.flatnonzero(size > .004 * size.max()))


def axis_of(m, side):
    ys, xs = np.nonzero(m)
    if side:
        return (xs.min() + xs.max() + 1) / 2
    best = None
    y0, y1 = ys.min(), ys.max()
    q = m[y0:y0 + (y1 - y0) * 2 // 3]                                              # head and trunk: weapons and feet are rarely symmetric
    for c in np.arange(xs.mean() - 60, xs.mean() + 60, .5):
        k = int(min(c, m.shape[1] - c)) - 1
        i = np.arange(1, k)
        a, b = q[:, np.clip((c + i - .5).astype(int), 0, m.shape[1] - 1)], q[:, np.clip((c - i - .5).astype(int), 0, m.shape[1] - 1)]
        s = (a & b).sum() / max((a | b).sum(), 1)
        if best is None or s > best[0]:
            best = s, c
    return best[1]


def grid(img, step, name, x0=0, y0=0, zoom=1.):
    g = img.copy()
    for i, n in ((0, "col"), (1, "row")):
        start = x0 if i == 0 else y0
        end = start + g.shape[1 - i] / zoom
        for v in np.arange(np.ceil(start / step) * step, end, step):
            p = int(round((v - start) * zoom))
            bold = round(v / step) % 5 == 0
            q, r = ((p, 0), (p, g.shape[0])) if i == 0 else ((0, p), (g.shape[1], p))
            cv2.line(g, q, r, (0, 0, 255) if bold else (90, 90, 200), 1)
            if bold:
                at = (p + 2, 12) if i == 0 else (2, p - 3)
                cv2.putText(g, f"{v:.0f}", at, cv2.FONT_HERSHEY_SIMPLEX, .42, (0, 0, 0), 3, cv2.LINE_AA)
                cv2.putText(g, f"{v:.0f}", at, cv2.FONT_HERSHEY_SIMPLEX, .42, (255, 255, 255), 1, cv2.LINE_AA)
    cv2.imwrite(name, g)


def profile(m, v, n=50):
    """edges of the outline at even heights, in metres from the axis"""
    o = []
    for i in range(n + 1):
        t = i / n
        r = int(np.clip(round(v["floor"] - .5 - t * (v["floor"] - v["top"])), 0, m.shape[0] - 1))
        x = np.flatnonzero(m[r])
        o.append((t, (x[0] - v["cx"]) * v["mpp"], (x[-1] + 1 - v["cx"]) * v["mpp"]) if len(x) else (t, np.nan, np.nan))
    return np.array(o)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--height", type=float, required=True, help="height of the painted figure in metres, hat and horns included")
    for v in YAW:
        a.add_argument("--" + v)
    a.add_argument("--out", default="work")
    a.add_argument("--limit", type=float, default=9, help="how far a colour must be from the background, 0..255")
    a.add_argument("--crop", action="append", default=[], help="view,column,row,size")
    o = a.parse_args()
    files = {v: getattr(o, v) for v in YAW if getattr(o, v)}
    if "front" not in files:
        stop("at least --front is needed: it decides the scale")
    os.makedirs(o.out, exist_ok=True)
    res, masks = {}, {}
    for v, p in files.items():
        img = cv2.imread(p)
        if img is None:
            stop(f"cannot read {p}")
        m = cutout(img, o.limit)
        ys = np.nonzero(m.any(1))[0]
        touches = m[:3].any() or m[-3:].any()
        res[v] = dict(yaw=YAW[v], pitch=0, mpp=o.height / (ys[-1] + 1 - ys[0]), cx=float(axis_of(m, v in ("left", "right"))), floor=int(ys[-1]) + 1, top=int(ys[0]),
                      cut=f"cut_{v}.png", source=os.path.abspath(p).replace("\\", "/"))
        masks[v] = m
        cv2.imwrite(f"{o.out}/cut_{v}.png", np.dstack([img, (m * 255).astype(np.uint8)]))
        grid(img, 50 if max(img.shape) > 700 else 25, f"{o.out}/grid_{v}.png")
        t = profile(m, res[v])
        with open(f"{o.out}/rows_{v}.csv", "w", newline="") as h:
            w = csv.writer(h)
            w.writerow(["height_m", "row", "left_edge_m", "right_edge_m", "width_m"])
            for q in t[::-1]:
                w.writerow([f"{q[0] * o.height:.4f}", f"{res[v]['floor'] - q[0] * (res[v]['floor'] - res[v]['top']):.1f}", f"{q[1]:.4f}", f"{q[2]:.4f}", f"{q[2] - q[1]:.4f}"])
        k = res[v]["mpp"] / res["front"]["mpp"]
        print(f"{v:6s} {res[v]['floor'] - res[v]['top']:5d} px high, 1 px = {res[v]['mpp'] * 1000:.3f} mm" + ("" if v == "front" else f" (drawn {(1 / k - 1) * 100:+.1f} % against the front)") + (", TOUCHES THE EDGE of the picture" if touches else ""))
    for x, y in (("front", "back"), ("left", "right")):
        if x in masks and y in masks:
            p, q = profile(masks[x], res[x]), profile(masks[y], res[y])
            d = np.abs(np.c_[p[:, 1] + q[:, 2], p[:, 2] + q[:, 1]]).max(1)
            w = np.argsort(-np.nan_to_num(d))[:4]
            print(f"{x} against {y} (turned round): outlines differ by {np.nanmedian(d) * 1000:.0f} mm in the middle, most at the heights " + ", ".join(f"{p[i, 0] * o.height:.2f} m ({d[i] * 1000:.0f} mm)" for i in w))
    with open(f"{o.out}/views.json", "w") as h:
        json.dump(dict(height=o.height, views=res), h, indent=1)
    for c in o.crop:
        try:
            v, x, y, s = c.split(",")
            x, y, s = int(x), int(y), int(s)
            img = cv2.imread(files[v])
        except (ValueError, KeyError):
            stop(f"--crop {c}: write view,column,row,size with a view that was given")
        q = img[max(y, 0):y + s, max(x, 0):x + s]
        z = max(1, 1400 // max(s, 1))
        grid(cv2.resize(q, None, fx=z, fy=z, interpolation=cv2.INTER_CUBIC), 10 if s > 150 else 5, f"{o.out}/crop_{v}_{x}_{y}.png", max(x, 0), max(y, 0), z)
    print(f"{o.out}/views.json written. Look at grid_*.png: does the axis (cx) run through the middle of the head? Correct it there.")


if __name__ == "__main__":
    main()
