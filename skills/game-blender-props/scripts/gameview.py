"""gameview.py: shows a .glb the way the player will see it: from the real game camera, at the real size in pixels.

    python gameview.py crate.glb --angle 50 --distance 15 --fov 36 --height 1080 --out crate_look.png
    python gameview.py cone.glb --eye 1.5 --distance 5 --fov 60                           a low camera, 1.5 m over the floor
    python gameview.py crate.glb --beside old_crate.glb barrel.glb --copies 7 --figure 1.8
    python gameview.py fence.glb --chain 2 --bend 0,15,15,-20,0 --end post.glb            pieces that meet, straight and in a bend
    python gameview.py sword.glb --turn 0,90,0 --no-floor

The sheet has three rows:
  1  four sides with colour, seen from the angle of the game camera, large: for faults
  2  the same in plain grey: shows shape, bevels, holes and lost parts that the colour hides. A part missing here is missing
  3  GAME SIZE, one pixel of the sheet = one pixel on the player's screen: colour, grey, black outline, beside a grey figure and the
     pieces of --beside, and a row of --copies turned copies, where the eye finds repetition. Judge the piece HERE, look at the
     sheet at 100 %; rows 1 and 2 always make you want more detail than the player can see
A mesh without colours of its own is shown in clay everywhere.
--angle      degrees the camera looks down (0 = level, 90 = straight down)     --distance  metres to the piece
--eye        height of the camera over the floor in metres, instead of --angle: right for a low camera, which sees a crate from above
             and a tall sign from below
--copies     free-standing things: a row of them, each turned by about 90 degrees. --chain STEP: fences, barriers, rails: every piece begins
             STEP metres along the x axis of the last one and is turned there by the next number of --bend (degrees, plus = to the left).
             --end: the piece that closes the row. Look at the joints, for gaps and for things that stab into the neighbour
--fov        vertical field of view in degrees                                --height    pixels of the game picture
--sun        direction the light comes from, degrees round the piece and above the floor: 215,45 = front left
--turn       degrees round x, y, z before anything else, for things that are held at a slant

What it cannot show: your engine's light, tone mapping, fog and motion. Needs Pillow, numpy and Blender (Cycles on the processor, so it
also works without a screen)."""
import argparse, json, os, sys, tempfile
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import blend

BIG = 440  # pixels of one picture in rows 1 and 2


def options():
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument("model")
    q.add_argument("--beside", nargs="*", default=[])
    q.add_argument("--out")
    q.add_argument("--copies", type=int, default=5)
    q.add_argument("--chain", type=float, help="metres from one piece to the next")
    q.add_argument("--bend", default="0,0,15,15,-15", help="degrees at every joint, one number per piece")
    q.add_argument("--end", help=".glb that closes the chain")
    q.add_argument("--eye", type=float)
    q.add_argument("--figure", type=float, default=1.8, help="height of the grey figure, 0 = none")
    q.add_argument("--sun", default="215,45")
    q.add_argument("--turn", default="0,0,0")
    q.add_argument("--no-floor", action="store_true")
    q.add_argument("--floor", default=".20,.19,.18", help="linear colour of the floor")
    q.add_argument("--samples", type=int, default=48)
    q.add_argument("--blender")
    for k, v in (("angle", 50.), ("distance", 15.), ("fov", 36.), ("height", 1080.)):
        q.add_argument(f"--{k}", type=float, default=v)
    return q


def chain(step, bends):
    """[(x, y, heading in degrees)] of pieces that stand end to end; the last entry is the free end. Laid out so that the row lies across the picture"""
    h = -sum(bends) / 2
    x = y = 0.
    out = []
    for b in bends:
        h += b
        out.append((x, y, h))
        x += step * np.cos(np.radians(h))
        y += step * np.sin(np.radians(h))
    return out + [(x, y, h)]


