"""Makes a small invented example for all scripts of this folder and shows how to call them.

  python example.py some/new/folder            writes areas, seats, floors and pictures there, then runs every script on them
                                               (blender_pictures.py has its own example, because it needs Blender)

Nothing of it comes from a game: figures are drawn from two shapes, floors are noise."""
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ni

sys.dont_write_bytecode = True
from wayline import Way, camera, project

HERE = Path(__file__).resolve().parent


def noise(rng, h, w, size):
    a = ni.gaussian_filter(rng.normal(0, 1, (h, w)), size, mode="wrap"); return (a - a.mean()) / a.std()


def shot(rng, path, floor, figure, lamp):
    """one picture as in the game and the same with the figure in flat magenta"""
    H, W = 720, 1280; a = np.array(floor, float) + (noise(rng, H, W, 9) * 5 + noise(rng, H, W, 2) * 2)[..., None]; game = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); flat = game.copy()
    for im, c in ((game, figure), (flat, (255, 0, 255))):
        d = ImageDraw.Draw(im); d.ellipse((628, 305, 652, 330), fill=c); d.polygon([(615, 328), (665, 328), (656, 405), (624, 405)], fill=c)
        if lamp:
            d.ellipse((980, 150, 1060, 230), fill=(255, 238, 200))
    game.save(path); flat.save(path.with_name(path.stem + "_m.png"))


def road(path, w, view, how, ground, way, signs):
    """a road over flat ground from a chase camera, as in the game and in flat colours; drawn from far to near"""
    H, W = 540, 960; eye, h, p = camera(view, how); game = Image.new("RGB", (W, H), (150, 180, 215)); flat = Image.new("RGB", (W, H), (20, 20, 20)); dg, df = ImageDraw.Draw(game), ImageDraw.Draw(flat); horizon = H / 2 + H / 2 / math.tan(math.radians(26)) * math.tan(p); dg.rectangle((0, horizon, W, H), fill=ground)
    def quad(P, a, b):
        c, r, z = project(np.array(P, float), eye, h, p, 52, W, H)
        if (z > .5).all():
            xy = [(float(u), float(v)) for u, v in zip(c, r)]; dg.polygon(xy, fill=a); df.polygon(xy, fill=b)
    at = lambda s, side, up=0.: [float(v) for v in w.at(s, side)[:2]] + [up]
    for s in np.arange(min(w.length, view["s"] + 150), view["s"] - 6, -1.5):
        quad([at(s, -w.width / 2), at(s, w.width / 2), at(s + 1.5, w.width / 2), at(s + 1.5, -w.width / 2)], way, (0, 255, 0))
    if signs:
        for s in np.arange(108, 58, -7.):                                               # boards outside of the left bend, turned to the driver
            x, y, _ = at(s, -9); u, v, _ = at(max(0, s - 45), 0); a = math.atan2(v - y, u - x); e = (-math.sin(a) * 1.6, math.cos(a) * 1.6); quad([(x - e[0], y - e[1], .8), (x + e[0], y + e[1], .8), (x + e[0], y + e[1], 2.6), (x - e[0], y - e[1], 2.6)], (235, 90, 60), (0, 0, 255))
    dg.ellipse((445, 330, 515, 400), fill=(240, 240, 240)); df.ellipse((445, 330, 515, 400), fill=(255, 0, 0)); game.save(path); flat.save(path.with_name(path.stem + "_w.png"))


