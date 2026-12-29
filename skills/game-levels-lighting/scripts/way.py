"""Does one see where the way goes? For everything that moves along something: a road, a corridor, a path in the wood. Three questions, in the order in which one needs them:

  python way.py plan --speed 40 --chase 9.5,4.6,-9 --fov 52 --width 14 --block 4
        before anything is built: how high is the way in the picture 1, 2, 3 seconds ahead, how big has a sign to be there, do repeating blocks flicker
  python way.py sight area.json --speed 40 --chase 9.5,4.6,-9
        from the plan: which things would stand between the eye and the way. They need "top", the height of their upper end in metres, on the same scale as the way (and "bottom", if one can look under them)
  python way.py look shots/before shots/after --area area.json --places places.json --speed 40 --chase 9.5,4.6,-9 --fov 52 --out review
        in the pictures: what is hidden, and how far the way differs from what lies beside it - in colour, and in lightness alone

--chase BACK,UP,PITCH: the eye behind the figure, above the ground, degrees (down is negative). First person: 0,1.7,0.
area.json holds the "way" as in points.py; places.json is what `points.py --every` or `--bends` writes (or entries with "eye": [x,y,z], "heading", "pitch").

look wants two pictures per place, of the same moment and camera:
  p00.png      as in the game
  p00_w.png    flat, unlit colours: the way green (00ff00), your own figure red (ff0000), signs and things that show the way blue (0000ff), all the rest dark.
               Things in front of the way have to stay in front of it. --suffix, --way, --figure, --guide take other names and colours
It asks at the two edges of the way, from 1 to 3 seconds ahead (--ahead):
  outside      share that lies outside of the picture        hidden   share of the rest that something else covers (your own figure does not count)
  colour       middle distance way / beside it, CIE Lab      grey     the same in lightness alone: what is left in a grey picture
  border       the strongest thing on the edge itself against the way (a white line, a kerb), lightness      lines  height of that piece of way in the picture
  guide        pixels of the blue things above the near end of that piece, for 1080 lines
A verdict, not a proof: grey under 10 is called vanished (the skill's own limit for "calm on the floor"), under 20 weak. Tried on one track: 2 had vanished, 27 was clear.
It knows nothing about movement, and a still picture gives more time than a game does. Take pictures of the real size: in small ones the far way melts into its surroundings. Needs numpy, scipy, Pillow."""
import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
from lookcommon import lab, picture
from wayline import Way, camera, chase, project, stop

VANISHED, WEAK, FLAT = 10, 20, 40                                                  # steps of L, steps of L, lines at 1080


def table(path):
    if not Path(path).is_file():
        stop(f"no such file: {path}")
    return json.loads(Path(path).read_text(encoding="utf-8"))


def plan(a):
    back, up, pitch = chase(a.chase); k = a.lines / 2 / math.tan(math.radians(a.fov) / 2); row = lambda d: k * math.tan(math.atan2(up, d) + math.radians(pitch)); z = a.lines / 1080
    print(f"flat ground, eye {up:g} m high, {back:g} m behind the figure, {a.speed:g} m/s, {a.lines} lines\n\n  ahead            way in the picture      1 m upright   board that can be read   stroke of its sign")
    T = [float(v) for v in a.seconds.split(",")]
    for t in T:
        d, e = a.speed * t, a.speed * (t + 1); m = k / (d + back); n = row(d + back) - row(e + back)
        print(f"  {t:4g} s = {d:5.0f} m   {n:5.0f} lines to {t + 1:g} s     {m:6.1f} px      {28 * z / m:5.2f} m or higher       {5.5 * z / m:5.2f} m or more" + ("   paint on the ground cannot show the way here" if n < FLAT * z else ""))
    print("\n  (board and stroke: 28 and 5.5 pixels at 1080 lines were easy to read on one track, by eye; not a tested limit)")
    if a.width:
        m = k / (a.speed * T[0] + back); print(f"  the way itself is {a.width * m:.0f} px wide at {T[0]:g} s")
    if a.block:
        f = a.speed / a.fps / a.block; print(f"\n  blocks of {a.block:g} m in two colours move {f:.2f} blocks a frame at {a.fps:g} frames a second: " + ("calm" if f < .5 else "FLICKER: near one block a frame the colours change places in every picture" if f < 1.5 else "TOO FAST FOR THE EYE: from picture to picture they may seem to stand still or to run backwards") + f"; calm from {2 * a.speed / a.fps:.1f} m on")


