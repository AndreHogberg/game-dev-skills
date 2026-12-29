"""Picture machine for a level that lies in a .blend file (blocked out there, or Blender as a stand-in for the engine). An example to copy from as well: every engine needs one like it.

  blender -b level.blend --python-exit-code 3 -P blender_pictures.py -- places.json --out shots/after --figure Ship --way Road --guide "Board*,Kerb*" --chase 9.5,4.6,-9 --fov 52
  blender -b level.blend -P blender_pictures.py -- places.json --out shots/light --figure Ship --chase 9.5,4.6,-9 --fov 52 --tries "a:;b:Sun=1.5,world=.6"
  blender -b level.blend -P blender_pictures.py -- --out shots/after --figure Ship --film 30 --area area.json --speed 40 --chase 9.5,4.6,-9 --fov 52
  blender -b --factory-startup -P blender_pictures.py -- --example some/new/folder          a small invented level to try all this on

places.json comes from points.py (x, y, heading; or eye, heading, pitch). --figure, --way, --guide: names of objects or collections, commas and * allowed.
In the file the figure stands at 0, 0, 0 (a ship that hovers: at its height above 0); --faces says where it looks there, in degrees from +x (default -90, towards you in the front view).
--passes game    p00.png      mask   p00_m.png  the figure magenta, for outline.py and squint.py      way   p00_w.png  way green, figure red, guide blue, for way.py
         key     p00_key.png  the strongest sun alone        top   top.png, straight from 100 m above the way (haze by distance would veil it from higher up): finds what floats, drowns or stands on the way
--tries: name:light=factor,world=factor;...  one folder per try, one start of the program for all.
What it takes care of, because each point cost somebody an hour: absolute paths (Blender resolves relative ones against the drive, not the working folder), old pictures are deleted first,
the files are counted before it says DONE, stamp.json says when the level was built, and a film carries that line in every frame.
Seen with Blender 5.3 and Eevee. Hair, volumes and effects of the compositor were not tried."""
import argparse
import fnmatch
import json
import math
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from wayline import Way, camera, chase, stop

ENDS = dict(game="", mask="_m", way="_w", key="_key"); DARK = 4                      # stops by which everything but the flat colours is darkened in mask and way


def named(text):
    """all meshes (and what else is drawn) whose own name, a parent's or a collection's fits"""
    pat = [p.strip() for p in (text or "").split(",") if p.strip()]; fits = lambda n: any(fnmatch.fnmatchcase(n, p) for p in pat); out = set()
    for c in bpy.data.collections:
        if fits(c.name):
            out |= set(c.all_objects)
    for o in bpy.data.objects:
        if fits(o.name):
            out |= {o, *o.children_recursive}
    missing = [p for p in pat if not any(fnmatch.fnmatchcase(n.name, p) for n in [*bpy.data.objects, *bpy.data.collections])]
    if missing:
        stop(f"nothing in the level is called {', '.join(missing)}")
    return out


def tree(owner):
    if bpy.app.version < (5, 0, 0):
        owner.use_nodes = True                                                        # since 5.0 always on, and the switch will go
    return owner.node_tree


def flat(name, rgb):
    m = bpy.data.materials.new(name); t = tree(m); t.nodes.clear(); e = t.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (*rgb, 1); e.inputs[1].default_value = 2 ** DARK
    t.links.new(e.outputs[0], t.nodes.new("ShaderNodeOutputMaterial").inputs[0]); return m


class Painted:
    """the given objects in one flat colour each, for one picture; afterwards everything as it was"""
    def __init__(self, sets): self.sets = sets
    def __enter__(self):
        sc = bpy.context.scene; v = sc.view_settings; self.view = (v.view_transform, v.look, v.exposure, v.gamma, sc.render.use_compositing); self.old = []; done = set()
        v.view_transform = "Standard"; v.look = "None"; v.exposure = -DARK; v.gamma = 1; sc.render.use_compositing = False
        for objects, m in self.sets:
            for o in objects - done:
                done.add(o)
                if not hasattr(o.data, "materials"):
                    continue
                if not o.material_slots:
                    o.data.materials.append(None)
                for s in o.material_slots:
                    self.old.append((s, s.link, s.material)); s.link = "OBJECT"; s.material = m
    def __exit__(self, *_):
        for s, link, m in self.old:
            s.material = None if link == "DATA" else m; s.link = link
        sc = bpy.context.scene; v = sc.view_settings; v.view_transform, v.look, v.exposure, v.gamma, sc.render.use_compositing = self.view


