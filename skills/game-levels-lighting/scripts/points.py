"""Where can a player stand, and which places should the test pictures show? Works on a plain description of the play area.

  python points.py area.json --n 20 --body .5              20 places, spread as far as possible, edges first
  python points.py area.json --lanes                       the widest body that gets from the start to every goal, and where the narrowest place is
  python points.py area.json --along --body 3.4            is anything standing on the way itself
  python points.py area.json --every 2 --speed 40          places along the way, one every 2 seconds, with a heading; --bends 2,1 = 2 s and 1 s before each bend and in it
  python points.py area.json --n 20 --out points.json --map area.png

area.json, metres, seen from above as on a map: x to the right, y up (Unreal: x, -y; Godot: x, -z; Unity: x, z)
  {"radius": 23}  or  {"half": [30, 18]}  or  {"polygon": [[0,0],[40,0],[40,25]]}      the outer edge
  "holes": [[[10,5],[20,5],[15,12]]]                                                   polygons inside of it where nobody can go
  "way": {"line": [[0,0],[50,0],[60,20]], "width": 14, "closed": true}                 track, corridor, path. Without an outer edge the way itself is the area
  "circles": [{"x": 1, "y": 2, "r": .8}],  "boxes": [{"x": 5, "y": 0, "hw": 2, "hd": 1, "rot": .3}]      what blocks (half sizes, radians); "what": a name for the messages
  "start": [0, 0],  "goals": {"north gate": [0, 18]}                                    start decides which part counts as walkable

Lanes count the width of the opening, not the distance to one obstacle: 1.2 m means that a body 1.2 m wide just gets through. They go round a stone, and on a closed way
round the other side of the map: a stone in the middle of the road is found by --along, not by --lanes.
The answer is as exact as --step (10 cm). Two openings of the same width cannot be told apart from one. Needs numpy, scipy; Pillow for --map."""
import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ni

sys.dont_write_bytecode = True
from lookcommon import stop
from wayline import Way


def to_line(x, y, p, reach=None):
    """distance to a chain of points. With reach only the cells near each piece of the line are looked at (x, y must be a grid); the rest keeps 1e9"""
    d = np.full(x.shape, 1e9)
    for (ax, ay), (bx, by) in zip(p[:-1], p[1:]):
        k = ...
        if reach is not None:
            st = x[0, 1] - x[0, 0]; cut = lambda lo, hi, o, n: slice(max(0, int((lo - reach - o) / st)), max(0, min(n, int((hi + reach - o) / st) + 2)))
            k = (cut(min(ay, by), max(ay, by), y[0, 0], x.shape[0]), cut(min(ax, bx), max(ax, bx), x[0, 0], x.shape[1]))
        u, v = x[k], y[k]; ex, ey = bx - ax, by - ay
        t = np.clip(((u - ax) * ex + (v - ay) * ey) / max(ex * ex + ey * ey, 1e-9), 0, 1); d[k] = np.minimum(d[k], np.hypot(u - ax - t * ex, v - ay - t * ey))
    return d


def in_polygon(x, y, points):
    """distance to the edge, below 0 = outside"""
    p = np.array(points, float); p = np.r_[p, p[:1]]; inside = np.zeros(x.shape, bool)
    for (ax, ay), (bx, by) in zip(p[:-1], p[1:]):
        if ay != by:
            inside ^= ((ay > y) != (by > y)) & (x < (bx - ax) * (y - ay) / (by - ay) + ax)
    d = to_line(x, y, p); return np.where(inside, d, -d)


def edge(area, x, y):
    if "radius" in area:
        d = area["radius"] - np.hypot(x, y)
    elif "half" in area:
        d = np.minimum(area["half"][0] - np.abs(x), area["half"][1] - np.abs(y))
    elif "polygon" in area:
        d = in_polygon(x, y, area["polygon"])
    elif "way" in area:
        w = Way(area["way"]); k = max(1, int(w.width / 14 / w.step)); p = w.p[:, :2]; p = np.r_[p[:-1:k], p[-1:]]                    # chords of a fourteenth of the width: under 1 cm off in bends
        d = w.width / 2 - to_line(x, y, p, w.width / 2 + 1 if x.ndim == 2 and x.shape[1] > 1 else None)
    else:
        stop("the area needs one of: radius, half, polygon, way")
    for h in area.get("holes", []):
        d = np.minimum(d, -in_polygon(x, y, h))
    return d


