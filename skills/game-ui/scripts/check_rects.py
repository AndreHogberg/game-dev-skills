"""Finds things that overlap, leave the screen or are too small to hit, from rectangles that the game prints.

  python check_rects.py rects.txt --screen 1280x720 --edge 12 --high 13 --min 44 --press "button*" "icon*"

rects.txt: one line per thing that must be seen or clicked: name x0 y0 x1 y1 in pixels, names without spaces or in quotes; lines with other text
are skipped, so a game log works as it is (--mark "UI rect" takes only lines that contain this). A name that begins with ~ may lie over others
(a tooltip, a drag picture). Feed it only the leaves (texts, buttons, icons), not the panels around them.
--high is the smallest height, for everything: this is the limit for texts, whose width says nothing ("7" is narrow and can still be read). --min is the
shortest side of what is pressed, in both directions; --press says which names that are (without it: all). Exit code 1 when something is wrong.
Needs nothing but Python."""
import argparse, re, sys
from fnmatch import fnmatch

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("file"); ap.add_argument("--screen", required=True); ap.add_argument("--edge", type=float, default=0, help="nothing nearer to the edge than this"); ap.add_argument("--high", type=float, default=0, help="smallest height, for everything"); ap.add_argument("--min", type=float, default=0, help="shortest side of things that are pressed"); ap.add_argument("--press", nargs="+", default=["*"], help="names of the things that are pressed, * and ? allowed"); ap.add_argument("--mark", default=""); ap.add_argument("--touch", type=float, default=2, help="overlap in pixels that does not matter")
o = ap.parse_args(); W, H = map(int, o.screen.split("x")); R = {}; num = r"(-?\d+(?:\.\d+)?)"
for l in open(o.file, encoding="utf-8", errors="replace"):
    m = re.search(r"""(?:"([^"]+)"|'([^']+)'|(\S+))\s+""" + r"[\s,]+".join([num] * 4), l) if o.mark in l else None
    if m: R[m[1] or m[2] or m[3]] = tuple(map(float, m.groups()[3:]))  # the last place of a name counts
if not R: sys.exit(f"no rectangles in {o.file}")
bad = []
for n, (x0, y0, x1, y1) in R.items():
    if x1 <= x0 or y1 <= y0: bad.append(f"{n}: empty ({x0:g},{y0:g} to {x1:g},{y1:g})"); continue
    out = [f"{v:.0f} px {s}" for v, s in ((o.edge - x0, "left"), (o.edge - y0, "top"), (x1 - W + o.edge, "right"), (y1 - H + o.edge, "bottom")) if v > .5]
    if out: bad.append(f"{n}: over the {'edge' if not o.edge else f'{o.edge:g} px margin'} by {', '.join(out)}")
    if y1 - y0 < o.high: bad.append(f"{n}: only {y1 - y0:.0f} high")
    elif min(x1 - x0, y1 - y0) < o.min and any(fnmatch(n.lstrip("~"), p) for p in o.press): bad.append(f"{n}: only {x1 - x0:.0f}x{y1 - y0:.0f}" + (" (if this is a text and not a button: --press, --high)" if o.press == ["*"] else ""))
L = [(n, r) for n, r in R.items() if not n.startswith("~") and r[2] > r[0] and r[3] > r[1]]
for i, (n, a) in enumerate(L):
    for k, b in L[:i]:
        w, h = min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])
        if w > o.touch and h > o.touch: bad.append(f"{k} and {n} overlap by {w:.0f}x{h:.0f}")
print(f"{len(R)} rectangles on {o.screen}: " + (f"{len(bad)} faults" if bad else "no faults")); [print("  " + b) for b in bad]; sys.exit(1 if bad else 0)
