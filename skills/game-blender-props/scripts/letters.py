"""letters.py: outlines of real letters for signs and numbers in relief. Blender draws them, plate() makes them solid.

    python letters.py "START" start.json --fat .05             the font Inter, which comes with Blender (free, Open Font License)
    python letters.py "24/7" sign.json --font my.ttf

then in the description:

    from solids import letters, plate
    for name, outline, holes in letters("start.json", height=.40, middle=(0, 1.9)):
        p.add(plate(outline, .05, .008, holes=holes, back=False).at((0, front, 0)), "cream", name=name)

height = that of a capital letter in metres; middle = (x, z) of the whole word. --fat makes the strokes thicker and the corners rounder, in parts of the
letter's height: Inter is thin, .03 gives normal, .06 bold toy letters. --fine = how exactly the curves are followed, smaller = more points.
Many fonts build a letter from pieces that overlap; that is why the letters are drawn, melted together and traced again. The chamfer of plate() has to be
smaller than half a stroke. Take a font that you may use in a game. Needs numpy, scipy, Pillow and Blender."""
import argparse, json, os, sys, tempfile
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import blend

PX = 640  # pixels per height of a capital while tracing


def options():
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument("text")
    q.add_argument("out")
    q.add_argument("--font")
    q.add_argument("--fat", type=float, default=0.)
    q.add_argument("--fine", type=float, default=.005)
    q.add_argument("--blender")
    return q


def draw(text, out, font, space):
    """inside Blender: every letter becomes curves, every curve a row of points"""
    import bpy
    from mathutils.geometry import interpolate_bezier
    font = font or os.path.join(bpy.utils.system_resource("DATAFILES", path="fonts"), "Inter.woff2")
    if not os.path.isfile(font): raise SystemExit(f"no font {font}: pass --font")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    f = bpy.data.fonts.load(font)

    def curves(t):
        c = bpy.data.curves.new("t", "FONT")
        c.body, c.font, c.space_character = t, f, float(space)
        o = bpy.data.objects.new("t", c)
        bpy.context.scene.collection.objects.link(o)
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        bpy.ops.object.convert(target="CURVE")
        o = bpy.context.object
        loops = []
        for s in o.data.splines:
            if s.type != "BEZIER":
                loops.append([(p.co.x, p.co.y) for p in s.points])
                continue
            b = list(s.bezier_points)
            loops.append([(p.x, p.y) for x, y in zip(b, b[1:] + b[:1]) for p in interpolate_bezier(x.co, x.handle_right, y.handle_left, y.co, 9)[:-1]])
        bpy.data.objects.remove(o)
        return loops
    json.dump(dict(tall=max(p[1] for l in curves("H") for p in l), loops=curves(text)), open(out, "w", encoding="utf-8"))
    print(f":'{text}' drawn with {os.path.basename(font)}")


def melt(loops, fat):
    """all loops as one picture: what several strokes cover is covered once, loops that run the other way are holes"""
    from PIL import Image, ImageDraw
    from scipy.ndimage import distance_transform_edt, gaussian_filter
    P = np.concatenate(loops)
    edge = 12 + int(abs(fat) * PX)
    low = P.min(0) - edge / PX
    w, h = (np.ptp(P, axis=0) * PX).astype(int) + 2 * edge
    sum_ = np.zeros((h, w), np.int32)
    for l in loops:
        q = (l - low) * PX
        im = Image.new("L", (w, h))
        ImageDraw.Draw(im).polygon([tuple(x) for x in q], fill=1)
        turn = (q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]).sum()
        sum_ += np.asarray(im, np.int32) * int(np.sign(turn))
    m = sum_ != 0
    if fat > 0: m = distance_transform_edt(~m) <= fat * PX
    if fat < 0: m = distance_transform_edt(m) > -fat * PX
    return gaussian_filter(m.astype(np.float32), 1.5) > .5, low


def trace(m):
    """outlines of a picture along the borders of its pixels -> closed loops (x, y); the filled side lies on the left"""
    m = np.pad(m, 1)
    go = {}
    for (dy, dx), (a, b) in {(-1, 0): ((0, 0), (1, 0)), (1, 0): ((1, 1), (0, 1)), (0, -1): ((0, 1), (0, 0)), (0, 1): ((1, 0), (1, 1))}.items():
        y, x = np.nonzero(m & ~np.roll(m, (-dy, -dx), (0, 1)))
        for i, j in zip(x.tolist(), y.tolist()): go.setdefault((i + a[0], j + a[1]), []).append((i + b[0], j + b[1]))
    out = []
    while go:
        start = p = next(iter(go))
        loop = []
        while p in go:
            loop.append(p)
            n = go[p].pop()
            if not go[p]: del go[p]
            p = n
            if p == start: break
        q = np.array(loop, float) - 1
        for _ in range(2): q = (np.roll(q, 1, 0) + 2 * q + np.roll(q, -1, 0)) / 4
        out.append(q)
    return out


def thin(q, away):
    """leaves out points that lie nearer than away to the line between their neighbours"""
    def half(a):
        if len(a) < 3: return [a[0]]
        d = a[-1] - a[0]
        n = np.linalg.norm(d)
        e = np.abs((a[:, 0] - a[0, 0]) * d[1] - (a[:, 1] - a[0, 1]) * d[0]) / n if n > 1e-9 else np.linalg.norm(a - a[0], axis=1)
        i = int(e.argmax())
        return half(a[:i + 1]) + half(a[i:]) if e[i] > away else [a[0]]
    i = int(np.linalg.norm(q - q[0], axis=1).argmax())
    return np.array(half(q[:i + 1]) + half(np.r_[q[i:], q[:1]]))


def main():
    if blend.inside(): return draw(*blend.arguments())
    a = options().parse_args(blend.signed())
    font = os.path.abspath(a.font) if a.font else ""
    if font and not os.path.isfile(font): raise SystemExit(f"no font {a.font}")
    with tempfile.TemporaryDirectory(prefix="letters_") as d:
        f = f"{d}/curves.json".replace("\\", "/")
        blend.run(__file__, [a.text, f, font, 1 + 1.6 * max(a.fat, 0)], a.blender)
        if not os.path.exists(f): raise SystemExit("Blender ended without drawing anything")
        with open(f, encoding="utf-8") as h: c = json.load(h)
    loops = [np.array(l) / c["tall"] for l in c["loops"] if len(l) > 2]
    if not loops: raise SystemExit(f"'{a.text}' has no visible letters in this font")
    m, low = melt(loops, a.fat)
    out = [thin(q, a.fine * PX) / PX + low for q in trace(m)]
    # specks where a stroke crosses itself are neither letter nor hole
    out = [q for q in out if len(q) > 2 and abs((q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]).sum()) / 2 > .0008]
    with open(a.out, "w", encoding="utf-8") as h: json.dump(dict(text=a.text, loops=[np.round(q, 5).tolist() for q in out]), h)
    print(f"written: {a.out}, {len(out)} outlines, {sum(map(len, out))} points")


if __name__ == "__main__": main()