def things(area, x, y):
    """name and distance for everything that stands in the area; below 0 = inside of it"""
    for i, c in enumerate(area.get("circles", [])):
        yield c.get("what", f"circle {i}"), c, np.hypot(x - c["x"], y - c["y"]) - c["r"]
    for i, b in enumerate(area.get("boxes", [])):
        c, s = math.cos(b.get("rot", 0)), math.sin(b.get("rot", 0)); dx, dy = x - b["x"], y - b["y"]
        u, v = np.abs(dx * c + dy * s) - b["hw"], np.abs(-dx * s + dy * c) - b["hd"]
        yield b.get("what", f"box {i}"), b, np.hypot(np.maximum(u, 0), np.maximum(v, 0)) + np.minimum(np.maximum(u, v), 0)


def clearance(area, x, y):
    """Distance in metres from every place to the nearest thing that blocks; below 0 = inside of it."""
    d = edge(area, x, y)
    for _, _, q in things(area, x, y):
        d = np.minimum(d, q)
    return d


def grid(area, step):
    if "radius" in area:
        lo, hi = -np.full(2, area["radius"]), np.full(2, area["radius"])
    elif "half" in area:
        hi = np.array(area["half"], float); lo = -hi
    elif "polygon" in area:
        p = np.array(area["polygon"], float); lo, hi = p.min(0), p.max(0)
    elif "way" in area:
        w = Way(area["way"]); lo, hi = w.p[:, :2].min(0) - w.width / 2, w.p[:, :2].max(0) + w.width / 2
    else:
        stop("the area needs one of: radius, half, polygon, way")
    if np.prod((hi - lo) / step) > 3e7:
        stop(f"the area is {hi[0] - lo[0]:.0f} x {hi[1] - lo[1]:.0f} m; at --step {step:g} that is too many cells. Take a larger --step")
    return np.meshgrid(np.arange(lo[0], hi[0] + step / 2, step), np.arange(lo[1], hi[1] + step / 2, step))


def cell(x, y, p, ok):
    d = np.where(ok, np.hypot(x - p[0], y - p[1]), 1e9)
    i = int(np.argmin(d))
    return np.unravel_index(i, x.shape), float(d.flat[i])


def looks_like_a_ring(area, x, y, d):
    """A closed road given by its outer edge alone: everybody lives in a strip along the edge, and the wide middle belongs to nobody."""
    P = [area["start"]] * ("start" in area) + list(area.get("goals", {}).values())
    if "polygon" not in area or area.get("holes") or len(P) < 3:
        return
    e = [abs(float(in_polygon(np.array([float(p[0])]), np.array([float(p[1])]), area["polygon"])[0])) for p in P]
    if max(e) < d.max() / 3:
        print(f"WARN  start and all goals lie within {max(e):.0f} m of the edge, but the middle of the area is {d.max():.0f} m away from it. Is this a ring (track, moat, corridor round a yard)?"
              "\n      Then the middle was counted as walkable, and all widths are wrong. Give \"holes\" or a \"way\".")


def walkable(area, x, y, d, body):
    ok = d > body / 2
    if not ok.any():
        stop("nothing is walkable for this body")
    lab, _ = ni.label(ok, np.ones((3, 3)))
    i, off = cell(x, y, area.get("start", [0, 0]), ok)
    if off > 1:
        print(f"WARN  the start is blocked; the nearest free place is {off:.1f} m away" if "start" in area else f"NOTE  no \"start\" in the file; I begin {off:.1f} m from 0, 0")
    return lab == lab[i]


def spread(X, first, n):
    """Farthest-first: every next place is the one farthest from all that are chosen. The rim and dead corners come early, which is the point."""
    out = [X[np.argmin(np.hypot(*(X - first).T))]]
    d = np.full(len(X), 1e9)
    while len(out) < min(n, len(X)):
        d = np.minimum(d, np.hypot(*(X - out[-1]).T))
        out.append(X[int(np.argmax(d))])
    return np.array(out)


def around(x, y, d, p, near):
    """The free cells within `near` metres of p, on the same side of every wall as p. A lane may begin at any of them, so a goal close to a wall does not make the lane narrow."""
    i, off = cell(x, y, p, d > 0)
    lab, _ = ni.label((np.hypot(x - x[i], y - y[i]) <= near) & (d > 0), np.ones((3, 3)))
    return lab == lab[i], off


