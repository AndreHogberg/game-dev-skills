"""colour.py PAINT.npz colours.json OUT [--ao AO.png] [--edge EDGE.png]     last step: clean colours, tone, paint, wear -> BC.png and ORM.png. Runs in seconds, so try things here.

    python colour.py work/paint/paint.npz colours.json tex/newt --ao bake/newt_AO.png --edge bake/newt_EDGE.png
    python colour.py work/paint/paint.npz colours.json tex/newt --size-check       the table of numbers only, no pictures

A painting on a texture brings wrong shadows, colours of the neighbour and gaps. So every substance gets a clean colour, and only as much of the painting as is good for it:
    colour = clean colour + tone * (broad light and dark of the painting) + fine * (its strokes) , then what the real shape says: light from above, grooves, edges
colours.json    {"substances": {"skin": {"colour": "73b89e", "tone": .6, "fine": .8, "rough": .65}, "wool": {"tone": .4, "fine": .2, "strokes": .05}}, "parts": {...}}
  colour    clean colour as hex; left out = the median of the painting. Measure it in the painting (eyedropper on five lit places), do not invent it
  tone      0..1  broad light and dark (larger than --broad)          fine  0..1  strokes and patterns smaller than that. A face wants 1 and 1, plain cloth .4 and .2
  hue       how far a colour may stray from the clean one, in Lab units (12; patterned cloth 100). Throws out blue shadows on gold and red rims on leather
  sky       .12   brighter where the surface looks up, darker below. More for figures seen from above against a dark floor (.2)
  ao        .5    how much of the baked occlusion is painted into the colour     edges .15  lighter outer edges     grooves .3  darker grooves   (from --edge, 128 = flat)
  floor     0     lifts the baked occlusion, here and in ORM: 0 = as baked, .6 = nothing darker than .6. For parts that open later: fingers that lie close together are
                  baked black between them, right at rest, but black crumbs as soon as the hand opens
  strokes   .03   brush strokes along the fall of the surface where the painting gives none   locks 0  hair: every island gets its own tone and fine lines along its length (.10 to .16)
  gain      1.0   brightness of everything of this substance                     rough, metal   .7, 0       vary .06  how much the roughness changes from place to place
  glow      0     share of its colour that goes into E.png                       views, paint   read by project.py
Prints per substance: brightness L (0 black, 100 white) of the painting and of the result, and the share of nearly black texels. All texels count, also inner sides nobody
sees and the occlusion darkens: one figure read 76 before and 55 after, and looked as bright as planned. Compare these numbers with a finished figure of the
same game, the eye gets used to everything within ten minutes. Needs numpy, scipy, opencv-python."""
import argparse
import json
import os
import sys

import cv2
import numpy as np
from scipy import ndimage as ni

sys.dont_write_bytecode = True
from common import norm, stop
from project import lab, rgb, spread

F = np.float32
START = dict(colour=None, tone=.6, fine=.6, hue=12., sky=.12, ao=.5, floor=0., edges=.15, grooves=.3, strokes=.03, locks=0., gain=1., rough=.7, metal=0., vary=.06, glow=0., views=None, paint=1)
RNG = np.random.default_rng(7)
TABLE = ni.gaussian_filter(RNG.normal(size=(64, 64, 64)), .6, mode="wrap").astype(F)
TABLE /= TABLE.std()


def noise(q):
    """smooth noise, about -2..2, one grain per unit"""
    return ni.map_coordinates(TABLE, np.asarray(q, F).T, order=1, mode="grid-wrap")


