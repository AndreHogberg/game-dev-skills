"""uvfix.py (a module for Blender's Python): mends single texture islands that Blender's unwrap has spoiled.

    import uvfix; uvfix.fix(object)        after bpy.ops.uv.unwrap(...); prints one line when something was mended

Seen with bpy.ops.uv.unwrap(method="MINIMUM_STRETCH") in Blender 5.3, now and then on a single island; no picture of the clay shows it:
folded     part of an island is upside down or has no area    -> on the figure: a patch, often a whole hand, in one flat colour with black shade
on itself  an island lies over itself without being upside down -> two places share one paint: scribbles beside the eye that belong to the ear
Cure: the island is unwrapped again, angle based, then conformal, the best stays; what still overlaps gets the smaller fold cut out by new seams.
A clean mesh stays bit for bit the same, so an old bake still fits. After a mended line you have to bake again.
uvcheck.py finds the same faults in a finished .glb, without Blender."""
import heapq

import bmesh
import bpy
import numpy as np

FOLD, OVER = .02, .004            # share of an island's area from which on it is a fault


def get_uv(o):
    uv = np.empty(len(o.data.loops) * 2, np.float32)
    o.data.uv_layers.active.data.foreach_get("uv", uv)
    return uv


def set_uv(o, uv):
    o.data.uv_layers.active.data.foreach_set("uv", np.asarray(uv, np.float32))
    o.data.update()


def get_seams(o):
    s = np.empty(len(o.data.edges), bool)
    o.data.edges.foreach_get("use_seam", s)
    return s


def set_seams(o, s):
    o.data.edges.foreach_set("use_seam", s)
    o.data.update()


def islands(o):
    """number of the island of every face, cut at the seams"""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    n = len(bm.faces)
    pairs = [[a.index, b.index] for e in bm.edges if not e.seam for a, b in zip(e.link_faces, list(e.link_faces)[1:])]
    bm.free()
    e, lab = np.array(pairs or np.empty((0, 2)), int).reshape(-1, 2), np.arange(n)
    while len(e):
        m = np.minimum(lab[e[:, 0]], lab[e[:, 1]])
        q = lab.copy()
        np.minimum.at(q, e[:, 0], m)
        np.minimum.at(q, e[:, 1], m)
        q = q[q]
        if (q == lab).all():
            break
        lab = q
    return np.unique(lab, return_inverse=True)[1].ravel()


def islands_by_uv(o):
    """number of the island of every face, cut where the UVs are cut (also for meshes that came with UVs and without seams)"""
    n, vert = np.empty(len(o.data.polygons), np.int32), np.empty(len(o.data.loops), np.int32)
    o.data.polygons.foreach_get("loop_total", n)
    o.data.loops.foreach_get("vertex_index", vert)
    place = np.c_[vert, np.round(get_uv(o).reshape(-1, 2) * 1e5)].astype(np.int64)
    key = np.unique(place, axis=0, return_inverse=True)[1].ravel()
    face, lab = np.repeat(np.arange(len(n)), n), np.arange(key.max() + 1)
    while True:                                                 # corners at the same place belong together, and so do the corners of a face
        low = np.full(len(n), len(lab))
        np.minimum.at(low, face, lab[key])
        q = lab.copy()
        np.minimum.at(q, key, low[face])
        q = q[q]
        if (q == lab).all():
            break
        lab = q
    first = np.r_[0, np.cumsum(n)[:-1]]
    return np.unique(lab[key[first]], return_inverse=True)[1].ravel()


def triangles(o):
    """corners on the sheet (n,3,2), face, area on the model. Triangles, not faces: a bent quad hides its fold"""
    me = o.data
    me.calc_loop_triangles()
    n = len(me.loop_triangles)
    loops, face, area = np.empty(n * 3, np.int32), np.empty(n, np.int32), np.empty(n, np.float32)
    me.loop_triangles.foreach_get("loops", loops)
    me.loop_triangles.foreach_get("polygon_index", face)
    me.loop_triangles.foreach_get("area", area)
    return get_uv(o).reshape(-1, 2).astype(float)[loops].reshape(-1, 3, 2), face, area.astype(float)


def flat_area(u):
    a, b = u[:, 1] - u[:, 0], u[:, 2] - u[:, 0]
    return (a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]) / 2


def folded(o, lab):
    """share of every island that is upside down or has no area"""
    u, face, real = triangles(o)
    i, k, a = lab[face], lab.max() + 1, flat_area(u)
    total = np.maximum(np.bincount(i, real, k), 1e-12)
    way = np.sign(np.bincount(i, np.sign(a) * real, k))
    density = np.bincount(i, np.abs(a), k) / total
    bad = (a * way[i] <= 0) | (np.abs(a) < .03 * density[i] * real)
    return np.bincount(i, bad * real, k) / total