def lane(d, A, B, step):
    """Widest body from A to B: raise the wanted clearance until the two lie in different parts. Also the places where they fall apart (cells of the narrowest openings)."""
    def joined(ok):
        lab, _ = ni.label(ok, np.ones((3, 3)))
        a = np.unique(lab[A]); return bool(np.intersect1d(a[a > 0], lab[B]).size)
    lo, hi = 0., float(min(d[A].max(), d[B].max()))
    if not joined(d > 1e-6):
        return 0., False, []
    if joined(d > hi - 1e-6):
        return 2 * hi, True, []                                                 # only the places round start or goal limit it
    while hi - lo > step / 20:
        m = (lo + hi) / 2
        lo, hi = (m, hi) if joined(d > m) else (lo, m)
    # an opening = where the clearance is just that and does not grow to either side; keep only those whose loss parts start and goal
    spots, n = ni.label((d > lo) & (d <= hi) & (d >= ni.maximum_filter(d, 3) - step / 2), np.ones((3, 3)))
    size = ni.sum_labels(np.ones(d.shape), spots, range(1, n + 1)); keep = [ni.binary_dilation(spots == i + 1, np.ones((3, 3))) for i in np.argsort(-size)[:16]]; shut = lambda q: (d > lo) & ~np.any(q, 0) if q else d > lo
    if joined(shut(keep)):
        return 2 * lo, False, []
    for q in list(keep):
        rest = [k for k in keep if k is not q]
        if not joined(shut(rest)):
            keep = rest
    return 2 * lo, False, keep


def beside(area, px, py):
    """what stands left and right of a place: the two nearest things, the edge included"""
    x, y = np.array([px]), np.array([py]); q = sorted([(float(v[0]), n) for n, _, v in things(area, x, y)] + [(float(edge(area, x, y)[0]), "the edge")])
    return " and ".join(n for _, n in q[:2]) if len(q) > 1 else "two sides of the edge"


def along(area, body, strip, step):
    """The way itself, cross-section by cross-section."""
    w = Way(area["way"]); S = np.arange(0, w.length, min(1., body / 2)); q = np.arange(-w.width / 2 + step / 2, w.width / 2, step); X, Y, _, _ = w.at(S[:, None], q[None]); free = np.full(X.shape, 1e9); found = []
    for name, t, d in things(area, X, Y):
        free = np.minimum(free, d); lx, ly, _, _ = w.at(S); one = next(v for n, k, v in things({"circles" if "r" in t else "boxes": [t]}, lx, ly)); i = int(np.argmin(one))
        if one[i] < strip / 2:
            found.append((float(one[i]), name, t, float(S[i])))
    run = best = np.zeros(len(S))
    for j in range(len(q)):
        run = np.where(free[:, j] > 0, run + step, 0); best = np.maximum(best, run)
    i = int(np.argmin(best)); print(f"way of {w.length:.0f} m, {w.width:g} m wide, {len(S)} cross-sections")
    if best[i] < w.width - 1.5 * step:
        print(f"  narrowest free width {best[i]:.1f} m, {S[i]:.0f} m along the way at ({float(w.at(S[i])[0]):.1f}, {float(w.at(S[i])[1]):.1f})" + ("   TOO NARROW FOR THE BODY" if best[i] < body else ""))
    else:
        print("  free over the whole width everywhere")
    for d, n, t, s in sorted(found, key=lambda v: v[0])[:20]:
        print(f"  WARN  ON THE WAY: {n} at ({t['x']:.1f}, {t['y']:.1f}), {s:.0f} m along, " + ("over the middle line" if d <= 0 else f"{d:.1f} m beside the middle line"))
    print(f"  {len(found)} things reach into the middle {strip:g} m" if found else f"  nothing reaches into the middle {strip:g} m")
    return w