def sight(a):
    area = table(a.area); w = Way(area.get("way")); how = chase(a.chase); near, far = (float(v) * a.speed for v in a.ahead.split(",")); S = np.arange(0, w.length, max(w.step, a.speed * .1)); A = np.linspace(near, far, 10)
    s0, ah = (v.ravel() for v in np.meshgrid(S, A, indexing="ij")); ok = w.there(s0 + ah); s0, ah = s0[ok], ah[ok]
    if not len(s0):
        stop("the way is shorter than the nearest look ahead")
    x, y, z, h = w.at(s0); E = np.stack([x - np.cos(h) * how[0], y - np.sin(h) * how[0], z + how[1]], -1); T = np.stack(w.at(s0 + ah)[:3], -1); T[:, 2] += a.over; D = T - E; L2 = (D[:, :2] ** 2).sum(1); rows = []; blind = 0; cut = np.zeros(len(s0), bool)
    U = np.linspace(.02, .98, 60)
    for kind in ("circles", "boxes"):
        for i, c in enumerate(area.get(kind, [])):
            if "top" not in c:
                blind += 1; continue
            r = c["r"] if kind == "circles" else math.hypot(c["hw"], c["hd"]); base = c.get("bottom", -1e9); u = np.clip(((c["x"] - E[:, 0]) * D[:, 0] + (c["y"] - E[:, 1]) * D[:, 1]) / L2, 0, 1); near_by = np.hypot(c["x"] - E[:, 0] - u * D[:, 0], c["y"] - E[:, 1] - u * D[:, 1]) < r
            if kind == "circles":
                q = E[:, 2] + u * D[:, 2]; hit = near_by & (q < c["top"]) & (q > base)
            else:
                hit = np.zeros(len(s0), bool); j = np.nonzero(near_by)[0]; q = E[j, None] + U[None, :, None] * D[j, None]; co, si = math.cos(c.get("rot", 0)), math.sin(c.get("rot", 0)); dx, dy = q[..., 0] - c["x"], q[..., 1] - c["y"]
                hit[j] = ((np.abs(dx * co + dy * si) < c["hw"]) & (np.abs(-dx * si + dy * co) < c["hd"]) & (q[..., 2] < c["top"]) & (q[..., 2] > base)).any(1)
            if hit.any():
                cut |= hit; rows.append((int(hit.sum()), c.get("what", f"{kind} {i}"), c, float(s0[hit].min()), float(s0[hit].max())))
    print(f"{len(s0)} lines of sight, from the eye to the middle of the way {near:.0f} to {far:.0f} m ahead; {cut.mean():.1%} are cut")
    for n, name, c, lo, hi in sorted(rows, key=lambda v: -v[0])[:a.show]:
        print(f"  {name:20} at ({c['x']:.1f}, {c['y']:.1f}), top at {c['top']:.1f} m: cuts {n} lines, seen from {lo:.0f} to {hi:.0f} m along")
    if len(rows) > a.show:
        print(f"  ... and {len(rows) - a.show} more")
    if not rows:
        print("  nothing stands in the way of the eye")
    if blind:
        print(f"NOTE  {blind} things have no \"top\" and were not looked at")


def colour(text):
    return np.array([int(text[i:i + 2], 16) for i in (0, 2, 4)], float)