def overlap(o, lab, only=None, size=900):
    """share of every island that lies on another part of the same island, and the pairs of faces {(a, b): texels}"""
    u, face, _ = triangles(o)
    i, k = lab[face], lab.max() + 1
    share, pairs = np.zeros(k), {}
    for isl in range(k) if only is None else only:
        t = np.flatnonzero(i == isl)
        if len(t) < 4:
            continue
        v = u[t]
        lo, s = v.reshape(-1, 2).min(0), np.ptp(v.reshape(-1, 2), axis=0).max()
        m = int(np.clip(14 * len(t) ** .5, 90, size))
        v = (v - lo) / max(s, 1e-12) * m
        own = np.full((m + 3, m + 3), -1, np.int32)
        total = double = 0
        for j, (a, b, c) in enumerate(v):
            d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
            if abs(d) < 1e-9:
                continue
            x0, y0 = int(min(a[0], b[0], c[0])), int(min(a[1], b[1], c[1]))
            x, y = np.meshgrid(np.arange(x0, int(max(a[0], b[0], c[0])) + 2) + .5, np.arange(y0, int(max(a[1], b[1], c[1])) + 2) + .5)
            p = ((b[0] - x) * (c[1] - y) - (c[0] - x) * (b[1] - y)) / d
            q = ((c[0] - x) * (a[1] - y) - (a[0] - x) * (c[1] - y)) / d
            row, col = np.nonzero(np.minimum(np.minimum(p, q), 1 - p - q) > .04)
            row, col = np.minimum(row + y0, m + 2), np.minimum(col + x0, m + 2)
            w, f = own[row, col], int(face[t[j]])
            total += len(row)
            hit = w[(w >= 0) & (w != f)]
            double += len(hit)
            for g in np.unique(hit):
                pairs[(int(g), f)] = pairs.get((int(g), f), 0) + int((hit == g).sum())
            own[row, col] = f
        share[isl] = double / max(total, 1)
    return share, pairs


def _unwrap(o, faces, method):
    """only these faces, all others keep their place"""
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    me = o.data
    me.vertices.foreach_set("select", np.zeros(len(me.vertices), bool))
    me.edges.foreach_set("select", np.zeros(len(me.edges), bool))
    me.polygons.foreach_set("select", faces)
    more = dict(iterations=40) if method == "MINIMUM_STRETCH" else {}
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.context.tool_settings.mesh_select_mode = (False, False, True)
    bpy.ops.uv.unwrap(method=method, fill_holes=True, correct_aspect=False, margin=.0, **more)
    bpy.ops.object.mode_set(mode="OBJECT")


def _take(o, before, faces):
    """the present sheet only for these faces, for the rest the one from before"""
    n = np.empty(len(o.data.polygons), np.int32)
    o.data.polygons.foreach_get("loop_total", n)
    set_uv(o, np.where(np.repeat(np.repeat(faces, n), 2), get_uv(o), before))


def _groups(bm, faces):
    """connected groups of faces, not across seams"""
    left, out = set(faces), []
    while left:
        stack = [left.pop()]
        g = set(stack)
        while stack:
            for e in bm.faces[stack.pop()].edges:
                if e.seam:
                    continue
                for f in e.link_faces:
                    if f.index in left:
                        left.discard(f.index)
                        g.add(f.index)
                        stack.append(f.index)
        out.append(g)
    return out


def _open_rings(bm, faces):
    """a piece that is a ring or a tube gets a cut from one rim to the next, so that it can lie flat"""
    for g in _groups(bm, {f.index for f in faces}):
        isl = {bm.faces[i] for i in g}
        for _ in range(12):
            edges = {e for f in isl for e in f.edges}
            near = {}
            for e in edges:
                if e.seam or len(e.link_faces) != 2:
                    a, b = e.verts
                    near.setdefault(a, set()).add(b)
                    near.setdefault(b, set()).add(a)
            rim, n = {}, 0
            for v in near:
                if v in rim:
                    continue
                stack = [v]
                rim[v] = n
                while stack:
                    for w in near[stack.pop()]:
                        if w not in rim:
                            rim[w] = n
                            stack.append(w)
                n += 1
            if n < 2:
                break
            dist, back, hit = {v: 0. for v in rim if rim[v] == 0}, {}, None
            heap = [(0., v.index) for v in dist]
            heapq.heapify(heap)
            while heap:
                d, i = heapq.heappop(heap)
                v = bm.verts[i]
                if d > dist.get(v, 1e9):
                    continue
                if rim.get(v, 0) > 0:
                    hit = v
                    break
                for e in v.link_edges:
                    if e in edges and not e.seam:
                        w = e.other_vert(v)
                        d2 = d + e.calc_length()
                        if d2 < dist.get(w, 1e9):
                            dist[w], back[w] = d2, (v, e)
                            heapq.heappush(heap, (d2, w.index))
            if hit is None:
                break
            while hit in back:
                hit, e = back[hit]
                e.seam = True


def _seam_round(o, bm, patch, island):
    """new seams round a patch and one ring of its neighbours"""
    ring = set(patch) | {f.index for i in patch for e in bm.faces[i].edges if not e.seam for f in e.link_faces}
    if len(ring) >= len(island):
        return False
    for i in ring:
        for e in bm.faces[i].edges:
            if any(f.index not in ring for f in e.link_faces):
                e.seam = True
    _open_rings(bm, [bm.faces[i] for i in island])
    bm.to_mesh(o.data)
    return True


