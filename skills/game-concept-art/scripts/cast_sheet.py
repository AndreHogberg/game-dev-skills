"""The whole cast side by side at the size the player gets: colour, values, black shape. Names the pairs that look alike.

    python cast_sheet.py out.png art/cast/*/front.png --pixels 110
    python cast_sheet.py out.png art/cast/*/front.png --distance 15.6 --hfov 60 --pitch 53 --screen 1920x1080 --metres 1.9
    python cast_sheet.py out.png art/cast/*/front.png --pixels 110 --metres baker=1.6,giant=3.2 --grounds 3b3a36,8d8a7c

The size on screen comes from --pixels (height of a figure of --metres, default 1.8 m), or is computed from the camera:
distance in metres, horizontal or vertical field of view (Unreal's camera value is the HORIZONTAL one, Blender's and
Unity's usual value for a wide picture is horizontal / vertical), pitch down in degrees.
A painted front view seen from a high camera is only squashed here. It cannot show the top of the head, shoulders and
back, which is most of what such a camera sees. As soon as a clay model exists, feed renders from the real camera instead.

Rows: 1 colour large, 2 colour at true size on each ground, 3 values, 4 black. Then in text: how alike each pair is,
how much of a figure is nearly black, how bright its head and shoulders are, how far it stands off the ground colour.
Pictures: any with one flat background colour or with transparency. Needs numpy, Pillow, scipy.
"""
import argparse, glob, itertools, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from turnaround_check import lab, load, axis


def cut(path, tol):
    """RGBA cropped to the figure."""
    im = Image.open(path)
    if im.mode in ("RGBA", "LA", "P"):
        a = im.convert("RGBA"); al = np.asarray(a)[..., 3]
        if (al < 128).mean() > .05: return a.crop(Image.fromarray((al > 127).astype("u1") * 255).getbbox())
    v = load(path, tol); return Image.fromarray(np.dstack([v["rgb"], v["mask"].astype("u1") * 255]))


def small(im, h, squash):
    h1 = max(3, round(h * squash)); return im.resize((max(2, round(im.width * h / im.height)), h1), Image.LANCZOS)


