"""Before-and-after sheet of a blow: the same moments after the impact above each other.

  python hit_sheet.py sheet.png before/ after/ --runs hit critical kill --ms 0 33 67 100 133 --box 0.3,0.2,0.7,0.8
  python hit_sheet.py sheet.png after/ --runs fight --ms 0 500 1000 1500 --squint
  python hit_sheet.py --plan 8 1.2 0.32 10          when to take the pictures of a repeated blow, see below
  python hit_sheet.py --demo somewhere/             draws a made-up blow, before/ and after/, to try the tools with

Pictures are called <run>_<ms>.png, ms = milliseconds after the impact, negative before it: hit_-17.png, hit_33.png. For every wanted
moment the nearest picture is taken, and its TRUE time is written on it: two rows that are 20 ms apart compare nothing.
--squint adds a small grey blurred row: what is left there is what a player sees in the corner of the eye.

--plan START PERIOD WINDUP COUNT: saving a picture takes longer than a frame. So let the test bench repeat the blow every PERIOD
seconds with a FIXED time step and take one picture per blow, each 1/30 s later in its blow than the one before.

Look at the sheet at 100 %. Needs pillow; --demo needs nothing else."""
import argparse, os, re, sys


def pictures(folder, run):
    out = []
    if not os.path.isdir(folder):
        sys.exit(f"no folder {folder}")
    for f in os.listdir(folder):
        m = re.fullmatch(re.escape(run) + r"_(-?\d+(?:\.\d+)?)\.(png|jpg|jpeg)", f, re.I)
        if m:
            out.append((float(m[1]), os.path.join(folder, f)))
    return sorted(out)


def plan(start, period, windup, count, step=1 / 30):
    times = [start + windup + i * (period + step) for i in range(count)]
    print("picture times, s:", ",".join(f"{t:.3f}" for t in times))
    print("after the impact, ms:", ", ".join(f"{1000 * i * step:.0f}" for i in range(count)))
    print(f"valid while the last one ({1000 * (count - 1) * step:.0f} ms) comes before the next blow ({1000 * period:.0f} ms)")


def demo(root):
    """A knight-less example: a red box is hit by a grey bar on a speckled floor."""
    import random
    from PIL import Image, ImageDraw
    for name, push, flash, shake in (("before", 4, 1.0, 26), ("after", 15, 0.35, 5)):
        os.makedirs(os.path.join(root, name), exist_ok=True)
        for ms in (-33, 0, 33, 67, 100, 133, 200, 300):
            u = 0 if ms <= 0 else min(1, ms / 30) if ms < 60 else max(0, 1 - (ms - 60) / 240) ** 2
            f = flash if 0 < ms < 60 else flash * 0.4 if 60 <= ms < 100 else 0
            cam = shake * u
            r = random.Random(5)
            im = Image.new("RGB", (640, 360), (122, 112, 100))
            d = ImageDraw.Draw(im)
            for _ in range(900):
                x, y, g = r.randrange(-40, 680), r.randrange(-40, 400), r.randrange(80, 160)
                d.ellipse([x - cam, y, x - cam + 5, y + 3], fill=(g, g - 8, g - 18))
            x = 330 + push * u - cam
            c = tuple(int(v + (255 - v) * f) for v in (170, 60, 52))
            d.rectangle([x, 130, x + 60, 230], fill=c, outline=(40, 20, 20), width=3)
            for i in range(5):
                d.line([x + 8, 145 + i * 17, x + 52, 140 + i * 17], fill=tuple(int(v * 0.7) for v in c), width=3)
            d.line([200 - cam, 180, (330 if ms >= 0 else 280) - cam, 170], fill=(190, 195, 205), width=9)
            im.save(os.path.join(root, name, f"hit_{ms}.png"))
    print("made", os.path.join(root, "before"), "and", os.path.join(root, "after"))


def sheet(a):
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    box = tuple(float(v) for v in a.box.split(","))
    if len(box) != 4 or not (0 <= box[0] < box[2] <= 1 and 0 <= box[1] < box[3] <= 1):
        sys.exit("--box wants left,top,right,bottom as shares of the picture, for example 0.3,0.2,0.7,0.8")
    names = [""] if len(a.folders) == 1 else ["before", "after"] if len(a.folders) == 2 else [os.path.basename(os.path.normpath(f)) for f in a.folders]
    rows = []
    for run in a.runs:
        for folder, name in zip(a.folders, names):
            have = pictures(folder, run)
            if not have:
                sys.exit(f"no pictures {run}_<ms>.png in {folder}")
            rows.append((run, name, [min(have, key=lambda p: abs(p[0] - w)) for w in a.ms]))
    w0, h0 = Image.open(rows[0][2][0][1]).size
    W = a.width
    H = round(W * (box[3] - box[1]) * h0 / ((box[2] - box[0]) * w0))
    small = H // 3 if a.squint else 0
    out = Image.new("RGB", (W * len(a.ms), (H + small) * len(rows)), (10, 10, 10))
    d = ImageDraw.Draw(out)
    font = ImageFont.load_default(max(12, W // 26))
    far = 0
    for r, (run, name, got) in enumerate(rows):
        for c, (ms, path) in enumerate(got):
            im = Image.open(path).convert("RGB")
            w, h = im.size
            im = im.crop((int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)))
            x, y = c * W, r * (H + small)
            out.paste(im.resize((W, H), Image.LANCZOS), (x, y))
            if small:
                g = im.convert("L").resize((small * W // H, small), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.5))
                out.paste(g.convert("RGB"), (x + (W - g.width) // 2, y + H))
            off = abs(ms - a.ms[c]) > 12
            far += off
            d.text((x + 6, y + 4), f"{run} {name} {ms:+.0f} ms", font=font, fill=(255, 120, 90) if off else (255, 240, 150), stroke_width=2, stroke_fill=(0, 0, 0))
    out.save(a.out)
    print(a.out, out.size, f"- {far} pictures more than 12 ms from the wanted moment (red)" if far else "")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("out", nargs="?")
    p.add_argument("folders", nargs="*", help="one folder, or before and after")
    p.add_argument("--runs", nargs="+", default=["hit"])
    p.add_argument("--ms", type=float, nargs="+", default=[0, 33, 67, 100, 133, 200])
    p.add_argument("--box", default="0,0,1,1", help="part of the picture: left,top,right,bottom from 0 to 1")
    p.add_argument("--width", type=int, default=400, help="width of one picture in the sheet")
    p.add_argument("--squint", action="store_true")
    p.add_argument("--plan", nargs=4, metavar=("START", "PERIOD", "WINDUP", "COUNT"), type=float)
    p.add_argument("--demo", metavar="FOLDER")
    a = p.parse_args()
    if a.plan:
        plan(a.plan[0], a.plan[1], a.plan[2], int(a.plan[3]))
    elif a.demo:
        demo(a.demo)
    elif a.out and a.folders:
        sheet(a)
    else:
        p.error("give the sheet and at least one folder, or --plan, or --demo")


if __name__ == "__main__":
    main()
