"""propkit.py: from a short description file to a finished prop: game mesh, textures, .glb, checks and a picture from the game camera.

    python propkit.py my_prop.py                             # everything, result in ./my_prop/
    python propkit.py my_prop.py build look --out work/      # single steps: build ao paint export check look
    python propkit.py my_prop.py --size 1024 --angle 50 --distance 15 --fov 36       # a camera that looks down
    python propkit.py my_prop.py --eye 1.5 --distance 5 --fov 60                     # a low one: its height over the floor

The description is plain Python (see examples/vending_machine.py):

    from solids import *
    NAME = "bench"; SIZE = 1024; BELOW = .002                 # BELOW: faces wholly under this height are dropped
    RECIPES = dict(oak=dict(colour="#8a6a48", ...))           # added to those in recipes.py
    def build(p): p.add(box((1.6, .3, .05), .006, wobble=1.5).at((0, 0, .45)), "oak", name="seat")
    FOOTPRINT = (1.7, .5)                                     # optional, checked at the end
    CAMERA = dict(eye=1.5, distance=5, fov=60, height=1080)   # optional: the game camera, angle= instead of eye= if it looks down

A file beside the description can be imported from it: that is the place for the recipes, the camera and the shapes of a whole set
(examples/toy_family.py). All keys: scripts/README.md.

Steps and what they leave behind. OUT is the folder of the piece, ready to be handed over; everything else lies beside it:
    build   _work/NAME/low.glb (no textures yet; grey picture: `look` right after it)
    ao      _work/NAME/ao.png, occlusion from Blender. Without Blender: --flat-ao, good enough for a first look only
    paint   OUT/NAME_BC.png, NAME_N.png (green points up, OpenGL), NAME_ORM.png (occlusion, roughness, metal), NAME_E.png if something glows
    export  OUT/NAME.glb and, last of all, OUT/NAME.json: an importer that waits for the .json never meets a half-written prop
    check   check_glb.py on the result
    look    gameview.py -> NAME_look.png beside OUT

Needs Python 3.10+, numpy, scipy, Pillow; Blender for ao and look."""
import argparse, json, os, runpy, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import atlas, blend, glbio, recipes, solids

STEPS = ("build", "ao", "paint", "export", "check", "look")
CAMERA = dict(angle=50., distance=15., fov=36., height=1080.)


def load(path):
    if not os.path.isfile(path): raise SystemExit(f"no description file {path}")
    # a set shares one file with its recipes: it lies beside the descriptions, behind the kit's own names
    sys.path.insert(1, os.path.dirname(os.path.abspath(path)))
    d = runpy.run_path(path)
    for k in ("NAME", "build"):
        if k not in d: raise SystemExit(f"{path}: {k} is missing (see examples/vending_machine.py)")
    return d


def camera(d, a):
    """the game camera: command line, else CAMERA of the description, else a default that is said aloud. All proportions are judged with it"""
    own = d.get("CAMERA", {})
    odd = set(own) - {*CAMERA, "eye"}
    if odd: raise SystemExit(f"CAMERA knows {', '.join(CAMERA)} and eye, not {', '.join(sorted(odd))}")
    given = {k for k in (*CAMERA, "eye") if getattr(a, k) is not None}
    if "angle" not in given and a.eye is None: a.eye = own.get("eye")
    for k, v in CAMERA.items():
        if getattr(a, k) is None: setattr(a, k, float(own.get(k, v)))
    where = f"{a.eye:g} m over the floor" if a.eye is not None else f"{a.angle:g} degrees down"
    print(f"camera: {where}, {a.distance:g} m away, field of view {a.fov:g}, {a.height:g} lines = {a.height / (2 * a.distance * np.tan(np.radians(a.fov / 2))):.0f} px per metre"
          + ("" if given or own else "\n        THIS IS THE DEFAULT AND NOT YOUR GAME: pass --angle or --eye, --distance, --fov, --height, or write CAMERA into the description"))


