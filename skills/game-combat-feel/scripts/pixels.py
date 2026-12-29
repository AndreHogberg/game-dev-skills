"""How large is a movement on the screen? From camera and distance to pixels, and back.

  python pixels.py --distance 15.6 --fov 36 --pitch 53 --lines 720 1080 --height 1.8
  python pixels.py --distance 4 --hfov 90 --aspect 16:9 --pitch 10          (behind the shoulder; engines often give the horizontal angle)
  python pixels.py --ortho 12 --pitch 0 --lines 1080                        (flat side view, 12 m of the world from top to bottom)

Metres, degrees, distance from the lens to the figure. Pitch: 0 = level with the figure, 90 = straight from above.
Do this before you choose the strength of a push, a tilt or a shake: a push of 4 cm sounds real and is 3 pixels in the first example.
Standard library only."""
import argparse, math, sys


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--distance", type=float, help="metres from the lens to the figure")
    p.add_argument("--fov", type=float, help="vertical field of view")
    p.add_argument("--hfov", type=float, help="horizontal field of view, instead of --fov")
    p.add_argument("--aspect", default="16:9", help="only needed with --hfov")
    p.add_argument("--ortho", type=float, help="orthographic camera: metres of the world from the top to the bottom of the picture")
    p.add_argument("--pitch", type=float, default=0.0)
    p.add_argument("--lines", type=int, nargs="+", default=[720, 1080], help="height of the picture in pixels")
    p.add_argument("--height", type=float, default=1.8, help="height of the figure")
    p.add_argument("--push", type=float, nargs="+", default=[4, 10, 15, 25, 50], help="centimetres along the ground")
    p.add_argument("--tilt", type=float, nargs="+", default=[8, 17, 25], help="degrees the figure leans over its feet")
    p.add_argument("--want", type=float, nargs="+", default=[3, 6, 10, 15], help="pixels wanted, answered in centimetres")
    a = p.parse_args()

    if a.ortho:
        seen = a.ortho
    else:
        if not a.distance or not (a.fov or a.hfov):
            sys.exit("give --distance and --fov (or --hfov), or --ortho")
        if a.fov:
            half = math.radians(a.fov / 2)
        else:
            w, h = (float(v) for v in a.aspect.replace("/", ":").split(":"))
            half = math.atan(math.tan(math.radians(a.hfov / 2)) * h / w)
        seen = 2 * a.distance * math.tan(half)  # metres of the world from top to bottom, at the figure

    down = math.radians(a.pitch)
    deep, tall = math.sin(down), math.cos(down)  # how much of a step into the picture, and of an upright height, is left on the screen
    print(f"At the figure the picture is {seen:.2f} m high.\n")
    head = "".join(f"{str(n) + ' lines':>12}" for n in a.lines)
    row = lambda text, f: print(f"{text:<46}" + "".join(f"{f(n / seen):>12.1f}" for n in a.lines))
    print(f"{'pixels for ...':<46}{head}")
    row("1 m across the picture", lambda k: k)
    row(f"the figure, {a.height:g} m, upright", lambda k: k * a.height * tall)
    for c in a.push:
        row(f"push {c:g} cm across the picture", lambda k: k * c / 100)
        row(f"push {c:g} cm into the picture", lambda k: k * c / 100 * deep)
    for d in a.tilt:
        row(f"lean {d:g} degrees sideways: way of the head", lambda k: k * a.height * math.sin(math.radians(d)))
    if deep < 0.35 and not a.ortho:
        for c in a.push:
            row(f"push {c:g} cm away: the figure shrinks by", lambda k: k * a.height * tall * (1 - a.distance / (a.distance + c / 100)))
    print(f"\n{'centimetres needed for ...':<46}{head}")
    for w in a.want:
        print(f"{f'{w:g} pixels across the picture':<46}" + "".join(f"{w / (n / seen) * 100:>12.1f}" for n in a.lines))
        if deep > 0.05:
            print(f"{f'{w:g} pixels into the picture':<46}" + "".join(f"{w / (n / seen) * 100 / deep:>12.1f}" for n in a.lines))
    if deep < 0.35:
        print("\nThe camera is nearly level: a push away from the lens hardly shows. Let the reaction go sideways, up, or into a turn or lean of the body.")


if __name__ == "__main__":
    main()