def places_along(w, speed, every, before):
    """places with a heading: one every so many seconds, or some seconds before each bend and in the middle of it"""
    out = []; one = lambda name, s, **k: out.append(dict(name=name, **{a: round(float(b), 2) for a, b in zip("xyz", w.at(s)[:3])}, s=round(float(s % w.length if w.closed else s), 2), heading=round(math.degrees(float(w.at(s)[3])), 1) % 360, **k))
    if every:
        for i, s in enumerate(np.arange(0, w.length - (1e-6 if w.closed else 0), every * speed)):
            one(f"w{i:03d}", s)
    if before is not None:
        for i, b in enumerate(w.bends(), 1):
            side = "left" if b["turn"] > 0 else "right"; print(f"  bend {i:2} {side:5} {abs(b['turn']):4.0f} degrees   from {b['start']:.0f} to {b['end'] % w.length:.0f} m")
            for t in before:
                if w.there(b["start"] - t * speed):
                    one(f"b{i:02d}_{t:g}s_before", b["start"] - t * speed, bend=side)
            one(f"b{i:02d}_inside", (b["start"] + b["end"]) / 2, bend=side)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("area"); ap.add_argument("--n", type=int, default=20); ap.add_argument("--body", type=float, default=.8, help="WIDTH of the figure in metres (in squint.py --body is its height)")
    ap.add_argument("--step", type=float, default=.1); ap.add_argument("--lanes", action="store_true"); ap.add_argument("--near", type=float, default=2, help="lanes may begin and end this many metres beside the point"); ap.add_argument("--out"); ap.add_argument("--map")
    ap.add_argument("--along", action="store_true", help="test the way itself"); ap.add_argument("--strip", type=float, help="with --along: how much of the middle has to be empty; default two bodies")
    ap.add_argument("--every", type=float, help="seconds between places along the way"); ap.add_argument("--bends", help="seconds before each bend, for example 2,1"); ap.add_argument("--speed", type=float, help="metres per second")
    a = ap.parse_args()
    if not Path(a.area).is_file():
        stop(f"no such file: {a.area}")
    area = json.loads(Path(a.area).read_text(encoding="utf-8")); run = a.every or a.bends is not None
    if (a.along or run) and "way" not in area:
        stop("--along, --every and --bends need a \"way\" in the area file")
    if run and not a.speed:
        stop("--every and --bends count in seconds and need --speed")
    if a.along:
        along(area, a.body, a.strip or 2 * a.body, min(a.step, a.body / 8))
    pts = places_along(Way(area["way"]), a.speed, a.every, [float(v) for v in a.bends.split(",") if v] if a.bends is not None else None) if run else []
    if a.lanes or a.map or not (a.along or run):
        x, y = grid(area, a.step); d = clearance(area, x, y); looks_like_a_ring(area, x, y, d)
        if "start" not in area and "way" in area:
            area["start"] = area["way"]["line"][0][:2]
        ok = walkable(area, x, y, d, a.body)
        print(f"walkable for a body {a.body:g} m wide: {ok.sum() * a.step ** 2:.0f} square metres")
        cut = (d > a.body / 2) & ~ok
        if cut.any():
            print(f"WARN  {cut.sum() * a.step ** 2:.0f} square metres are free but cannot be reached from the start")
    if a.lanes:
        if not area.get("goals"):
            stop("--lanes needs \"goals\" in the area file")
        A, _ = around(x, y, d, area.get("start", [0, 0]), a.near)
        for name, g in area["goals"].items():
            B, off = around(x, y, d, g, a.near); w, more, spots = lane(d, A, B, a.step); where = ""
            if not more and w >= .92 * 2 * min(d[A].max(), d[B].max()):
                where = "   nowhere clearly narrower than at its two ends"
            elif not more and w >= a.step:
                at = []
                for q in spots[:3]:
                    u, v = x[q], y[q]; i = int(np.argmax(d[q] - 1e-3 * np.hypot(u - u.mean(), v - v.mean()))); at.append(f"({u[i]:.1f}, {v[i]:.1f}) between {beside(area, u[i], v[i])}")
                where = "   narrowest at " + (" and at ".join(at) or "more than one place")
            print(f"  {name:20} widest body {w:5.2f} m{' or more' if more else ''}" + ("   CLOSED" if w < a.step else "   too narrow for the body" if w < a.body - a.step / 2 else "") + where + (f"   (goal is blocked, taken {off:.1f} m beside it)" if off > .5 else ""))
    if not run and not a.along:
        P = spread(np.c_[x[ok], y[ok]], np.array(area.get("start", [0, 0])[:2], float), a.n)
        pts = [{"name": f"p{i:02d}", "x": round(float(p[0]), 2), "y": round(float(p[1]), 2)} for i, p in enumerate(P)]
    if a.out and pts:
        Path(a.out).write_text(json.dumps(pts, indent=1), encoding="utf-8"); print("wrote", a.out, f"({len(pts)} places)")
    elif pts and not a.lanes:
        print("  ".join(f"{p['name']} ({p['x']:g}, {p['y']:g}" + (f"; {p['heading']:g} deg" if "heading" in p else "") + ")" for p in pts))
    if a.map:
        from PIL import Image, ImageDraw
        z = max(1, round(900 / max(x.shape)))
        im = np.where(ok, 150, np.where(d > a.body / 2, 95, np.where(d > 0, 60, 25))).astype(np.uint8)
        im = Image.fromarray(im).convert("RGB").resize((x.shape[1] * z, x.shape[0] * z), 0); D = ImageDraw.Draw(im); n = max(5, max(im.size) // 220)
        for p in pts:
            u, v = (p["x"] - x[0, 0]) / a.step * z, (p["y"] - y[0, 0]) / a.step * z
            if "heading" in p:
                h = math.radians(p["heading"]); D.line((u, v, u + 4 * n * math.cos(h), v + 4 * n * math.sin(h)), fill=(255, 170, 60), width=max(1, n // 3))
            D.ellipse((u - n, v - n, u + n, v + n), fill=(255, 170, 60)); D.text((u + n + 2, v - 6), p["name"], fill=(255, 220, 140))
        im.save(a.map); print("wrote", a.map, "(y grows downwards)")


if __name__ == "__main__":
    main()
