"""Shared helpers for the scripts beside it: read a .glb, play its clips, bend its skin, measure and draw.

Not called directly. Needs numpy and Pillow, nothing else.
Space: glTF as every exporter writes it, metres, Y up, the figure looks along +Z, its left side is +X.
From FBX or a .blend, one line through Blender:
  blender -b --python-expr "import bpy;bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath='in.fbx');bpy.ops.export_scene.gltf(filepath='out.glb')"
Looking at a .glb in Blender: set scene.render.fps to the clip's rate BEFORE the import, an empty file has 24 and the clip is
squeezed into it for good. Imported clips lie on tracks that begin at frame 1: frame 12 of the file is frame 13 there.
"""
import json
import re
import struct
import sys

import numpy as np

FINGERS = ("thumb", "index", "middle", "ring", "pinky")


def stop(text):
    sys.exit("stopped: " + text)


# ---------------------------------------------------------------- numbers for turns
def qmat(q):
    q = np.asarray(q, float)
    q = q / np.maximum(np.linalg.norm(q, axis=-1, keepdims=True), 1e-12)
    x, y, z, w = np.moveaxis(q, -1, 0)
    m = np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w),
                  2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w),
                  2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)
    return m.reshape(q.shape[:-1] + (3, 3))


def matq(m):
    """3x3 to x, y, z, w."""
    m = np.asarray(m, float)
    k = np.array([[m[0, 0] - m[1, 1] - m[2, 2], 0, 0, 0],
                  [m[0, 1] + m[1, 0], m[1, 1] - m[0, 0] - m[2, 2], 0, 0],
                  [m[0, 2] + m[2, 0], m[1, 2] + m[2, 1], m[2, 2] - m[0, 0] - m[1, 1], 0],
                  [m[2, 1] - m[1, 2], m[0, 2] - m[2, 0], m[1, 0] - m[0, 1], np.trace(m)]])
    return np.linalg.eigh(k)[1][:, -1]


def about(axis, deg):
    """Turn matrix about an axis."""
    a = np.asarray(axis, float) / np.linalg.norm(axis)
    h = np.radians(deg) / 2
    return qmat(np.r_[a * np.sin(h), np.cos(h)])


def swing(a, b):
    """Shortest turn that brings direction a onto b; works on stacks."""
    a, b = unit(a), unit(b)
    q = np.concatenate([np.cross(a, b), 1 + np.sum(a * b, -1, keepdims=True)], -1)
    return qmat(q)


