"""glbio.py: read and write .glb files with nothing but numpy. Used by the other scripts; useful on its own:

    python glbio.py model.glb            # lists meshes, triangles, size and pictures

Everything is handed over in Blender's axes (metres, z up, front towards -Y); the file itself is y up, as glTF wants it.
Not supported: Draco or meshopt compression, sparse accessors (a clear error says so)."""
import json, os, struct, sys
from dataclasses import dataclass, field
import numpy as np

TYPES = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
TO_Z_UP = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)  # glTF (x, y, z) -> Blender (x, -z, y)


@dataclass
class Mesh:
    name: str
    pos: np.ndarray  # (n, 3) metres
    tri: np.ndarray  # (m, 3) counter-clockwise from outside
    nrm: np.ndarray = None  # (n, 3)
    uv: np.ndarray = None  # (n, 2) v runs DOWN, as in the picture and in glTF
    col: np.ndarray = None  # (n, 4) 0..1
    material: str = ""


@dataclass
class Model:
    meshes: list
    images: dict = field(default_factory=dict)  # name -> (bytes, mime type)
    materials: list = field(default_factory=list)  # as in the file
    slots: dict = field(default_factory=dict)  # BC, N, ORM, E -> name of the picture

    def joined(self):
        """all meshes as one: pos, tri, nrm, uv, number of the mesh per triangle"""
        p, t, n, u, k, o = [], [], [], [], [], 0
        for i, m in enumerate(self.meshes):
            p.append(m.pos)
            t.append(m.tri + o)
            o += len(m.pos)
            k.append(np.full(len(m.tri), i))
            n.append(m.nrm if m.nrm is not None else np.zeros_like(m.pos))
            u.append(m.uv if m.uv is not None else np.zeros((len(m.pos), 2)))
        return tuple(np.concatenate(x) for x in (p, t, n, u, k))


def _matrix(node):
    if "matrix" in node: return np.array(node["matrix"], float).reshape(4, 4).T
    x, y, z, w = node.get("rotation", (0, 0, 0, 1))
    s = node.get("scale", (1, 1, 1))
    m = np.eye(4)
    m[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z),
            2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * s
    m[:3, 3] = node.get("translation", (0, 0, 0))
    return m


def read(path):
    b = open(path, "rb").read()
    if b[:4] != b"glTF": raise ValueError(f"{path} is not a .glb file")
    if struct.unpack("<I", b[8:12])[0] != len(b):
        raise ValueError(f"{path} is cut off or has something behind its end")
    n = struct.unpack("<I", b[12:16])[0]
    J = json.loads(b[20:20 + n])
    B = b[28 + n:]
    for x in J.get("extensionsRequired", []):
        if "draco" in x or "meshopt" in x:
            raise ValueError(f"{path} is compressed ({x}): export it again without compression")

    def acc(i):
        a = J["accessors"][i]
        if "sparse" in a or "bufferView" not in a:
            raise ValueError(f"{path}: accessor {i} is sparse or empty, not supported")
        v = J["bufferViews"][a["bufferView"]]
        t = np.dtype(TYPES[a["componentType"]])
        w = WIDTH[a["type"]]
        o = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        st = v.get("byteStride") or t.itemsize * w
        if st == t.itemsize * w: r = np.frombuffer(B, t, a["count"] * w, o).reshape(-1, w)
        else:
            raw = np.frombuffer(B, np.uint8, st * (a["count"] - 1) + t.itemsize * w, o)
            r = np.stack([raw[k * st:k * st + t.itemsize * w] for k in range(a["count"])]).copy().view(t).reshape(-1, w)
        if a.get("normalized"): r = r.astype(np.float64) / np.iinfo(t).max
        return r

    out = Model([], materials=J.get("materials", []))
    for i, im in enumerate(J.get("images", [])):
        if "bufferView" in im:
            v = J["bufferViews"][im["bufferView"]]
            o = v.get("byteOffset", 0)
            out.images[im.get("name") or f"image{i}"] = (B[o:o + v["byteLength"]], im.get("mimeType", ""))
    names = [im.get("name") or f"image{i}" for i, im in enumerate(J.get("images", []))]
    tex = lambda r: names[J["textures"][r["index"]]["source"]] if r and "source" in J["textures"][r["index"]] else None
    if out.materials:
        m = out.materials[0]
        q = m.get("pbrMetallicRoughness", {})
        out.slots = {k: t for k, t in (("BC", tex(q.get("baseColorTexture"))), ("N", tex(m.get("normalTexture"))), ("ORM",
                tex(q.get("metallicRoughnessTexture"))), ("E", tex(m.get("emissiveTexture")))) if t}

    def walk(i, M):
        node = J["nodes"][i]
        M = M @ _matrix(node)
        if "mesh" in node:
            ms = J["meshes"][node["mesh"]]
            R = M[:3, :3]
            for k, p in enumerate(ms["primitives"]):
                if p.get("mode", 4) != 4: continue
                at = p["attributes"]
                pos = acc(at["POSITION"]).astype(float)
                tri = acc(p["indices"]).reshape(-1, 3).astype(np.int64) if "indices" in p else np.arange(len(pos)).reshape(-1, 3)
                pos = (pos @ R.T + M[:3, 3]) @ TO_Z_UP.T
                nrm = None
                if "NORMAL" in at:
                    nrm = acc(at["NORMAL"]).astype(float) @ np.linalg.inv(R) @ TO_Z_UP.T
                    nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
                if np.linalg.det(R) < 0: tri = tri[:, ::-1]
                c = acc(at["COLOR_0"]).astype(float) if "COLOR_0" in at else None
                if c is not None and c.shape[1] == 3: c = np.c_[c, np.ones(len(c))]
                name = node.get("name") or ms.get("name") or f"mesh{i}"
                out.meshes.append(Mesh(name + (f"#{k}" if k else ""), pos, tri, nrm, acc(at["TEXCOORD_0"]).astype(float)
                        if "TEXCOORD_0" in at else None, c, out.materials[p["material"]].get("name", "") if "material" in p
                        and out.materials else ""))
        for c in node.get("children", []): walk(c, M)

    for r in J.get("scenes", [{}])[J.get("scene", 0)].get("nodes", range(len(J.get("nodes", [])))):
        walk(r, np.eye(4))
    if not out.meshes: raise ValueError(f"{path} holds no triangles")
    return out


