"""Paints made-up test pictures, so that the scripts can be tried without buying anything.

    python make_test_pictures.py FOLDER            writes FOLDER/good, FOLDER/bad, FOLDER/moody and FOLDER/mud.png

good     four views of a space racer that agree
bad      arms at the body in front, figure 10 % smaller from behind, belt and hem 6 % too low on the left, the right side leans
moody    the same faults on a dark backdrop with vignette, a halo round the lamp, a floor shadow, light from the left
mud.png  a plate with a light side and a seam, for tile.py

Then, for example:
    python ../scripts/turnaround_check.py FOLDER/good FOLDER/bad FOLDER/moody --sheet FOLDER/check.png
    python ../scripts/fix_views.py FOLDER/moody --out FOLDER/fixed --side left --move left 0.31=0.31 0.58=0.52 0.71=0.65 --light 0.7
    python ../scripts/cast_sheet.py FOLDER/cast.png FOLDER/good/front.png FOLDER/bad/front.png --pixels 110
    python ../scripts/tile.py FOLDER/mud.png FOLDER/mud_tile.png --preview FOLDER/mud_3x3.png
Needs numpy, Pillow, scipy. Files of the same name in FOLDER are written over.
"""
import argparse, os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd


def racer(view, scale=1., belt=0., arms=45, lean=0.):
    """The figure alone, transparent around it, and the place of its lamp."""
    im = Image.new("RGBA", (1024, 1536), (0, 0, 0, 0)); d = ImageDraw.Draw(im); H = 1240 * scale; X = 512
    Y = lambda t: 1440 - H + t * H
    side = view in ("left", "right"); w = .6 if side else 1; nose = -1 if view == "left" else 1
    lamp = (X + (nose * 90 * scale if side else 0), Y(.03)); d.line([(X, Y(.12)), (X, Y(.06)), lamp], fill=(200, 205, 210), width=int(16 * scale)); d.ellipse([lamp[0] - 26, lamp[1] - 26, lamp[0] + 26, lamp[1] + 26], fill=(150, 255, 240))
    if not side:
        for s in (-1, 1):
            a = np.radians(arms); p = (X + s * 120 * scale, Y(.31)); q = (p[0] + s * np.sin(a) * 430 * scale, p[1] + np.cos(a) * 430 * scale)
            d.line([p, q], fill=(240, 140, 30), width=int(95 * scale)); d.ellipse([q[0] - 60, q[1] - 60, q[0] + 60, q[1] + 60], fill=(250, 250, 250))
    for s in ((0,) if side else (-1, 1)):
        x = X + s * 105 * scale; d.rectangle([x - 60 * scale, Y(.62), x + 60 * scale, Y(1)], fill=(60, 80, 200)); d.rectangle([x - 75 * scale, Y(.93), x + 75 * scale, Y(1)], fill=(240, 240, 240))
    d.rounded_rectangle([X - 190 * w * scale, Y(.27), X + 190 * w * scale, Y(.65 + belt)], 50, fill=(240, 140, 30))
    d.rectangle([X - 190 * w * scale, Y(.52 + belt), X + 190 * w * scale, Y(.56 + belt)], fill=(40, 40, 60))
    d.ellipse([X - 200 * w * scale, Y(.06), X + 200 * w * scale, Y(.31)], fill=(245, 245, 245))
    if view == "front": d.ellipse([X - 140, Y(.12), X + 140, Y(.25)], fill=(40, 160, 200))
    if side: d.polygon([(X + nose * 100, Y(.11)), (X + nose * 170, Y(.18)), (X + nose * 100, Y(.27))], fill=(40, 160, 200))
    if lean: k = lean * nose; im = im.transform(im.size, Image.AFFINE, (1, -k, k * 1440, 0, 1, 0), Image.BILINEAR)
    return im, lamp


def plain(im): g = Image.new("RGBA", im.size, (128, 128, 128, 255)); g.alpha_composite(im); return g.convert("RGB")


def moody(im, lamp, rng):
    a = np.asarray(im).astype(float); h, w = a.shape[:2]; y, x = np.mgrid[0:h, 0:w]; m = a[..., 3:] / 255
    base = np.array([95., 110, 118]) * np.exp(-2.2 * ((x / w - .5) ** 2 * 2.2 + (y / h - .5) ** 2 * 1.6))[..., None] + 10
    base *= (1 - .7 * np.exp(-((x - 512) / 260) ** 2 - ((y - 1440) / 24) ** 2))[..., None]
    base += np.array([20., 120, 110]) * np.exp(-((x - lamp[0]) ** 2 + (y - lamp[1]) ** 2) / 9000)[..., None]
    fig = a[..., :3] * (1.15 - .75 * np.clip((x - 250) / 520, 0, 1))[..., None] * (.72 + .05 * nd.gaussian_filter(rng.normal(0, 1, (h, w)), 1.5) * 4)[..., None]
    return Image.fromarray(np.clip(fig * m + base * (1 - m), 0, 255).astype("u1"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("folder", help="where the pictures go; is made if it does not exist"); a = ap.parse_args()
    rng = np.random.default_rng(1); faults = dict(front=dict(arms=14), back=dict(scale=.9), left=dict(belt=.06), right=dict(lean=.09))
    for name in ("good", "bad", "moody"):
        os.makedirs(os.path.join(a.folder, name), exist_ok=True)
        for v in ("front", "back", "left", "right"):
            im, lamp = racer(v, **({} if name == "good" else faults[v])); (moody(im, lamp, rng) if name == "moody" else plain(im)).save(os.path.join(a.folder, name, v + ".png"))
    r = rng.normal(0, 1, (512, 512)); g = sum(nd.gaussian_filter(r, s) * s * 20 for s in (1, 3, 9)); g = (g + np.linspace(-40, 40, 512)[:, None] + 140).clip(0, 255)
    Image.fromarray(np.stack([g, g * .8, g * .6], -1).astype("u1")).save(os.path.join(a.folder, "mud.png")); print(f"{a.folder}: good/  bad/  moody/  mud.png")


if __name__ == "__main__": main()
