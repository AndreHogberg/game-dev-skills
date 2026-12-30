"""check_delivery.py FOLDER [FOLDER ...]     opens every .png .glb .fbx .json of a finished folder once more and says whether it is whole. Reads only. No Blender.

    python check_delivery.py models/newt/final
    python check_delivery.py --tree models          every folder below that holds a .glb or .fbx

Why: a copy that was cut off, an export that was still being written, a single bit that flipped in memory. An importer often takes such a file without a word, and three days
later somebody looks for the reason of a spike that runs through the whole level. Run it after every delivery, on the files in the place where they are taken from.
  png    check sum of every block, then decoded completely
  glb    lengths, all numbers finite and sane, stored bounds = real bounds, triangle numbers inside the mesh, normals of length 1, single points far from all neighbours, pictures inside
  fbx    (binary) every packed array unpacked against its own check sum, numbers finite and sane, corners inside the mesh
  glb and fbx of the same name against each other: every point and its place in the texture. A glb has no check sum, the fbx has one; so the one proves the other
  jpg inside a glb against NAME_BC.png, _N.png, _ORM.png, _E.png beside it (block by block: after one wrong bit the rest of a jpg keeps a shifted
         colour). Tried with one flipped bit in 64 jpgs: 28 were visibly damaged, all of those were found
BAD  = broken for certain, export again (exit code 1).      look = odd, may be meant like this: go to the named place.
What it cannot see: a bit that flipped before the file was written and left an ordinary looking number or colour. For that, look at a picture made from the delivered file.
Files younger than --age seconds (5) are not judged, because they may still be written. Needs numpy, scipy, opencv-python; about 2 s per folder without a dense model, 10 with one."""
import argparse
import json
import os
import struct
import sys
import time
import zlib

import cv2
import numpy as np
from scipy.spatial import cKDTree

FAR = 1000.                                        # no point may lie further out, in units of the file


class Bad(Exception):
    pass


# ------------------------------------------------------------------ pictures
def check_png(b):
    if bytes(b[:8]) != b"\x89PNG\r\n\x1a\n":
        raise Bad("not a png")
    i = 8
    while True:
        if i + 12 > len(b):
            raise Bad("no end, cut off")
        n, kind = struct.unpack(">I", b[i:i + 4])[0], bytes(b[i + 4:i + 8])
        if i + 12 + n > len(b):
            raise Bad(f"block {kind.decode('latin1')} at byte {i} runs beyond the end")
        if zlib.crc32(b[i + 4:i + 8 + n]) != struct.unpack(">I", b[i + 8 + n:i + 12 + n])[0]:
            raise Bad(f"check sum of block {kind.decode('latin1')} at byte {i} is wrong")
        i += 12 + n
        if kind == b"IEND":
            break
    a = cv2.imdecode(np.frombuffer(b, np.uint8), cv2.IMREAD_UNCHANGED)
    if a is None:
        raise Bad("cannot be decoded")
    return f"{a.shape[1]}x{a.shape[0]}"


def compare_jpgs(pictures, folder, say):
    for name, raw in pictures:
        a = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)
        if a is None:
            raise Bad(f"picture {name} inside cannot be decoded")
        words = name.replace(".", "_").replace("-", "_").split("_")
        kind = next((k for k in ("ORM", "BC", "E", "N") if k in words), None)
        twin = [f for f in os.listdir(folder) if kind and f.endswith(f"_{kind}.png")]
        b = cv2.imread(os.path.join(folder, twin[0]), cv2.IMREAD_COLOR) if len(twin) == 1 else None
        if b is None:
            continue
        if b.shape != a.shape:
            b = cv2.resize(b, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_AREA)
        h, w = a.shape[0] // 16, a.shape[1] // 16                                  # mean of blocks of 16: jpg blurs fine colour, but keeps the mean
        mean = lambda x: cv2.resize(x[:h * 16, :w * 16].astype(np.float32), (w, h), interpolation=cv2.INTER_AREA)
        d = mean(a) - mean(b)
        if kind == "N":                                                            # green may point the other way
            c = b.copy()
            c[..., 1] = 255 - c[..., 1]
            c = mean(a) - mean(c)
            d = c if np.median(np.abs(c)) < np.median(np.abs(d)) else d
        row = np.abs(np.median(d, 1)).max(1)
        d = np.abs(d).max(2)
        if np.median(d) > 12:
            say(f"picture {name} inside is another one than {twin[0]}")
        elif row.max() > 6:
            raise Bad(f"picture {name} inside: colours shifted from line {int(np.argmax(row > 6)) * 16} on against {twin[0]} (by {row.max():.0f} of 255)")
        elif d.max() > 22:
            y, x = np.unravel_index(d.argmax(), d.shape)
            raise Bad(f"picture {name} inside differs from {twin[0]} round pixel {x * 16}, {y * 16} (by {d.max():.0f} of 255, elsewhere {np.median(d):.1f})")


