"""crops.py: the picture sheet of a critic's round, cut from screenshots at original size (never enlarged or shrunk).

    python crops.py sheet   places.json -o round1.png                   # one crop per finding, four in a row
    python crops.py compare places.json -o round2.png --new-dir shots2  # the same places, before and after

places.json, or the same columns as .csv (comma or semicolon):

    [{"title": "loud red barrels", "picture": "shots/start.png", "x": 1410, "y": 620},
     {"title": "gap in the fence", "picture": "shots/curve.png", "x": 0.31, "y": 0.55, "new": "shots2/curve_b.png"}]

title    three or four words; numbers are given in the order of the list, or take your own with "number"
picture  the screenshot; paths count from the folder of the places file
x, y     the MIDDLE of the place, in pixels of the screenshot. Two values from 0 to 1 are shares of width and height:
         use them if you looked at a reduced copy. A crop that would leave the picture is pushed back inside.
new      only for compare: the later screenshot. Without it, a file of the same name is taken from --new-dir.
         A place without a later picture stays on the sheet, marked as missing. If the camera moved: "new_x", "new_y".

Options: --size 640x420 (of one crop), --columns 4 (sheet) or 2 (pairs, compare), --font some.ttf.
It also prints the file time of every picture, because judging an old picture is an easy mistake to make.
Needs Pillow 10.1 or newer (tried with Pillow 13.0, Python 3.12)."""
import argparse
import csv
import io
import json
import sys
import time
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    sys.exit("ERROR: this script needs Pillow (package name: pillow)")

BAR, GAP = 40, 8                                                      # height of the title bar, space between the crops
DARK, BACK, YELLOW, GREY = (20, 20, 20), (0, 0, 0), (255, 226, 110), (170, 170, 170)


def stop(text):
    """one clear line instead of a stack trace, exit code 2"""
    print("ERROR: " + text, file=sys.stderr)
    sys.exit(2)


def warn(text):
    print("  note: " + text)


def read_places(path):
    if not path.is_file():
        stop(f"no such file: {path}")
    text = path.read_text(encoding="utf-8-sig")
    if path.suffix.lower() == ".csv":
        head = text.split("\n", 1)[0]
        rows = list(csv.DictReader(io.StringIO(text), delimiter=";" if head.count(";") > head.count(",") else ","))
        rows = [{(k or "").strip(): (v or "").strip() for k, v in r.items() if isinstance(v, (str, type(None)))} for r in rows]
        rows = [r for r in rows if any(r.values())]
    else:
        try:
            rows = json.loads(text)
        except json.JSONDecodeError as e:
            stop(f"{path.name}, line {e.lineno}: {e.msg}. In JSON, write paths with / and not with \\")
        if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
            stop(f"{path.name} must be a list of places: [{{...}}, {{...}}]")
    if not rows:
        stop(f"{path.name} contains no places")
    places = []
    for i, r in enumerate(rows, 1):
        missing = [k for k in ("title", "picture", "x", "y") if r.get(k) in (None, "")]
        if missing:
            stop(f"place {i} ({r.get('title') or 'no title'}): missing {', '.join(missing)}")
        p = dict(number=str(r.get("number") or i), title=str(r["title"]), picture=str(r["picture"]), new=str(r.get("new") or ""))
        for k in ("x", "y", "new_x", "new_y"):
            v = r.get(k)
            try:
                p[k] = None if v in (None, "") else float(str(v).replace(",", "."))
            except ValueError:
                stop(f"place {i} ({p['title']}): {k} is not a number: {v}")
        if (p["new_x"] is None) != (p["new_y"] is None):
            stop(f"place {i} ({p['title']}): give new_x and new_y together")
        places.append(p)
    return places


def share(x, y, size, who):
    """a place as shares of width and height, whichever way it was written"""
    if 0 <= x <= 1 and 0 <= y <= 1:
        return x, y
    if not (0 <= x < size[0] and 0 <= y < size[1]):
        stop(f"{who}: {x:g}, {y:g} lies outside the picture of {size[0]} x {size[1]}")
    return x / size[0], y / size[1]


def load(path, who, seen):
    if path not in seen:
        if not path.is_file():
            stop(f"{who}: no such picture: {path}")
        try:
            seen[path] = Image.open(path).convert("RGB")
        except OSError as e:
            stop(f"{who}: cannot read {path}: {e}")
        print(time.strftime("%Y-%m-%d %H:%M", time.localtime(path.stat().st_mtime)), "%5d x %-5d" % seen[path].size, path)
    return seen[path]


