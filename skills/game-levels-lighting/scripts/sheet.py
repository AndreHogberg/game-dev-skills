"""Old beside new: puts pictures of the same places next to each other, in colour or small and grey, with the time at which each level was built.

  python sheet.py shots/before shots/after --out sheet.png                   every place that all folders have; one folder = a plain sheet of its pictures
  python sheet.py shots/before shots/after --grey --width 240                 small and grey: what the eye gets first
  python sheet.py shots/light/a shots/light/b shots/light/c --names p03,p07   three settings of the light
  python sheet.py shots/before shots/after --level levels/track.blend         warns if the level is newer than the last folder

A folder may hold stamp.json: {"level_built": "2031-05-04 16:20:00", "errors": 0, "level_file": "..."}; the picture machine should write it. Without one the sheet says so.
The commonest false "nothing has changed" is a sheet of an old level, so read the line on top first. Needs Pillow."""
import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

sys.dont_write_bytecode = True
from PIL import Image, ImageDraw, ImageFont

from lookcommon import stop

FORM = "%Y-%m-%d %H:%M:%S"; GOLD, RED = (255, 220, 120), (255, 110, 90)


def when(t):
    return datetime.fromtimestamp(t).strftime(FORM)


def stamp(folder, pictures, level, last):
    """one line of text about a folder, and whether something is wrong with it"""
    f = folder / "stamp.json"; q = json.loads(f.read_text(encoding="utf-8")) if f.is_file() else None; shot = min(p.stat().st_mtime for p in pictures); bad = []
    if q is None:
        text = f"NO STAMP, pictures from {when(shot)}"; bad.append("no stamp.json: nobody can tell which level this shows")
    else:
        n = q.get("errors", 0); n = n if isinstance(n, int) else len(n); text = f"level built {q.get('level_built', '?')}, {n} errors"
        if n:
            bad.append(f"{n} errors while the pictures were made")
        if q.get("pictures_missing"):
            bad.append(f"{q['pictures_missing']} pictures are missing")
    source = Path(level) if level and last else Path(q["level_file"]) if q and last and q.get("level_file") else None
    if source and source.is_file() and source.stat().st_mtime > shot + 1:
        bad.append(f"OLD PICTURES: {source.name} was built at {when(source.stat().st_mtime)}, the first picture is from {when(shot)}")
    return text, bad


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folders", nargs="+"); ap.add_argument("--out", default="sheet.png"); ap.add_argument("--names", help="only these places, in this order"); ap.add_argument("--grey", action="store_true"); ap.add_argument("--width", type=int, default=640, help="of one picture"); ap.add_argument("--cols", type=int, help="places side by side")
    ap.add_argument("--leave", default="_m,_w,_key", help="endings of helper pictures that do not belong on the sheet"); ap.add_argument("--level", help="file of the level that the last folder should show")
    a = ap.parse_args(); F = [Path(f) for f in a.folders]; ends = tuple(e for e in a.leave.split(",") if e); per = []
    for f in F:
        if not f.is_dir():
            stop(f"not a folder: {f}")
        per.append({p.stem: p for p in sorted(f.iterdir()) if p.suffix.lower() in (".png", ".jpg", ".jpeg") and not p.stem.endswith(ends)})
        if not per[-1]:
            stop(f"no pictures in {f}")
    common = [n for n in per[0] if all(n in q for q in per)]; names = a.names.split(",") if a.names else common
    for n in names:
        if n not in common:
            stop(f"{n} is not in every folder")
    if not names:
        stop("the folders have no picture name in common")
    lost = sum(len(q) for q in per) - len(common) * len(per); w = a.width; cols = a.cols or (2 if len(F) > 1 else max(1, 1900 // w)); first = Image.open(per[0][names[0]]); h = round(w * first.height / first.width); font = ImageFont.load_default(15); block = len(F) * w + 14; lines = []
    for i, (f, q) in enumerate(zip(F, per)):
        text, bad = stamp(f, list(q.values()), a.level, i == len(F) - 1); where = "" if len(F) == 1 else "left: " if i == 0 else "right: " if i == len(F) - 1 else f"{i + 1}.: "; lines.append((f"{where}{f.name}   {text}" + ("   " + "; ".join(bad) if bad else ""), RED if bad else GOLD))
    head = 20 * len(lines) + 6; S = Image.new("RGB", (min(cols, len(names)) * block - 14, head + -(-len(names) // cols) * (h + 24)), (24, 26, 30)); D = ImageDraw.Draw(S)
    for i, (text, c) in enumerate(lines):
        D.text((8, 3 + 20 * i), text, font=font, fill=c); print(("WARN  " if c == RED else "") + text)
    for i, n in enumerate(names):
        x, y = i % cols * block, head + i // cols * (h + 24); D.text((x + 6, y + 2), n.replace("_", " "), font=font, fill=(220, 220, 220))
        for j, q in enumerate(per):
            im = Image.open(q[n]).convert("L").convert("RGB") if a.grey else Image.open(q[n]).convert("RGB"); S.paste(im.resize((w - 2, h - 2), Image.LANCZOS), (x + j * w, y + 22))
    Path(a.out).resolve().parent.mkdir(parents=True, exist_ok=True); S.save(a.out); print(f"wrote {a.out}: {len(names)} places, {len(F)} folders" + (f" ({lost} pictures without a partner left out)" if lost else ""))


if __name__ == "__main__":
    main()
