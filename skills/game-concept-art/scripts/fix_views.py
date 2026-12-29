"""Repairs what image work can repair on the four views of one figure or object, without buying a picture.

    python fix_views.py art/monster                                     look only: what each side view is worth, writes nothing
    python fix_views.py art/monster --out art/monster_fixed --side left
    python fix_views.py art/monster --out art/monster_fixed --side left --move left 0.42=0.36 0.65=0.59 --light 0.6

What it does, in this order
  backdrop    vignette, halo and floor shadow away, flat grey #808080 (or --transparent, better when the figure itself is grey)
  height      all views equally tall, soles on one line, trunk in the middle
  --side      the side that counts (left or right); the other one becomes its mirror picture. "keep" leaves both
  --move      moves rows up or down: VIEW, then pairs "where it is in this view=where it is in the front view", both as a share
              of the height, 0 crown, 1 sole. Read them off the yellow lines of turnaround_check.py --sheet (one line = 0.1).
              Crown and sole stay. Add a mark for what shall stay as well (the chin: 0.27=0.27). Once per view, before mirroring.
  --light     0 to 1, presses the painted-in light and shade together. 0 (default) leaves the paint alone; 0.5 to 0.7 is usual.

What to know
  Moving rows moves EVERYTHING in them. If the belly line goes up, the hand that hangs beside it goes up too. So choose the
  marks on the trunk, and write into the builder's note: "arm length and hands count from the front view". The script says
  which strips it squeezed or stretched. More than about 20 % and one sees it in the paint: order that view again.
  What exists only on one side (scar, pouch, badge) is on both after mirroring. That belongs into the note as well.
  It cannot turn a pose, free an arm, or take the front's belly off a back view. That is an order for the painter.
The folder given with --out is made if it is missing; the original folder is never written to. Needs numpy, Pillow, scipy.
"""
import argparse, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from turnaround_check import EXT, VIEWS, H as HT, NoFigure, cut_out, lab, lean, load

GREY = 128.


def loosen(path, tol):
    """The figure with a soft edge, as colour x cover + cover, cropped to its box."""
    im = Image.open(path).convert("RGBA"); k = min(1., 1200 / im.height); small = im.resize((max(8, round(im.width * k)), round(im.height * k)), Image.LANCZOS)
    c = cut_out(small, tol)
    if c["why"]: raise NoFigure(c["why"])
    m = np.asarray(Image.fromarray(c["mask"].astype(np.float32)).resize(im.size, Image.BILINEAR)) > .5; a = np.asarray(im).astype(np.float32)
    if c["how"] == "transparent": cover = a[..., 3] / 255
    else: cover = nd.gaussian_filter(nd.binary_erosion(m, iterations=1).astype(np.float32), .8)              # one pixel off the edge: there the old backdrop is mixed in
    y, x = np.flatnonzero(m.any(1)), np.flatnonzero(m.any(0)); box = np.s_[max(0, y[0]):y[-1] + 1, max(0, x[0]):x[-1] + 1]
    return np.dstack([a[..., :3] * cover[..., None], cover])[box], m[box]


def reach(m, height):
    """How far the figure reaches from the middle of its trunk to the farther side, when it is `height` pixels tall."""
    c = np.nonzero(m[int(.35 * len(m)):int(.55 * len(m))])[1]; c = np.median(c); return max(c, m.shape[1] - c) * height / len(m)


def place(p, m, size, height, sole):
    """Scaled so that crown to sole is `height` pixels, standing on row `sole`, trunk in the middle of the canvas."""
    k = height / m.shape[0]; w = max(2, round(m.shape[1] * k)); up = lambda z: np.asarray(Image.fromarray(z.astype(np.float32)).resize((w, height), Image.LANCZOS if k < 1 else Image.BICUBIC))
    q = np.stack([up(p[..., c]) for c in range(4)], -1); q[..., 3] = q[..., 3].clip(0, 1); q[..., :3] = q[..., :3].clip(0, 255); mm = up(m) > .5
    trunk = np.nonzero(mm[int(.35 * height):int(.55 * height)])[1]; W, Hh = size; ox = W // 2 - int(np.median(trunk)); out = np.zeros((Hh, W, 4), np.float32); a, b = max(0, ox), min(W, ox + w)
    if ox < 0 or ox + w > W: print(f"   note: the figure is wider than the canvas, {max(0, -ox) + max(0, ox + w - W)} pixels are cut off; give a wider --size")
    out[sole - height:sole, a:b] = q[:, a - ox:b - ox]; return out


