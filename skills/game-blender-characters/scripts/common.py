"""common.py: what all scripts of this kit share. Not started by itself.

Frame of every model here: metres, Z up, the figure looks to -Y, stands on z = 0 and is centred on x = 0.
The figure's OWN left hand is at +X, so in the front picture its left is on the right side.
Camera: yaw 0 = front, 90 = the figure's left side, 180 = back, -90 = its right side; pitch 90 = straight from above.

Part            one named object: v (n,3), f (m,3) triangles, uv (n,2) or None, mat (m,) index into mats, mats [(name, (r,g,b))]
read_glb / write_glb   plain glTF 2.0 with one node per part and one primitive per material; empties are carried as points
raster          triangles to a picture: number of the triangle, depth, place inside it

Needs numpy. raster() and everything that draws also needs numba and opencv (cv2). Inside Blender only the numpy part is used."""
import json
import os
import struct
import sys
import tempfile

import numpy as np

sys.dont_write_bytecode = True                    # nothing is written into the folder of the kit: no byte code here, translated loops in the temp folder
os.environ.setdefault("NUMBA_CACHE_DIR", os.path.join(tempfile.gettempdir(), "character_kit_numba"))

for _old, _new in dict(row_stack="vstack", in1d="isin", trapz="trapezoid").items():
    if not hasattr(np, _old):                      # numba builds of late 2026 still ask numpy for names it has dropped
        setattr(np, _old, getattr(np, _new))
try:
    import numba as nb
except ImportError:                                # Blender's own Python
    nb = None


def stop(text):
    """one clear line instead of a stack trace, exit code 2"""
    print("ERROR: " + text, file=sys.stderr)
    sys.exit(2)


def norm(a):
    a = np.asarray(a, float)
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)


def smoothstep(x, a, b):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def camera(yaw, pitch=0.):
    """-> d (towards the camera), r (right in the picture), u (up in the picture)"""
    y, p = np.radians(yaw), np.radians(pitch)
    d = np.array([np.sin(y) * np.cos(p), -np.cos(y) * np.cos(p), np.sin(p)])
    r = np.array([np.cos(y), np.sin(y), 0.])
    return d, r, np.cross(d, r)


GAME = "50,15,36,1080"                                                             # default of every --camera; replace it by your game's


def game_camera(text):
    """--camera ANGLE,DISTANCE,FOV,LINES (degrees down, metres to the figure, VERTICAL field of view in degrees, height of the picture in pixels) -> angle, pixels per metre.
    Engines often show the horizontal field of view (Unreal does): vertical = 2 * atan(tan(horizontal / 2) * height / width), 60 degrees at 16:9 are 36"""
    try:
        angle, far, fov, lines = [float(x) for x in text.split(",")]
        k = lines / (2 * far * np.tan(np.radians(fov) / 2))
        assert 0 <= angle <= 90 and 0 < fov < 170 and far > 0 and lines > 0
    except (ValueError, AssertionError):
        stop(f"--camera '{text}': write ANGLE,DISTANCE,FOV,LINES, for example {GAME}")
    return angle, k


# ------------------------------------------------------------------ parts
class Part:
    def __init__(self, name, v, f, uv=None, mat=None, mats=None, n=None):
        self.name = name
        self.v = np.asarray(v, np.float32).reshape(-1, 3)
        self.f = triangles(f)
        self.uv = None if uv is None else np.asarray(uv, np.float32).reshape(-1, 2)
        self.mats = list(mats) if mats else [("default", (.6, .6, .6))]
        self.mat = np.zeros(len(self.f), np.int32) if mat is None else np.asarray(mat, np.int32)
        self.n = None if n is None else np.asarray(n, np.float32)
        if len(self.mat) != len(self.f):
            raise ValueError(f"{name}: {len(self.f)} triangles but {len(self.mat)} material numbers")

    def mirrored(self, name):
        """the twin on the other side (x -> -x), faces turned so that they still look outwards"""
        return Part(name, self.v * [-1, 1, 1], self.f[:, ::-1], self.uv, self.mat, self.mats)


