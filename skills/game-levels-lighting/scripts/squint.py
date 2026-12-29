"""Is the figure the first thing one sees? The painter's squint test on pictures of the play camera.

  python squint.py shot1.png shot2.png --camera 53,15,36,1080 --body 1.8 --out squint.png

--camera ANGLE,DISTANCE,FOV,LINES: DISTANCE = metres from the eye to the FIGURE, FOV vertical. ANGLE = how far down the line from the eye to the figure points, which is
         not the tilt of the camera: a chase camera tilted by 9 degrees, 9.5 m behind and 3.4 m above its ship, has 19.7 and 10.1. Only the distance enters the sizes here.
--body   HEIGHT of the figure as it appears in the picture, in metres (in points.py it is the width). For things that are wide or lie flat: the pixels from their upper to their
         lower end (outline.py prints them) / pixels per metre. It matters: clutter went from 5.9 to 3.0 on the same pictures with --body 1.8 and 3.4.
--at     where the figure stands, per cent from left and top. If name_m.png (the flat magenta mask of outline.py) lies beside a picture, the figure is found by itself.
The picture is made small and grey, the way a squinting eye sees it. Per picture:
  figure   contrast of the figure as one patch against what is round it (steps of L, 0 black .. 100 white)
  rank     1 = no other patch of that size stands out more. rival = the strongest other patch and its place (per cent from left, top)
  clutter  how loud the floor round the figure is at the size of stones and tufts; ground, spread = its lightness and the range of the middle 80 %
Rank says nothing about a large figure (over a fifth of the picture's height): it always wins. Clutter counts everything in the ring round the figure, also its own shadow, edge lines
and kerbs that you want there; then compare only with older pictures of the same places. The strongest rival may be a part or the shadow of the figure itself: look at the sheet.
Limits: a red figure on a green floor of the same lightness counts as invisible here, and movement does not count at all. Needs numpy, scipy, Pillow."""
import argparse
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ni

sys.dont_write_bytecode = True
from lookcommon import lightness, linear, picture, pixels_per_metre, place, stop

HEIGHT = 270                                                                           # lines of the small picture


def small(path):
    y = linear(picture(path)) @ np.array([.2126, .7152, .0722], np.float32)
    h, w = y.shape; W = round(w * HEIGHT / h)
    return lightness(np.asarray(Image.fromarray(y.astype(np.float32)).resize((W, HEIGHT), Image.BOX)))   # made small in light, not in sRGB, like an eye does it


def look(path, camera, body, at):
    L = small(path); H, W = L.shape; m = pixels_per_metre(camera, H) * body / 1.8       # all sizes below are for a figure of 1.8 m
    y, x = np.mgrid[:H, :W]; r = np.hypot(x - at[0] * W, (y - at[1] * H) / .8) / m
    if m * 1.8 < 8:
        print(f"WARN  {Path(path).name}: the figure is only {m * 1.8:.0f} of {H} lines high, too small for this test")
    s = np.abs(ni.gaussian_filter(L, .28 * m) - ni.gaussian_filter(L, .8 * m)); fig = float(s[r < .6].max())
    rim = 10; o = np.where((r > 1.7) & (x > rim) & (x < W - rim) & (y > rim) & (y < H - rim), s, 0)
    peaks = (o == ni.maximum_filter(o, int(1.1 * m) | 1)) & (o > fig); i = np.unravel_index(int(np.argmax(o)), o.shape)
    fine = ni.gaussian_filter(L, .05 * m) - ni.gaussian_filter(L, .28 * m); ring = (r > 1.2) & (r < 3.5); lo, mid, hi = np.percentile(L[ring], (10, 50, 90))
    return L, s, dict(figure=fig, rank=1 + int(peaks.sum()), rival=float(o[i]), where=(round(i[1] / W * 100), round(i[0] / H * 100)), clutter=float(fine[ring].std()), ground=float(mid), spread=float(hi - lo), body=float(L[r < .35].mean()))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pictures", nargs="+"); ap.add_argument("--camera", required=True); ap.add_argument("--body", type=float, default=1.8, help="height of the figure as it appears, metres"); ap.add_argument("--at", help="per cent from left and top"); ap.add_argument("--out", default="squint.png")
    a = ap.parse_args(); rows = []; told = set()
    def tell(k, text):
        if k not in told:
            told.add(k); print(text)
    for f in a.pictures:
        m = Path(f).with_name(Path(f).stem + "_m.png"); real = None
        if m.is_file():
            w = np.linalg.norm(picture(m).astype(float) - (255, 0, 255), axis=-1) < 110; real = (float(np.nonzero(w)[1].mean() / w.shape[1]), float(np.nonzero(w)[0].mean() / w.shape[0])) if w.sum() > 50 else None
        at = place(a.at) if a.at else real or (.5, .5)
        if not a.at and not real:
            tell("at", "NOTE  no --at and no mask beside the picture: I take the middle of the picture for the figure. A camera behind the figure has it lower, for example --at 50,69")
        if a.at and real and math.hypot(at[0] - real[0], at[1] - real[1]) > .1:
            tell("real", f"WARN  {Path(f).name}: by its mask the figure stands at {real[0] * 100:.0f},{real[1] * 100:.0f}, not at {a.at}")
        L, s, q = look(f, a.camera, a.body, at); q["at"] = at; rows.append((L, s, q))
        if pixels_per_metre(a.camera, HEIGHT) * a.body > HEIGHT / 5:
            tell("big", "NOTE  the figure is higher than a fifth of the picture: rank 1 says nothing here, and the clutter of --body-sized rings holds only for comparing the same places")
        q["text"] = f"{Path(f).stem:24} figure {q['figure']:4.1f}  rank {q['rank']:2}  rival {q['rival']:4.1f} at {q['where']}  clutter {q['clutter']:.1f}  body L {q['body']:.0f}  ground L {q['ground']:.0f} spread {q['spread']:.0f}"; print(q["text"])
    W = max(r[0].shape[1] for r in rows); S = Image.new("RGB", (2 * W, len(rows) * (HEIGHT + 18))); D = ImageDraw.Draw(S)
    for i, (L, s, q) in enumerate(rows):
        at = q["at"]; y = i * (HEIGHT + 18) + 18; grey = lambda v: Image.fromarray(np.clip(v, 0, 255).astype(np.uint8)).convert("RGB"); S.paste(grey(L * 2.55), (0, y)); S.paste(grey(s * 12), (W, y)); D.text((6, y - 15), q["text"], fill=(255, 220, 120))
        w = L.shape[1]; c = (W + at[0] * w, y + at[1] * HEIGHT); D.ellipse((c[0] - 20, c[1] - 18, c[0] + 20, c[1] + 18), outline=(255, 160, 60)); u, v = W + q["where"][0] / 100 * w, y + q["where"][1] / 100 * HEIGHT; D.rectangle((u - 12, v - 12, u + 12, v + 12), outline=(90, 170, 255))
    S.save(a.out); print("wrote", a.out, "(left the small grey picture, right what stands out; circle = figure, square = strongest rival)")


if __name__ == "__main__":
    main()