def build(d, a):
    """parts -> packed texture coordinates -> game mesh"""
    p = solids.Prop(d["NAME"])
    d["build"](p)
    if not p.parts: raise SystemExit("build(p) has added no parts")
    rims = [q.name for q in p.parts if open_edges(q)]
    before = sum(len(q.tri) for q in p.parts)
    gone = p.cull(below=d.get("BELOW"))
    known = {**recipes.RECIPES, **d.get("RECIPES", {})}
    missing = sorted({q.material for q in p.parts} - set(known))
    if missing: raise SystemExit(f"no recipe for {', '.join(missing)}; there are: {', '.join(sorted(known))}")
    look = {}
    for q in p.parts:
        if q.share is not None and look.setdefault(q.share, q.material) != q.material:
            raise SystemExit(f"'{q.name}' shares its place in the texture ('{q.share}') with a part made of {look[q.share]}, so it would look like that and not like {q.material}: one word per substance")
    uv, density = atlas.pack(p.parts, a.size, a.pad, d.get("DENSITY"))
    used = _raster(p, uv, a.size)[0]
    lo, hi = p.bounds()
    print(f"{p.name}: {len(p.parts)} parts, {before - gone} triangles ({gone} hidden ones dropped), size {np.round(hi - lo, 3).tolist()} m, lowest point {lo[2]:.3f}\ntexture {a.size}: {density:.0f} px per metre, {100 * (used >= 0).mean():.0f} % filled, {max(int(q.chart.max()) for q in p.parts) + 1} charts in the largest part")
    if rims:
        print(f"parts with an open rim: {', '.join(rims[:8])}{' ...' if len(rims) > 8 else ''} (fine where they sit on something)")
    glbio.write(f"{a.work}/low.glb", meshes(p, uv, shift=True))
    return p, uv, density


def open_edges(q):
    key = np.unique(np.round(q.pos, 6), axis=0, return_inverse=True)[1].reshape(-1)
    T = key[q.tri]
    e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])
    n = key.max() + 1
    return int((~np.isin(e[:, 0] * n + e[:, 1], e[:, 1] * n + e[:, 0])).sum())


def first(p):
    """parts that own a place in the texture: of shared copies only the first one"""
    seen = set()
    return [q.share is None or not (q.share in seen or seen.add(q.share)) for q in p.parts]


def meshes(p, uv, shift=False):
    """one mesh per part, corners welded where nothing splits them. shift: copies move one tile aside, so that they cast occlusion but are not baked twice"""
    out = []
    for q, u, own in zip(p.parts, uv, first(p)):
        v = np.c_[q.pos[q.tri].reshape(-1, 3), q.nrm.reshape(-1, 3), u.reshape(-1, 2) + ((1, 0) if shift and not own else (0, 0))]
        _, i, k = np.unique(np.round(v, 5), axis=0, return_index=True, return_inverse=True)
        v = v[i]
        out.append(glbio.Mesh(q.name, v[:, :3], k.reshape(-1, 3), v[:, 3:6], v[:, 6:], None, q.material))
    return out


def _raster(p, uv, size):
    own = first(p)
    px = np.concatenate([u * size if o else np.zeros_like(u) for u, o in zip(uv, own)])
    return atlas.raster(px, size)


def texels(p, uv, density, size):
    """everything the painter wants to know about each used texel"""
    idx, bar, count = _raster(p, uv, size)
    m = idx >= 0
    t = idx[m]
    b = np.c_[bar[m], 1 - bar[m].sum(1)].astype(np.float32)
    part = np.concatenate([np.full(len(q.tri), i) for i, q in enumerate(p.parts)])
    weight = np.array([q.weight for q in p.parts])[part]
    # metres in the texture, v up
    mix = lambda per_corner: np.einsum("nk,nkc->nc", b, per_corner[t].astype(np.float32))
    pos = np.concatenate([q.pos[q.tri] for q in p.parts])
    rest = np.concatenate([q.rest[q.tri] for q in p.parts])
    nrm = np.concatenate([q.nrm for q in p.parts])
    flat = np.concatenate(uv) * (1, -1) * size / (density * weight)[:, None, None]
    e1, e2, r1, r2 = flat[:, 1] - flat[:, 0], flat[:, 2] - flat[:, 0], rest[:, 1] - rest[:, 0], rest[:, 2] - rest[:, 0]
    det = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]
    det = np.where(np.abs(det) < 1e-14, np.inf, det)[:, None]
    ju = (r1 * e2[:, 1:] - r2 * e1[:, 1:]) / det
    jv = (r2 * e1[:, :1] - r1 * e2[:, :1]) / det
    base = dict(pos=mix(pos), rest=mix(rest), nrm=solids.unit(mix(nrm)), edge=edges(p, part[t], mix(pos)))
    return m, count, part[t], base, ju[t].astype(np.float32), jv[t].astype(np.float32), 1 / density