def render(job):
    """inside Blender"""
    import bpy
    from mathutils import Euler, Matrix, Vector
    a = json.load(open(job, encoding="utf-8"))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try: bpy.ops.preferences.addon_enable(module="io_scene_gltf2")
    except Exception: pass
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples = a["samples"]
    s.cycles.use_denoising = True
    s.view_settings.view_transform = "Standard"
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGBA"

    def load(path):
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=path)
        new = [o for o in bpy.data.objects if o not in before]
        root = bpy.data.objects.new("root", None)
        s.collection.objects.link(root)
        for o in new:
            if o.parent is None: o.parent = root
        bpy.context.view_layer.update()
        P = [o.matrix_world @ Vector(c) for o in new if o.type == "MESH" for c in o.bound_box]
        return root, [o for o in new if o.type == "MESH"], [min(p[i] for p in P) for i in range(3)], [max(p[i] for p in P) for i in range(3)]

    def copy(meshes, M):
        for o in meshes:
            c = o.copy()
            c.parent = None
            c.matrix_world = M @ o.matrix_world
            s.collection.objects.link(c)
            extra.append(c)
    extra = []
    turn = Euler([np.radians(x) for x in a["turn"]]).to_matrix().to_4x4()
    models = []
    for p in [a["model"], *a["beside"]]:
        r, ms, lo, hi = load(p)
        models.append([r, ms, lo, hi])
    r, ms, lo, hi = models[0]
    r.matrix_world = turn
    bpy.context.view_layer.update()
    P = [o.matrix_world @ Vector(c) for o in ms for c in o.bound_box]
    lo, hi = [min(p[i] for p in P) for i in range(3)], [max(p[i] for p in P) for i in range(3)]
    mid = (Vector(lo) + Vector(hi)) / 2
    rad = (Vector(hi) - Vector(lo)).length / 2
    print(f":{sum(len(o.data.polygons) for o in ms)} faces in {len(ms)} meshes")
    grey = bpy.data.materials.new("clay")
    grey.use_nodes = True
    b = next(n for n in grey.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (.27, .27, .27, 1)
    b.inputs["Roughness"].default_value = .65

    def bare(o):
        """no material, or one without pictures and without a colour of its own (plain white)"""
        m = [q.material for q in o.material_slots if q.material]
        if not m: return True
        n = [x for q in m if q.node_tree for x in q.node_tree.nodes]
        return not any(x.type == "TEX_IMAGE" for x in n) and all(min(x.inputs["Base Color"].default_value[:3]) > .79 for x in n if x.type == "BSDF_PRINCIPLED")
    for o in [o for m in models for o in m[1] if bare(o)]:
        o.data.materials.clear()
        o.data.materials.append(grey)
    black = bpy.data.materials.new("black")
    black.use_nodes = True
    nt = black.node_tree
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = (0, 0, 0, 1)
    nt.links.new(em.outputs[0], next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL").inputs[0])
    bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, min(lo[2], 0) if a["floor"] else -500))
    ground = bpy.context.object
    fm = bpy.data.materials.new("floor")
    fm.use_nodes = True
    fb = next(n for n in fm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    fb.inputs["Base Color"].default_value = (*(a["floor"] or (0, 0, 0)), 1)
    fb.inputs["Roughness"].default_value = .95
    ground.data.materials.append(fm)
    ground.hide_render = not a["floor"]
    az, el = (np.radians(x) for x in a["sun"])
    d = Vector((np.sin(az) * np.cos(el), np.cos(az) * np.cos(el), np.sin(el)))
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = 3.4
    sun.angle = .05
    sun.color = (1, .95, .88)
    so = bpy.data.objects.new("sun", sun)
    so.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    s.collection.objects.link(so)
    w = bpy.data.worlds.new("w")
    s.world = w
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (.55, .65, .80, 1)
    bg.inputs[1].default_value = .55
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    s.collection.objects.link(co)
    s.camera = co
    cam.sensor_fit = "VERTICAL"
    layer = bpy.context.view_layer
    # a low camera sees low things from above and high things from below: the angle belongs to the piece, not to the camera
    down = lambda z: np.radians(a["angle"]) if a["eye"] is None else np.arcsin(np.clip((a["eye"] - z) / a["distance"], -.99, .99))

    def shoot(name, target, dist, fov, turn_, size, mat=None, plain=False, window=None):
        """window = the part of the full picture that is wanted: (width, height) in pixels round its middle"""
        q = np.radians(turn_)
        ang = down(target[2])
        v = Vector((np.sin(q) * np.cos(ang), -np.cos(q) * np.cos(ang), np.sin(ang)))
        co.location = Vector(target) + v * dist
        co.rotation_euler = v.to_track_quat("Z", "Y").to_euler()
        cam.clip_end = 1000
        cam.clip_start = min(.05, dist / 50)
        W, H = size
        k = 1.
        if window:
            k = window[1] / H
            W, H = window
        cam.angle_y = 2 * np.arctan(np.tan(np.radians(fov) / 2) * k)
        s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = int(W), int(H), 100
        layer.material_override = mat
        plain = plain or co.location.z < ground.location.z + .02  # from below, the floor would hide everything
        s.render.film_transparent = plain or not a["floor"]
        hide = ground.hide_render
        ground.hide_render = plain or hide
        s.render.filepath = f"{a['dir']}/{name}.png"
        bpy.ops.render.render(write_still=True)
        ground.hide_render = hide
        layer.material_override = None
    for m in models[1:]:
        m[0].hide_render = True
        [setattr(o, "hide_render", True) for o in m[1]]
    far = rad / np.sin(np.radians(15)) * 1.02
    for i, t in enumerate((-30, 60, 150, 240)):
        shoot(f"a{i}", mid, far, 30, t, (BIG, BIG))
        shoot(f"b{i}", mid, far, 30, t, (BIG, BIG), grey)
    # row 3: everything stands beside each other on one line across the picture
    x = hi[0]
    gap = max(.35, rad * .25)
    row = [(lo[0], hi[0])]
    for r, ms2, l, h in models[1:]:
        r.location.x = x + gap - l[0]
        x += gap + h[0] - l[0]
        [setattr(o, "hide_render", False) for o in ms2]
    if a["figure"]:
        f = a["figure"]
        x += gap + f * .16
        parts = [((0, 0, f * .93), (f * .065, f * .07, f * .075)), ((0, 0, f * .66), (f * .135, f * .085, f * .20)), ((-f * .06, 0, f * .24),
                (f * .055, f * .06, f * .26)), ((f * .06, 0, f * .24), (f * .055, f * .06, f * .26)), ((-f * .145, 0, f * .62),
                (f * .036, f * .04, f * .20)), ((f * .145, 0, f * .62), (f * .036, f * .04, f * .20))]
        for c, r_ in parts:
            bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, location=(x + c[0], c[1], c[2]))
            o = bpy.context.object
            o.scale = r_
            o.data.materials.append(grey)
            [setattr(p, "use_smooth", True) for p in o.data.polygons]
        x += f * .16
    ppm = a["height"] / (2 * a["distance"] * np.tan(np.radians(a["fov"] / 2)))
    m3 = ((lo[0] + x) / 2, mid.y, mid.z)
    wide = int((x - lo[0] + 1.) * ppm)
    top = max([hi[2], a["figure"]] + [m[3][2] for m in models[1:]])
    bottom = min([lo[2]] + [m[2][2] for m in models[1:]])
    deep = max([hi[1] - lo[1]] + [m[3][1] - m[2][1] for m in models[1:]])
    m3 = (m3[0], m3[1], (top + bottom) / 2)
    ang = abs(down(m3[2]))
    tall = int(((top - bottom) * np.cos(ang) + deep * np.sin(ang) + 1.2) * ppm * 1.1)
    screen = int(a["height"] * 16 / 9)  # the game's own picture is no larger than this
    if wide > screen: print(":note: the pieces do not fit beside each other into one picture of the game, the ends are cut off")
    window = (min(max(wide, 120), screen), min(max(tall, 120), int(a["height"])))
    full = (0, a["height"])
    shoot("c0", m3, a["distance"], a["fov"], 0, full, window=window)
    shoot("c1", m3, a["distance"], a["fov"], 0, full, grey, window=window)
    shoot("c2", m3, a["distance"], a["fov"], 0, full, black, True, window=window)
    alone = [o for o in s.objects if o.type == "MESH" and o is not ground and o not in models[0][1]]
    label = ""
    if a["chain"]:
        for o in alone: o.hide_render = True
        row = chain(a["chain"], a["bend"])
        end = load(a["end"])[1] if a["end"] else []
        stand = lambda x, y, h: Matrix.Translation((x, y, 0)) @ Matrix.Rotation(np.radians(h), 4, "Z")
        for q in row[:-1]: copy(models[0][1], stand(*q))
        copy(end, stand(*row[-1]))
        for o in [*models[0][1], *end]: o.hide_render = True
        c = np.array(row)[:, :2]
        c = (c.min(0) + c.max(0)) / 2
        shoot("d0", (c[0], c[1], mid.z), a["distance"], a["fov"], 0, full, window=(screen, int(a["height"])))
        label = f"{len(row) - 1} pieces end to end, turned at the joints by {', '.join(f'{b:g}' for b in a['bend'])}"
    else:
        step = max(hi[0] - lo[0], hi[1] - lo[1]) * 1.25 + .1
        n = min(a["copies"], int(screen / (step * ppm) - .3))  # as many as one picture of the game can hold
        if n < a["copies"]: print(f":note: one picture of the game holds {max(n, 1)} of the {a['copies']} copies asked for")
        if n > 1:
            for o in alone: o.hide_render = True
            g = np.random.default_rng(3)
            for i in range(1, n):
                copy(models[0][1], Matrix.Translation((step * i, g.uniform(-.1, .1), 0)) @ Matrix.Rotation(np.radians((90 * i) % 360 + g.uniform(-9, 9)),
                        4, "Z"))
            shoot("d0", (mid.x + step * (n - 1) / 2, mid.y, mid.z), a["distance"], a["fov"], 0, full, window=(int(step * (n + .3) * ppm), window[1]))
            label = f"{n} copies, turned"
    json.dump(dict(ppm=ppm, label=label), open(f"{a['dir']}/done.json", "w"))
    print(f":game size: {ppm:.0f} px per metre")


