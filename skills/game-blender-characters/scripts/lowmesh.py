"""lowmesh.py (runs inside Blender): dense soft sculpt -> game mesh with one texture sheet.

    blender -b --factory-startup -P lowmesh.py -- sculpt.glb recipe.json low.glb [--given given.glb] [--blend low.blend] [--margin .003]

recipe.json
    {"parts": {"body": {"method": "quads", "faces": 2600, "symmetric": true, "fine": [[x, y, z, radius, 1.7]], "texel": 1.0},
               "cap":  {"method": "triangles", "faces": 1100},
               "cape": {"method": "given"}, "teeth": {"method": "keep"}}}
method   quads      QuadriFlow: rows of quads that follow the forms. For everything that bends at a joint (rows round shoulder, elbow, knee, neck, mouth). faces = quads
         triangles  a softened copy thinned to triangles. For stiff parts and thin torn cloth: keeps points and tears that quads thin out to threads. faces = triangles
         given      the part comes ready with UVs from --given (sheets.py)
         keep       the sculpt itself is coarse enough already
fine     places with smaller faces: hands, eyes, mouth (point, radius in metres, how many times finer)
soften   0..12 (quads 6, triangles 2): how far forms smaller than a face are ironed out before the mesh is laid on. A mesh that follows every groove folds up;
         grooves belong into the normal map
texel    room on the texture sheet against the rest: head 1.5 to 2, undersides and hidden parts .5
Objects named part__detail in the sculpt (head__ear) belong to the part before the two underscores. Without recipe entry a part is thinned to 1500 triangles.

The remesh is not the same every time, even from the same sculpt: look at every new mesh all round, and keep the .glb of a good one (method "given")
instead of making it again. Works with Blender 5.3. Needs common.py and uvfix.py beside it; numpy comes with Blender."""
import json
import os
import sys
import time

sys.dont_write_bytecode = True                                                      # Blender's Python would leave a __pycache__ in this folder
import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import uvfix
from common import Part, inside_out, merge, read_glb, signed_area, stop, upright, weld, write_glb

T0 = time.time()


def say(*a):
    print(f"LOWMESH {time.time() - T0:5.0f}s", *a, flush=True)


def link(o):
    bpy.context.scene.collection.objects.link(o)
    return o


def to_blender(p):
    """Part -> object, points welded"""
    w = weld(p.v)
    first = np.unique(w, return_index=True)[1]
    f = w[p.f]
    ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])
    f, mat, corner = f[ok].astype(np.int32), p.mat[ok], p.f[ok]
    me = bpy.data.meshes.new(p.name)
    me.vertices.add(len(first))
    me.vertices.foreach_set("co", p.v[first].ravel())
    me.loops.add(f.size)
    me.loops.foreach_set("vertex_index", f.ravel())
    me.polygons.add(len(f))
    me.polygons.foreach_set("loop_start", np.arange(0, f.size, 3, dtype=np.int32))
    for name, rgb in p.mats:
        m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
        m.diffuse_color = (*rgb, 1)
        me.materials.append(m)
    me.polygons.foreach_set("material_index", mat.astype(np.int32))
    if p.uv is not None:
        me.uv_layers.new(name="UVMap").data.foreach_set("uv", p.uv[corner.ravel()].astype(np.float32).ravel())
    me.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    me.update(calc_edges=True)
    if me.validate():
        say(f"{p.name}: some faces were there twice or empty and are gone")
    return link(bpy.data.objects.new(p.name, me))


def from_blender(o):
    """object with UVs -> Part, points split where the texture is cut"""
    me = o.data
    me.calc_loop_triangles()
    n = len(me.loop_triangles)
    loops, face = np.empty(n * 3, np.int32), np.empty(n, np.int32)
    me.loop_triangles.foreach_get("loops", loops)
    me.loop_triangles.foreach_get("polygon_index", face)
    vert, mat = np.empty(len(me.loops), np.int32), np.empty(len(me.polygons), np.int32)
    me.loops.foreach_get("vertex_index", vert)
    me.polygons.foreach_get("material_index", mat)
    uv = uvfix.get_uv(o).reshape(-1, 2)
    key = np.c_[vert, np.round(uv * 1e6)].astype(np.int64)
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    mats = [(m.name, tuple(m.diffuse_color[:3])) for m in me.materials] or [("default", (.6, .6, .6))]
    return Part(o.name, points(o)[vert[first]], inv.ravel()[loops].reshape(-1, 3), uv[first], mat[face], mats)