def unit(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def angle(a, b):
    return np.degrees(np.arccos(np.clip(np.sum(unit(a) * unit(b), -1), -1, 1)))


def turn_of(m):
    """How many degrees a turn matrix turns."""
    return np.degrees(np.arccos(np.clip((np.trace(m, axis1=-2, axis2=-1) - 1) / 2, -1, 1)))


def clean(m):
    """3x3 part without scale."""
    m = np.asarray(m, float)[..., :3, :3]
    return m / np.maximum(np.linalg.norm(m, axis=-2, keepdims=True), 1e-12)


# ---------------------------------------------------------------- the file
KIND = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
WIDE = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


class Glb:
    def __init__(self, path):
        try:
            raw = open(path, "rb").read()
        except OSError as e:
            stop(f"cannot read {path}: {e.strerror}")
        if raw[:4] != b"glTF":
            stop(f"{path} is no .glb (a .gltf with side files: export it as .glb; FBX: see the head of rigio.py)")
        n = struct.unpack("<I", raw[12:16])[0]
        self.path, self.j, self.bin = path, json.loads(raw[20:20 + n]), raw[28 + n:]
        j = self.j
        if any(k.startswith("KHR_draco") or k.startswith("EXT_meshopt") for k in j.get("extensionsRequired", [])):
            stop(f"{path} is packed with {j['extensionsRequired']}; export it without mesh compression")
        N = j.get("nodes", [])
        self.names = [x.get("name", f"node{i}") for i, x in enumerate(N)]
        self.parent = np.full(len(N), -1)
        for i, x in enumerate(N):
            for c in x.get("children", []):
                self.parent[c] = i
        self.order = []
        todo = [i for i in range(len(N)) if self.parent[i] < 0]
        while todo:
            i = todo.pop()
            self.order.append(i)
            todo += N[i].get("children", [])
        self.T = np.zeros((len(N), 3))
        self.Q = np.tile([0, 0, 0, 1.0], (len(N), 1))
        self.S = np.ones((len(N), 3))
        for i, x in enumerate(N):
            if "matrix" in x:
                m = np.array(x["matrix"], float).reshape(4, 4).T
                self.T[i], self.S[i] = m[:3, 3], np.linalg.norm(m[:3, :3], axis=0)
                self.Q[i] = matq(clean(m))
            self.T[i] = x.get("translation", self.T[i])
            self.Q[i] = x.get("rotation", self.Q[i])
            self.S[i] = x.get("scale", self.S[i])
        self.meshes = [m for i, x in enumerate(N) if "mesh" in x for m in self._mesh(i, x)]
        self.clips = {a.get("name", f"clip{i}"): a for i, a in enumerate(j.get("animations", []))}

    def acc(self, i):
        a = self.j["accessors"][i]
        if "sparse" in a or "bufferView" not in a:
            stop(f"{self.path}: sparse data is not read by this small loader; export without shape keys")
        v = self.j["bufferViews"][a["bufferView"]]
        t, w = np.dtype(KIND[a["componentType"]]), WIDE[a["type"]]
        at, step = v.get("byteOffset", 0) + a.get("byteOffset", 0), v.get("byteStride", 0) or t.itemsize * w
        d = np.ndarray((a["count"], w), t, self.bin, at, (step, t.itemsize))
        if a.get("normalized"):
            d = np.maximum(d / float(np.iinfo(t).max), -1)
        return np.array(d)

    def _mesh(self, node, x):
        skin = self.j["skins"][x["skin"]] if "skin" in x else None
        for p in self.j["meshes"][x["mesh"]]["primitives"]:
            if p.get("mode", 4) != 4:
                continue
            at = p["attributes"]
            V = self.acc(at["POSITION"]).astype(float)
            F = self.acc(p["indices"]).reshape(-1, 3).astype(int) if "indices" in p else np.arange(len(V)).reshape(-1, 3)
            m = dict(node=node, name=self.names[node], V=V, F=F)
            if skin and "JOINTS_0" in at:
                J = np.concatenate([self.acc(at[k]) for k in ("JOINTS_0", "JOINTS_1") if k in at], 1).astype(int)
                W = np.concatenate([self.acc(at[k]) for k in ("WEIGHTS_0", "WEIGHTS_1") if k in at], 1).astype(float)
                m["J"] = np.array(skin["joints"])[J]
                m["W"] = W / np.maximum(W.sum(1, keepdims=True), 1e-9)
                inv = np.tile(np.eye(4), (len(self.names), 1, 1))
                if "inverseBindMatrices" in skin:
                    inv[skin["joints"]] = self.acc(skin["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
                m["inv"] = inv
            yield m

    # ---- poses
    def world(self, T=None, Q=None, S=None):
        """World matrices, frames x nodes x 4 x 4; without arguments the pose saved in the file."""
        T, Q, S = (self.T[None] if T is None else T), (self.Q[None] if Q is None else Q), (self.S[None] if S is None else S)
        L = np.zeros(T.shape[:2] + (4, 4))
        L[..., :3, :3] = qmat(Q) * S[..., None, :]
        L[..., :3, 3], L[..., 3, 3] = T, 1
        for i in self.order:
            if self.parent[i] >= 0:
                L[:, i] = L[:, self.parent[i]] @ L[:, i]
        return L

    def play(self, clip, fps=30.0, source=None):
        """Times and world matrices of a clip; source = another Glb whose bones have the same names."""
        src = source or self
        a = src.clips[clip]
        where = {n: i for i, n in enumerate(self.names)}
        tracks = []
        for c in a["channels"]:
            if "node" not in c["target"] or c["target"]["path"] not in ("translation", "rotation", "scale"):
                continue
            s = a["samplers"][c["sampler"]]
            i = where.get(src.names[c["target"]["node"]])
            if i is not None:
                tracks.append((i, c["target"]["path"], src.acc(s["input"])[:, 0], src.acc(s["output"]).astype(float),
                               s.get("interpolation", "LINEAR")))
        if not tracks:
            stop(f"clip {clip}: not one bone name of the clip is in the figure")
        end = max(t[2][-1] for t in tracks)
        time = np.arange(0, end + .25 / fps, 1 / fps)
        out = {k: np.repeat(v[None], len(time), 0) for k, v in (("translation", self.T), ("rotation", self.Q), ("scale", self.S))}
        for i, path, tt, v, how in tracks:
            if how == "CUBICSPLINE":
                v = v[1::3]
            k = np.clip(np.searchsorted(tt, time, "right") - 1, 0, max(len(tt) - 2, 0))
            if len(tt) == 1 or how == "STEP":
                out[path][:, i] = v[np.clip(np.searchsorted(tt, time + 1e-6, "right") - 1, 0, len(tt) - 1)]
                continue
            u = np.clip((time - tt[k]) / np.maximum(tt[k + 1] - tt[k], 1e-9), 0, 1)[:, None]
            a0, b0 = v[k], v[k + 1]
            if path == "rotation":
                b0 = np.where(np.sum(a0 * b0, -1, keepdims=True) < 0, -b0, b0)
            out[path][:, i] = a0 + (b0 - a0) * u
        return time, self.world(out["translation"], out["rotation"], out["scale"])

    def bend(self, m, W):
        """Points of a mesh in one pose (W: nodes x 4 x 4)."""
        V1 = np.c_[m["V"], np.ones(len(m["V"]))]
        if "J" not in m:
            return (V1 @ W[m["node"]].T)[:, :3]
        M = W @ m["inv"]
        return np.einsum("vk,vkij,vj->vi", m["W"], M[m["J"]][:, :, :3], V1)


# ---------------------------------------------------------------- which bone is what
ROLES = [("clavicle", r"clavicle|shoulder|collar(bone)?"), ("upperarm", r"upperarm|uparm|arm"),
         ("forearm", r"forearm|lowerarm|loarm"), ("wrist", r"wrist"), ("hand", r"hand|palm"),
         ("thigh", r"thigh|upperleg|upleg"), ("calf", r"calf|shin|lowerleg|leg"), ("foot", r"foot|ankle")]
MIDDLE = [("pelvis", r"pelvis|hips?"), ("head", r"head")]


def read_name(name):
    """Side and bare word of a bone name: mixamorig:LeftForeArm, DEF-forearm.L, lowerarm_l ..."""
    s = re.sub(r"^(mixamorig\d*[:_]|def-|org-|bip0*1[ _]|[a-z0-9]+:)", "", name, flags=re.I)
    s = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", s).lower()
    words = [w for w in re.split(r"[^a-z0-9]+", s) if w]
    side = next((w[0] for w in words if w in ("l", "r", "left", "right")), "")
    return side, "".join(w for w in words if w not in ("l", "r", "left", "right"))


class Body:
    """A figure with the bones found by name; mapping: {"hand_r": "MyBone", ...} overrules the guess."""

    def __init__(self, glb, mapping=None):
        self.g, self.bone, self.finger = glb, {}, {}
        for i in glb.order:
            side, word = read_name(glb.names[i])
            for role, pat in (ROLES if side else MIDDLE):
                key = role + ("_" + side if side else "")
                if re.fullmatch(pat, word) and key not in self.bone:
                    self.bone[key] = i
            f = next((f for f in FINGERS if side and f in word.replace("little", "pinky")), None)
            if f and "metacarpal" not in word:
                self.finger.setdefault(f + "_" + side, []).append(i)
        for k, v in (mapping or {}).items():
            if v not in glb.names:
                stop(f"--map {k}={v}: no such bone. Bones: {', '.join(glb.names)}")
            self.bone[k] = glb.names.index(v)
        for s in "lr":
            if "wrist_" + s in self.bone:
                self.bone["palm_" + s] = self.bone.get("hand_" + s)
                self.bone["hand_" + s] = self.bone["wrist_" + s]
        need = [r + "_" + s for r in ("upperarm", "forearm", "hand") for s in "lr"]
        lost = [k for k in need if k not in self.bone]
        if lost:
            stop(f"{glb.path}: no bone found for {', '.join(lost)}. Name them, e.g. --map {lost[0]}=BoneName. "
                 f"Bones: {', '.join(glb.names)}")
        self.part = []
        back = {}
        for k, i in self.bone.items():
            if k.split("_")[0] not in ("palm", "wrist", "clavicle", "pelvis"):
                back[i] = k
        for i in range(len(glb.names)):
            k = i
            while k >= 0 and k not in back:
                k = glb.parent[k]
            self.part.append(back[k] if k >= 0 else "trunk")
        self.which = {i: f for f, L in self.finger.items() for i in L}
        self.rest = glb.world()[0]
        skinned = [m for m in glb.meshes if "J" in m]
        for m in skinned:
            m["own"] = m["J"][np.arange(len(m["J"])), m["W"].argmax(1)]
        self.skin = skinned
        self.rigid = [m for m in glb.meshes if "J" not in m]
        if skinned:
            y = np.concatenate([glb.bend(m, self.rest)[:, 1] for m in skinned])
            self.height = float(y.max() - y.min())
        else:
            self.height = float(np.ptp(self.rest[:, 1, 3])) * 1.06

    def spot(self, W, key):
        return W[..., self.bone[key], :3, 3]

    def pointing(self, W, s):
        """Direction of the hand: wrist to the middle knuckle, without fingers to whatever hangs in the hand."""
        w = self.spot(W, "hand_" + s)
        k = self.finger.get("middle_" + s) or self.finger.get("index_" + s)
        if k:
            return unit(W[..., k[0], :3, 3] - w)
        if self.bone.get("palm_" + s) is not None:
            return unit(self.spot(W, "palm_" + s) - w)
        kids = [i for i in range(len(self.g.names)) if self.g.parent[i] == self.bone["hand_" + s]]
        d = np.linalg.norm(self.rest[kids, :3, 3] - self.rest[self.bone["hand_" + s], :3, 3], axis=1) if kids else np.zeros(0)
        if len(d) and d.max() > .01:
            return unit(W[..., kids[int(d.argmax())], :3, 3] - w)
        fore = unit(self.spot(self.rest, "hand_" + s) - self.spot(self.rest, "forearm_" + s))
        return (W[..., self.bone["hand_" + s], :3, :3] @ (clean(self.rest[self.bone["hand_" + s]]).T @ fore))

    def joints(self, W, s):
        """Wrist bend, forearm twist and elbow fold in degrees for every frame of W."""
        sh, el, wr = (self.spot(W, k + "_" + s) for k in ("upperarm", "forearm", "hand"))
        wrist = angle(wr - el, self.pointing(W, s))
        fold = angle(el - sh, wr - el)
        u, h = clean(W[..., self.bone["upperarm_" + s], :, :]), clean(W[..., self.bone["hand_" + s], :, :])
        u0, h0 = clean(self.rest[self.bone["upperarm_" + s]]), clean(self.rest[self.bone["hand_" + s]])
        d0 = unit(self.spot(self.rest, "hand_" + s) - self.spot(self.rest, "forearm_" + s))
        # the hand's turn seen from the upper arm, without the part that only folds the elbow
        r = np.swapaxes(u @ u0.T, -1, -2) @ (h @ h0.T)
        d1 = (np.swapaxes(u @ u0.T, -1, -2) @ unit(wr - el)[..., None])[..., 0]
        r = np.swapaxes(swing(np.broadcast_to(d0, d1.shape), d1), -1, -2) @ r
        ax = np.stack([r[..., 2, 1] - r[..., 1, 2], r[..., 0, 2] - r[..., 2, 0], r[..., 1, 0] - r[..., 0, 1]], -1)
        twist = 2 * np.degrees(np.arctan2((ax * d0).sum(-1), 1 + np.trace(r, axis1=-2, axis2=-1)))
        return wrist, (twist + 180) % 360 - 180, fold


# ---------------------------------------------------------------- inside, outside, how far
def winding(P, tri, block=400_000):
    """How often a surface goes round each point: 1 inside, 0 outside, in between at open edges."""
    out = np.zeros(len(P))
    P, tri = np.asarray(P, "f4"), np.asarray(tri, "f4").transpose(2, 1, 0)      # x, y, z apart is three times faster
    n = max(1, block // max(tri.shape[2], 1))
    for i in range(0, len(P), n):
        p = P[i:i + n].T[:, None, :, None]
        (ax, bx, cx), (ay, by, cy), (az, bz, cz) = (tri[:, :, None, :] - p)
        la, lb, lc = np.sqrt(ax * ax + ay * ay + az * az), np.sqrt(bx * bx + by * by + bz * bz), np.sqrt(cx * cx + cy * cy + cz * cz)
        det = ax * (by * cz - bz * cy) + ay * (bz * cx - bx * cz) + az * (bx * cy - by * cx)
        low = (la * lb * lc + (ax * bx + ay * by + az * bz) * lc + (bx * cx + by * cy + bz * cz) * la
               + (cx * ax + cy * ay + cz * az) * lb)
        out[i:i + n] = np.arctan2(det, low).sum(1) / (2 * np.pi)
    return out


def distance(P, tri, block=200_000):
    """Exact distance from each point to the nearest triangle, and the nearest spot."""
    best, spot = np.full(len(P), np.inf), np.zeros((len(P), 3))
    n = max(1, block // max(len(tri), 1))
    mid = tri.mean(1)
    size = np.linalg.norm(tri - mid[:, None], axis=2).max(1)
    for i in range(0, len(P), n):
        far = np.sqrt(np.maximum((P[i:i + n] ** 2).sum(1)[:, None] + (mid ** 2).sum(1) - 2 * P[i:i + n] @ mid.T, 0))
        keep = (far - size <= (far + size).min(1)[:, None] + 1e-6).any(0)       # the others cannot be the nearest
        a, b, c = tri[keep, 0], tri[keep, 1], tri[keep, 2]
        ab, ac = b - a, c - a
        nn = np.cross(ab, ac)
        n2 = np.maximum((nn * nn).sum(1), 1e-18)
        p = P[i:i + n, None]
        ap = p - a
        v = (np.cross(ap, ac) * nn).sum(-1) / n2
        w = (np.cross(ab, ap) * nn).sum(-1) / n2
        inside = (v >= 0) & (w >= 0) & (v + w <= 1)
        q = np.where(inside[..., None], a + v[..., None] * ab + w[..., None] * ac, 0)
        d = np.where(inside, ((p - q) ** 2).sum(-1), np.inf)
        for s, e in ((a, ab), (b, c - b), (c, -ac)):
            t = np.clip(((p - s) * e).sum(-1) / np.maximum((e * e).sum(-1), 1e-18), 0, 1)
            r = s + t[..., None] * e
            dr = ((p - r) ** 2).sum(-1)
            near = dr < d
            d, q = np.where(near, dr, d), np.where(near[..., None], r, q)
        k = d.argmin(1)
        r = np.arange(len(k))
        best[i:i + n], spot[i:i + n] = np.sqrt(d[r, k]), q[r, k]
    return best, spot


def depth(P, tri):
    """Depth of each point below a surface in metres, 0 outside."""
    out = np.zeros(len(P))
    if not len(tri) or not len(P):
        return out
    lo, hi = tri.min((0, 1)), tri.max((0, 1))
    near = np.flatnonzero(((P > lo) & (P < hi)).all(1))
    if len(near):
        inside = near[np.abs(winding(P[near], tri)) > .5]
        if len(inside):
            out[inside] = distance(P[inside], tri)[0]
    return out


def thin(ids, most):
    """At most so many of a list, evenly taken."""
    return ids[:: max(1, -(-len(ids) // most))]


def sample(V, F, n=500, seed=1):
    """Corner points of a mesh plus points spread evenly over it (a long shaft has corners only at its ends)."""
    t = V[F]
    area = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)
    r = np.random.default_rng(seed)
    f = r.choice(len(F), n, p=area / area.sum())
    u = np.sort(r.random((n, 2)), axis=1)
    bary = np.stack([u[:, 0], u[:, 1] - u[:, 0], 1 - u[:, 1]], 1)
    return f, bary


# ---------------------------------------------------------------- pictures
def view(yaw, pitch):
    """Rows right, up, towards the viewer. yaw 0 looks at the face, 90 at the figure's left side."""
    y, p = np.radians(yaw), np.radians(pitch)
    to = np.array([np.sin(y) * np.cos(p), np.sin(p), np.cos(y) * np.cos(p)])
    right = np.array([np.cos(y), 0, -np.sin(y)])
    return np.stack([right, np.cross(to, right), to])


def raster(img, zbuf, P, F, col):
    """Draw triangles into img (h, w, 3) with a depth buffer; P: x, y in pixels, z towards the viewer."""
    h, w = zbuf.shape
    T = P[F]
    lo = np.floor(np.clip(T[..., :2].min(1), -1, (w, h))).astype(int)
    size = (np.ceil(np.clip(T[..., :2].max(1), -1, (w, h))).astype(int) - lo).max(1) + 1
    e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
    det = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]
    ok = (np.abs(det) > 1e-9) & (lo < (w, h)).all(1) & (lo + size[:, None] > 0).all(1)
    pix, zz, ff = [], [], []
    k = 2
    while k < 2 * max(h, w, 2):
        sel = np.flatnonzero(ok & (size <= k) & ((size > k // 2) | (k == 2)))
        gy, gx = np.mgrid[0:k, 0:k].reshape(2, -1)
        step = max(1, 3_000_000 // (k * k))
        for i in range(0, len(sel), step):
            s = sel[i:i + step]
            x, y = lo[s, 0, None] + gx, lo[s, 1, None] + gy
            dx, dy = x + .5 - T[s, 0, 0, None], y + .5 - T[s, 0, 1, None]
            u = (dx * e2[s, 1, None] - dy * e2[s, 0, None]) / det[s, None]
            v = (dy * e1[s, 0, None] - dx * e1[s, 1, None]) / det[s, None]
            hit = (u >= 0) & (v >= 0) & (u + v <= 1) & (x >= 0) & (x < w) & (y >= 0) & (y < h)
            z = T[s, 0, 2, None] + u * e1[s, 2, None] + v * e2[s, 2, None]
            pix.append((y * w + x)[hit])
            zz.append(z[hit])
            ff.append(np.broadcast_to(s[:, None], hit.shape)[hit])
        k *= 2
    if not pix:
        return
    pix, zz, ff = np.concatenate(pix), np.concatenate(zz), np.concatenate(ff)
    keep = zz > zbuf.reshape(-1)[pix]
    pix, zz, ff = pix[keep], zz[keep], ff[keep]
    o = np.argsort(zz)                      # nearest last, so it stays
    zbuf.reshape(-1)[pix[o]] = zz[o]
    img.reshape(-1, 3)[pix[o]] = col[ff[o]]


def lit(n, base, cam):
    """Plain light from above and beside the viewer, so that forms read; base: colour per face."""
    light = unit(cam[2] * .8 + np.array([0, .7, 0]) + cam[0] * .35)
    k = .38 + .62 * np.clip(n @ light, 0, 1)
    return np.clip(base * k[:, None], 0, 255)


def font(size):
    from PIL import ImageFont
    try:
        return ImageFont.load_default(size)
    except TypeError:
        return ImageFont.load_default()


def stamp(*paths):
    """Name, date and fingerprint of the files a picture was made from. The fingerprint survives copying, the date does not."""
    import datetime
    import hashlib
    import os
    out = []
    for p in paths:
        if p and os.path.isfile(p):
            when = datetime.datetime.fromtimestamp(os.path.getmtime(p)).strftime("%Y-%m-%d %H:%M")
            out.append(f"{os.path.basename(p)} {when} #{hashlib.sha1(open(p, 'rb').read()).hexdigest()[:6]}")
    return out


def pairs(text):
    """hand_r=Bone,hand_l=Bone to a dict."""
    try:
        return dict(p.split("=") for p in text.split(",")) if text else {}
    except ValueError:
        stop(f"--map {text}: write it as role=Bone,role=Bone")


def pick(clips, name, path):
    if not clips:
        stop(f"{path} holds no clip")
    if name is None:
        return next(iter(clips))
    if name not in clips:
        stop(f"no clip {name} in {path}. It holds: {', '.join(clips)}")
    return name