def edges(p, part, pos, reach=.04, step=.0015):
    """distance of every texel to the nearest outer edge of its own part: that is where things wear"""
    from scipy.spatial import cKDTree
    out = np.full(len(part), reach, np.float32)
    order = np.argsort(part, kind="stable")
    cut = np.searchsorted(part[order], np.arange(len(p.parts) + 1))
    for i, q in enumerate(p.parts):
        k = order[cut[i]:cut[i + 1]]
        if not len(k): continue
        P, T = q.solid
        key = np.unique(np.round(P, 6), axis=0, return_inverse=True)[1].reshape(-1)
        n = solids.unit(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]))
        mid = P[T].mean(1)
        side = {}
        seg = []
        for f, t in enumerate(T):
            for a in range(3): side[int(key[t[a]]), int(key[t[(a + 1) % 3]])] = f, t[a], t[(a + 1) % 3]
        for (a, b), (f, x, y) in side.items():
            o = side.get((b, a))
            if o and a < b and n[f] @ n[o[0]] < np.cos(np.radians(min(q.crease, 40)
                    if q.bevel.any() else q.crease)) and (mid[o[0]] - P[x]) @ n[f] < 0:
                seg.append((P[x], P[y]))
        if not seg: continue
        S = np.concatenate([A + (B - A) * np.linspace(0, 1, max(2, int(np.linalg.norm(B - A) / step) + 1))[:, None] for A, B in seg])
        out[k] = cKDTree(S).query(pos[k], distance_upper_bound=reach)[0].clip(0, reach)
    return out


def paint(d, a, p, uv, density):
    from PIL import Image
    m, count, part, base, ju, jv, texel = texels(p, uv, density, a.size)
    twice = int((count > 1).sum())
    if twice > 20: print(f"note: {twice} texels are claimed by more than one triangle")
    f = f"{a.work}/ao.png"
    ao = np.ones(len(part), np.float32)
    if os.path.exists(f) and not a.flat_ao:
        A = np.asarray(Image.open(f).convert("L"), np.float32) / 255
        if A.shape != m.shape:
            raise SystemExit(f"{f} has another size than --size {a.size}: run the step ao again")
        ao = A[m]
    elif not a.flat_ao:
        raise SystemExit("no occlusion yet: run the step ao first, or pass --flat-ao for a rough look")
    C, O, N, E = recipes.paint(p.parts, part, base, ju, jv, texel, ao, {**recipes.RECIPES, **d.get("RECIPES", {})}, d.get("REFLECTION", 0.))
    r, c = atlas.nearest(m)
    files = {}

    def save(key, v):
        im = np.zeros((*m.shape, 3), np.float32)
        im[m] = v
        files[key] = f"{a.out}/{p.name}_{key}.png"
        blend.write_png(files[key], np.round(np.clip(im[r, c], 0, 1) * 255).astype(np.uint8))
    save("BC", recipes.srgb(C))
    save("N", N * .5 + .5)
    save("ORM", O)
    glow = f"{a.out}/{p.name}_E.png"
    if E.max() > .001: save("E", recipes.srgb(E))
    elif os.path.exists(glow): os.remove(glow)
    metal = O[:, 2] > .5
    grey = recipes.srgb(C) @ (.2126, .7152, .0722)
    show = lambda q: f"{100 * np.median(grey[q]):.0f} % (5..95: {100 * np.percentile(grey[q], 5):.0f}..{100 * np.percentile(grey[q], 95):.0f})" if q.any() else "-"
    print(f"painted: {', '.join(files)}; lightness non-metal {show(~metal)}, metal {show(metal)}")
    return files


def export(d, a, p, uv, density):
    files = {k: f"{a.out}/{p.name}_{k}.png" for k in ("BC", "N", "ORM", "E") if os.path.exists(f"{a.out}/{p.name}_{k}.png")}
    ms = meshes(p, uv)
    o = np.cumsum([0] + [len(m.pos) for m in ms])
    whole = glbio.Mesh(p.name, *(np.concatenate(q) for q in ([m.pos for m in ms], [m.tri + k for m, k in zip(ms, o)], [m.nrm for m in ms],
            [m.uv for m in ms])))
    glb = f"{a.out}/{p.name}.glb"
    meta = f"{a.out}/{p.name}.json"
    if os.path.exists(meta): os.remove(meta)
    # read back what really lies on the disk
    glbio.write(glb, [whole], files, p.name)
    back = glbio.read(glb).meshes[0]
    lo, hi = p.bounds()
    if not (np.allclose(back.pos, whole.pos, atol=1e-5) and (back.tri == whole.tri).all() and all(blend.png_ok(open(f, "rb").read())
            for f in files.values())):
        raise SystemExit(f"{glb} does not read back as it was written")
    info = dict(name=p.name, triangles=len(whole.tri), size=[round(float(x), 4) for x in hi - lo], low=[round(float(x), 4) for x in lo],
            high=[round(float(x), 4) for x in hi], axes="metres, z up, front to -y", sockets=p.sockets, texture=a.size,
            pixels_per_metre=round(density), normal_green="up", pictures={k: os.path.basename(f) for k, f in files.items()})
    open(meta, "w", encoding="utf-8").write(json.dumps(info, indent=1))
    print(f"written: {glb} ({os.path.getsize(glb) // 1024} KB) and {os.path.basename(meta)}")


