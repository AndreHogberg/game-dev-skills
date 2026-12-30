"""look.py MODEL.glb OUT.png [camera ...]     pictures of a model in seconds, without Blender. For every round of the work; the final judgement belongs in the engine.

    python look.py sculpt.glb clay.png                                   front, 35 degrees, left, back and the view of the game camera
    python look.py sculpt.glb face.png 0,0,0,-.2,1.6,.4 35,10,0,-.2,1.6,.4     camera = yaw,pitch or yaw,pitch,x,y,z,size (middle and metres shown)
    python look.py low.glb game.png --camera 50,15,36,1080 --floor 6b6258     as the game shows it, too: degrees down, distance, vertical field of view, lines of the picture
    python look.py low.glb a.png --beside views.json                     every painting beside the model in the same frame
    python look.py low.glb a.png --color BC.png --normal N.png --orm ORM.png     with these maps instead of those inside the file (normal map with green up)
    python look.py low.glb face.png --face --camera 50,15,36,1080        the head large: front, half, side, AND from the game's angle. A smile from the front can be a worried face from above
    --clay      grey even when the file has colours         --flat   the plain material colours         --wire   the edges of the triangles on top: rows of points can only be judged so
Bright pink = the inside of a face: nothing may be pink except openings that are meant to be open.
No perspective, two lights, no shadows between parts: forms, colours and outlines can be judged here, the mood cannot.
Needs numpy, numba, opencv-python."""
import argparse
import re
import sys

sys.dont_write_bytecode = True
import cv2
import numpy as np

from common import GAME, camera, corner_mix, game_camera, load_views, merge, norm, read_glb, shot, stop, vertex_normals


def tangents(p):
    v, uv, f = p.v.astype(float), p.uv.astype(float), p.f
    e1, e2 = v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]
    a, b = uv[f[:, 1]] - uv[f[:, 0]], uv[f[:, 2]] - uv[f[:, 0]]
    r = a[:, 0] * b[:, 1] - b[:, 0] * a[:, 1]
    s = np.where(r < 0, -1., 1.)
    return norm((e1 * b[:, 1:] - e2 * a[:, 1:]) * s[:, None]), s


def sample(img, uv):
    h, w = img.shape[:2]
    x, y = (uv[:, 0] * w - .5).astype(np.float32), ((1 - uv[:, 1]) * h - .5).astype(np.float32)
    return np.concatenate([cv2.remap(img, x[i:i + 30000][None], y[i:i + 30000][None], cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)[0] for i in range(0, len(x), 30000)])


