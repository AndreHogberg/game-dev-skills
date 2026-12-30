"""bake.py: occlusion for a finished game mesh, or all maps from a dense model onto a game mesh. Starts Blender by itself.

    python bake.py occlusion --low low.glb --out ao.png --size 2048 --distance .6 --ground 0
    python bake.py maps --low low.glb --high high.glb --out bake/robot --size 4096 --distance .02 --distance-of head=.008

occlusion: Cycles, everything in the file occludes everything. Meshes whose UV lie in the tile 1..2 cast occlusion but are not
baked (use it for copies that share a place in the texture). --ground Z puts a floor under the prop, --ground none leaves it out.

maps: every mesh of --low takes only from the meshes of --high that belong to it: the same name, or the name + "__" + anything
(low "head" takes from "head", "head__eye", "head__ear"). So nothing leaks from the arm onto the chest. Written are
    OUT_N.png      tangent normals (MikkTSpace); green points up (OpenGL, Blender, Godot, Unity), --green down for DirectX (Unreal)
    OUT_AO.png     occlusion, reckoned on the dense model with all parts present. --apart arm+hand: these parts neither darken the
                   others nor are darkened by them (repeat for more groups): arms of a T-pose must not shade the chest
    OUT_EDGE.png   128 = flat, brighter = outer edge, darker = groove; for wear and dirt. --edge-size = width in metres
    OUT_ID.png     one flat colour per substance of the dense model: its vertex colour, else the base colour of its material.
                   Taken from the nearest corner and never blended, so the values stay exact
    OUT_bake.json  what was baked, texels without a hit per part, direction of green
--high takes several files, .glb (compressed ones do not work) or .ply; a .ply is one part named after the file.
Rays start --distance outside the low mesh and look inwards; faces that look the other way are passed. A ray that starts inside the
dense part (in the next finger, when the gap is narrower than --distance) counts only if it lands within a quarter of --distance of the
game mesh, otherwise it is no hit: occlusion and edges come from the neighbours, the normal stays flat; the report says how many. --rays smooth (default, no
gaps at hard edges), face (no skew on flat boards), or a direction such as 0,-1,0 for relief that was drawn from the front.
--over 2 takes four rays per texel: use it when fine lines crawl.

Needs Blender (its Python brings numpy). 2.1 million dense triangles onto 1024 took 100 s, most of it occlusion; the rays add about 25 s per million texels."""
import argparse, json, os, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import atlas, blend, glbio


def options():
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument("what", choices=("occlusion", "maps"))
    q.add_argument("--low", required=True)
    q.add_argument("--high", nargs="+")
    q.add_argument("--out", required=True)
    q.add_argument("--size", type=int, default=2048)
    q.add_argument("--distance", type=float, help="occlusion: how far it reaches (.6), maps: how far outside the rays start (.02)")
    q.add_argument("--distance-of", action="append", default=[], metavar="PART=M")
    q.add_argument("--ao-distance", type=float, default=.6)
    q.add_argument("--samples", type=int, default=64)
    q.add_argument("--ground", default="none")
    q.add_argument("--apart", action="append", default=[], metavar="A+B")
    q.add_argument("--edge-size", type=float, default=.01)
    q.add_argument("--rays", default="smooth")
    q.add_argument("--green", choices=("up", "down"), default="up")
    q.add_argument("--over", type=int, default=1)
    q.add_argument("--pad", type=int, default=16)
    q.add_argument("--blender")
    return q


def base(name): return name.split("#")[0]  # glbio writes head#1 for the second material of one mesh


# ---------------------------------------------------------------- everything below runs inside Blender
def scene(samples, distance):
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples = samples
    s.world = bpy.data.worlds.new("w")
    s.world.light_settings.distance = distance
    return s


def mesh(name, pos, tri, nrm=None, uv=None):
    import bpy
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(pos))
    me.vertices.foreach_set("co", np.asarray(pos, np.float32).ravel())
    me.loops.add(len(tri) * 3)
    me.loops.foreach_set("vertex_index", np.asarray(tri, np.int32).ravel())
    me.polygons.add(len(tri))
    me.polygons.foreach_set("loop_start", np.arange(0, len(tri) * 3, 3, dtype=np.int32))
    me.update(calc_edges=True)
    if uv is not None:
        me.uv_layers.new(name="UV").data.foreach_set("uv", np.asarray(uv, np.float32)[tri].reshape(-1))
    me.polygons.foreach_set("use_smooth", np.ones(len(tri), bool))
    if nrm is not None: me.normals_split_custom_set_from_vertices(np.asarray(nrm, np.float32))
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def bake_ao(objects, target):
    import bpy
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects: o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.context.scene.render.bake.target = target
    bpy.ops.object.bake(type="AO", margin=4, use_clear=target == "IMAGE_TEXTURES")