def points(o):
    v = np.empty(len(o.data.vertices) * 3, np.float32)
    o.data.vertices.foreach_get("co", v)
    return v.reshape(-1, 3)


def put(o, v):
    o.data.vertices.foreach_set("co", np.asarray(v, np.float32).ravel())
    o.data.update()


def edges(o):
    e = np.empty(len(o.data.edges) * 2, np.int32)
    o.data.edges.foreach_get("vertices", e)
    return e.reshape(-1, 2)


def only(*objects):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]


def modify(o, kind, **k):
    m = o.modifiers.new(kind, kind)
    for a, b in k.items():
        setattr(m, a, b)
    only(o)
    bpy.ops.object.modifier_apply(modifier=m.name)


def copy(o, name):
    q = o.copy()
    q.data = o.data.copy()
    q.name = q.data.name = name
    return link(q)


def tree(o):
    return BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get())


# ------------------------------------------------------------------ repairs
def close_rims(o):
    """open rims (sleeve, neckline, cut arm) get a lid: the voxel step turns an open sheet into a double wall, and the game mesh folds up"""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    left, n = {e for e in bm.edges if e.is_boundary}, 0
    while left:
        e = left.pop()
        loop = [e.verts[0], e.verts[1]]
        while loop[-1] is not loop[0]:
            q = next((q for q in loop[-1].link_edges if q in left), None)
            if q is None:
                break
            left.discard(q)
            loop.append(q.other_vert(loop[-1]))
        loop = loop[:-1] if loop[-1] is loop[0] else loop
        if len(loop) < 3:
            continue
        corners = [l.vert for l in e.link_faces[0].loops]
        turn = corners[(corners.index(loop[0]) + 1) % len(corners)] is loop[1]
        c = bm.verts.new(sum((v.co for v in loop), Vector()) / len(loop))
        n += 1
        for a, b in zip(loop, loop[1:] + loop[:1]):
            try:
                bm.faces.new((b, a, c) if turn else (a, b, c))
            except ValueError:                                                      # this face is there already
                pass
    if n:
        bm.to_mesh(o.data)
        o.data.update()
    bm.free()
    return n


def manifold(o, rounds=12):
    """every edge gets exactly two faces: cuts out the few places where the surface touches itself and closes them again"""
    for _ in range(rounds):
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bad = {v for e in bm.edges if len(e.link_faces) != 2 for v in e.verts}
        for v in bm.verts:                                                          # two sheets that touch in one point only
            if v in bad or not v.link_faces:
                continue
            seen = {v.link_faces[0]}
            stack = [v.link_faces[0]]
            while stack:
                for e in stack.pop().edges:
                    if v in e.verts:
                        for g in e.link_faces:
                            if g not in seen:
                                seen.add(g)
                                stack.append(g)
            if len(seen) != len(v.link_faces):
                bad.add(v)
        if not bad:
            bm.free()
            return True
        bmesh.ops.delete(bm, geom=list({f for v in bad for f in v.link_faces}), context="FACES_ONLY")
        bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context="EDGES")
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if len(e.link_faces) == 1], sides=0)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(o.data)
        bm.free()
        o.data.update()
    return False