def main():
    if len(sys.argv) != 2 or sys.argv[1] in ("-h", "--help"):
        sys.exit(__doc__)
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); rng = np.random.default_rng(4)
    if any(out.iterdir()):
        sys.exit(f"ERROR: {out} is not empty; name a new folder")
    area = {"half": [20, 12], "circles": [{"x": 3, "y": 1, "r": 1.2}], "boxes": [{"x": -8, "y": 0, "hw": .4, "hd": 11.2, "rot": 0}, {"x": 12, "y": 5, "hw": 2, "hd": 1, "rot": .4}], "start": [0, 0], "goals": {"east door": [19, 0], "west door": [-19, 0]}}
    (out / "area.json").write_text(json.dumps(area, indent=1), encoding="utf-8")
    (out / "seats.json").write_text(json.dumps([[x * .6 + (j % 2) * .3, j * .8, j * .75] for j in range(4) for x in range(40)]), encoding="utf-8")
    for name, floor in (("dark_floor", (60, 62, 70)), ("light_floor", (120, 118, 112))):
        (out / name).mkdir()
        for i in range(4):
            shot(rng, out / name / f"p{i:02d}.png", [v + 9 * i for v in floor], (48, 40, 38), i == 2)
    tile = noise(rng, 256, 256, 3) + noise(rng, 256, 256, 14); dirt = noise(rng, 1024, 1024, 30)
    for name, a in (("floor_tiled", np.tile(tile, (4, 4)) + dirt), ("floor_free", noise(rng, 1024, 1024, 3) + noise(rng, 1024, 1024, 14) + dirt)):
        Image.fromarray(np.clip(110 + a[..., None] * 18 + np.array([8, 0, -10]), 0, 255).astype(np.uint8)).save(out / f"{name}.png")
    line = [[0, 0], [60, 0], *[[60 + 30 * math.sin(k), 30 - 30 * math.cos(k)] for k in np.linspace(.1, 1.5, 15)], [90, 90]]; track = dict(line=line, width=10); w = Way(track)
    (out / "track.json").write_text(json.dumps(dict(way=track, start=[0, 0], goals={"end": [90, 88]}, circles=[dict(what="rock", x=30, y=1, r=1.2, top=1.5), dict(what="hedge inside of the bend", x=74, y=16, r=4, top=5)]), indent=1), encoding="utf-8")
    for name, way in (("pale_way", (139, 139, 139)), ("dark_way", (76, 78, 85))):
        (out / name).mkdir()
        for i in range(4):
            s = i * 20.; x, y, _, h = (float(v) for v in w.at(s)); road(out / name / f"w{i:03d}.png", w, dict(x=x, y=y, s=s, heading=math.degrees(h)), (9.5, 4.6, -9), (95, 154, 72), way, name == "dark_way")
        (out / name / "stamp.json").write_text(json.dumps(dict(level_built="invented", errors=0)), encoding="utf-8")
    eye = ["--speed", "40", "--chase", "9.5,4.6,-9"]
    for call in (["points.py", "area.json", "--lanes", "--n", "12", "--out", "points.json", "--map", "area.png"], ["outline.py", "dark_floor", "light_floor", "--out", "review"],
                 ["squint.py", "dark_floor/p00.png", "light_floor/p02.png", "--camera", "53,15,36,1080", "--out", "squint.png"], ["repeat.py", "floor_tiled.png", "--ppm", "100"], ["repeat.py", "floor_free.png", "--ppm", "100"],
                 ["spread.py", "seats.json", "--kinds", "8", "--rare", "bald man:3", "--out", "dealt.json"],
                 ["points.py", "track.json", "--along", "--lanes", "--body", "3"], ["points.py", "track.json", "--every", "0.5", "--speed", "40", "--out", "places.json"], ["points.py", "track.json", "--bends", "1", "--speed", "40"],
                 ["way.py", "plan", *eye, "--fov", "52", "--width", "10", "--block", "4"], ["way.py", "sight", "track.json", *eye], ["way.py", "look", "pale_way", "dark_way", "--area", "track.json", "--places", "places.json", *eye, "--fov", "52", "--out", "review"],
                 ["sheet.py", "pale_way", "dark_way", "--grey", "--width", "240", "--out", "sheet.png"]):
        print("\n> python " + " ".join(f'"{c}"' if " " in c else c for c in call), flush=True); subprocess.run([sys.executable, str(HERE / call[0]), *call[1:]], cwd=out, check=True)


if __name__ == "__main__":
    main()