def occlusion(a):
    import bpy
    s = scene(a.samples, a.distance or .6)
    m = glbio.read(a.low)
    pos, tri, nrm, uv, k = m.joined()
    if any(q.uv is None for q in m.meshes): raise SystemExit(f"{a.low}: a mesh has no texture coordinates")
    side = uv[tri][:, :, 0].mean(1) > 1
    o = mesh("low", pos, tri, nrm, np.c_[uv[:, 0], 1 - uv[:, 1]])
    im = bpy.data.images.new("ao", a.size, a.size, float_buffer=True)
    mt = bpy.data.materials.new("m")
    mt.use_nodes = True
    t = mt.node_tree.nodes.new("ShaderNodeTexImage")
    t.image = im
    mt.node_tree.nodes.active = t
    o.data.materials.append(mt)
    if a.ground != "none":
        z = float(a.ground)
        mesh("ground", [(-50, -50, z), (50, -50, z), (50, 50, z), (-50, 50, z)], np.array([(0, 1, 2), (0, 2, 3)]))
        lost = int((pos[:, 2] < z - .001).sum())
    t0 = time.time()
    bake_ao([o], "IMAGE_TEXTURES")
    px = np.empty(a.size * a.size * 4, np.float32)
    im.pixels.foreach_get(px)
    blend.write_png(a.out, np.round(np.clip(px.reshape(a.size, a.size, 4)[::-1, :, 0], 0, 1) * 255).astype(np.uint8))
    print(f":occlusion: {len(tri)} triangles in {len(m.meshes)} meshes, {int(side.sum())} only cast, {time.time() - t0:.0f} s -> {a.out}")
    if a.ground != "none" and lost: print(f":note: {lost} corners lie under the ground at {z}")


def dense(files):
    """all parts of the dense model -> list of (name, pos, tri, normals per vertex, colour per vertex)"""
    import bpy
    out = []
    for f in files:
        if f.lower().endswith(".ply"):
            bpy.ops.wm.ply_import(filepath=os.path.abspath(f))
            o = bpy.context.object
            me = o.data
            me.calc_loop_triangles()
            n = len(me.vertices)
            p, v = np.empty(n * 3, np.float32), np.empty(n * 3, np.float32)
            me.vertices.foreach_get("co", p)
            me.vertices.foreach_get("normal", v)
            t = np.empty(len(me.loop_triangles) * 3, np.int32)
            me.loop_triangles.foreach_get("vertices", t)
            c = np.ones((n, 3), np.float32) * .5
            if me.color_attributes and me.color_attributes[0].domain == "POINT":
                q = np.empty(n * 4, np.float32)
                me.color_attributes[0].data.foreach_get("color_srgb", q)
                c = q.reshape(-1, 4)[:, :3]
            out.append((os.path.splitext(os.path.basename(f))[0], p.reshape(-1, 3), t.reshape(-1, 3), v.reshape(-1, 3), c))
            bpy.data.objects.remove(o)
        else:
            g = glbio.read(f)
            flat = {x.get("name", ""): srgb(np.array(x.get("pbrMetallicRoughness", {}).get("baseColorFactor", (1, 1, 1, 1))[:3]))
                    for x in g.materials}
            for m in g.meshes:
                if m.nrm is None:
                    raise SystemExit(f"{f}: mesh {m.name} has no normals, export it with normals")
                out.append((base(m.name), m.pos, m.tri, m.nrm, m.col[:, :3] if m.col is not None else np.tile(flat.get(m.material, (.5, .5, .5)),
                        (len(m.pos), 1))))
    return out


def srgb(c): return np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 0, 1) ** (1 / 2.4) - .055)