def symmetric(o):
    """left half and its mirror image, welded into one closed skin without a seam along the middle"""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().x < 0], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    for e in bm.edges:
        if len(e.link_faces) == 1:
            for v in e.verts:
                v.co.x = 0
    flat = [f for f in bm.faces if all(abs(v.co.x) < 1e-7 for v in f.verts)]        # faces in the middle plane would be there twice
    if flat:
        bmesh.ops.delete(bm, geom=flat, context="FACES")
    for v in bm.verts:
        v.co.x = max(v.co.x, 0.) if v.is_boundary else max(v.co.x, 2e-4)
    g = bmesh.ops.duplicate(bm, geom=[*bm.verts, *bm.edges, *bm.faces])["geom"]
    for v in g:
        if isinstance(v, bmesh.types.BMVert):
            v.co.x = -v.co.x
    bmesh.ops.reverse_faces(bm, faces=[f for f in g if isinstance(f, bmesh.types.BMFace)])
    bmesh.ops.remove_doubles(bm, verts=[v for v in bm.verts if v.is_boundary], dist=1e-5)
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()


# ------------------------------------------------------------------ the meshes
def soften(src, voxel, rounds):
    """copy of the sculpt without forms smaller than the faces of the game mesh; there and back, so the grooves go and the volume stays"""
    o = copy(src, "_soft")
    close_rims(o)
    only(o)
    o.data.remesh_voxel_size = voxel
    o.data.remesh_voxel_adaptivity = 0
    bpy.ops.object.voxel_remesh()
    v, e = points(o).astype(float), edges(o)
    deg = np.maximum(np.bincount(e.ravel(), minlength=len(v)), 1)[:, None]
    for i in range(rounds * 2):
        s = np.stack([np.bincount(e[:, 0], v[e[:, 1], k], len(v)) + np.bincount(e[:, 1], v[e[:, 0], k], len(v)) for k in range(3)], 1)
        v = v + (s / deg - v) * .6 * (1 if i % 2 == 0 else -.75)
    put(o, v)
    return o


def spread(v, spots, back=False):
    """blows up the space round some points before the remesh, so these places get smaller faces"""
    for x, y, z, r, s in (spots[::-1] if back else spots):
        d = v - np.array([x, y, z])
        l = np.linalg.norm(d, axis=1)
        if back:
            m = np.where(l < r * s, l / s, l - r * (s - 1))
        else:
            m = np.where(l < r, l * s, l + r * (s - 1))
        v = np.array([x, y, z]) + d * (m / np.maximum(l, 1e-9))[:, None]
    return v


def settle(o, src, rounds=14, reach=.03, sym=False):
    """slides the game mesh over the sculpt: points spread evenly along the surface, then sit on it; folded faces are ironed out and laid down again"""
    t = tree(src)
    n = len(o.data.vertices)
    e = edges(o)
    deg = np.maximum(np.bincount(e.ravel(), minlength=n), 1)[:, None]
    v = points(o).astype(float)
    mid = (np.abs(v[:, 0]) < 1e-6) if sym else np.zeros(n, bool)
    q = np.array([f if len(f) == 4 else f + f[-1:] for f in ([*p.vertices] for p in o.data.polygons if len(p.vertices) < 5)])
    three = q[:, 2] == q[:, 3]

    def normals(v):
        f = np.cross(v[q[:, 2]] - v[q[:, 0]], v[q[:, 3]] - v[q[:, 1]])
        f[three] = np.cross(v[q[:, 1]] - v[q[:, 0]], v[q[:, 2]] - v[q[:, 0]])[three]
        m = np.zeros_like(v)
        for i in range(4):
            np.add.at(m, q[:, i], f)
        return m / np.maximum(np.linalg.norm(m, axis=1), 1e-12)[:, None], f / np.maximum(np.linalg.norm(f, axis=1), 1e-15)[:, None]

    def folded(v, m):
        a = m[q].mean(1)
        a /= np.maximum(np.linalg.norm(a, axis=1), 1e-9)[:, None]
        b = (normals(v)[1] * a).sum(1) < .35
        for i in range(4):
            x, y, z = v[q[:, i - 1]], v[q[:, i]], v[q[:, (i + 1) % 4]]
            c = np.cross(y - x, z - y)
            l = np.linalg.norm(c, axis=1)
            b |= (l > 1e-9) & ((c * a).sum(1) < .05 * l)
        return b

    ground = normals(v)[0]
    for k in range(rounds + 12):
        nn = normals(v)[0]
        s = np.zeros_like(v)
        np.add.at(s, e[:, 0], v[e[:, 1]])
        np.add.at(s, e[:, 1], v[e[:, 0]])
        d = s / deg - v
        up, late = (d * nn).sum(1)[:, None] * nn, k >= rounds
        w, stay = np.full(n, 0. if late else .5), 1. if late else .25 if k < rounds // 2 else 0.
        if late:
            b = folded(v, ground)
            if not b.any():
                break
            w[np.unique(q[b])] = .9
            near = np.zeros(n)
            np.maximum.at(near, e[:, 0], w[e[:, 1]])
            np.maximum.at(near, e[:, 1], w[e[:, 0]])
            w = np.maximum(w, .6 * (near > .8))
        v += (d - up * (1 - stay)) * w[:, None]
        v[mid, 0] = 0
        for i in range(n):
            if late and not w[i]:
                continue
            p, m, _, _ = t.find_nearest(v[i], reach)
            if p is None:
                continue
            if m.dot(Vector(nn[i])) < .1:                                           # the nearest place is the other side of a crease or thin sheet
                h = t.ray_cast(Vector(v[i]) + Vector(nn[i]) * .008, -Vector(nn[i]), .02)
                if h[0] is None or h[1].dot(Vector(nn[i])) <= .1:
                    continue
                p, m = h[0], h[1]
            v[i], ground[i] = p, m
        v[mid, 0] = 0
    b = folded(v, ground)
    put(o, v)
    return int(b.sum()), [np.round(v[q[i]].mean(0), 3).tolist() for i in np.flatnonzero(b)[:4]]