def sheet(folder, a, ppm, label):
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.load_default(15)
    back = (58, 60, 64)
    get = lambda n: Image.open(f"{folder}/{n}.png").convert("RGBA")

    def flat(im, c=back):
        b = Image.new("RGBA", im.size, (*c, 255))
        return Image.alpha_composite(b, im).convert("RGB")
    row3 = [("colour", flat(get("c0"))), ("grey", flat(get("c1"))), ("outline", flat(get("c2"), (190, 190, 190)))] + ([(label, flat(get("d0")))] if os.path.exists(f"{folder}/d0.png") else [])
    lines, x, line = [], 0, []
    for q in row3:
        if line and x + q[1].width + 8 > 4 * (BIG + 8):
            lines.append(line)
            line, x = [], 0
        line.append(q)
        x += q[1].width + 8
    lines.append(line)
    W = max(4 * (BIG + 8), max(sum(q[1].width + 8 for q in l) for l in lines))
    H = 2 * (BIG + 8) + 34 + sum(max(q[1].height for q in l) + 26 for l in lines) + 8
    im = Image.new("RGB", (W, H), (32, 33, 36))
    dr = ImageDraw.Draw(im)
    for r, k in enumerate("ab"):
        for i in range(4): im.paste(flat(get(f"{k}{i}")), (i * (BIG + 8), r * (BIG + 8)))
    y = 2 * (BIG + 8)
    dr.text((6, y + 8), f"GAME SIZE, look at 100 %: camera {f'{a.angle:g} degrees down' if a.eye is None else f'{a.eye:g} m over the floor'}, {a.distance:g} m, field of view {a.fov:g}, {a.height:g} lines = {ppm:.0f} px per metre", font=font, fill=(255, 214, 120))
    y += 34
    for l in lines:
        x = 0
        for t, q in l:
            im.paste(q, (x, y + 20))
            dr.text((x + 6, y), t, font=font, fill=(200, 200, 200))
            x += q.width + 8
        y += max(q[1].height for q in l) + 26
    im.save(a.out)
    print(f"look at {a.out}")