def alike(a, b):
    """Share of common area of two black shapes at the same height, middle on middle, in %."""
    H = 120; m = [np.asarray(i.resize((max(2, round(i.width * H / i.height)), H), Image.BILINEAR))[..., 3] > 127 for i in (a, b)]; out = []
    for x in m: c = np.zeros((H, 6 * H), bool); o = round(3 * H - axis(np.repeat(np.repeat(x, 5, 0), 5, 1)) / 5); c[:, o:o + x.shape[1]] = x; out.append(c)
    return 100 * (out[0] & out[1]).sum() / (out[0] | out[1]).sum()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out"); ap.add_argument("pictures", nargs="+"); ap.add_argument("--pixels", type=float, help="height on screen of a figure of 1.8 m")
    ap.add_argument("--distance", type=float); ap.add_argument("--hfov", type=float); ap.add_argument("--vfov", type=float); ap.add_argument("--pitch", type=float, default=0); ap.add_argument("--screen", default="1920x1080")
    ap.add_argument("--metres", default="", help="one height for all, or name=1.6,other=3.2 (name = folder or file name)"); ap.add_argument("--grounds", default="2b2a28,8d8a7c", help="colours of the game's floor, dark and light")
    ap.add_argument("--tolerance", type=float, default=9); ap.add_argument("--alike", type=float, default=80, help="name pairs from this value on"); a = ap.parse_args()
    files = [f for p in a.pictures for f in (sorted(glob.glob(p)) or [p])]; names = [os.path.basename(os.path.dirname(os.path.abspath(f))) for f in files]
    if len(set(names)) < len(names): names = [os.path.splitext(os.path.basename(f))[0] for f in files]
    if len(set(names)) < len(names): names = [f"{i + 1} {n}" for i, n in enumerate(names)]
    m = dict(x.split("=") for x in a.metres.split(",") if "=" in x); every = float(a.metres) if a.metres and not m else 1.8
    for n in m:
        if n not in names: sys.exit(f"--metres {n}: no such picture; names are {', '.join(names)}")
    W, Hs = map(int, a.screen.split("x")); squash = 1.
    if a.pixels: per = a.pixels / 1.8
    elif a.distance and (a.hfov or a.vfov):
        half = math.tan(math.radians(a.vfov / 2)) if a.vfov else math.tan(math.radians(a.hfov / 2)) * Hs / W
        per = Hs / (2 * a.distance * half); squash = math.cos(math.radians(a.pitch))
    else: ap.error("give --pixels, or --distance with --hfov or --vfov")
    ims = []
    for f in files:
        try: ims.append(cut(f, a.tolerance))
        except (OSError, ValueError) as e: sys.exit(f"{f}: {e}")
    px = [float(m.get(n, every)) * per for n in names]; g = [tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) for c in a.grounds.split(",")]
    big = [i.resize((max(2, round(i.width * 260 / i.height)), 260), Image.LANCZOS) for i in ims]; tiny = [small(i, p, squash) for i, p in zip(ims, px)]
    cw = max(max(i.width for i in big), max(i.width for i in tiny)) + 12; th = max(i.height for i in tiny) + 12; n = len(ims)
    s = Image.new("RGB", (cw * n, 24 + 268 + th * (len(g) + 2)), (90, 90, 90)); d = ImageDraw.Draw(s)
    put = lambda im, i, y, h: s.paste(im, (i * cw + (cw - im.width) // 2, y + h - im.height), im)
    y = 24 + 268
    for k, c in enumerate(g + [(128, 128, 128), (235, 235, 235)]): d.rectangle([0, y + k * th, s.width, y + (k + 1) * th - 1], fill=c)
    print(f"{per * every * squash:.0f} pixels for {every:g} m" + (f" (squashed to {squash:.2f} by the camera)" if squash < .99 else "") + "\n")
    print(f"{'':20s} pixels  nearly black  head+shoulders  accent  off the ground"); gl = [lab(np.array(c, float)) for c in g]
    for i, (nm, b, t) in enumerate(zip(names, big, tiny)):
        d.text((i * cw + 6, 6), nm, fill=(255, 220, 0)); put(b, i, 24, 264)
        for k in range(len(g)): put(t, i, y + k * th, th - 6)
        v = t.convert("L").convert("RGBA"); v.putalpha(t.getchannel("A")); put(v, i, y + len(g) * th, th - 6)
        k = Image.new("RGBA", t.size, (0, 0, 0, 255)); k.putalpha(t.getchannel("A")); put(k, i, y + (len(g) + 1) * th, th - 6)
        p = np.asarray(b); q = p[..., 3] > 127; L = lab(p[..., :3]); top = q.copy(); top[int(.3 * len(q)):] = False
        ch = np.hypot(L[..., 1], L[..., 2]); far = [float(np.linalg.norm(L[q].mean(0) - x)) for x in gl]
        print(f"{nm[:20]:20s} {px[i] * squash:5.0f}   {100 * (L[..., 0][q] < 20).mean():8.0f} %   {np.percentile(L[..., 0][top], 75):10.0f}     {100 * (ch[q] > 40).mean():5.0f} %   " + " / ".join(f"{x:.0f}" for x in far) + ("   <- sinks into the floor" if min(far) < 12 else ""))
    if n > 1:
        r = sorted(((alike(ims[i], ims[j]), names[i], names[j]) for i, j in itertools.combinations(range(n), 2)), reverse=True); hot = [x for x in r if x[0] >= a.alike]
        print(f"\nblack shapes that share {a.alike:.0f}% or more of their area at equal height:" if hot else f"\nno two black shapes share {a.alike:.0f}% of their area; the closest:")
        for v, p, q in (hot or r[:3])[:20]: print(f"  {v:3.0f}%  {p} / {q}")
    s.save(a.out); print(f"\nsheet: {a.out}")


if __name__ == "__main__": main()