def quads(src, name, r):
    sym, spots = bool(r.get("symmetric")), [tuple(s) for s in r.get("fine", [])]
    size = float(np.ptp(points(src), axis=0).max())
    voxel = float(r.get("voxel", np.clip(size / 260, .0015, .006)))
    o = copy(src, name)
    n = close_rims(o)
    if n:
        say(f"WARNING {name}: the sculpt has {n} open rims, closed here with a lid. Better close them in the sculpt")
    only(o)
    o.data.remesh_voxel_size = voxel
    o.data.remesh_voxel_adaptivity = 0
    bpy.ops.object.voxel_remesh()
    if not manifold(o):
        say(f"WARNING {name}: not a clean closed skin after 12 rounds")
    modify(o, "SMOOTH", factor=.5, iterations=3)
    v = spread(points(o), spots)
    e = edges(o)
    short = np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1).min()
    scale = 10 * float(np.clip(4e-4 / max(short, 1e-9), 1, 200))                    # Blender takes edges under .1 mm for zero and refuses the mesh
    put(o, v * scale)
    o.data.use_mirror_x = sym
    only(o)
    done = bpy.ops.object.quadriflow_remesh(use_mesh_symmetry=sym, use_preserve_sharp=False, use_preserve_boundary=False, smooth_normals=True,
                                            mode="FACES", target_faces=int(r["faces"]))
    if done != {"FINISHED"}:
        stop(f"{name}: QuadriFlow refused the mesh. Thin or touching places? Try another 'voxel' (now {voxel:.4f}), or method 'triangles'")
    put(o, spread(points(o) / scale, spots, True))
    if sym:
        symmetric(o)
    soft = soften(src, min(.0035, voxel), int(r.get("soften", 6)))
    left, where = settle(o, soft, sym=sym)
    bpy.data.objects.remove(soft)
    if sym:
        symmetric(o)
    say(f"{name}: {len(o.data.polygons)} quads" + (f", {left} folded faces left at {where}" if left else ""))
    if left > 40:
        say(f"WARNING {name}: more than 40 folded faces. Usually an open or double-walled sculpt, or grooves finer than the faces")
    return o