def curvature(pos, tri, nrm, size):
    """-1 groove .. 1 outer edge, per vertex; measured across the edges of the dense mesh, so a hard edge without a bevel gives nothing"""
    key = np.unique(np.round(pos, 5), axis=0, return_inverse=True)[1].reshape(-1)
    n = key.max() + 1
    N = np.stack([np.bincount(key, nrm[:, i], n) for i in range(3)], 1)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    P = np.zeros((n, 3))
    P[key] = pos
    T = key[tri]
    e = np.unique(np.sort(np.concatenate([T[:, :2], T[:, 1:], T[:, ::2]]), 1), axis=0)
    e = e[e[:, 0] != e[:, 1]]
    d = P[e[:, 1]] - P[e[:, 0]]
    L = np.linalg.norm(d, axis=1)
    k = ((N[e[:, 1]] - N[e[:, 0]]) * d).sum(1) / np.maximum(L ** 2, 1e-12)
    w = L
    s = np.bincount(np.r_[e[:, 0], e[:, 1]], np.r_[k * w, k * w], n) / np.maximum(np.bincount(np.r_[e[:, 0], e[:, 1]], np.r_[w, w], n), 1e-12)
    return np.clip(s * size, -1, 1)[key]


def maps(a):
    import bpy
    from mathutils.bvhtree import BVHTree
    if not a.high: raise SystemExit("maps needs --high")
    t0 = time.time()
    scene(a.samples, a.ao_distance)
    low = glbio.read(a.low)
    D = dense(a.high)
    reach = a.distance or .02
    own = {}
    for x in a.distance_of:
        k, _, v = x.partition("=")
        own[k] = float(v)
    print(f":dense: {len(D)} parts, {sum(len(d[2]) for d in D)} triangles; low: {len(low.meshes)} meshes, {sum(len(m.tri) for m in low.meshes)} triangles")
    names = {base(m.name) for m in low.meshes}
    pairs = {n: [i for i, d in enumerate(D) if d[0] == n or d[0].startswith(n + "__")] for n in names}
    empty = [n for n, k in pairs.items() if not k]
    unused = [d[0] for i, d in enumerate(D) if not any(i in k for k in pairs.values())]
    unknown = [k for k in own if k not in names]
    if empty:
        raise SystemExit(f"no dense part belongs to: {', '.join(empty)}\ndense parts: {', '.join(d[0] for d in D)}")
    if unused: print(f":WARNING: dense parts that nobody takes from: {', '.join(unused)}")
    if unknown: raise SystemExit(f"--distance-of names no low mesh: {', '.join(unknown)}")
    if any(m.uv is None or m.nrm is None for m in low.meshes):
        raise SystemExit("the low mesh needs texture coordinates and normals")
    # occlusion and edges live on the corners of the dense model and are carried over by the rays
    mt = bpy.data.materials.new("m")
    objects = []
    for n, p, t, v, c in D:
        o = mesh(n, p, t, v)
        o.data.materials.append(mt)
        at = o.data.color_attributes.new("ao", "FLOAT_COLOR", "CORNER")
        o.data.color_attributes.active_color = at
        objects.append(o)
    groups = [[i for i, d in enumerate(D) if any(d[0] == w or d[0].startswith(w + "__") for w in g.split("+"))] for g in a.apart]
    bad = [g for g, k in zip(a.apart, groups) if not k]
    if bad: raise SystemExit(f"--apart {bad[0]} names no dense part")
    taken = {i for g in groups for i in g}
    groups = [[i for i in range(len(D)) if i not in taken]] + groups
    for g in groups:
        if not g: continue
        for i, o in enumerate(objects):
            o.hide_render = i not in g
            o.hide_set(i not in g)
        bake_ao([objects[i] for i in g], "VERTEX_COLORS")
    AO = []
    for o in objects:
        q = np.empty(len(o.data.loops) * 4, np.float32)
        o.data.color_attributes["ao"].data.foreach_get("color", q)
        AO.append(q.reshape(-1, 3, 4)[:, :, 0])
        o.hide_set(False)
        o.hide_render = False
    edge = [curvature(p, t, v, a.edge_size) for _, p, t, v, _ in D]
    print(f":occlusion and edges on the dense model: {time.time() - t0:.0f} s")
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    trees = [BVHTree.FromObject(o, dg) for o in objects]
    S = a.size * a.over
    out = {k: np.zeros((a.size * a.size, n)) for k, n in (("N", 3), ("AO", 1), ("EDGE", 1))}
    ID = np.zeros((a.size * a.size, 3))
    hits = np.zeros(a.size * a.size)
    hasid = np.zeros(a.size * a.size, bool)
    used = np.zeros(a.size * a.size, bool)
    report = {}
    for m in low.meshes:
        t1 = time.time()
        n = base(m.name)
        dist = own.get(n, reach)
        o = mesh("low", m.pos, m.tri, m.nrm, np.c_[m.uv[:, 0], 1 - m.uv[:, 1]])
        me = o.data
        me.calc_tangents(uvmap="UV")
        L = len(me.loops)
        T, B, N = np.empty(L * 3, np.float32), np.empty(L, np.float32), np.empty(L * 3, np.float32)
        me.loops.foreach_get("tangent", T)
        me.loops.foreach_get("bitangent_sign", B)
        me.loops.foreach_get("normal", N)
        T, B, N = T.reshape(-1, 3, 3), B.reshape(-1, 3), N.reshape(-1, 3, 3)
        inside = (m.uv[m.tri][:, :, 0].mean(1) <= 1)
        idx, bar, _ = atlas.raster(np.where(inside[:, None, None], m.uv[m.tri] * S, 0.), S)
        y, x = np.nonzero(idx >= 0)
        f = idx[y, x]
        b = np.c_[bar[y, x], 1 - bar[y, x].sum(1)].astype(np.float64)
        to = (y // a.over) * a.size + x // a.over
        used[to] = True
        mix = lambda q: np.einsum("nk,nkc->nc", b, q[f])
        P, vN, vT = mix(m.pos[m.tri]), mix(N), mix(T)
        vB = np.cross(vN, vT) * B[f, 0][:, None]
        if a.rays == "smooth":
            key = np.unique(np.round(m.pos, 5), axis=0, return_inverse=True)[1].reshape(-1)
            s = np.stack([np.bincount(key, m.nrm[:, i]) for i in range(3)], 1)[key]
            R = mix(s[m.tri])
        elif a.rays == "face":
            g = np.cross(m.pos[m.tri[:, 1]] - m.pos[m.tri[:, 0]], m.pos[m.tri[:, 2]] - m.pos[m.tri[:, 0]])
            R = g[f]
        else: R = np.tile(np.array([float(v) for v in a.rays.split(",")]), (len(f), 1))
        R /= np.maximum(np.linalg.norm(R, axis=1, keepdims=True), 1e-12)
        face = vN / np.maximum(np.linalg.norm(vN, axis=1, keepdims=True), 1e-12)
        which = np.full(len(f), -1, np.int32)
        where = np.zeros(len(f), np.int64)
        spot = np.zeros((len(f), 3))
        began, dropped = 0, 0
        from mathutils import Vector
        for i in range(len(f)):
            d = Vector(-R[i])
            best, lost, start0 = None, False, Vector(P[i] + R[i] * dist)
            first = [trees[j].ray_cast(start0, d, 2 * dist) for j in pairs[n]]
            near = min((h for h in first if h[0] is not None), key=lambda h: h[3], default=None)
            inner = near is not None and near[1].dot(d) > 0        # leaves before it enters: the start lies inside. Asked of all pieces together, one material alone is an open shell
            for h, j in zip(first, pairs[n]):
                start = start0
                left = 2 * dist if best is None else best[0]
                gone = 0.
                for turn in range(4):
                    if turn: h = trees[j].ray_cast(start, d, left - gone)
                    if h[0] is None or gone + h[3] > left: break
                    gone += h[3]
                    if h[1].dot(Vector(face[i])) > 0:
                        if inner and abs(gone - dist) > dist / 4:
                            lost = True
                            break
                        best = (gone, j, h[2], h[0])
                        break
                    start = h[0] + d * 1e-5
                    gone += 1e-5
            if best: which[i], where[i], spot[i] = best[1], best[2], best[3]
            began += inner
            dropped += lost and best is None
        ok = which >= 0
        hn = np.zeros((len(f), 3))
        hv = np.zeros((len(f), 5))
        for j in pairs[n]:
            k = np.flatnonzero(which == j)
            if not len(k): continue
            _, p, t, v, c = D[j]
            q = t[where[k]]
            A, e1, e2 = p[q[:, 0]], p[q[:, 1]] - p[q[:, 0]], p[q[:, 2]] - p[q[:, 0]]
            w = spot[k] - A
            d11, d12, d22, d1, d2 = (e1 * e1).sum(1), (e1 * e2).sum(1), (e2 * e2).sum(1), (w * e1).sum(1), (w * e2).sum(1)
            dn = np.maximum(d11 * d22 - d12 * d12, 1e-30)
            u1, u2 = (d22 * d1 - d12 * d2) / dn, (d11 * d2 - d12 * d1) / dn
            u = np.clip(np.c_[1 - u1 - u2, u1, u2], 0, 1)
            u /= u.sum(1, keepdims=True)
            hn[k] = np.einsum("nk,nkc->nc", u, v[q])
            hv[k, 0] = (AO[j][where[k]] * u).sum(1)
            hv[k, 1] = (edge[j][q] * u).sum(1)
            hv[k, 2:] = c[q[np.arange(len(k)), u.argmax(1)]]
        hn /= np.maximum(np.linalg.norm(hn, axis=1, keepdims=True), 1e-12)
        M = np.stack([vT, vB, vN], 2)
        det = np.linalg.det(M)
        fine = ok & (np.abs(det) > 1e-9)
        tn = np.zeros((len(f), 3))
        tn[:, 2] = 1
        tn[fine] = np.linalg.solve(M[fine], hn[fine][:, :, None])[:, :, 0]
        tn /= np.maximum(np.linalg.norm(tn, axis=1, keepdims=True), 1e-12)
        for c in range(3): out["N"][:, c] += np.bincount(to, tn[:, c], a.size ** 2)
        k = np.flatnonzero(ok)
        hits += np.bincount(to[k], minlength=a.size ** 2)
        out["AO"][:, 0] += np.bincount(to[k], hv[k, 0], a.size ** 2)
        out["EDGE"][:, 0] += np.bincount(to[k], hv[k, 1], a.size ** 2)
        ID[to[k]] = hv[k, 2:]
        hasid[to[k]] = True
        bpy.data.objects.remove(o)
        r = report.setdefault(m.name, dict(texels=int(len(f)), missed=round(float(1 - ok.mean()) if len(f) else 1., 5), parts=[D[j][0]
                for j in pairs[n]], no_hit_on=[D[j][0] for j in pairs[n] if not (which == j).any()], distance=dist,
                began_inside=round(began / max(len(f), 1), 5), of_these_no_hit=int(dropped)))
        print(f":{m.name}: {len(f)} rays, {100 * r['missed']:.2f} % without a hit, from {len(pairs[n])} dense parts" + (f" ({len(r['no_hit_on'])} of them are not in this piece: {', '.join(r['no_hit_on'][:6])})" if r["no_hit_on"] else "")
              + (f", {100 * r['began_inside']:.1f} % began inside the dense part, {dropped} of them no hit" if began else "") + f", {time.time() - t1:.0f} s")
    z = a.size
    good = (hits > 0).reshape(z, z)
    mask = used.reshape(z, z)
    rr, cc = atlas.nearest(mask)
    ra, ca = atlas.nearest(good)
    v = out["N"]
    v = v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-9)
    v[~used] = (0, 0, 1)
    v[:, 1] *= 1 if a.green == "up" else -1
    h = np.maximum(hits, 1)
    to8 = lambda q: np.round(np.clip(q, 0, 1) * 255).astype(np.uint8)
    blend.write_png(a.out + "_N.png", to8(v.reshape(z, z, 3)[rr, cc] * .5 + .5))
    blend.write_png(a.out + "_AO.png", to8((out["AO"][:, 0] / h).reshape(z, z)[ra, ca]))
    blend.write_png(a.out + "_EDGE.png", np.clip(128 + 127 * (out["EDGE"][:, 0] / h).reshape(z, z)[ra, ca], 0, 255).round().astype(np.uint8))
    ri, ci = atlas.nearest(hasid.reshape(z, z))
    blend.write_png(a.out + "_ID.png", to8(ID.reshape(z, z, 3)[ri, ci]))
    json.dump(dict(size=a.size, green=a.green, dense_parts=len(D), unused=unused, parts=report), open(a.out + "_bake.json", "w"), indent=1)
    print(f":written: {a.out}_N, _AO, _EDGE, _ID .png, green points {a.green}, {time.time() - t0:.0f} s in all")


if __name__ == "__main__":
    if blend.inside():
        a = options().parse_args(blend.arguments())
        occlusion(a) if a.what == "occlusion" else maps(a)
    else:
        a = options().parse_args()
        os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
        blend.run(__file__, sys.argv[1:], a.blender)