def triangles(f):
    """triangles or quads -> triangles (a quad that repeats a corner is a triangle)"""
    f = np.asarray(f, np.int64)
    if f.ndim == 2 and f.shape[1] == 4:
        t = np.empty((len(f) * 2, 3), np.int64)
        t[0::2], t[1::2] = f[:, [0, 1, 2]], f[:, [0, 2, 3]]
        f = t
    f = f.reshape(-1, 3)
    return f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]


def solid(v, f, least=1e-12):
    """triangles without those that have no area"""
    v, f = np.asarray(v, float), triangles(f)
    return f[np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1) / 2 > least]


def quads_to_triangles_index(q):
    """which quad every triangle of triangles(q) comes from"""
    q = np.asarray(q)
    if q.shape[1] == 3:
        return np.arange(len(q))
    i = np.repeat(np.arange(len(q)), 2)
    t = np.empty((len(q) * 2, 3), np.int64)
    t[0::2], t[1::2] = q[:, [0, 1, 2]], q[:, [0, 2, 3]]
    return i[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]


def merge(parts, name="all"):
    """several parts as one, materials by name"""
    v, f, uv, mat, mats, base = [], [], [], [], {}, 0
    for p in parts:
        ids = [mats.setdefault(m[0], (len(mats), tuple(m[1])))[0] for m in p.mats]
        v.append(p.v); f.append(p.f + base); mat.append(np.asarray(ids)[p.mat]); base += len(p.v)
        uv.append(p.uv if p.uv is not None else np.zeros((len(p.v), 2), np.float32))
    table = [(k, c) for k, (i, c) in sorted(mats.items(), key=lambda x: x[1][0])]
    return Part(name, np.concatenate(v), np.concatenate(f), np.concatenate(uv), np.concatenate(mat), table)


def weld(v, tol=1e-5):
    """-> number of the place of every point; points at the same place share it (glTF splits points at the borders of the UVs)"""
    q = np.round(np.asarray(v, float) / tol).astype(np.int64)
    return np.unique(q, axis=0, return_inverse=True)[1].ravel()


def vertex_normals(v, f, tol=1e-5):
    """smooth normals, also across points that were only split for the UVs"""
    v = np.asarray(v, float)
    g = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    w = weld(v, tol)
    n = np.stack([np.bincount(w[f].ravel(), np.repeat(g[:, i], 3), w.max() + 1 if len(w) else 0) for i in range(3)], 1)
    return norm(n)[w].astype(np.float32)


def islands(f, n):
    """-> number of the island of every triangle (triangles that share a point; n = number of points)"""
    lab = np.arange(n)
    e = np.r_[f[:, [0, 1]], f[:, [1, 2]]]
    while True:
        m = np.minimum(lab[e[:, 0]], lab[e[:, 1]])
        q = lab.copy()
        np.minimum.at(q, e[:, 0], m)
        np.minimum.at(q, e[:, 1], m)
        q = q[q]
        if (q == lab).all():
            return np.unique(lab[f[:, 0]], return_inverse=True)[1].ravel()
        lab = q


def signed_area(uv, f):
    a, b = uv[f[:, 1]] - uv[f[:, 0]], uv[f[:, 2]] - uv[f[:, 0]]
    return (a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]) / 2


def upright(uv, f):
    """turns mirrored islands of the texture round, so that writing on them reads the right way and all tangents agree"""
    uv = np.array(uv, float)
    lab = islands(f, len(uv))
    s = np.bincount(lab, signed_area(uv, f))
    for i in np.flatnonzero(s < 0):
        p = np.unique(f[lab == i])
        uv[p, 0] = uv[p, 0].max() + uv[p, 0].min() - uv[p, 0]
    return uv