# ------------------------------------------------------------------ glb
def lonely(p, t, say):
    """points whose nearest neighbour in the mesh is absurdly far away: one flipped bit in a coordinate"""
    if len(p) < 400 or len(t) < 400:
        return
    near, some = np.full(len(p), np.inf, np.float32), []
    for a in range(0, len(t), 1 << 20):
        q = t[a:a + (1 << 20)].astype(np.int64)
        for i, j in ((0, 1), (1, 2), (2, 0)):
            e = np.linalg.norm(p[q[:, i]] - p[q[:, j]], axis=1)
            e = np.where(e > 0, e, np.inf)
            np.minimum.at(near, q[:, i], e)
            np.minimum.at(near, q[:, j], e)
            some.append(e[::max(len(e) // 5000, 1)])
    some = np.concatenate(some)
    some = some[np.isfinite(some)]
    if len(some):
        k = np.flatnonzero(np.isfinite(near) & (near > max(40 * float(np.median(some)), .12 * float(np.linalg.norm(np.ptp(p, axis=0))))))
        if 0 < len(k) <= 12:
            say(f"{len(k)} point(s) far from all neighbours, first at {np.round(p[k[0]], 3).tolist()}")


def flipped_bit(n):
    """a normal of odd length: which single bit, turned back, gives it length 1 again?"""
    for c in range(3):
        u = struct.unpack("<I", np.float32(n[c]).tobytes())[0]
        for bit in range(32):
            x = struct.unpack("<f", struct.pack("<I", u ^ (1 << bit)))[0]
            m = [float(v) for v in n]
            m[c] = x
            if x == x and abs(x) < 2 and abs(sum(v * v for v in m) ** .5 - 1) < 1e-5:
                return f"bit {bit} of {'xyz'[c]}"
    return None


def check_glb(b, say):
    """-> text, [(name, points, uv, triangles)], [(name, jpg)]"""
    if len(b) < 20 or bytes(b[:4]) != b"glTF":
        raise Bad("not a glb")
    if struct.unpack("<I", b[8:12])[0] != len(b):
        raise Bad(f"{len(b)} bytes long, its own header says {struct.unpack('<I', b[8:12])[0]}")
    q = struct.unpack("<I", b[12:16])[0]
    j = json.loads(bytes(b[20:20 + q]))
    data = b[28 + q:]
    if j.get("extensionsRequired"):
        say(f"needs {j['extensionsRequired']}, meshes may not be readable here")
    kinds = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
    width = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT2=4, MAT3=9, MAT4=16)
    views, accessors, meshes, pictures, done = j.get("bufferViews", []), j.get("accessors", []), [], [], set()

    def get(i):
        a = accessors[i]
        if "bufferView" not in a:
            return None
        v, t, c = views[a["bufferView"]], np.dtype(kinds[a["componentType"]]), width[a["type"]]
        w, start = t.itemsize * c, v.get("byteOffset", 0) + a.get("byteOffset", 0)
        step = v.get("byteStride", w)
        if start + step * (a["count"] - 1) + w > len(data):
            raise Bad(f"accessor {i} runs beyond the end")
        if step == w:
            return np.frombuffer(data, t, a["count"] * c, start).reshape(-1, c)
        raw = np.frombuffer(data, "u1", step * (a["count"] - 1) + w, start)
        return np.lib.stride_tricks.as_strided(raw, (a["count"], w), (step, 1)).copy().view(t).reshape(-1, c)

    names = {n["mesh"]: n.get("name", "?") for n in j.get("nodes", []) if "mesh" in n}
    lo, hi, count = np.full(3, np.inf), np.full(3, -np.inf), 0
    for mi, mesh in enumerate(j.get("meshes", [])):
        name = names.get(mi, mesh.get("name", "?"))
        for prim in mesh["primitives"]:
            a, p = prim["attributes"], get(prim["attributes"]["POSITION"])
            if p is None:
                continue
            for key, i in a.items():
                v = get(i)
                if v is None or i in done or v.dtype.kind != "f":
                    continue
                done.add(i)
                bad = ~np.isfinite(v).all(1)
                if bad.any():
                    raise Bad(f"{name} {key}: {int(bad.sum())} entries are not numbers, first at {int(np.flatnonzero(bad)[0])}")
                limit = FAR if key == "POSITION" else 200 if key.startswith("TEXCOORD") else 4
                if len(v) and np.abs(v).max() > limit and not key.startswith("_"):
                    raise Bad(f"{name} {key}: absurd number {v.flat[int(np.abs(v).argmax())]:.6g} at {int(np.abs(v).max(1).argmax())}")
                if key == "POSITION" and "min" in accessors[i]:
                    d = max(np.abs(np.array(accessors[i]["min"]) - v.min(0)).max(), np.abs(np.array(accessors[i]["max"]) - v.max(0)).max())
                    if d > 1e-3 * max(1, float(np.ptp(v, axis=0).max())):
                        raise Bad(f"{name}: real bounds {v.min(0).round(4).tolist()} {v.max(0).round(4).tolist()}, stored {accessors[i]['min']} {accessors[i]['max']}")
                if key == "NORMAL":
                    l = np.linalg.norm(v, axis=1)
                    zero, odd = int((l < 1e-6).sum()), np.flatnonzero((np.abs(l - 1) > .004) & (l >= 1e-6))
                    which = [flipped_bit(v[k]) for k in odd] if 0 < len(odd) <= 5 and len(v) > 200 else []
                    if which and all(which):
                        raise Bad(f"{name}: flipped bit in the normal of point {int(odd[0])} ({which[0]}, length {l[odd[0]]:.3f})")
                    if len(odd):
                        say(f"{name}: {len(odd)} normals of odd length ({l[odd].min():.3g} to {l[odd].max():.3g})")
                    if zero:
                        say(f"{name}: {zero} normals of length 0")
            t = get(prim["indices"]).ravel() if "indices" in prim else np.arange(len(p))
            if len(t) and int(t.max()) >= len(p):
                raise Bad(f"{name}: triangle number {int(t.max())}, but the mesh has {len(p)} points")
            if prim.get("mode", 4) != 4 or not len(p):
                continue
            t = t[:len(t) // 3 * 3].reshape(-1, 3).astype(np.int64)
            count += len(t)
            lo, hi = np.minimum(lo, p.min(0)), np.maximum(hi, p.max(0))
            lonely(p, t, lambda x: say(f"{name}: {x}"))
            uv = get(a["TEXCOORD_0"]) if "TEXCOORD_0" in a else None
            meshes.append((name, p, uv if uv is not None and uv.dtype.kind == "f" else None, t))
    for i, img in enumerate(j.get("images", [])):
        if "bufferView" in img:
            v = views[img["bufferView"]]
            x = data[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]]
            if img.get("mimeType") == "image/jpeg":
                pictures.append((str(img.get("name", i)), x))
            elif img.get("mimeType") == "image/png":
                try:
                    check_png(x)
                except Bad as e:
                    raise Bad(f"picture {img.get('name', i)} inside: {e}")
    return f"{count} triangles, {np.round(hi - lo, 2).tolist() if count else 'no mesh'}", meshes, pictures


# ------------------------------------------------------------------ fbx
def check_fbx(b):
    """-> text, [{"Vertices", "PolygonVertexIndex", "UV", "UVIndex"}]"""
    if bytes(b[:18]) != b"Kaydara FBX Binary":
        raise Bad("not a binary fbx")
    head = struct.Struct("<QQQB" if struct.unpack("<I", b[23:27])[0] >= 7500 else "<IIIB")
    plain, packed = {b"Y": 2, b"C": 1, b"I": 4, b"F": 4, b"D": 8, b"L": 8}, {b"f": "<f4", b"d": "<f8", b"l": "<i8", b"i": "<i4", b"b": "i1"}
    arrays, geo, stack = 0, [], [(27, len(b), None)]
    while stack:
        i, end, g = stack.pop()
        while i + head.size <= end:
            e, n, _, nl = head.unpack(b[i:i + head.size])
            if e == 0:
                break
            if e > len(b) or e <= i:
                raise Bad(f"node at byte {i} ends at {e}, the file has {len(b)}")
            k = i + head.size
            name = bytes(b[k:k + nl]).decode("latin1")
            k += nl
            here = g
            if name == "Geometry":
                here = {}
                geo.append(here)
            for _ in range(n):
                t = bytes(b[k:k + 1])
                k += 1
                if t in plain:
                    k += plain[t]
                elif t in (b"S", b"R"):
                    k += 4 + struct.unpack("<I", b[k:k + 4])[0]
                elif t in packed:
                    c, zipped, size = struct.unpack("<III", b[k:k + 12])
                    k += 12
                    raw = b[k:k + size] if zipped else b[k:k + c * np.dtype(packed[t]).itemsize]
                    k += len(raw)
                    arrays += 1
                    if zipped:
                        try:
                            raw = zlib.decompress(raw)
                        except zlib.error as x:
                            raise Bad(f"{name} at byte {k - size}: packed array is broken ({x})")
                    v = np.frombuffer(raw, packed[t])
                    if len(v) != c:
                        raise Bad(f"{name}: {len(v)} entries, its header says {c}")
                    if v.dtype.kind == "f" and c and (not np.isfinite(v).all() or np.abs(v).max() > 1e7):
                        raise Bad(f"{name}: absurd numbers")
                    if here is not None and name in ("Vertices", "PolygonVertexIndex", "UV", "UVIndex") and name not in here:
                        here[name] = v
                else:
                    raise Bad(f"{name}: unknown property {t!r} at byte {k - 1}")
            if k > e:
                raise Bad(f"node {name} at byte {i} is longer than its end")
            if k < e:
                stack.append((k, e, here))
            i = e
    geo = [g for g in geo if "Vertices" in g and "PolygonVertexIndex" in g]
    for g in geo:
        c = g["PolygonVertexIndex"]
        if len(c) and int(np.where(c < 0, ~c, c).max()) >= len(g["Vertices"]) // 3:
            raise Bad("a corner points beyond the points of its mesh")
    return f"{len(geo)} meshes, {arrays} arrays", geo


def twins(a_, geo, say):
    """every point of the glb must have its twin in the fbx, at the same place in space and in the texture"""
    if not a_ or not geo:
        return
    a = np.concatenate([p for _, p, _, _ in a_]).astype(float)
    b = np.concatenate([g["Vertices"].reshape(-1, 3) for g in geo]).astype(float)
    size, best = float(np.linalg.norm(np.ptp(a, axis=0))), None
    turns = (lambda p: np.stack([p[:, 0], p[:, 2], -p[:, 1]], 1), lambda p: np.stack([-p[:, 0], p[:, 2], p[:, 1]], 1), lambda p: p)
    for scale in (1., .01, 100.):
        for turn in turns:
            q = turn(b * scale)
            e = np.abs(q.min(0) - a.min(0)).max() + np.abs(q.max(0) - a.max(0)).max()
            if best is None or e < best[0]:
                best = (e, q)
    if best[0] > .03 * size:
        say("glb and fbx were not compared, their points do not lie on each other")
        return
    q, names = best[1], np.repeat([n for n, _, _, _ in a_], [len(p) for _, p, _, _ in a_])
    d = cKDTree(q).query(a, workers=2)[0]
    w = np.flatnonzero(d > max(2e-4 * size, 2e-5))
    if len(w) > .01 * len(a):
        say(f"glb and fbx are not the same mesh: {len(w)} of {len(a)} points differ")
        return
    if len(w):
        raise Bad(f"{len(w)} point(s) of the glb have no twin in the fbx, first in {names[w[0]]} at {a[w[0]].round(4).tolist()}, {d[w[0]]:.4f} away")
    if any(u is None for _, _, u, _ in a_) or not all("UV" in g and "UVIndex" in g and len(g["UVIndex"]) == len(g["PolygonVertexIndex"]) for g in geo):
        return
    c, start = [], 0
    for g in geo:
        i = g["PolygonVertexIndex"]
        n = len(g["Vertices"]) // 3
        c.append(np.c_[q[start:start + n][np.where(i < 0, ~i, i)] / size, g["UV"].reshape(-1, 2)[g["UVIndex"]]])
        start += n
    tree, u = cKDTree(np.concatenate(c)), np.concatenate([u for _, _, u, _ in a_]).astype(float)
    d = min((tree.query(np.c_[a / size, x], workers=2)[0] for x in (np.c_[u[:, 0], 1 - u[:, 1]], u)), key=np.median)
    w = np.flatnonzero(d > 3e-4)
    if len(w) > .01 * len(a):
        say(f"places in the texture differ between glb and fbx at {len(w)} of {len(a)} points")
    elif len(w):
        raise Bad(f"{len(w)} place(s) in the texture have no twin in the fbx, first in {names[w[0]]} at {a[w[0]].round(4).tolist()}")


# ------------------------------------------------------------------ folder
def check(folder, age):
    bad, look, glbs, fbxs, n = [], [], {}, {}, 0
    for f in sorted(os.listdir(folder)):
        path = os.path.join(folder, f)
        kind = f.rsplit(".", 1)[-1].lower()
        if not os.path.isfile(path) or kind not in ("png", "glb", "fbx", "json"):
            continue
        n += 1
        say = lambda x, f=f: look.append(f"{f}: {x}")
        if time.time() - os.path.getmtime(path) < age:
            say("written just now, check again")
            continue
        try:
            if not os.path.getsize(path):
                raise Bad("empty")
            b, text = memoryview(np.memmap(path, np.uint8, "r")), ""
            if kind == "png":
                text = check_png(b)
            elif kind == "glb":
                text, meshes, pictures = check_glb(b, say)
                compare_jpgs(pictures, folder, say)
                if sum(len(t) for *_, t in meshes) < 500000:
                    glbs[f[:-4]] = meshes
            elif kind == "fbx":
                text, fbxs[f[:-4]] = check_fbx(b)
            else:
                json.loads(bytes(b).decode("utf8"))
            print("  ok  ", f, text)
        except Bad as x:
            bad.append(f"{f}: {x}")
        except (struct.error, ValueError, KeyError, IndexError, UnicodeDecodeError) as x:
            bad.append(f"{f}: cannot be read ({type(x).__name__}: {str(x)[:160]})")
    for k in glbs.keys() & fbxs.keys():
        try:
            twins(glbs[k], fbxs[k], lambda x: look.append(f"{k}: {x}"))
        except Bad as x:
            bad.append(f"{k}.glb: {x}")
    for word, lines in (("look", look), ("BAD ", bad)):
        for x in lines:
            print(f"  {word} {x}")
    print(f"{folder}: " + (f"{len(bad)} BAD of {n} files, export them again" if bad else f"{n} files, all whole" if n else "nothing to check") + (f", {len(look)} place(s) to look at" if look else ""))
    return bool(bad) or not n


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("folder", nargs="+"); a.add_argument("--tree", action="store_true"); a.add_argument("--age", type=float, default=5)
    o = a.parse_args()
    todo = []
    for f in o.folder:
        if not os.path.isdir(f):
            print(f"ERROR: {f} is no folder", file=sys.stderr)
            sys.exit(2)
        todo += [d for d, _, files in os.walk(f) if any(x.lower().endswith((".glb", ".fbx")) for x in files)] if o.tree else [f]
    sys.exit(1 if sum([check(d, o.age) for d in todo]) else 0)


if __name__ == "__main__":
    main()