def thinned(src, name, r):
    size = float(np.ptp(points(src), axis=0).max())
    o = soften(src, float(r.get("voxel", np.clip(size / 200, .0012, .004))), int(r.get("soften", 2)))
    o.name = o.data.name = name
    manifold(o)
    modify(o, "TRIANGULATE")
    modify(o, "DECIMATE", ratio=min(1., int(r["faces"]) / max(len(o.data.polygons), 1)))
    manifold(o)
    say(f"{name}: {len(o.data.polygons)} triangles")
    return o


def materials(o, src):
    """every face takes the substance of the sculpt next to it"""
    t = tree(src)
    o.data.materials.clear()
    for m in src.data.materials:
        o.data.materials.append(m)
    if len(src.data.materials) > 1:
        for f in o.data.polygons:
            i = t.find_nearest(f.center)[2]
            f.material_index = src.data.polygons[i].material_index if i is not None else 0


# ------------------------------------------------------------------ the sheet
def connected(n, pairs):
    lab = np.arange(n)
    while True:
        m = np.minimum(lab[pairs[:, 0]], lab[pairs[:, 1]])
        q = lab.copy()
        np.minimum.at(q, pairs[:, 0], m)
        np.minimum.at(q, pairs[:, 1], m)
        q = q[q]
        if (q == lab).all():
            return lab
        lab = q


def cut_by_direction(o, small=40, rounds=10):
    """seams between the sides a face looks to (outside, inside of the limbs, front, back, top, bottom); small spots go to their neighbours.
    So face and chest come out whole, and the cuts run where limbs are seen from the side"""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    n = len(bm.faces)
    normal = np.array([f.normal[:] for f in bm.faces])
    c = np.array([f.calc_center_median()[:] for f in bm.faces])
    e = np.array([[q.link_faces[0].index, q.link_faces[1].index] for q in bm.edges if len(q.link_faces) == 2] or np.empty((0, 2)), int).reshape(-1, 2)
    if len(e):
        deg = np.maximum(np.bincount(e.ravel(), minlength=n), 1)[:, None]
        s = normal.copy()
        for _ in range(rounds):
            a = np.zeros_like(s)
            np.add.at(a, e[:, 0], s[e[:, 1]])
            np.add.at(a, e[:, 1], s[e[:, 0]])
            s = s * .5 + a / deg * .5
        s /= np.maximum(np.linalg.norm(s, axis=1), 1e-9)[:, None]
        side = np.where(c[:, 0] >= 0, 1, -1)
        lab = np.stack([s[:, 0] * side, -s[:, 0] * side * .75, -s[:, 1], s[:, 1], s[:, 2] * .8, -s[:, 2] * .8], 1).argmax(1)
        lab = np.where(lab < 2, lab * 2 + (side < 0), lab + 2)
        small = min(small, max(n // 12, 2))
        for _ in range(60):
            piece = connected(n, e[lab[e[:, 0]] == lab[e[:, 1]]])
            count = np.bincount(piece, minlength=n)
            tiny = count[piece] < small
            a, b = np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]]
            k = tiny[a] & (lab[a] != lab[b]) & (count[piece[b]] >= count[piece[a]])
            if not k.any():
                break
            vote = np.zeros((n, 8))
            np.add.at(vote, (piece[a[k]], lab[b[k]]), 1)
            lab = np.where(tiny & (vote.sum(1)[piece] > 0), vote.argmax(1)[piece], lab)
        for q in bm.edges:
            q.seam = len(q.link_faces) != 2 or bool(lab[q.link_faces[0].index] != lab[q.link_faces[1].index])
        bm.to_mesh(o.data)
    bm.free()


def unwrap(o):
    if not o.data.uv_layers:
        o.data.uv_layers.new(name="UVMap")
    only(o)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.unwrap(method="MINIMUM_STRETCH", iterations=40, fill_holes=True, correct_aspect=False, margin=.0)
    bpy.ops.object.mode_set(mode="OBJECT")
    uvfix.fix(o)