def render(p, n, yaw, pitch, middle, size, px, maps=None, back=(.24, .25, .27), mode="clay", tan=None, wire=False):
    """-> picture 0..1 (px, px, 3), mask"""
    d, r, u = camera(yaw, pitch)
    s = 2
    tri, z, bar = shot(p, yaw, pitch, middle, size, px * s)
    m = tri >= 0
    out = np.empty((px * s, px * s, 3), np.float32)
    out[:] = back
    if not m.any():
        return cv2.resize(out, (px, px), interpolation=cv2.INTER_AREA), m[::s, ::s]
    t = tri[m]
    v = p.v.astype(float)
    g = norm(np.cross(v[p.f[t, 1]] - v[p.f[t, 0]], v[p.f[t, 2]] - v[p.f[t, 0]]))
    nn = norm(corner_mix(n, p.f, tri, bar))
    rough, metal, ao = np.full(len(t), .7), np.zeros(len(t)), np.ones(len(t))
    if maps:
        uv = corner_mix(p.uv, p.f, tri, bar)
        if "normal" in maps and tan is not None:
            q = sample(maps["normal"], uv) * 2 - 1
            a = tan[0][t]
            a = norm(a - nn * (a * nn).sum(1)[:, None])
            nn = norm(a * q[:, :1] + np.cross(nn, a) * tan[1][t][:, None] * q[:, 1:2] + nn * q[:, 2:])
        if "orm" in maps:
            ao, rough, metal = sample(maps["orm"], uv).T
    if mode == "clay":
        base = np.full((len(t), 3), .52)
    elif mode == "flat" or not maps or "color" not in maps:
        base = np.array([c for _, c in p.mats])[p.mat[t]] ** 2.2
    else:
        base = sample(maps["color"], uv) ** 2.2
    key, fill = norm(d * .55 + u * .75 - r * .45), norm(d * .4 + r * .9 + u * .2)
    light = np.clip(nn @ key, 0, 1)[:, None] * [1.45, 1.38, 1.27] + np.clip(nn @ fill, 0, 1)[:, None] * [.32, .35, .4]
    sky = (.30 + .14 * nn[:, 2])[:, None] * ao[:, None]
    e = np.where(m, z, 0).astype(np.float32)
    w = m.astype(np.float32)
    o = np.zeros_like(e)
    for k in (5 * s, 16 * s):                                                      # cheap occlusion: what lies deeper than its surroundings gets darker
        b = cv2.GaussianBlur(e, (0, 0), k) / np.maximum(cv2.GaussianBlur(w, (0, 0), k), 1e-3)
        o += np.clip((b - e) / (size / (px * s) * k * 1.2), 0, 1) * .3
    shade = (1 - o[m])[:, None]
    h = norm(key + d)
    gloss = np.clip(nn @ h, 0, 1) ** (2 / np.maximum(rough, .2) ** 4) * .25 / np.maximum(rough, .2) ** 2
    spec = (.04 * (1 - metal) + metal)[:, None] * (1 + (base - 1) * metal[:, None])
    c = base * (1 - metal[:, None] * .45) * (light + sky) * shade + spec * gloss[:, None] * 1.2
    if maps and "emissive" in maps:
        c = c + sample(maps["emissive"], uv) ** 2.2
    c = np.clip(c, 0, 1) ** (1 / 2.2)
    c[g @ d < -.02] = (1., .1, .7)
    if wire:                                                                       # distance of the pixel to the nearest edge, in pixels: hidden edges stay hidden
        q = np.stack([v @ r, v @ u], 1)[p.f[t]] * (px * s / size)
        side = np.linalg.norm(q[:, [2, 0, 1]] - q[:, [1, 2, 0]], axis=2)           # the edge opposite of each corner
        a = np.abs((q[:, 1, 0] - q[:, 0, 0]) * (q[:, 2, 1] - q[:, 0, 1]) - (q[:, 2, 0] - q[:, 0, 0]) * (q[:, 1, 1] - q[:, 0, 1]))
        b = np.c_[bar[m], 1 - bar[m].sum(1)]
        far = (b * a[:, None] / np.maximum(side, 1e-6)).min(1)
        c = c * np.clip(.15 + far / (.75 * s), .15, 1)[:, None]
    out[m] = c
    return cv2.resize(out, (px, px), interpolation=cv2.INTER_AREA), cv2.resize(w, (px, px), interpolation=cv2.INTER_AREA) > .5


