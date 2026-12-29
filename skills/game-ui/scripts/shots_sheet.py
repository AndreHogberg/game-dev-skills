"""One sheet of all screenshots of an interface, screens as rows and window sizes as columns, and the faults a machine can see.

  python shots_sheet.py shots sheet.jpg                              files named <screen>_<width>x<height>.png, or folders <width>x<height>/<screen>.png
  python shots_sheet.py shots sheet.jpg --only menu,shop,results --width 640
  python shots_sheet.py shots sheet.jpg --want screens.txt           one screen per line; says which picture is missing

Reports pictures that are missing at one size, have another size than their name says, are black or one flat colour, or are the same as another
(then the screen did not open, or the picture was taken too early). Needs: numpy, pillow."""
import argparse, re, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("folder"); ap.add_argument("out"); ap.add_argument("--only"); ap.add_argument("--want"); ap.add_argument("--width", type=int, default=640)
    o = ap.parse_args(); shots = {}; faults = []
    for f in sorted(p for p in Path(o.folder).rglob("*") if p.suffix.lower() in (".png", ".jpg", ".jpeg")):
        m = re.fullmatch(r"(.+?)[_-](\d+x\d+)", f.stem); d = re.search(r"\d{3,5}x\d{3,5}", f.parent.name)
        if m or d: shots.setdefault(m[1] if m else f.stem, {})[m[2] if m else d[0]] = f
    if not shots: sys.exit(f"nothing named <screen>_<width>x<height>.png or <width>x<height>/<screen>.png in {o.folder}")
    want = [l.strip() for l in open(o.want, encoding="utf-8") if l.strip()] if o.want else sorted(shots); want = [w for w in want if not o.only or w in o.only.split(",")]
    sizes = sorted({s for v in shots.values() for s in v}, key=lambda s: tuple(map(int, s.split("x")))); hs = {s: round(o.width * int(s.split("x")[1]) / int(s.split("x")[0])) for s in sizes}; rh = max(hs.values()) + 20; S = Image.new("RGB", (o.width * len(sizes), rh * max(1, len(want))), (24, 24, 28)); d = ImageDraw.Draw(S); seen = {}
    for r, n in enumerate(want):
        for c, s in enumerate(sizes):
            x, y = c * o.width, r * rh; f = shots.get(n, {}).get(s); d.text((x + 6, y + 4), f"{n}  {s}", fill=(255, 215, 130))
            if not f: faults.append(f"missing: {n} at {s}"); d.text((x + 6, y + 40), "missing", fill=(255, 90, 80)); continue
            im = Image.open(f).convert("RGB")
            if f"{im.width}x{im.height}" != s: faults.append(f"wrong size: {f} is {im.width}x{im.height}")
            t = np.asarray(im.resize((64, 36), Image.BOX), np.float32)
            if t.std() < 2: faults.append(f"empty: {f} is one flat colour")
            for other, q in seen.get(s, []):
                if np.abs(q - t).mean() < .4: faults.append(f"same picture: {n} and {other} at {s}")
            seen.setdefault(s, []).append((n, t)); S.paste(im.resize((o.width, hs[s]), Image.LANCZOS), (x, y + 20))
    S.save(o.out, **({"quality": 88} if str(o.out).lower().endswith(("jpg", "jpeg")) else {})); print(f"{len(want)} screens x {len(sizes)} sizes ({', '.join(sizes)}) -> {o.out} {S.width}x{S.height}"); [print("  " + x) for x in faults]; sys.exit(1 if faults else 0)


if __name__ == "__main__": main()