def one(folder, v, w, a, how, ahead):
    im, ids = picture(folder / f"{v['name']}.png"), picture(folder / f"{v['name']}{a.suffix}.png").astype(float)
    if im.shape != ids.shape:
        stop(f"{v['name']}: the picture and its flat picture differ in size")
    H, W = im.shape[:2]; is_ = lambda c: np.linalg.norm(ids - colour(c), axis=-1) < 90; way, me, guide = is_(a.way), is_(a.figure), is_(a.guide); eye, h, p = camera(v, how); s0 = v["s"] if "s" in v else w.nearest(v.get("x", eye[0]), v.get("y", eye[1]))
    S = s0 + np.linspace(ahead[0], ahead[1], 36); S = S[w.there(S)]; dots = []; dE, dL, bd = [], [], []; out = hid = own = tot = over = fair = 0; L = None; half = w.width / 2; sides = np.linspace(.75, a.beside, 9) * half
    if not len(S):
        return None
    y0, y1 = 0, H; L = lab(im)
    for sg in (1, -1):
        P = np.stack([np.stack(w.at(S, sg * q)[:3], -1) for q in sides], 1); c, r, _ = project(P.reshape(-1, 3), eye, h, p, a.fov, W, H); c, r = c.reshape(P.shape[:2]), r.reshape(P.shape[:2]); e = len(sides) // 2; tx, ty = (np.gradient(v[:, e]) if len(S) > 1 else np.ones(1) for v in (c, r)); apart = np.abs((c[:, -1] - c[:, e]) * ty - (r[:, -1] - r[:, e]) * tx) / np.maximum(np.hypot(tx, ty), 1e-6)        # pixels between the edge and the place beside it, square to the way
        for x, y, gap in zip(c, r, apart):
            tot += 1; ok = (x > 3) & (x < W - 4) & (y > 3) & (y < H - 4)
            if not (ok[0] and ok[-1]):
                out += 1; continue
            x, y = x.round().astype(int), y.round().astype(int); box = lambda m, i: m[y[i] - 1:y[i] + 2, x[i] - 1:x[i] + 2]; g = round(H / 1080)
            if box(me, 0).any() or box(me, -1).any():
                own += 1; dots.append((x[0], y[0], (255, 200, 60))); continue
            if gap > 3:                                                             # nearer than that rounding decides, and says nothing about the camera
                fair += 1; over += bool(way[y[-1], x[-1]])
            if not box(way, 0).any():
                hid += 1; dots.append((x[0], y[0], (255, 60, 60))); continue
            q = np.array([L[v - g:v + g + 1, u - 1 - g:u + 2 + g].mean((0, 1)) for u, v in zip(x, y)]); dots.append((x[0], y[0], (80, 255, 120))); dE.append(np.linalg.norm(q[-1] - q[0])); dL.append(abs(q[-1, 0] - q[0, 0])); bd.append(np.abs(q[1:-1, 0] - q[0, 0]).max())
    c, r, _ = project(np.stack(w.at(S)[:3], -1), eye, h, p, a.fov, W, H); k = (c > 0) & (c < W) & (r > 0) & (r < H); z = 1080 / H; seen = tot - out - own; mid = lambda v: float(np.median(v)) if v else 0.
    top = guide[:max(0, int(r[k].max()))].sum() if k.any() else 0
    return dict(misfit=over, fair=fair, outside=out / tot, hidden=hid / max(seen, 1), points=seen, colour=mid(dE), grey=mid(dL), border=mid(bd), lines=float(np.ptp(r[k]) * z) if k.any() else 0., guide=int(top * z * z), dots=dots)


def verdict(q):
    t = []; g = max(q["grey"], q["border"])
    if q["points"] and q["hidden"] < .9:
        t.append("IN GREY THE WAY VANISHES" if g < VANISHED else "weak in grey" if g < WEAK else "clear in grey" if q["grey"] >= WEAK else "in grey only its border line holds it")
    if q["hidden"] > .25:
        t.append(f"{q['hidden']:.0%} HIDDEN")
    if q["outside"] > .5:
        t.append("mostly outside of the picture")
    elif q["lines"] < FLAT:
        t.append(f"only {q['lines']:.0f} lines high" + ("" if q["guide"] else ", and nothing stands up to show it"))
    return ", ".join(t) or "nothing to judge"