def write(path, meshes, textures=None, material="prop", double_sided=False):
    """textures = {"BC": file, "N": file (OpenGL, green up), "ORM": file, "E": file}; every key may be missing"""
    B, views, accs, images = bytearray(), [], [], []
    textures = {k: v for k, v in (textures or {}).items() if v}

    def view(data, target=None):
        B.extend(b"\0" * (-len(B) % 4))
        views.append(dict(buffer=0, byteOffset=len(B), byteLength=len(data), **(dict(target=target) if target else {})))
        B.extend(data)
        return len(views) - 1

    def acc(a, kind, comp, target=34962, **k):
        a = np.ascontiguousarray(a)
        accs.append(dict(bufferView=view(a.tobytes(), target), componentType=comp, count=len(a), type=kind, **k))
        return len(accs) - 1

    prims = []
    for m in meshes:
        p = (m.pos @ TO_Z_UP).astype("<f4")
        at = dict(POSITION=acc(p, "VEC3", 5126, min=p.min(0).tolist(), max=p.max(0).tolist()))
        if m.nrm is not None: at["NORMAL"] = acc((m.nrm @ TO_Z_UP).astype("<f4"), "VEC3", 5126)
        if m.uv is not None: at["TEXCOORD_0"] = acc(m.uv.astype("<f4"), "VEC2", 5126)
        if m.col is not None:
            at["COLOR_0"] = acc(np.round(np.clip(m.col, 0, 1) * 255).astype(np.uint8), "VEC4", 5121, normalized=True)
        prims.append((m.name, dict(attributes=at, indices=acc(m.tri.astype("<u4").ravel(), "SCALAR", 5125, 34963), material=0)))
    ref = {}
    for k, f in textures.items():
        data = open(f, "rb").read()
        mime = "image/png" if data[:4] == b"\x89PNG" else "image/jpeg"
        images.append(dict(name=os.path.splitext(os.path.basename(f))[0], mimeType=mime, bufferView=view(data)))
        ref[k] = dict(index=len(images) - 1)
    pbr = dict(metallicFactor=1. if "ORM" in ref else 0., roughnessFactor=1. if "ORM" in ref else .8)
    mat = dict(name=material, pbrMetallicRoughness=pbr, doubleSided=double_sided)
    if "BC" in ref: pbr["baseColorTexture"] = ref["BC"]
    if "ORM" in ref:
        pbr["metallicRoughnessTexture"] = ref["ORM"]
        mat["occlusionTexture"] = ref["ORM"]
    if "N" in ref: mat["normalTexture"] = ref["N"]
    if "E" in ref:
        mat["emissiveTexture"] = ref["E"]
        mat["emissiveFactor"] = [1, 1, 1]
    B.extend(b"\0" * (-len(B) % 4))
    J = dict(asset=dict(version="2.0", generator="propkit"), scene=0, scenes=[dict(nodes=list(range(len(prims))))], nodes=[dict(mesh=i, name=n) for i,
            (n, _) in enumerate(prims)], meshes=[dict(name=n, primitives=[p]) for n, p in prims], materials=[mat], accessors=accs, bufferViews=views,
            buffers=[dict(byteLength=len(B))])
    if images:
        J.update(images=images, textures=[dict(source=i, sampler=0) for i in range(len(images))],
                samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)])
    j = json.dumps(J).encode()
    j += b" " * (-len(j) % 4)
    with open(path, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(B)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(B),
                b"BIN\0") + bytes(B))


if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    for f in sys.argv[1:]:
        m = read(f)
        p, t, *_ = m.joined()
        print(f"{f}: {len(t)} triangles, size {np.ptp(p, axis=0).round(3).tolist()} m, lowest point {p[:, 2].min():.3f}")
        for q in m.meshes[:40]:
            print(f"  {q.name:28s} {len(q.tri):6d} triangles, material {q.material or '-'}")
        for k, (b, mime) in m.images.items(): print(f"  picture {k}: {len(b) // 1024} KB {mime}")
