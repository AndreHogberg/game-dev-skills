"""Two states of the same effects above each other, picture by picture, with their times.

  python pair_sheet.py before/ after/ sheet.png nova:0,1,2,4 slash:0,1,2 --ms 0,33,67,100,133 --crop 0.8

Both folders hold <name>_<number>.png (or .jpg). Shoot them with a fixed time step, or the rows do not show the same moment. Judge at 100 %: a sheet that is scaled down hides noise and flatters thin lines. Needs pillow."""
import argparse, os, sys
from PIL import Image, ImageDraw, ImageFont
def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); A = p.add_argument; A("before"); A("after"); A("out"); A("scenes", nargs="+"); A("--ms", default="", help="time of picture 0,1,2,... in milliseconds"); A("--crop", type=float, default=1., help="share of the picture around its middle"); A("--width", type=int, default=420); a = p.parse_args()
    rows = [(n, [int(i) for i in f.split(",")]) for n, f in (s.split(":") for s in a.scenes)]; ms = a.ms.split(",") if a.ms else []; find = lambda d, n, i: next((q for e in ("png", "jpg") if os.path.exists(q := os.path.join(d, f"{n}_{i}.{e}"))), None); first = next((q for n, f in rows for q in (find(a.after, n, f[0]), find(a.before, n, f[0])) if q), None)
    if not first: sys.exit("not one of these pictures exists")
    w, h = Image.open(first).size; W = a.width; H = round(W * h / w); o = Image.new("RGB", (W * max(len(f) for _, f in rows), (2 * H + 10) * len(rows)), (8, 8, 8)); d = ImageDraw.Draw(o); F = ImageFont.load_default(max(12, W // 24)); miss = 0; text = dict(fill=(255, 240, 190), font=F, stroke_width=2, stroke_fill=(0, 0, 0))
    for r, (n, fs) in enumerate(rows):
        for k, folder in enumerate((a.before, a.after)):
            y = r * (2 * H + 10) + k * H
            for c, i in enumerate(fs):
                q = find(folder, n, i)
                if not q: miss += 1; continue
                im = Image.open(q).convert("RGB"); iw, ih = im.size; cw, ch = iw * a.crop / 2, ih * a.crop / 2; o.paste(im.crop((int(iw / 2 - cw), int(ih / 2 - ch), int(iw / 2 + cw), int(ih / 2 + ch))).resize((W, H), Image.LANCZOS), (c * W, y)); i < len(ms) and d.text((c * W + 6, y + H - F.size - 8), ms[i] + " ms", **text)
            d.text((6, y + 4), f"{n}: {('before', 'after')[k]}", **text)
    o.save(a.out); print(a.out, o.size, f"{miss} pictures missing" if miss else "")
if __name__ == "__main__": main()