def look(a):
    area = table(a.area); w = Way(area.get("way")); V = table(a.places); how = chase(a.chase) if a.chase else None; ahead = [float(v) * a.speed for v in a.ahead.split(",")]; Path(a.out).mkdir(parents=True, exist_ok=True); per = {}
    for f in map(Path, a.folders):
        if not f.is_dir():
            stop(f"not a folder: {f}")
        have = [v for v in V if (f / f"{v['name']}.png").is_file() and (f / f"{v['name']}{a.suffix}.png").is_file()]
        if not have:
            stop(f"{f}: no pair name.png + name{a.suffix}.png for the names in {a.places}")
        rows = {v["name"]: q for v in have if (q := one(f, v, w, a, how, ahead))}; per[f.name] = rows; print(f"\n{f.name}: {len(rows)} of {len(V)} places, {ahead[0]:.0f} to {ahead[1]:.0f} m ahead\n  {'place':22} outside hidden colour  grey border lines   guide")
        line = lambda n, q: f"  {n:22} {q['outside']:6.0%} {q['hidden']:6.0%} {q['colour']:6.0f} {q['grey']:5.0f} {q['border']:6.0f} {q['lines']:5.0f} {q['guide']:7d}"
        bad = sorted(rows, key=lambda n: max(rows[n]["grey"], rows[n]["border"]) * (1 - rows[n]["hidden"]))
        for n in bad if a.all else bad[:a.show]:
            print(line(n, rows[n]), " ", verdict(rows[n]))
        if len(bad) > a.show and not a.all:
            print(f"  ... {len(bad) - a.show} better ones (--all shows them)")
        me = {k: float(np.mean([q[k] for q in rows.values()])) for k in ("outside", "hidden", "colour", "grey", "border", "lines", "guide")}; me["guide"] = int(me["guide"]); me["points"] = 1; print(line("MEAN", me))
        q = sum(q["misfit"] for q in rows.values()) / max(1, sum(q["fair"] for q in rows.values()))
        if q > .1 or me["hidden"] > .6:
            print(f"WARN  NO VERDICT for {f.name}, the camera does not fit: {me['hidden']:.0%} of the edge is not on the way in the flat picture, and at {q:.0%} the way lies where its surroundings should be. Unless nearly everything is hidden, --chase, --fov, the heading or the colour of the way do not fit: the dots on the sheet have to lie on the edges of the way")
        else:
            print(f"  VERDICT for {f.name}: {verdict(me)}")
        sheet(f, rows, bad[:12], Path(a.out) / f"way_{f.name}.png")
    (Path(a.out) / "way.json").write_text(json.dumps({f: {n: {k: v for k, v in q.items() if k != "dots"} for n, q in r.items()} for f, r in per.items()}, indent=1), encoding="utf-8"); print(f"\nwrote {a.out}/way_*.png (worst first; green = edge of the way seen, red = hidden, yellow = behind the own figure) and way.json")


def sheet(folder, rows, names, path):
    from PIL import Image, ImageDraw
    w = 480; T = []
    for n in names:
        im = Image.open(folder / f"{n}.png").convert("RGB"); h = round(w * im.height / im.width); k = w / im.width; both = Image.new("RGB", (2 * w + 4, h + 18)); D = ImageDraw.Draw(both); small = im.resize((w, h), Image.LANCZOS); both.paste(small, (0, 18)); both.paste(small.convert("L").convert("RGB"), (w + 4, 18)); D.text((4, 3), f"{n}   {verdict(rows[n])}", fill=(255, 220, 120))
        for x, y, c in rows[n]["dots"]:
            D.ellipse((x * k - 2, y * k + 16, x * k + 2, y * k + 20), fill=c)
        T.append(both)
    H = max(t.height for t in T); S = Image.new("RGB", (2 * T[0].width + 8, -(-len(T) // 2) * H)); [S.paste(t, (i % 2 * (T[0].width + 8), i // 2 * H)) for i, t in enumerate(T)]; S.save(path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = ap.add_subparsers(dest="what", required=True, metavar="plan | sight | look")
    p, s, l = (sub.add_parser(n, description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter) for n in ("plan", "sight", "look"))
    for q in (p, s, l):
        q.add_argument("--speed", type=float, required=True, help="metres per second"); q.add_argument("--chase", required=q is not l, help="BACK,UP,PITCH")
    p.add_argument("--fov", type=float, required=True, help="vertical, degrees"); p.add_argument("--lines", type=int, default=1080); p.add_argument("--seconds", default="1,2,3"); p.add_argument("--width", type=float, help="of the way"); p.add_argument("--block", type=float, help="length of one block of a kerb, fence or wall"); p.add_argument("--fps", type=float, default=60)
    s.add_argument("area"); s.add_argument("--ahead", default="1,3", help="seconds"); s.add_argument("--over", type=float, default=.3, help="metres above the ground that have to be seen"); s.add_argument("--show", type=int, default=20)
    l.add_argument("folders", nargs="+"); l.add_argument("--area", required=True); l.add_argument("--places", required=True); l.add_argument("--fov", type=float, required=True, help="vertical, degrees"); l.add_argument("--ahead", default="1,3", help="seconds"); l.add_argument("--suffix", default="_w"); l.add_argument("--way", default="00ff00"); l.add_argument("--figure", default="ff0000"); l.add_argument("--guide", default="0000ff")
    l.add_argument("--beside", type=float, default=1.25, help="where 'beside the way' is measured, in half widths of the way"); l.add_argument("--out", default="."); l.add_argument("--show", type=int, default=8); l.add_argument("--all", action="store_true")
    if any(v.startswith("-") and v[1:2].isdigit() for v in sys.argv):
        stop("write numbers that begin with a minus as --chase=-1,2,3")
    a = ap.parse_args(); {"plan": plan, "sight": sight, "look": look}[a.what](a)


if __name__ == "__main__":
    main()