def _start(o):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.faces.ensure_lookup_table()
    bm.verts.ensure_lookup_table()
    return bm


def _cut_overlap(o, island, pairs):
    """seams round the smaller of two patches that lie on each other"""
    bm = _start(o)
    g = _groups(bm, {f for p, k in pairs.items() if k > 1 for f in p})
    ok = False
    if g:
        big = max(g, key=len)
        mates = {b if a in big else a for (a, b) in pairs if (a in big) != (b in big)}
        other = [q for q in g if q is not big and q & mates]
        patch = min(other, key=len) if other else big
        if patch is big:                                                            # folded in itself: halve it
            i = list(big)
            c = np.array([bm.faces[k].calc_center_median()[:] for k in i])
            axis = np.argmax(np.ptp(c, axis=0))
            patch = {k for k, q in zip(i, c) if q[axis] > np.median(c[:, axis])}
        ok = _seam_round(o, bm, patch, island)
    bm.free()
    return ok


def _cut_fold(o, island):
    """seams round the largest upside down patch"""
    u, face, real = triangles(o)
    a, m = flat_area(u), np.isin(face, list(island))
    way = np.sign((np.sign(a) * real)[m].sum())
    density = np.abs(a[m]).sum() / max(real[m].sum(), 1e-12)
    bad = set(face[m & ((a * way <= 0) | (np.abs(a) < .03 * density * real))].tolist())
    bm = _start(o)
    g = _groups(bm, bad)
    ok = bool(g) and _seam_round(o, bm, max(g, key=lambda q: sum(bm.faces[i].calc_area() for i in q)), island)
    bm.free()
    return ok


def _state(o):
    lab = islands(o)
    return lab, folded(o, lab), *overlap(o, lab)


def _fault(o, state):
    """faulty area in all"""
    lab, fold, over, _ = state
    a = np.empty(len(lab), np.float32)
    o.data.polygons.foreach_get("area", a)
    return float((np.bincount(lab, a, len(fold)) * (np.where(fold > FOLD, fold, 0) + np.where(over > OVER, over, 0) * 2)).sum())


def fix(o):
    """-> True when something was mended. A try that brings nothing is taken back bit for bit"""
    lab, fold, over, pairs = state = _state(o)
    fold0, over0 = fold.max(), over.max()
    if fold0 <= FOLD and over0 <= OVER:
        return False
    uv0, seams0, fault0, done, cuts = get_uv(o), get_seams(o), _fault(o, state), False, 0
    for method in ("ANGLE_BASED", "CONFORMAL"):
        w = np.flatnonzero(fold > FOLD)
        if not len(w):
            break
        before = get_uv(o)
        _unwrap(o, np.isin(lab, w), method)
        new = folded(o, lab)
        better = w[new[w] < .7 * fold[w]]
        _take(o, before, np.isin(lab, better))
        fold[better] = new[better]
        done |= len(better) > 0
    given_up = set()
    for _ in range(30):
        lab, fold, over, pairs = _state(o)
        w = [i for i in np.argsort(-np.maximum(fold / FOLD, over / OVER))
             if (fold[i] > FOLD or over[i] > OVER) and frozenset(np.flatnonzero(lab == i).tolist()) not in given_up]
        if not w:
            break
        isl = set(np.flatnonzero(lab == w[0]).tolist())
        score, faces = fold[w[0]] / FOLD + over[w[0]] / OVER, np.isin(np.arange(len(lab)), list(isl))
        before, seams, best = get_uv(o), get_seams(o), None
        for way in (("overlap", "fold") if over[w[0]] > OVER else ("fold",)):
            cut = _cut_overlap(o, isl, {q: c for q, c in pairs.items() if q[0] in isl}) if way == "overlap" else _cut_fold(o, isl)
            if not cut:
                set_seams(o, seams)
                continue
            now = get_seams(o)
            for method in ("MINIMUM_STRETCH", "ANGLE_BASED"):
                _unwrap(o, faces, method)
                l2 = islands(o)
                m = np.unique(l2[faces])
                q = folded(o, l2)[m].max() / FOLD + overlap(o, l2, m)[0][m].max() / OVER
                if best is None or q < best[0]:
                    best = q, now, get_uv(o)
            set_seams(o, seams)
            set_uv(o, before)
            if best[0] < 1:
                break
        if best is None or best[0] > .93 * score:
            given_up.add(frozenset(isl))
            continue
        set_seams(o, best[1])
        set_uv(o, best[2])
        cuts += 1
        done = True
    if not done or _fault(o, _state(o)) > .75 * fault0:
        set_seams(o, seams0)
        set_uv(o, uv0)
        if fold0 > 2 * FOLD or over0 > 2 * OVER:
            print(f"UV NOT MENDED: {o.name}  folded {fold0:.1%}  on itself {over0:.1%}: set seams by hand there, or give the part more faces")
        return False
    _, fold, over, _ = _state(o)
    print(f"UV mended: {o.name}  folded {fold0:.1%} -> {fold.max():.1%}  on itself {over0:.1%} -> {over.max():.1%}  {cuts} cuts. Bake again")
    return True
