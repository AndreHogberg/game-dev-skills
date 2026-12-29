"""Measures a blow in its pictures: how far the CAMERA moved, how far the BODY moved, and how much of its colour the FLASH took.

  python hit_meter.py after/ --run hit --figure 0.50,0.33,0.63,0.67 --still 0.05,0.05,0.35,0.40
  python hit_meter.py before/ after/ --run critical --figure ... --still ... --lines 720

Pictures are called <run>_<ms>.png, ms = milliseconds after the impact (see hit_sheet.py). The first one, before the blow, is the rest.
--figure  a box around the struck body in that first picture; shares of the picture, left,top,right,bottom
--still   a box with nothing but ground or wall, some pattern in it, no figure and no effect
--lines   give the pixels for this height of the picture, so that different sizes can be compared

camera   way of the still ground. A sheet of cropped pictures hides it completely: ours jumped by 40 pixels at 720 lines and nobody had noticed.
body     way of the figure on the screen MINUS the camera. '?' = not found again (covered by an effect, turned, or fallen).
         Rough on animated figures (about 10 pixels at 720 lines): breathing and the change of pose are in it. The exact way comes from the game: project hip and head to the screen and log them.
white    share of the way from its resting brightness to plain white; colour = how much of its colourfulness is left.
         Values above about 60 % white with less than half the colour left: a white cut-out, the flinch cannot be seen any more.

It cannot tell how the blow feels, only what is there. Needs numpy and pillow."""
import argparse, os, re, sys
import numpy as np
from PIL import Image


def box(text):
    b = tuple(float(v) for v in text.split(","))
    if len(b) != 4 or not (0 <= b[0] < b[2] <= 1 and 0 <= b[1] < b[3] <= 1):
        sys.exit(f"a box is left,top,right,bottom from 0 to 1, not {text}")
    return b


def edges(rgb):
    g = rgb @ np.array([.2126, .7152, .0722])
    y, x = np.gradient(g)
    e = np.hypot(x, y)
    n = max(1, round(len(g) / 240))  # soft edges are found again although the figure bends or the picture is blurred
    k = np.hanning(2 * n + 3)[1:-1]
    k /= k.sum()
    for axis in (0, 1):
        e = np.apply_along_axis(np.convolve, axis, e, k, mode="same")
    return e


def find(piece, area):
    """Best place of piece in area by normalised correlation: dx, dy from the top left corner, and how sure (0..1)."""
    h, w = piece.shape
    H, W = area.shape
    t = piece - piece.mean()
    s = (H + h, W + w)
    c = np.fft.irfft2(np.fft.rfft2(area, s) * np.conj(np.fft.rfft2(t, s)), s)[:H - h + 1, :W - w + 1]
    pad = lambda a: np.pad(a.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    total = lambda i: i[h:, w:] - i[:-h, w:] - i[h:, :-w] + i[:-h, :-w]
    var = total(pad(area ** 2)) - total(pad(area)) ** 2 / t.size
    n = c / np.sqrt(np.maximum(var, 1e-9) * max((t ** 2).sum(), 1e-9))
    y, x = np.unravel_index(n.argmax(), n.shape)

    def fine(v, i):  # between the pixels, by a parabola through three values
        if 0 < i < len(v) - 1:
            d = v[i - 1] - 2 * v[i] + v[i + 1]
            return i + (0.5 * (v[i - 1] - v[i + 1]) / d if abs(d) > 1e-9 else 0)
        return float(i)
    return fine(n[y], x), fine(n[:, x], y), float(n[y, x])


def track(rest, now, b, reach):
    H, W = rest.shape
    x0, y0, x1, y1 = int(b[0] * W), int(b[1] * H), int(b[2] * W), int(b[3] * H)
    ax, ay = max(0, x0 - reach), max(0, y0 - reach)
    dx, dy, sure = find(rest[y0:y1, x0:x1], now[ay:min(H, y1 + reach), ax:min(W, x1 + reach)])
    return dx + ax - x0, dy + ay - y0, sure


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("folders", nargs="+")
    p.add_argument("--run", default="hit")
    p.add_argument("--figure", required=True)
    p.add_argument("--still", required=True)
    p.add_argument("--lines", type=int, help="count pixels as if the picture had this height")
    p.add_argument("--reach", type=float, default=0.08, help="how far to search, share of the picture height")
    a = p.parse_args()
    fig, still = box(a.figure), box(a.still)
    for folder in a.folders:
        if not os.path.isdir(folder):
            sys.exit(f"no folder {folder}")
        F = sorted((float(m[1]), f) for f in os.listdir(folder) if (m := re.fullmatch(re.escape(a.run) + r"_(-?\d+(?:\.\d+)?)\.(?:png|jpg|jpeg)", f, re.I)))
        if len(F) < 2:
            sys.exit(f"needs at least two pictures {a.run}_<ms>.png in {folder}")
        load = lambda f: np.asarray(Image.open(os.path.join(folder, f)).convert("RGB"), dtype=float)
        R = load(F[0][1])
        H, W, _ = R.shape
        E, k, reach = edges(R), (a.lines or H) / H, max(4, int(a.reach * H))
        # colour of the body: the pixels in the box that differ from the ground around the box
        x0, y0, x1, y1 = int(fig[0] * W), int(fig[1] * H), int(fig[2] * W), int(fig[3] * H)
        body = R[y0:y1, x0:x1]
        ring = np.concatenate([R[max(0, y0 - 6):y0, x0:x1].reshape(-1, 3), R[y1:y1 + 6, x0:x1].reshape(-1, 3)])
        far = np.abs(body - np.median(ring, 0)).sum(2) if len(ring) else np.ones(body.shape[:2])
        mask = far > max(40.0, 0.35 * np.percentile(far, 95))
        if mask.mean() < 0.1:  # a figure in the colours of its ground: take the whole box
            mask[:] = True
        light = lambda c: float(c @ np.array([.2126, .7152, .0722]))
        colourful = lambda c: float(c.max() - c.min())
        rest = np.median(body[mask], 0)
        print(f"\n{folder}  run {a.run}, rest = {F[0][1]}, pixels of a picture with {a.lines or H} lines")
        print(f"{'ms':>6}{'camera':>10}{'body':>10}{'white':>9}{'colour':>9}")
        top = [0.0, 0.0, 0.0]
        for ms, f in F:
            N = load(f)
            G = edges(N)
            cx, cy, cs = track(E, G, still, reach)
            bx, by, bs = track(E, G, fig, reach)
            cam, way = np.hypot(cx, cy) * k, np.hypot(bx - cx, by - cy) * k
            seen = bs > 0.35
            sx, sy = (int(round(bx)), int(round(by))) if seen else (int(round(cx)), int(round(cy)))
            Y0, X0 = min(max(0, y0 + sy), H - body.shape[0]), min(max(0, x0 + sx), W - body.shape[1])
            c = np.median(N[Y0:Y0 + body.shape[0], X0:X0 + body.shape[1]][mask], 0)
            white = max(0.0, (light(c) - light(rest)) / max(1.0, 255 - light(rest)))
            left = colourful(c) / max(1.0, colourful(rest))
            print(f"{ms:>6.0f}{cam:>10.1f}{(f'{way:.1f}' if seen else '?'):>10}{100 * white:>8.0f}%{100 * left:>8.0f}%" + ("" if cs > 0.35 else "   the still box was not found again, choose another"))
            top = [max(top[0], cam), max(top[1], way if seen else 0), max(top[2], white)]
        print(f"  most{top[0]:>10.1f}{top[1]:>10.1f}{100 * top[2]:>8.0f}%")


if __name__ == "__main__":
    main()