def main():
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument("description")
    q.add_argument("steps", nargs="*", help=" ".join(STEPS))
    q.add_argument("--out")
    q.add_argument("--size", type=int)
    q.add_argument("--pad", type=int, default=8, help="texels between charts")
    q.add_argument("--blender")
    q.add_argument("--flat-ao", action="store_true")
    q.add_argument("--ao-distance", type=float, default=.6)
    for k, v in CAMERA.items(): q.add_argument(f"--{k}", type=float, help=f"of the game camera, {v:g} if nobody says anything")
    q.add_argument("--eye", type=float, help="height of a low camera over the floor in metres, instead of --angle")
    a = q.parse_args(blend.signed())
    steps = a.steps or STEPS
    bad = [s for s in steps if s not in STEPS]
    if bad: q.error(f"unknown step {bad[0]}, there are {' '.join(STEPS)}")
    # building takes a second or two, so it always runs: no step can work on an old mesh
    d = load(a.description)
    a.size = a.size or d.get("SIZE", 2048)
    a.out = (a.out or d["NAME"]).replace("\\", "/").rstrip("/")
    beside = os.path.dirname(a.out) or "."
    a.work = f"{beside}/_work/{os.path.basename(a.out)}"
    os.makedirs(a.work, exist_ok=True)
    os.makedirs(a.out, exist_ok=True)
    camera(d, a)
    t = time.time()
    p, uv, density = build(d, a)
    glb = f"{a.out}/{d['NAME']}.glb"
    if "ao" in steps and not a.flat_ao:
        blend.run(f"{HERE}/bake.py", ["occlusion", "--low", f"{a.work}/low.glb", "--out", f"{a.work}/ao.png", "--size", a.size, "--distance",
                a.ao_distance, "--ground", d.get("GROUND", 0.) if d.get("GROUND", 0.) is not None else "none"], a.blender)
    if "paint" in steps: paint(d, a, p, uv, density)
    if "export" in steps: export(d, a, p, uv, density)
    if "check" in steps:
        import check_glb
        q = [glb, "--open", "all", "--names", f"{a.work}/low.glb", f"--camera={a.angle},{a.distance},{a.fov},{a.height}"]
        if d.get("FOOTPRINT"): q += ["--footprint", "x".join(map(str, d["FOOTPRINT"]))]
        if d.get("GROUND", 0.) is None: q += ["--no-ground"]
        if d.get("PIVOT"): q += ["--pivot", d["PIVOT"]]
        if d.get("CLEAN"): q += ["--clean"]
        check_glb.main(q, stop=False)
    if "look" in steps:
        import gameview
        q = [glb if "export" in steps or (os.path.exists(glb) and "build" not in steps) else f"{a.work}/low.glb", "--out", f"{beside}/{d['NAME']}_look.png"]
        for k in (*CAMERA, "eye"):
            if getattr(a, k) is not None and (k != "angle" or a.eye is None): q.append(f"--{k}={getattr(a, k)}")
        c = d.get("CHAIN")
        if c:  # pieces that stand in a row: dict(step=metres, bend=(degrees at each joint, ...), end="name of the piece that closes the row")
            q += [f"--chain={c['step']}", f"--bend={','.join(map(str, c.get('bend', (0,) * 5)))}"]
            end = f"{beside}/{c.get('end')}/{c.get('end')}.glb"
            if c.get("end") and os.path.exists(end): q += ["--end", end]
            elif c.get("end"): print(f"note: {end} is not there yet, the row ends without it")
        gameview.main(q + (["--blender", a.blender] if a.blender else []))
    print(f"{time.time() - t:.0f} s")


if __name__ == "__main__": main()