def main(argv=None):
    argv = blend.signed(argv)
    a = options().parse_args(argv)
    if not any(x.startswith(("--angle", "--eye", "--distance", "--fov")) for x in argv):
        print("note: no camera given, so this is one that looks 50 degrees down from 15 m. Pass --angle or --eye, --distance, --fov, --height of your game")
    a.out = a.out or os.path.splitext(os.path.basename(a.model))[0] + "_look.png"
    for f in [a.model, *a.beside, *([a.end] if a.end else [])]:
        if not os.path.isfile(f): raise SystemExit(f"no file {f}")
    with tempfile.TemporaryDirectory(prefix="gameview_") as d:
        d = d.replace("\\", "/")
        nums = lambda t: [float(x) for x in t.split(",")]
        json.dump(dict(model=os.path.abspath(a.model), beside=[os.path.abspath(f) for f in a.beside], dir=d, turn=nums(a.turn), sun=nums(a.sun),
                bend=nums(a.bend), end=os.path.abspath(a.end) if a.end else None,
                floor=None if a.no_floor else nums(a.floor), **{k: getattr(a, k) for k in ("angle", "eye", "distance", "fov", "height", "copies", "chain", "figure",
                "samples")}), open(f"{d}/job.json", "w", encoding="utf-8"))
        blend.run(__file__, [f"{d}/job.json"], a.blender)
        if not os.path.exists(f"{d}/done.json"):
            raise SystemExit("Blender ended without finishing the pictures")
        with open(f"{d}/done.json", encoding="utf-8") as f: done = json.load(f)
        sheet(d, a, done["ppm"], done["label"])


if __name__ == "__main__": render(blend.arguments()[0]) if blend.inside() else main()