def inside_out(p, least=1e-7):
    """closed pieces of a part whose faces all look inwards -> [(volume in m3, middle)]. Open sheets have no inside and are left out"""
    w = weld(p.v)
    f = w[p.f]
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    if not len(f):
        return []
    v = np.zeros((w.max() + 1, 3)); v[w] = p.v
    k = islands(f, len(v))
    e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1)
    _, inv, c = np.unique(e, axis=0, return_inverse=True, return_counts=True)
    is_open = np.zeros(k.max() + 1, bool)
    np.logical_or.at(is_open, np.tile(k, 3), c[inv.ravel()] == 1)
    n = np.bincount(k)
    mid = np.stack([np.bincount(k, v[f].mean(1)[:, i]) / n for i in range(3)], 1)
    x = v[f] - mid[k][:, None]
    vol = np.bincount(k, (np.cross(x[:, 0], x[:, 1]) * x[:, 2]).sum(1) / 6)
    return [(-vol[i], mid[i]) for i in np.flatnonzero((vol < -least) & ~is_open)]


# ------------------------------------------------------------------ glb
_TYPE = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
_SIZE = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def to_gltf(v):
    v = np.asarray(v)
    return np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1)


def from_gltf(v):
    v = np.asarray(v)
    return np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)


def write_glb(path, parts, points=None, images=None):
    """points {name: (x, y, z)} become empties (joints, landmarks). images {"color": png, "normal": png (green up), "orm": png, "emissive": png}
    are put on every material; with images there is one material for the whole model, otherwise one per name with its plain colour"""
    blob, views, acc, nodes, meshes, mats, textures, pics = bytearray(), [], [], [], [], [], [], []

    def buffer(a, target=None):
        while len(blob) % 4:
            blob.append(0)
        views.append(dict(buffer=0, byteOffset=len(blob), byteLength=len(a), **({"target": target} if target else {})))
        blob.extend(a)
        return len(views) - 1

    def accessor(a, kind, target):
        a = np.ascontiguousarray(a)
        code = 5125 if a.dtype.kind in "ui" else 5126
        a = a.astype("<u4" if code == 5125 else "<f4")
        d = dict(bufferView=buffer(a.tobytes(), target), componentType=code, count=len(a), type=kind)
        if kind == "VEC3" and target == 34962:
            d["min"], d["max"] = a.min(0).tolist(), a.max(0).tolist()
        acc.append(d)
        return len(acc) - 1

    names = {}
    if images:
        slot = {}
        for key, file in images.items():
            with open(file, "rb") as h:
                pics.append(dict(bufferView=buffer(h.read()), mimeType="image/png", name=os.path.basename(file)))
            textures.append(dict(source=len(pics) - 1))
            slot[key] = dict(index=len(textures) - 1)
        m = dict(name="figure", pbrMetallicRoughness=dict(metallicFactor=1. if "orm" in slot else 0., roughnessFactor=1. if "orm" in slot else .7))
        if "color" in slot:
            m["pbrMetallicRoughness"]["baseColorTexture"] = slot["color"]
        if "orm" in slot:
            m["pbrMetallicRoughness"]["metallicRoughnessTexture"] = m["occlusionTexture"] = slot["orm"]
        if "normal" in slot:
            m["normalTexture"] = slot["normal"]
        if "emissive" in slot:
            m["emissiveTexture"], m["emissiveFactor"] = slot["emissive"], [1, 1, 1]
        mats.append(m)
    for p in parts:
        n = p.n if p.n is not None else vertex_normals(p.v, p.f)
        n = np.where(np.linalg.norm(n, axis=1, keepdims=True) < .5, np.float32([0, 0, 1]), n)              # points whose triangles have no area
        base = dict(POSITION=accessor(to_gltf(p.v), "VEC3", 34962), NORMAL=accessor(to_gltf(n), "VEC3", 34962))
        if p.uv is not None:
            base["TEXCOORD_0"] = accessor(np.c_[p.uv[:, 0], 1 - p.uv[:, 1]], "VEC2", 34962)
        prim = []
        for i, (name, rgb) in enumerate(p.mats):
            t = p.f[p.mat == i] if not images else (p.f if i == 0 else p.f[:0])
            if not len(t):
                continue
            if not images and name not in names:
                names[name] = len(mats)
                c = [float(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for x in rgb]
                mats.append(dict(name=name, pbrMetallicRoughness=dict(baseColorFactor=[*c, 1.], metallicFactor=0., roughnessFactor=.7)))
            prim.append(dict(attributes=base, indices=accessor(t.ravel(), "SCALAR", 34963), material=0 if images else names[name]))
        if prim:
            meshes.append(dict(name=p.name, primitives=prim))
            nodes.append(dict(name=p.name, mesh=len(meshes) - 1))
    for name, q in (points or {}).items():
        nodes.append(dict(name=name, translation=[float(q[0]), float(q[2]), -float(q[1])]))
    j = dict(asset=dict(version="2.0", generator="game-blender-characters"), scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes,
             meshes=meshes, materials=mats, accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(blob))])
    if pics:
        j["images"], j["textures"] = pics, textures
    text = json.dumps(j, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    blob += b"\0" * (-len(blob) % 4)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "wb") as h:
        h.write(struct.pack("<4sII", b"glTF", 2, 28 + len(text) + len(blob)))
        h.write(struct.pack("<II", len(text), 0x4E4F534A) + text)
        h.write(struct.pack("<II", len(blob), 0x004E4942) + blob)