def label(img, text):
    img = (np.clip(img, 0, 1) * 255).astype(np.uint8).copy()
    for c, x, y in (((0, 0, 0), 11, 25), ((0, 0, 0), 9, 23), ((255, 255, 255), 10, 24)):
        cv2.putText(img, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, .6, c, 1, cv2.LINE_AA)
    return img


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("model"); a.add_argument("out"); a.add_argument("cams", nargs="*")
    a.add_argument("--px", type=int, default=700); a.add_argument("--cols", type=int, default=0)
    a.add_argument("--beside"); a.add_argument("--camera"); a.add_argument("--floor", default="6b6258")
    a.add_argument("--color"); a.add_argument("--normal"); a.add_argument("--orm"); a.add_argument("--emissive")
    a.add_argument("--clay", action="store_true"); a.add_argument("--flat", action="store_true"); a.add_argument("--wire", action="store_true")
    a.add_argument("--face", nargs="?", const="^head", help="regular expression for the part that is the head (default ^head)")
    a.add_argument("--only", help="regular expression: only parts with such names"); a.add_argument("--without", help="regular expression: leave these parts out")
    o = a.parse_intermixed_args([" " + x if re.match(r"-[\d.]+,", x) else x for x in sys.argv[1:]])          # -90,0 is a camera, not an option
    parts, _, inside = read_glb(o.model)
    if o.only or o.without:
        parts = [p for p in parts if (not o.only or re.search(o.only, p.name)) and not (o.without and re.search(o.without, p.name))]
        if not parts:
            stop("no part is left after --only / --without")
    p = merge(parts)
    maps = {}
    for key in ("color", "normal", "orm", "emissive"):
        file = getattr(o, key)
        q = cv2.imread(file) if file else cv2.imdecode(np.frombuffer(inside[key], np.uint8), 1) if key in inside else None
        if file and q is None:
            stop(f"cannot read {file}")
        if q is not None:
            maps[key] = q[..., ::-1].astype(np.float32) / 255
    if maps and any(q.uv is None for q in parts):
        stop("a part has no UVs, the maps cannot be shown: use --flat or --clay")
    mode = "clay" if o.clay else "flat" if o.flat else "maps" if "color" in maps else "clay"
    n = vertex_normals(p.v, p.f)
    tan = tangents(p) if "normal" in maps else None
    lo, hi = p.v.min(0), p.v.max(0)
    whole = [*((lo + hi) / 2), 1.08 * float((hi - lo).max())]
    floor = tuple(int(o.floor[i:i + 2], 16) / 255 for i in (0, 2, 4))
    pics = []

    def take(cam, back=(.24, .25, .27), px=o.px):
        c = [float(x) for x in cam.split(",")]
        if len(c) not in (2, 6):
            stop(f"camera '{cam}': write yaw,pitch or yaw,pitch,x,y,z,size")
        c = c + whole if len(c) == 2 else c
        return render(p, n, c[0], c[1], c[2:5], c[5], px, maps, back, mode, tan, o.wire)

    if o.beside:
        for v in load_views(o.beside).values():
            q = v.picture().astype(np.float32) / 255
            size = whole[3]
            mid = np.array(whole[:3])
            col, row = v.pixel(mid[None])
            k = o.px * v.mpp / size
            q = np.dstack([q[..., :3] * q[..., 3:], q[..., 3]])
            w = cv2.warpAffine(q, np.array([[k, 0, o.px / 2 - k * col[0]], [0, k, o.px / 2 - k * row[0]]]), (o.px, o.px), flags=cv2.INTER_AREA if k < 1 else cv2.INTER_LINEAR)
            pics += [label(w[..., :3] + (1 - w[..., 3:]) * .24, f"{v.name}: painting"), label(take(f"{v.yaw},{v.pitch}")[0], "model")]
    if o.face:
        q = [w.v for w in parts if re.search(o.face, w.name)]
        if not q:
            stop(f"--face: no part is called '{o.face}'; parts: {', '.join(w.name for w in parts)}")
        a_, b_ = np.concatenate(q).min(0), np.concatenate(q).max(0)
        w = ",".join(f"{x:.4f}" for x in (*((a_ + b_) / 2), 1.12 * float((b_ - a_).max())))
        down = game_camera(o.camera or GAME)[0]
        for y, e in ((0, 0), (35, 5), (90, 0), (0, down), (30, down), (-35, down)):
            pics.append(label(take(f"{y},{e},{w}")[0], f"{y},{e:g}" + ("  the game's angle" if e == down else "")))
        if not o.camera:
            print(f"  the game's angle is taken from the example {GAME}; give yours with --camera")
    for cam in o.cams or ([] if o.beside or o.camera or o.face else ["0,0", "35,10", "90,0", "180,0", "180,53", "0,53"]):
        pics.append(label(take(cam)[0], ",".join(cam.strip().split(",")[:2])))
    if o.camera and not o.face:
        pitch, k = game_camera(o.camera)
        for yaw in (20, 160, 250):                                                 # towards us, away from us, sideways: runners mostly show their back
            size = 1.5 * float((hi - lo).max())
            px = int(round(k * size))
            q, _ = take(f"{yaw},{pitch},{whole[0]},{whole[1]},{whole[2]},{size}", floor, px)
            big = cv2.resize(q, (o.px, o.px), interpolation=cv2.INTER_NEAREST)
            y = o.px - px - 8
            big[y - 2:y + px + 2, 6:px + 10] = 0
            big[y:y + px, 8:8 + px] = q                                            # small one at its real size
            pics.append(label(big, f"game view, yaw {yaw}, {k:.0f} px per metre"))
    cols = o.cols or (len(pics) if len(pics) < 5 else int(np.ceil(len(pics) / 2)))
    pics += [np.zeros_like(pics[0])] * (-len(pics) % cols)
    img = np.concatenate([np.concatenate(pics[i:i + cols], 1) for i in range(0, len(pics), cols)])
    if not cv2.imwrite(o.out, img[..., ::-1]):
        stop(f"cannot write {o.out}")
    print(f"{o.out}: {len(p.f)} triangles, {len(parts)} parts, {hi[2] - lo[2]:.3f} m high")


if __name__ == "__main__":
    main()