def move_rows(p, top, height, marks):
    """marks: (share of the height here, share in the front view). Between two marks the rows are stretched evenly."""
    marks = [(0., 0.)] + sorted(marks) + [(1., 1.)]; src, dst = map(np.array, zip(*marks))
    if (np.diff(src) <= 0).any() or (np.diff(dst) <= 0).any(): raise ValueError("--move: the marks must lie between 0 and 1 and keep their order from top to bottom")
    for i in range(len(src) - 1):
        f = (dst[i + 1] - dst[i]) / (src[i + 1] - src[i])
        if abs(f - 1) > .01: print(f"   rows {100 * src[i]:.0f} to {100 * src[i + 1]:.0f} % {'stretched' if f > 1 else 'squeezed'} to {100 * f:.0f} %, with everything in them (hands too)" + ("   <- one will see it, better order this view again" if abs(f - 1) > .2 else ""))
    t = np.arange(p.shape[0], dtype=float); u = (t - top) / height; want = np.where((u >= 0) & (u <= 1), np.interp(u, dst, src) * height + top, t)
    i = np.clip(want.astype(int), 0, len(t) - 2); f = (want - i)[:, None, None].astype(np.float32); return p[i] * (1 - f) + p[i + 1] * f


def press_light(p, height, amount):
    """Painted light = the slow change of brightness that is left when every material has its own mean brightness. Materials are
    found by hue and depth of colour, which light hardly changes, and only coarsely by brightness. Where a material is so much
    darker in the shade that it counts as another one, less is taken out: this errs towards leaving light in."""
    cover = p[..., 3]; on = cover > .9; rgb = p[..., :3] / np.maximum(cover, 1e-3)[..., None]; e = np.log(rgb.clip(0, 255) + 10); x = np.dstack([16 * e.mean(-1), 45 * (e[..., 0] - e[..., 1]), 45 * (e[..., 2] - e[..., 1])])[on]; rng = np.random.default_rng(0)
    pick = x[rng.choice(len(x), min(len(x), 20000), replace=False)]; mid = [pick[0]]
    for _ in range(11):                                              # one more material as long as 1 % of the figure is far from all found so far
        d = np.sqrt(np.min([((pick - c) ** 2).sum(1) for c in mid], 0)); far = np.percentile(d, 99)
        if far < 16: break
        mid.append(pick[int(np.argmin(np.abs(d - far)))])
    mid = np.array(mid)
    for _ in range(12):
        n = ((pick[:, None] - mid[None]) ** 2).sum(-1).argmin(1); mid = np.array([pick[n == i].mean(0) if (n == i).any() else mid[i] for i in range(len(mid))])
    kind = np.stack([((x - c) ** 2).sum(1) for c in mid]).argmin(0); l = np.log(rgb.mean(-1)[on].clip(4)); own = np.array([np.median(l[kind == i]) if (kind == i).any() else 0. for i in range(len(mid))])
    w = nd.gaussian_filter(on.astype(np.float32), .045 * height); light = 0.
    for _ in range(8):
        f = np.zeros(on.shape, np.float32); f[on] = l - own[kind]; light = nd.gaussian_filter(f, .045 * height) / np.maximum(w, 1e-3); own = np.array([np.median((l - light[on])[kind == i]) if (kind == i).any() else 0. for i in range(len(mid))])
    light = np.where(w > 1e-3, light, 0); light -= np.median(light[on]); gain = np.exp(-amount * light).clip(.55, 1.8); q = p.copy(); q[..., :3] = (rgb * gain[..., None]).clip(0, 255) * cover[..., None]
    return q, float(np.exp(np.percentile(light[on], 95) - np.percentile(light[on], 5)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", help="with front/back/left/right pictures, any of them may be missing"); ap.add_argument("--out", help="folder for the repaired views; without it nothing is written")
    ap.add_argument("--side", choices=("left", "right", "keep"), help="which side view counts; needed with --out when both exist"); ap.add_argument("--move", nargs="+", action="append", default=[], metavar="VIEW HERE=FRONT")
    ap.add_argument("--light", type=float, default=0.); ap.add_argument("--size", help="canvas in pixels, default 1024x1536 and wider where the figure needs it"); ap.add_argument("--transparent", action="store_true", help="save with transparency instead of flat grey"); ap.add_argument("--fill", type=float, default=.86, help="height of the figure as a share of the canvas")
    ap.add_argument("--tolerance", type=float, default=9); a = ap.parse_args(); W, Hh = map(int, (a.size or "1024x1536").split("x")); files, cut = {}, {}
    for v in VIEWS:
        f = next((os.path.join(a.folder, v + e) for e in EXT if os.path.exists(os.path.join(a.folder, v + e))), None)
        if f: files[v] = f
    if not files: sys.exit(f"{a.folder}: no picture called front, back, left or right")
    if a.out and os.path.abspath(a.out) == os.path.abspath(a.folder): sys.exit("--out must be another folder, the originals stay")
    moves = {}
    for m in a.move:
        try: moves[m[0]] = [tuple(float(z) for z in q.split("=")) for q in m[1:]]; assert m[0] in files and moves[m[0]] and all(len(q) == 2 and 0 < min(q) and max(q) < 1 for q in moves[m[0]])
        except (ValueError, AssertionError): sys.exit(f"--move {' '.join(m)}: write a view that exists, then pairs like 0.42=0.36 (shares of the height, between 0 and 1)")
    if a.side in ("left", "right") and a.side not in files: sys.exit(f"--side {a.side}: there is no such picture")
    if a.side in ("left", "right"):
        other = "right" if a.side == "left" else "left"
        if other in moves: sys.exit(f"--move {other}: that view is replaced by the mirrored {a.side}; move the rows of {a.side}")
    if "left" in files and "right" in files and a.side is None:
        print("Both sides exist. Choose the one that is complete (count fins, straps, fingers against the front) and stands upright; wrong heights can be moved, missing parts cannot.")
        for v in ("left", "right"):
            try: p = load(files[v], a.tolerance); n = lean(p["mask"]) * (1 if v == "left" else -1); print(f"   {v:5s}  width {100 * p['mask'].shape[1] / HT:.0f} % of the height, the head stands {abs(n):.0f} % {'behind' if n > 0 else 'in front of'} the middle of the feet, area {100 * p['mask'].sum() / HT ** 2:.0f} (more = fuller, or more parts)")
            except NoFigure as e: print(f"   {v}: cannot be cut out ({e})")
        if a.out: sys.exit("nothing written; add --side left, right or keep")
    if not a.out: print("nothing written; name a folder with --out"); return
    height, sole = round(a.fill * Hh), round(Hh * (1 + a.fill) / 2); done = {}
    for v, f in files.items():
        if a.side in ("left", "right") and v == other: continue
        try: cut[v] = loosen(f, a.tolerance)
        except NoFigure as e: sys.exit(f"{v}: the figure cannot be told from the backdrop ({e}). Nothing written. Cut it out by hand and save it with transparency, then run this again")
    if not a.size: W = max(W, 16 * int(np.ceil(2.1 * max(reach(m, height) for _, m in cut.values()) / 16)))
    for v, (p, m) in cut.items():
        print(f"{v}: {m.shape[0]} pixels tall, scaled to {100 * height / m.shape[0]:.0f} %"); p = place(p, m, (W, Hh), height, sole)
        if v in moves: p = move_rows(p, sole - height, height, moves[v])
        if a.light: p, was = press_light(p, height, a.light); print(f"   light: brightest to darkest side was {was:.1f} to 1")
        done[v] = p
    if a.side in ("left", "right"): done[other] = done[a.side][:, ::-1]; print(f"{other}: {a.side}, mirrored" + (f"; the old {other} is not used" if other in files else ""))
    os.makedirs(a.out, exist_ok=True)
    for v, p in done.items():
        q = p[..., :3] + GREY * (1 - p[..., 3:]); like = float((np.linalg.norm(lab(q) - lab(np.full(3, GREY)), axis=-1) < a.tolerance)[p[..., 3] > .95].mean())
        if a.transparent: q = np.dstack([p[..., :3] / np.maximum(p[..., 3:], 1e-3), p[..., 3] * 255])
        elif like > .05: print(f"{v}: {100 * like:.0f} % of the figure has the grey of the backdrop; --transparent keeps the outline certain")
        Image.fromarray(q.clip(0, 255).round().astype("u1")).save(os.path.join(a.out, v + ".png"))
    print(f"written: {a.out}. Now turnaround_check.py on it, then the builder's note: which side counts, what is now on both sides by mirroring, which rows moved.")


if __name__ == "__main__": main()