def broad_tone(P, value, weight, cell):
    """mean of the colours in cells of this size in space (not on the sheet: there neighbours of the figure are far apart)"""
    lo = P.min(0) - 2 * cell
    n = np.ceil((P.max(0) + 2 * cell - lo) / cell).astype(int) + 1
    q = (P - lo) / cell
    i = np.ravel_multi_index(np.round(q).astype(int).T, n)
    w = np.bincount(i, weight, n.prod()).reshape(n)
    s = ni.gaussian_filter(w, .8)
    out = np.empty((len(P), 3), F)
    for c in range(3):
        g = ni.gaussian_filter(np.bincount(i, weight * value[:, c], n.prod()).reshape(n), .8) / np.maximum(s, 1e-6)
        out[:, c] = ni.map_coordinates(g, q.T, order=1)
    return out


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("paint"); a.add_argument("colours"); a.add_argument("out", help="beginning of the names: tex/newt -> tex/newt_BC.png, tex/newt_ORM.png")
    a.add_argument("--ao"); a.add_argument("--edge"); a.add_argument("--broad", type=float, help="size of 'broad' in metres (2.5 %% of the height)"); a.add_argument("--size-check", action="store_true")
    o = a.parse_args()
    if not os.path.exists(o.paint):
        stop(f"{o.paint} does not exist: run project.py first")
    d = np.load(o.paint)
    info = json.loads(str(d["info"]))
    kinds, names, S, at, P, N = info["substances"], info["parts"], int(d["size"]), d["at"].astype(np.int64), d["P"], d["N"].astype(F)
    try:
        with open(o.colours, encoding="utf8") as h:
            book = json.load(h)
    except (OSError, ValueError) as e:
        stop(f"{o.colours}: {e}")
    book = dict(dict(substances={}, parts={}), **book)
    for group, known in (("substances", kinds), ("parts", names)):
        for k, r in book[group].items():
            if k not in known:
                stop(f"{o.colours}: '{k}' is not among the {group} {known}")
            for q in r:
                if q not in START:
                    stop(f"{o.colours}: {k} has the unknown word '{q}', known are {list(START)}")

    def map_of(file, neutral):
        if not file:
            return np.full(len(at), neutral, F)
        q = cv2.imread(file, cv2.IMREAD_GRAYSCALE)
        if q is None:
            stop(f"cannot read {file}")
        return cv2.resize(q, (S, S), interpolation=cv2.INTER_AREA).ravel()[at].astype(F) / 255

    ao, edge = map_of(o.ao, 1.), (map_of(o.edge, .5) - .502) * 2
    shut = ao.copy()                                                                                 # occlusion as it goes into the pictures, lifted where 'floor' says so
    tall = info["tall"]
    cell = o.broad or .025 * tall
    part, one, two, share, seen, painted = d["part"], d["one"], d["two"], d["share"].astype(F), d["seen"], d["lab"].astype(F)
    fall = norm(np.array([0, 0, -1.]) + N * N[:, 2:]).astype(F)                                      # down along the surface: that is how cloth hangs and how a painter pulls the brush
    pull = lambda width, long: (P - fall * ((P * fall).sum(1) * (1 - 1 / long))[:, None]) / (width * tall)
    grain = .7 * noise(pull(.010, 9)) + .5 * noise(pull(.004, 12) + 7)
    patch = noise(P / (.03 * tall) + 3)

    def finish(i, k):
        """colour, roughness, metal and glow of the texels i when they are of substance k"""
        out, orm, glow = np.empty((len(i), 3), F), np.empty((len(i), 2), F), np.zeros(len(i), F)
        for g in np.unique(part[i]):
            s = np.flatnonzero(part[i] == g)
            j = i[s]
            r = dict(START, **book["substances"].get(kinds[k], {}))
            r.update(book["parts"].get(names[g], {}))
            q = painted[j]
            w = np.where(seen[j] & (one[j] == k), 1., .08)
            typical = np.median(q[w > .5] if (w > .5).sum() > 50 else q, 0)
            clean = lab(np.array([int(r["colour"].lstrip("#")[t:t + 2], 16) / 255 for t in (0, 2, 4)])[None])[0] if r["colour"] else typical
            low = broad_tone(P[j], q, w, cell) if r["paint"] else np.broadcast_to(typical, q.shape)
            c = clean + r["tone"] * (low - typical) + r["fine"] * (q - low) * (seen[j] & (one[j] == k))[:, None] * r["paint"]
            off = c[:, 1:] - clean[1:]
            c[:, 1:] = clean[1:] + off * np.minimum(1, r["hue"] / np.maximum(np.linalg.norm(off, axis=1), 1e-6))[:, None]
            shut[j] = r["floor"] + (1 - r["floor"]) * ao[j]
            light = (1 + r["sky"] * N[j, 2]) * (1 - r["ao"] * (1 - shut[j])) * (1 + r["edges"] * np.clip(edge[j], 0, 1)) * (1 - r["grooves"] * np.clip(-edge[j], 0, 1))
            light = light * (1 + r["strokes"] * grain[j] * np.where(seen[j], .5, 1.) + .5 * r["strokes"] * patch[j])
            if r["locks"]:
                light = light * locks(j, r["locks"])
            c[:, 0] = c[:, 0] * light * r["gain"]
            out[s] = c
            orm[s, 0] = r["rough"] + r["vary"] * (.6 * patch[j] + .4 * grain[j]) - .5 * r["vary"] * np.clip(edge[j], 0, 1)
            orm[s, 1] = r["metal"]
            glow[s] = r["glow"]
        return rgb(out), orm, glow

    def locks(j, much):
        """hair: a tone for every lock, dark lines between the strands, computed per texel and therefore sharp at any size"""
        xy = np.c_[at[j] % S, at[j] // S].astype(float)
        out = np.ones(len(j), F)
        isl = d["island"][j]
        for n in np.unique(isl):
            m = isl == n
            q = xy[m] - xy[m].mean(0)
            if len(q) < 40:
                continue
            _, e = np.linalg.eigh(q.T @ q)
            across, along = q @ e[:, 0], q @ e[:, 1]
            across, along = across / max(np.abs(across).max(), 1), along / max(np.abs(along).max(), 1)
            rng = np.random.default_rng(int(n))
            x = across * 5.5 + .5 * np.sin(along * 2.5 + rng.uniform(0, 6)) + rng.uniform(0, 9)      # lines sway a little, all of one lock together
            line = np.abs(np.sin(np.pi * x / 2)) ** .7                                                   # 0 in the gap between two strands
            tone = np.sin(np.floor(x / 2) * 12.9898) * .5
            crest = np.exp(-((along - rng.uniform(-.3, .1)) / .22) ** 2) * (line > .55)                 # one band of light, broken by the strands
            out[m] = (1 + much * rng.uniform(-1, 1)) * (1 + much * tone) * (1 - 2.4 * much * (1 - line)) * (1 + 1.6 * much * crest)
        return out

    color, orm, glow = np.zeros((len(at), 3), F), np.zeros((len(at), 2), F), np.zeros(len(at), F)
    for k in np.unique(one):
        i = np.flatnonzero(one == k)
        color[i], orm[i], glow[i] = finish(i, k)
    for k in np.unique(two[one != two]):                                                             # soft borders between two substances
        i = np.flatnonzero((two == k) & (one != two) & (share < .98))
        if len(i):
            c, r, g = finish(i, k)
            t = np.clip((share[i] - .5) / .3 * .5 + .5, 0, 1)[:, None]
            color[i], orm[i], glow[i] = color[i] * t + c * (1 - t), orm[i] * t + r * (1 - t), glow[i] * t[:, 0] + g * (1 - t[:, 0])
    L = lab(color)[:, 0]
    print(f"{'substance':12s} {'painting L':>10s} {'result L':>9s} {'nearly black':>13s}")
    for k, n in enumerate(kinds):
        m = one == k
        if m.any():
            q = m & seen if (m & seen).any() else m                                                      # the same texels in both columns, or hidden places make the result look darker
            print(f"{n:12s} {np.median(painted[q, 0]) if (m & seen).any() else np.nan:10.0f} {np.median(L[q]):9.0f} {(L[m] < 12).mean() * 100:11.1f} %")
    print(f"{'all':12s} {np.median(painted[seen, 0]) if seen.any() else np.nan:10.0f} {np.median(L[seen]) if seen.any() else np.median(L):9.0f} {(L < 12).mean() * 100:11.1f} %")
    if o.size_check:
        return
    os.makedirs(os.path.dirname(os.path.abspath(o.out)), exist_ok=True)
    mask = np.zeros(S * S, bool)
    mask[at] = True
    mask = mask.reshape(S, S)

    def save(name, values):
        img = np.zeros((S * S, 3), np.uint8)
        img[at] = np.round(np.clip(values, 0, 1) * 255)
        cv2.imwrite(f"{o.out}_{name}.png", spread(img.reshape(S, S, 3), mask)[..., ::-1])
        print(f"{o.out}_{name}.png")

    save("BC", color)
    save("ORM", np.c_[shut, np.clip(orm[:, 0], .04, 1), orm[:, 1]])
    if glow.any():
        save("E", color * glow[:, None])


if __name__ == "__main__":
    main()