class Light:
    """factors on lights and world, always counted from the state in the file"""
    def __init__(self):
        self.lights = {o.name: (o, o.data.energy) for o in bpy.data.objects if o.type == "LIGHT"}; w = bpy.context.scene.world
        self.world = [(n, n.inputs[1].default_value) for n in w.node_tree.nodes if n.type == "BACKGROUND"] if w and w.node_tree else []; suns = [n for n, (o, _) in self.lights.items() if o.data.type == "SUN"]
        self.key = max(suns, key=lambda n: self.lights[n][1]) if suns else None
    def set(self, factors, only=None):
        for n in factors:
            if n != "world" and n not in self.lights:
                stop(f"--tries: no light is called {n}; there are {', '.join(self.lights) or 'none'}")
        for n, (o, e) in self.lights.items():
            o.data.energy = e * factors.get(n, 1) if only in (None, n) else 0
        for n, e in self.world:
            n.inputs[1].default_value = e * factors.get("world", 1) if only is None else 0


def render(path):
    bpy.context.scene.render.filepath = str(path); bpy.ops.render.render(write_still=True)


def main():
    ap = argparse.ArgumentParser(prog="blender -b level.blend -P blender_pictures.py --", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("places", nargs="?"); ap.add_argument("--out"); ap.add_argument("--figure"); ap.add_argument("--way"); ap.add_argument("--guide"); ap.add_argument("--faces", type=float, default=-90); ap.add_argument("--chase"); ap.add_argument("--fov", type=float, help="vertical, degrees")
    ap.add_argument("--names", help="only these places"); ap.add_argument("--passes", default="game,mask,way"); ap.add_argument("--tries", default=":"); ap.add_argument("--size", default="1920x1080"); ap.add_argument("--samples", type=int); ap.add_argument("--metres", type=float, default=0, help="width of the view from above")
    ap.add_argument("--film", type=int, help="frames a second"); ap.add_argument("--area"); ap.add_argument("--speed", type=float); ap.add_argument("--seconds", type=float, help="length of the film; default the whole way"); ap.add_argument("--begin", type=float, default=0, help="metres along the way where the film begins"); ap.add_argument("--film-size", default="854x480"); ap.add_argument("--example")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    if a.example:
        return example(Path(a.example).resolve())
    if not bpy.data.filepath:
        stop("open the level first: blender -b level.blend -P ...")
    if not a.out or not a.fov or not (a.places or a.film):
        stop("needs --out, --fov and places.json (or --film)")
    T0 = time.time(); out = Path(a.out).resolve(); level = Path(bpy.data.filepath); built = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(level.stat().st_mtime)); sc = bpy.context.scene; r = sc.render; how = chase(a.chase) if a.chase else None; want, errors = [], []; passes = a.passes.split(",")
    figure, way, guide = named(a.figure), named(a.way), named(a.guide); lamp = Light(); magenta, green, red, blue = (flat("flat " + n, c) for n, c in (("magenta", (1, 0, 1)), ("green", (0, 1, 0)), ("red", (1, 0, 0)), ("blue", (0, 0, 1))))
    if "mask" in passes and not figure and a.places:
        stop("the pass 'mask' needs --figure")
    if "way" in passes and not way:
        passes.remove("way")
    rig = bpy.data.objects.new("rig of the figure", None); sc.collection.objects.link(rig); turn = Matrix.Rotation(math.radians(-a.faces), 4, "Z")
    for o in figure:
        if o.parent not in figure:
            m = o.matrix_world.copy(); o.parent = rig; o.matrix_parent_inverse = Matrix(); o.matrix_basis = turn @ m
    cam = bpy.data.cameras.new("test camera"); eye = bpy.data.objects.new("test camera", cam); sc.collection.objects.link(eye); sc.camera = eye; cam.sensor_fit = "VERTICAL"; cam.angle_y = math.radians(a.fov); cam.clip_end = 1e4; cam.clip_start = .05
    r.resolution_x, r.resolution_y = (int(v) for v in a.size.split("x")); r.resolution_percentage = 100; r.image_settings.file_format = "PNG"
    if a.samples and r.engine.startswith("BLENDER_EEVEE"):
        sc.eevee.taa_render_samples = a.samples
    def stand(x, y, z, heading): rig.location = (x, y, z); rig.rotation_euler = (0, 0, heading)
    def aim(e, heading, pitch): eye.location = e; eye.rotation_euler = (math.pi / 2 + pitch, 0, heading - math.pi / 2)
    def shoot(path): want.append(path); path.unlink(missing_ok=True); render(path)

    V = json.loads(Path(a.places).read_text(encoding="utf-8")) if a.places else []; V = [v for v in V if not a.names or v["name"] in a.names.split(",")]
    for one in a.tries.split(";") if V else []:
        tag, _, sets = one.partition(":"); factors = {k.strip(): float(v) for k, v in (p.split("=") for p in sets.split(",") if "=" in p)}; to = out / tag.strip(); to.mkdir(parents=True, exist_ok=True); lamp.set(factors)
        for v in V:
            e, h, p = camera(v, how); aim(e, h, p)
            if "x" in v:
                stand(v["x"], v["y"], v.get("z", 0), h)
            for k in passes:
                path = to / f"{v['name']}{ENDS.get(k, '')}.png"
                if k == "game":
                    shoot(path)
                elif k == "mask":
                    with Painted([(figure, magenta)]):
                        shoot(path)
                elif k == "way":
                    with Painted([(figure, red), (guide, blue), (way, green)]):
                        shoot(path)
                elif k == "key":
                    lamp.set(factors, only=lamp.key); shoot(path); lamp.set(factors)
                elif k != "top":
                    stop(f"unknown pass {k}")
        if "top" in passes:
            b = np.array([o.matrix_world @ v.co for o in way if o.type == "MESH" for v in o.data.vertices]) if way else np.array([[-50, -50, 0], [50, 50, 0]]); lo, hi = b.min(0), b.max(0); wide = a.metres or 1.15 * max(hi[0] - lo[0], (hi[1] - lo[1]) * r.resolution_x / r.resolution_y)
            cam.type = "ORTHO"; cam.sensor_fit = "HORIZONTAL"; cam.ortho_scale = wide; eye.location = (*(lo + hi)[:2] / 2, hi[2] + 100); eye.rotation_euler = (0, 0, 0); shoot(to / "top.png"); cam.type = "PERSP"; cam.sensor_fit = "VERTICAL"; print(f"top.png: --ppm {r.resolution_x / wide:.2f} for repeat.py")
    if a.film:
        if not a.area or not a.speed or how is None:
            stop("--film needs --area with a way, --speed and --chase")
        w = Way(json.loads(Path(a.area).read_text(encoding="utf-8")).get("way")); n = int(min(a.seconds or 1e9, (w.length - (0 if w.closed else a.begin)) / a.speed) * a.film); lamp.set({}); out.mkdir(parents=True, exist_ok=True); last = 0.
        for i in range(n):
            x, y, z, h = (float(v) for v in w.at(a.begin + a.speed * i / a.film)); h += round((last - h) / math.tau) * math.tau; last = h; stand(x, y, z, h); aim((x - math.cos(h) * how[0], y - math.sin(h) * how[0], z + how[1]), h, math.radians(how[2]))
            for o in (rig, eye):
                o.keyframe_insert("location", frame=i + 1); o.keyframe_insert("rotation_euler", frame=i + 1)
        sc.frame_start, sc.frame_end = 1, n; r.fps = a.film; r.fps_base = 1; r.resolution_x, r.resolution_y = (int(v) // 2 * 2 for v in a.film_size.split("x")); s = r.image_settings
        if hasattr(s, "media_type"):
            s.media_type = "VIDEO"                                                 # Blender 5; before that the file format alone was enough
        s.file_format = "FFMPEG"; r.ffmpeg.format = "MPEG4"; r.ffmpeg.codec = "H264"; r.ffmpeg.constant_rate_factor = "HIGH"; r.use_file_extension = False
        for k in dir(r):
            if k.startswith("use_stamp_"):
                setattr(r, k, k in ("use_stamp_note", "use_stamp_frame"))
        r.use_stamp = True; r.stamp_font_size = 14; r.stamp_note_text = f"{level.name}, built {built}"; film = out / "film.mp4"; want.append(film); film.unlink(missing_ok=True); r.filepath = str(film); bpy.ops.render.render(animation=True); print(f"film: {n} frames")
    lost = [str(p) for p in want if not p.is_file() or p.stat().st_size < 500 or p.stat().st_mtime < T0 - 2]
    for d in sorted({p.parent for p in want}):
        (d / "stamp.json").write_text(json.dumps(dict(level_file=str(level), level_built=built, taken=time.strftime("%Y-%m-%d %H:%M:%S"), pictures=sum(p.parent == d for p in want), pictures_missing=sum(Path(p).parent == d for p in lost), errors=errors), indent=1), encoding="utf-8")
    if lost or not want:
        print("FAILED  these files are not where they should be:\n  " + "\n  ".join(lost or ["(nothing was asked for)"])); sys.exit(3)
    print(f"DONE  {len(want)} files counted in {out}, level built {built}, {time.time() - T0:.0f} s")


def example(folder):
    """Two invented levels with the same way: a grey strip on grass, and the same with a darker way, a light border and boards outside of the bend."""
    folder.mkdir(parents=True, exist_ok=True)
    if any(folder.iterdir()):
        stop(f"{folder} is not empty; name a new folder")
    line = [[0, 0], [60, 0], *[[60 + 30 * math.sin(k), 30 - 30 * math.cos(k)] for k in np.linspace(.1, 1.5, 15)], [90, 90]]; q = dict(line=line, width=10); w = Way(q); (folder / "area.json").write_text(json.dumps(dict(way=q), indent=1), encoding="utf-8")
    lin = lambda h: [(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))]
    def paint(name, h):
        m = bpy.data.materials.new(name); b = tree(m).nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*lin(h), 1); b.inputs["Roughness"].default_value = .9; return m
    def solid(name, v, f, m):
        d = bpy.data.meshes.new(name); d.from_pydata([[float(c) for c in p] for p in v], [], f); d.materials.append(m); o = bpy.data.objects.new(name, d); bpy.context.scene.collection.objects.link(o); return o
    def box(name, at, half, m, turn=0.):
        c, s = math.cos(turn), math.sin(turn); v = [(at[0] + c * x * half[0] - s * y * half[1], at[1] + s * x * half[0] + c * y * half[1], at[2] + z * half[2]) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
        return solid(name, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m)
    def strip(name, a, b, z, m):
        S = np.linspace(0, w.length, 200); v = [p for s in S for p in zip(*(np.array([w.at(s, k)[i] for k in (a, b)]) for i in (0, 1)), (z, z))]; return solid(name, v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(S) - 1)], m)
    for name in ("bare", "dressed"):
        bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.view_settings.view_transform = "Standard"; W = bpy.data.worlds.new("world"); sc.world = W; tree(W).nodes["Background"].inputs[0].default_value = (*lin("a9c8e8"), 1)
        sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN")); sun.data.energy = 2.5; sun.rotation_euler = (.7, 0, .6); sc.collection.objects.link(sun); solid("Grass", [(-300, -300, 0), (400, -300, 0), (400, 400, 0), (-300, 400, 0)], [(0, 1, 2, 3)], paint("grass", "5f9a48")); strip("Way", -5, 5, .02, paint("way", "8b8b8b" if name == "bare" else "4c4e55"))
        body = paint("ship", "f2f2f2"); hull = box("Ship", (0, 0, 1.2), (1.1, 2.2, .6), body)
        for x in (-1.6, 1.6):
            box("engine", (x, 1.2, 1.1), (.4, 1.2, .4), paint("engine", "5a49d0")).parent = hull                       # it looks towards -y, as Blender's front view has it
        if name == "dressed":
            light, sign = paint("light", "f6f3ea"), paint("sign", "e0533c")
            for k in (-1, 1):
                strip(f"Border{k}", 5 * k, 5.5 * k, .03, light)
            for s in np.arange(58, 112, 7.):
                (x, y), (u, v) = ([float(k) for k in w.at(*q)[:2]] for q in ((s, -9), (max(0, s - 45),))); box("Board", (x, y, 1.1), (.12, 1.5, 1.1), light if int(s / 7) % 2 else sign, math.atan2(v - y, u - x))          # it faces the place from which one has to read it
        sc.render.engine = "BLENDER_EEVEE"; bpy.ops.wm.save_as_mainfile(filepath=str(folder / f"{name}.blend"))
    print(f"wrote bare.blend, dressed.blend and area.json into {folder}\nnext:  python points.py area.json --every 0.5 --speed 40 --out places.json\n       blender -b dressed.blend -P blender_pictures.py -- places.json --out shots/dressed --figure Ship --way Way --guide \"Board*,Border*\" --chase 9.5,4.6,-9 --fov 52")


main()