def read_glb(path):
    """-> parts, points {name: (x, y, z)}, images {"color" | "normal" | "orm" | "emissive": bytes of the first material}"""
    if not os.path.exists(path):
        stop(f"{path} does not exist")
    with open(path, "rb") as h:
        b = h.read()
    if b[:4] != b"glTF":
        stop(f"{path} is no .glb file (a .gltf with separate files is not read, export as .glb)")
    n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + n])
    data = memoryview(b)[28 + n:]
    for x in j.get("extensionsRequired", []):
        if "draco" in x.lower() or "meshopt" in x.lower():
            stop(f"{path} is compressed ({x}): export it without compression")

    def get(i):
        a = j["accessors"][i]
        w = j["bufferViews"][a["bufferView"]]
        t, k = np.dtype(_TYPE[a["componentType"]]), _SIZE[a["type"]]
        start, step = w.get("byteOffset", 0) + a.get("byteOffset", 0), w.get("byteStride", 0)
        if step and step != t.itemsize * k:
            raw = np.frombuffer(data, "u1", step * (a["count"] - 1) + t.itemsize * k, start)
            raw = np.lib.stride_tricks.as_strided(raw, (a["count"], t.itemsize * k), (step, 1)).copy()
            o = raw.reshape(-1).view(t).reshape(-1, k)
        else:
            o = np.frombuffer(data, t, a["count"] * k, start).reshape(-1, k)
        return o / np.iinfo(t).max if a.get("normalized") else o

    def matrix(q):
        if "matrix" in q:
            return np.array(q["matrix"], float).reshape(4, 4).T
        m = np.eye(4)
        x, y, z, w = q.get("rotation", [0, 0, 0, 1])
        m[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                              [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                              [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * q.get("scale", [1, 1, 1])
        m[:3, 3] = q.get("translation", [0, 0, 0])
        return m

    parts, points, table = [], {}, []
    for m in j.get("materials", []):
        c = np.clip(m.get("pbrMetallicRoughness", {}).get("baseColorFactor", [1, 1, 1, 1])[:3], 0, 1)
        table.append((m.get("name", f"material{len(table)}"), tuple(np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055).round(4).tolist())))
    table = table or [("default", (.6, .6, .6))]
    todo = [(i, np.eye(4)) for i in j["scenes"][j.get("scene", 0)]["nodes"]]
    while todo:
        i, up = todo.pop(0)
        q = j["nodes"][i]
        m = up @ matrix(q)
        todo += [(k, m) for k in q.get("children", [])]
        name = q.get("name", f"node{i}")
        if "mesh" not in q:
            points[name] = from_gltf(m[None, :3, 3])[0]
            continue
        v, f, uv, nn, mat, base, seen = [], [], [], [], [], 0, {}
        for p in j["meshes"][q["mesh"]]["primitives"]:
            if p.get("mode", 4) != 4:
                continue
            a = p["attributes"]
            key = (a["POSITION"], a.get("TEXCOORD_0"), a.get("NORMAL"))
            if key not in seen:
                x = get(a["POSITION"]).astype(float)
                seen[key] = base
                v.append(x @ m[:3, :3].T + m[:3, 3]); base += len(x)
                uv.append(get(a["TEXCOORD_0"]).astype(float) if "TEXCOORD_0" in a else np.full((len(x), 2), np.nan))
                nn.append(get(a["NORMAL"]).astype(float) @ np.linalg.inv(m[:3, :3]) if "NORMAL" in a else np.full((len(x), 3), np.nan))
            t = (get(p["indices"]).astype(np.int64) if "indices" in p else np.arange(len(x))).reshape(-1, 3)
            f.append(t + seen[key]); mat.append(np.full(len(t), p.get("material", 0)))
        if not v:
            continue
        v, f, uv, nn, mat = np.concatenate(v), np.concatenate(f), np.concatenate(uv), np.concatenate(nn), np.concatenate(mat)
        used, mat = np.unique(mat, return_inverse=True)
        uv = None if np.isnan(uv).any() else np.c_[uv[:, 0], 1 - uv[:, 1]]
        if np.linalg.det(m[:3, :3]) < 0:
            f = f[:, ::-1]
        part = Part(name, from_gltf(v), f, uv, mat.ravel(), [table[k] for k in used], None if np.isnan(nn).any() else norm(from_gltf(nn)))
        if len(part.mat) == len(part.f):
            parts.append(part)
    images = {}
    for m in j.get("materials", [])[:1]:
        pbr = m.get("pbrMetallicRoughness", {})
        for key, t in dict(color=pbr.get("baseColorTexture"), orm=pbr.get("metallicRoughnessTexture"), normal=m.get("normalTexture"), emissive=m.get("emissiveTexture")).items():
            if t is not None:
                w = j["images"][j["textures"][t["index"]]["source"]]
                if "bufferView" in w:
                    w = j["bufferViews"][w["bufferView"]]
                    images[key] = bytes(data[w.get("byteOffset", 0):w.get("byteOffset", 0) + w["byteLength"]])
    if not parts:
        stop(f"{path} holds no triangles")
    return parts, points, images


# ------------------------------------------------------------------ drawing
if nb is not None:
    @nb.njit(cache=True)
    def _raster(x, y, z, f, w, h, eps):
        depth = np.full((h, w), -1e9, np.float32)
        tri = np.full((h, w), -1, np.int32)
        bar = np.zeros((h, w, 2), np.float32)
        for t in range(len(f)):
            a, b, c = f[t]
            ax, ay, bx, by, cx, cy = x[a], y[a], x[b], y[b], x[c], y[c]
            d = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
            if abs(d) < 1e-12:
                continue
            for j in range(max(0, int(min(ay, by, cy) - .5)), min(h - 1, int(max(ay, by, cy) + .5)) + 1):
                for i in range(max(0, int(min(ax, bx, cx) - .5)), min(w - 1, int(max(ax, bx, cx) + .5)) + 1):
                    px, py = i + .5, j + .5
                    u = ((bx - px) * (cy - py) - (cx - px) * (by - py)) / d
                    v = ((cx - px) * (ay - py) - (ax - px) * (cy - py)) / d
                    q = 1 - u - v
                    if u < -eps or v < -eps or q < -eps:
                        continue
                    k = u * z[a] + v * z[b] + q * z[c]
                    if k > depth[j, i]:
                        depth[j, i] = k
                        tri[j, i] = t
                        bar[j, i, 0] = u
                        bar[j, i, 1] = v
        return tri, depth, bar


def raster(x, y, z, f, w, h, eps=1e-4):
    """picture coordinates x, y (y down), z = nearness -> triangle number (-1 = empty), nearness, weights of the first two corners"""
    if nb is None:
        stop("this step needs the Python package numba")
    return _raster(np.asarray(x, float), np.asarray(y, float), np.asarray(z, float), np.asarray(f, np.int64), int(w), int(h), eps)


def corner_mix(values, f, tri, bar):
    """values at the points -> values at the pixels that raster() filled (one row per filled pixel)"""
    m = tri >= 0
    t = f[tri[m]]
    b = np.c_[bar[m], 1 - bar[m].sum(1)]
    return (np.asarray(values)[t] * b[..., None]).sum(1)


def shot(part, yaw, pitch, middle, size, px):
    """one part (see merge) from a camera that sees no perspective -> tri, nearness, weights. middle = point in the middle of the picture, size = metres shown"""
    d, r, u = camera(yaw, pitch)
    q = part.v.astype(float) - np.asarray(middle, float)
    k = px / size
    return raster(px / 2 + q @ r * k, px / 2 - q @ u * k, q @ d, part.f, px, px)


# ------------------------------------------------------------------ paintings as measuring tools
class View:
    """one painting of the figure in the frame of the model: metres <-> painting pixels. Kept in views.json, written by measure.py.
    yaw, pitch: camera; mpp: metres per painting pixel; cx: column of the axis (x = 0 or y = 0); floor: row of z = 0;
    rows (optional): [[row, height in metres], ...] where this painting shows things higher or lower than the front does"""

    def __init__(self, name, d, folder="."):
        self.name = name
        self.yaw, self.pitch = float(d["yaw"]), float(d.get("pitch", 0))
        self.mpp, self.cx, self.floor = float(d["mpp"]), float(d["cx"]), float(d["floor"])
        self.rows = sorted(d["rows"], key=lambda q: q[1]) if d.get("rows") else None
        self.file = os.path.join(folder, d["cut"])
        self.weight = float(d.get("weight", 1.))
        self.paint = bool(d.get("paint", True))
        self.d, self.r, self.u = camera(self.yaw, self.pitch)

    def pixel(self, p):
        """points (n,3) -> columns, rows (pixel centres are at .5)"""
        p = np.asarray(p, float)
        x, h = p @ self.r, p @ self.u
        return self.cx + x / self.mpp, np.interp(h, [q[1] for q in self.rows], [q[0] for q in self.rows]) if self.rows else self.floor - h / self.mpp

    def metres(self, col, row):
        """painting pixels -> (sideways, height) in metres; sideways is x in the front view, y in the left view, -x behind, -y from the right"""
        row = np.asarray(row, float)
        h = np.interp(-row, [-q[0] for q in self.rows], [q[1] for q in self.rows]) if self.rows else (self.floor - row) * self.mpp
        return (np.asarray(col, float) - self.cx) * self.mpp, h

    def picture(self):
        """RGBA, 0..255, uint8"""
        import cv2
        a = cv2.imread(self.file, cv2.IMREAD_UNCHANGED)
        if a is None or a.ndim != 3 or a.shape[2] != 4:
            stop(f"{self.file} is missing or has no alpha: run measure.py again")
        return a[..., [2, 1, 0, 3]]


def load_views(path):
    if not os.path.exists(path):
        stop(f"{path} does not exist: run measure.py first")
    with open(path, encoding="utf8") as h:
        j = json.load(h)
    return {k: View(k, d, os.path.dirname(os.path.abspath(path))) for k, d in j["views"].items()}