def pack(objects, weight, margin):
    """all parts into one square: the same density everywhere, times the weight of the part"""
    for o in objects:                                                               # density measured per island, so ready made UVs are treated like the others
        u, face, real = uvfix.triangles(o)
        lab = uvfix.islands_by_uv(o)
        i = lab[face]
        k = np.sqrt(np.bincount(i, real) / np.maximum(np.bincount(i, np.abs(uvfix.flat_area(u))), 1e-15)) * weight.get(o.name, 1.)
        n = np.empty(len(o.data.polygons), np.int32)
        o.data.polygons.foreach_get("loop_total", n)
        uvfix.set_uv(o, (uvfix.get_uv(o).reshape(-1, 2) * k[np.repeat(lab, n)][:, None]).ravel())
    only(*objects)
    ts = bpy.context.scene.tool_settings
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    ts.use_uv_select_sync = False
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True, rotate_method="ANY", scale=True, margin_method="FRACTION", margin=margin, shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")


def main():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    opt = {}
    for k in ("--given", "--blend", "--margin"):
        if k in a:
            i = a.index(k)
            opt[k] = a[i + 1]
            del a[i:i + 2]
    if len(a) != 3:
        stop("usage: blender -b --factory-startup -P lowmesh.py -- sculpt.glb recipe.json low.glb [--given given.glb] [--blend low.blend] [--margin .003]")
    with open(a[1], encoding="utf8") as h:
        recipe = json.load(h)["parts"]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sculpt, joints, _ = read_glb(a[0])
    given = {p.name: p for p in read_glb(opt["--given"])[0]} if "--given" in opt else {}
    group = {}
    for p in sculpt:
        base = p.name.split("__")[0]
        group.setdefault(base if base in recipe or base != p.name and any(q.name == base for q in sculpt) else p.name, []).append(p)
    low, weight = [], {}
    for name in dict.fromkeys([*group, *recipe]):
        r = {"method": "triangles", "faces": 1500, **recipe.get(name, {})}
        weight[name] = float(r.get("texel", 1.))
        if r["method"] == "given":
            if name not in given or given[name].uv is None:
                stop(f"part '{name}' is to be taken from --given, but is not there or has no UVs")
            low.append(to_blender(given[name]))
            continue
        if name not in group:
            stop(f"part '{name}' of the recipe is not in the sculpt; there are: {', '.join(group)}")
        whole = merge(group[name], name + "_sculpt")
        for vol, at in inside_out(whole):
            say(f"WARNING {name}: a closed piece of {vol * 1e6:.0f} cm3 at {np.round(at, 2).tolist()} is inside out, its faces look inwards")
        for x, y, z, rad, *_ in r.get("fine", []):
            d = np.linalg.norm(whole.v - [x, y, z], axis=1).min()
            if d > rad:
                say(f"WARNING {name}: the fine spot at {x}, {y}, {z} (radius {rad}) hits nothing, the skin is {d * 100:.1f} cm away. Was the part moved after the recipe was written?")
        if r.get("fine") and r["method"] != "quads":
            say(f"note {name}: 'fine' only works with quads, here it does nothing")
        src = to_blender(whole)
        if r["method"] == "keep":
            o = copy(src, name)
        elif r["method"] in ("quads", "triangles"):
            o = (quads if r["method"] == "quads" else thinned)(src, name, r)
        else:
            stop(f"part '{name}': method is quads, triangles, given or keep, not {r['method']}")
        materials(o, src)
        bpy.data.objects.remove(src)
        cut_by_direction(o)
        unwrap(o)
        o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), bool))
        low.append(o)
    pack(low, weight, float(opt.get("--margin", .003)))
    out = [from_blender(o) for o in low]
    for p in out:
        p.uv = np.asarray(upright(p.uv, p.f), np.float32)
    used = sum(float(np.abs(signed_area(p.uv, p.f)).sum()) for p in out)
    write_glb(a[2], out, joints)
    if "--blend" in opt:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(opt["--blend"]))
    say(f"{a[2]}: {sum(len(p.f) for p in out)} triangles in {len(out)} parts, {used * 100:.0f} % of the sheet used: " + ", ".join(f"{p.name} {len(p.f)}" for p in out))


if __name__ == "__main__":
    main()