def cut(img, at, size):
    """size pixels round the place, one to one; a picture smaller than the crop gets a dark border"""
    left, top = (max(0, min(round(a * n - s / 2), n - s)) for a, n, s in zip(at, img.size, size))
    part = img.crop((left, top, min(left + size[0], img.width), min(top + size[1], img.height)))
    out = Image.new("RGB", size, DARK)
    out.paste(part, ((size[0] - part.width) // 2, (size[1] - part.height) // 2))
    return out


def tile(crop, number, title, side, size, font):
    out = Image.new("RGB", (size[0], size[1] + BAR), DARK)
    if crop is not None:
        out.paste(crop, (0, BAR))
    d = ImageDraw.Draw(out)
    room = size[0] - 20 - (d.textlength(side, font=font) + 16 if side else 0)
    full = text = f"{number}  {title}"
    while d.textlength(text, font=font) > room and len(text) > 1:
        text = text[:-2].rstrip() + "…"
    if text != full and side != "after":
        warn(f"title shortened, it is too long for the bar: {full}")
    d.text((10, BAR / 2), text, fill=YELLOW, font=font, anchor="lm")
    if side:
        d.text((size[0] - 10, BAR / 2), side, fill=GREY, font=font, anchor="rm")
    if crop is None:
        d.text((size[0] / 2, BAR + size[1] / 2), "no later picture", fill=GREY, font=font, anchor="mm")
    return out


def join(tiles, columns, gap):
    w, h = tiles[0].size
    rows = -(-len(tiles) // columns)
    columns = min(columns, len(tiles))
    out = Image.new("RGB", (columns * w + (columns - 1) * gap, rows * h + (rows - 1) * gap), BACK)
    for i, t in enumerate(tiles):
        out.paste(t, (i % columns * (w + gap), i // columns * (h + gap)))
    return out


def main():
    for s in (sys.stdout, sys.stderr):                                # a console that lacks a letter shows "?" instead of failing
        if hasattr(s, "reconfigure"):
            s.reconfigure(errors="replace")
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("mode", choices=("sheet", "compare"))
    a.add_argument("places", type=Path)
    a.add_argument("-o", "--out", type=Path, required=True)
    a.add_argument("--new-dir", type=Path, help="compare: folder with later screenshots of the same names")
    a.add_argument("--size", default="640x420")
    a.add_argument("--columns", type=int)
    a.add_argument("--font", type=Path)
    a = a.parse_args()
    try:
        size = tuple(int(v) for v in a.size.lower().split("x"))
        assert len(size) == 2 and min(size) >= 64
    except (ValueError, AssertionError):
        stop(f"--size must look like 640x420, at least 64 each way, not {a.size}")
    if a.columns is not None and a.columns < 1:
        stop("--columns must be 1 or more")
    if a.out.suffix.lower() not in (".png", ".jpg", ".jpeg", ".webp"):
        stop(f"{a.out.name}: the sheet must end in .png, .jpg or .webp")
    if a.new_dir and not a.new_dir.is_dir():
        stop(f"no such folder: {a.new_dir}")
    try:
        font = ImageFont.truetype(str(a.font), 22) if a.font else ImageFont.load_default(22)
    except OSError:
        stop(f"cannot read the font {a.font}")

    home, seen, tiles, later = a.places.resolve().parent, {}, [], 0
    for p in read_places(a.places):
        who = f"place {p['number']} ({p['title']})"
        old_path = (home / p["picture"]).resolve()
        old = load(old_path, who, seen)
        at = share(p["x"], p["y"], old.size, who)
        left = tile(cut(old, at, size), p["number"], p["title"], "before" if a.mode == "compare" else "", size, font)
        if a.mode == "sheet":
            tiles.append(left)
            continue
        new_path = (home / p["new"]).resolve() if p["new"] else (a.new_dir / old_path.name).resolve() if a.new_dir else None
        crop = None
        if new_path is None or not (p["new"] or new_path.is_file()):
            warn(f"{who}: no later picture")
        elif new_path == old_path:
            stop(f"{who}: before and after are the same file: {old_path}")
        else:
            new = load(new_path, who, seen)
            if new_path.stat().st_mtime <= old_path.stat().st_mtime:
                warn(f"{who}: the picture for 'after' is not newer than the one for 'before'")
            if new.size != old.size:
                warn(f"{who}: the pictures differ in size, so the two crops show the place at different scales")
            if p["new_x"] is not None:
                at = share(p["new_x"], p["new_y"], new.size, who)
            crop, later = cut(new, at, size), later + 1
        tiles.append(join([left, tile(crop, p["number"], p["title"], "after", size, font)], 2, 2))
    if a.mode == "compare" and not later:
        stop("not one place has a later picture: give --new-dir, or \"new\" in the places file")
    if a.out.resolve() in seen:
        stop(f"{a.out} is one of the screenshots; choose another name for the sheet")
    a.out.parent.mkdir(parents=True, exist_ok=True)
    sheet = join(tiles, a.columns or (2 if a.mode == "compare" else 4), GAP * (3 if a.mode == "compare" else 1))
    sheet.save(a.out)
    print(f"{a.out}: {len(tiles)} places, {sheet.width} x {sheet.height}")


if __name__ == "__main__":
    main()
