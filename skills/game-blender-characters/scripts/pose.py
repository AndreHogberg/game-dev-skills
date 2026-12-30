"""pose.py MODEL.glb OUTFOLDER     bends the game mesh over its own joints, before anybody has a rig: does the cut hold? Seconds, no Blender.

    python pose.py low.glb poses --pic poses.png --camera 50,15,36,1080
    python pose.py low.glb poses fist wave                        only these. There are: rest step up wave fist
    python pose.py low.glb poses --follow "scarf|bag=spine_02" "coat=cloth"      what a part follows, when its name does not say it

Reads joints of any naming (joints.py), mirrors the left ones, gives every point to the nearest bone, softens the weights over the mesh, writes one .glb per pose and a picture,
and prints per part how much its edges are stretched: "99 % / worst". Then look at the armpits, the elbow, the fist from the inside, the skirt in the step.

A part follows    head, pelvis ...   one bone, stiff          auto    the nearest bones, soft
                  hand               hand and fingers; what lies behind the wrist (a cuff) stays stiff on the forearm
                  cloth              hangs from the pelvis, its hem follows the thighs a little
                  like:body          the weights of the nearest point of another part: a bib, a strap, a collar
Without --follow it goes by the name: rigid_<bone>, plate_*, then the usual words (hat, hair, eyes ... skirt, apron, belt, glove, hand), everything else auto. The table is printed.

To compare with, one friendly, round figure with short arms that moved well: fist 2.6/5.1 in thick gloves, step 1.4/1.5, wave 1.6/3.0 at the armpit. Arms straight up 2.6/4.2, and one could see it.
A test of the mesh, not the final weights: a rigger will do better, but a mesh that tears here tears there. Needs numpy, scipy; the picture also numba, opencv-python."""
import argparse
import os
import re
import sys

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

sys.dont_write_bytecode = True
from common import GAME, Part, game_camera, merge, norm, read_glb, smoothstep, stop, vertex_normals, weld, write_glb
from joints import FINGERS, parents, report, standard

FOUR = FINGERS[1:]
WORDS = (("hand", r"glove|hand|gauntlet|mitten"), ("head", r"head|hair|hat|cap$|cap_|eye|lid|brow|lash|beard|braid|lock|veil|crown|helm|ear|horn|teeth|tongue|jaw|mask|tuft|face"),
         ("cloth", r"skirt|apron|tabard|coat|robe|cloak|cape|tail(?!_)"), ("pelvis", r"belt|pouch|buckle"))
#  bone: where it ends, thickness as a share of the height (only a start, then measured on the mesh)
BONES = dict(pelvis=("spine_01", .13), spine_01=("spine_02", .13), spine_02=("spine_03", .12), spine_03=("neck", .11), spine_04=("neck", .11), spine_05=("neck", .11), neck=("head", .05), head=(None, .11),
             clavicle=("upperarm", .04), upperarm=("lowerarm", .04), lowerarm=("hand", .03), hand=("middle_01", .02), thigh=("calf", .05), calf=("foot", .04), foot=("ball", .035), ball=(None, .03),
             **{f"{f}_0{i}": (f"{f}_0{i + 1}" if i < 3 else None, .011) for f in FINGERS for i in (1, 2, 3)})


def turn(axis, deg):
    a, t = norm(axis), np.radians(deg)
    k = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + np.sin(t) * k + (1 - np.cos(t)) * k @ k


def frame(d, axis):
    """columns: d, axis square to it, third"""
    d = norm(d)
    a = norm(np.asarray(axis, float) - d * (d @ np.asarray(axis, float)))
    return np.stack([d, a, np.cross(d, a)], 1)


def skeleton(points):
    """-> joints, parents; also chains the table does not know (joint_tail_01, joint_tail_02): each hangs on the one before, the first on the nearest known joint"""
    J = standard(points)
    if not J:
        stop("no joints found. pose.py needs empties like joint_upperarm_l or the bones of a rig in the .glb: python joints.py MODEL.glb")
    P = parents(J)
    known = list(J)
    for k in sorted(points):
        m = re.match(r"joint_(.+?)_?(\d+)$", k)
        if m and not standard({k: points[k]}, False):
            b = f"{m[1]}_{int(m[2]) - 1:02d}"
            n = f"{m[1]}_{int(m[2]):02d}"
            J[n] = np.array(points[k], float)
            P[n] = b if b in J else known[int(np.argmin([np.linalg.norm(J[q] - J[n]) for q in known]))]
    return J, P


def segments(J, P, tall):
    out = []
    for k in J:
        s = k[-2:] if k[-2:] in ("_l", "_r") else ""
        if k.startswith("eye"):
            continue
        end, r = BONES.get(k[:-2] if s else k, ("?", .04))
        a = J[k]
        if end == "?":
            c = [q for q in J if P[q] == k]
            b = J[c[0]] if c else a + (a - J[P[k]]) * .8
        elif end and end + s in J:
            b = J[end + s]
        elif end and end in J:
            b = J[end]
        elif k.startswith("spine") or k == "pelvis":
            up = [q for q in ("neck", "head") if q in J]
            b = J[up[0]] if up else a + [0, 0, .1 * tall]
        elif k == "head":
            b = a + [0, 0, .12 * tall]
        elif k[:-2] == "ball":
            b = a + [0, -.045 * tall, 0]
        elif P[k]:
            b = a + (a - J[P[k]]) * .8
        else:
            continue
        if k == "pelvis":
            a = a - [0, 0, .04 * tall]
        if k[:-2] == "clavicle":
            b = a + (b - a) * .8                                               # the shoulder itself belongs to the arm
        out.append((k, a, b, r * tall))
    return out


def nearest(v, seg, rounds=3):
    """number of the bone of every point: distance divided by the thickness of the limb, and the thickness measured on the points themselves"""
    d = np.stack([np.linalg.norm(v - a - np.clip((v - a) @ (b - a) / max((b - a) @ (b - a), 1e-12), 0, 1)[:, None] * (b - a), axis=1) for _, a, b, _ in seg], 1)
    r0 = np.array([q[3] for q in seg])
    r = r0.copy()
    for _ in range(rounds):
        i = np.argmin(d / r, 1)
        for k in range(len(seg)):
            if (i == k).sum() > 8:
                r[k] = np.clip(np.median(d[i == k, k]), .5 * r0[k], 2 * r0[k])
    return np.argmin(d / r, 1)


def edges(p):
    """points at the same place as one -> number of the place, edges between places"""
    w = weld(p.v)
    e = np.unique(np.sort(np.concatenate([w[p.f[:, [0, 1]]], w[p.f[:, [1, 2]]], w[p.f[:, [2, 0]]]]), 1), axis=0)
    return w, e[e[:, 0] != e[:, 1]]


def one_area(p, bone):
    """a thick bone (hip, thigh) also grabs what only hangs near it, a finger tip for example. So every bone keeps its largest connected area and the rest goes to the neighbours on the skin"""
    w, e = edges(p)
    n = w.max() + 1
    lab = np.zeros(n, int); lab[w] = bone
    comp = lambda m: connected_components(coo_matrix((np.ones(m.sum()), (e[m, 0], e[m, 1])), shape=(n, n)), directed=False)[1]
    whole, area = comp(np.ones(len(e), bool)), comp(lab[e[:, 0]] == lab[e[:, 1]])
    size, best = np.bincount(area), {}
    for a, k in zip(*np.unique(area, return_index=True)):
        key = (whole[k], lab[k])                                               # loose pieces are looked at one by one
        if size[a] > size[best.get(key, a)] or key not in best:
            best[key] = a
    lost = np.array([area[i] != best[(whole[i], lab[i])] for i in range(n)])
    while lost.any():
        ok = (lost[e[:, 0]] != lost[e[:, 1]])
        if not ok.any():
            break
        a, b = np.where(lost[e[ok, 0]], e[ok, 0], e[ok, 1]), np.where(lost[e[ok, 0]], e[ok, 1], e[ok, 0])
        lab[a] = lab[b]
        lost[a] = False
    return lab[w]


def soften(p, W, rounds):
    """averages with the neighbours, also across the seams of the texture"""
    w, e = edges(p)
    n = w.max() + 1
    X = np.zeros((n, W.shape[1])); X[w] = W
    deg = np.maximum(np.bincount(e.ravel(), minlength=n), 1)[:, None]
    for _ in range(rounds):
        s = np.zeros_like(X)
        np.add.at(s, e[:, 0], X[e[:, 1]]); np.add.at(s, e[:, 1], X[e[:, 0]])
        X = .5 * X + .5 * s / deg
    return X[w]


def follows(parts, J, rules):
    out = {}
    for p in parts:
        n = p.name.lower()
        for r in rules:
            if re.search(r[0], p.name):
                out[p.name] = r[1]
                break
        else:
            m = re.match(r"rigid_(.+)", n)
            if m and (m[1] in J or m[1] + "_l" in J):
                out[p.name] = m[1]
            elif n.startswith("plate_"):
                out[p.name] = "nearest"
            else:
                out[p.name] = next((b for b, w in WORDS if re.search(w, n)), "auto")
        if out[p.name] == "head" and "head" not in J:
            out[p.name] = "auto"
    return out


def weights(parts, J, P, follow):
    names = list(J)
    at = {k: i for i, k in enumerate(names)}
    tall = float(max(p.v[:, 2].max() for p in parts) - min(p.v[:, 2].min() for p in parts))
    if "head" in J:                                                            # hands alone have no height
        tall = min(tall, 1.35 * J["head"][2]) if J["head"][2] > 0 else tall
    elif "hand_l" in J and "middle_01_l" in J:
        tall = 18 * float(np.linalg.norm(J["middle_01_l"] - J["hand_l"]))
    seg = segments(J, P, tall)
    finger = lambda k: k[:-5] in FINGERS or k[:-2] == "hand"
    apart = any(f == "hand" for f in follow.values())
    out = {}

    def one(n, b):
        W = np.zeros((n, len(names))); W[:, at[b]] = 1
        return W

    def auto(p, use, rounds):
        i = one_area(p, nearest(p.v.astype(float), use))
        W = np.zeros((len(p.v), len(names)))
        W[np.arange(len(p.v)), [at[use[k][0]] for k in i]] = 1
        return soften(p, W, rounds)
    for p in sorted(parts, key=lambda q: follow[q.name].startswith("like:")):
        f, v = follow[p.name], p.v.astype(float)
        s = "_l" if v[:, 0].mean() > 0 else "_r"
        if f == "hand" and "hand" + s in J:
            use = [q for q in seg if finger(q[0]) and q[0].endswith(s)]
            use += [("hand" + s, J["hand" + s], J[f"{g}_01{s}"], .015 * tall) for g in FOUR if f"{g}_01{s}" in J]
            W = auto(p, use, 2)
            if "lowerarm" + s in J:
                d = norm(J["hand" + s] - J["lowerarm" + s])
                t = smoothstep((v - J["hand" + s]) @ d, -.010 * tall, .007 * tall)[:, None]
                W = W * t + one(len(v), "lowerarm" + s) * (1 - t)
        elif f == "cloth" and "thigh_l" in J and "pelvis" in J:
            z0, z1 = J["pelvis"][2] + .07 * tall, J["calf_l"][2] if "calf_l" in J else 0.
            b = "pelvis" if v[:, 2].max() < J["pelvis"][2] + .25 * tall else max((k for k in J if k.startswith("spine")), default="pelvis")
            down = smoothstep(-v[:, 2], -z0, -z1)[:, None] * .62
            side = smoothstep(v[:, 0], -.11 * tall, .11 * tall)[:, None]
            up = smoothstep(v[:, 2], z0, z0 + .08 * tall)[:, None]
            W = (one(len(v), "pelvis") * (1 - up) + one(len(v), b) * up) * (1 - down) + down * (side * one(len(v), "thigh_l") + (1 - side) * one(len(v), "thigh_r"))
        elif f.startswith("like:") and any(q.name == f[5:] for q in parts):
            b = next(q for q in parts if q.name == f[5:])
            W = out[b.name][cKDTree(b.v).query(v)[1]]
        elif f in J:
            W = one(len(v), f)
        elif f + s in J:
            W = one(len(v), f + s)
        elif f == "nearest":
            i = nearest(v, seg, 0)
            W = one(len(v), seg[np.bincount(i).argmax()][0])
        elif f in ("auto", "hand", "cloth"):
            W = auto(p, [q for q in seg if not (apart and finger(q[0]))] or seg, 5 if len(v) > 300 else 3)
        else:
            stop(f"--follow: '{f}' for part {p.name} is no joint of this model and none of hand, cloth, auto, like:<part>; joints: {', '.join(names)}")
        out[p.name] = W
    return out, names


# ------------------------------------------------------------------ poses: {bone: local 3 x 3 rotation, in the axes of the resting figure}
def fingers(J, s, bend, spread=0., thumb=(0, 0, 0)):
    """bend: angles of the three joints of each finger against a straight hand, whatever the rest pose is"""
    if any(f"{f}_0{i}{s}" not in J for f in FOUR for i in (1, 2, 3)):
        return {}
    h = J["hand" + s]
    x = norm((J["middle_01" + s] + J["ring_01" + s]) / 2 - h)
    y = J["index_01" + s] - J["pinky_01" + s]
    y = norm(y - x * (x @ y))
    z = np.cross(x, y) * (1 if s == "_r" else -1)                              # the back of the hand, on both sides
    out = {}
    for f, k in zip(FOUR, (1.5, .5, -.5, -1.5)):
        p = [J[f"{f}_0{i}{s}"] for i in (1, 2, 3)]
        d = [norm(p[1] - p[0]), norm(p[2] - p[1])]
        hinge = norm(np.cross(d[0], -z) if abs(d[0] @ z) < .95 else -y)       # turning about it by a positive angle brings the finger to the palm
        now = [np.degrees(np.arcsin(np.clip(-d[0] @ z, -1, 1))), np.degrees(np.arctan2(np.cross(d[0], d[1]) @ hinge, d[0] @ d[1]))]
        now.append(.6 * now[1])
        side = turn(z, spread * k * (1 if s == "_r" else -1))
        for i in (0, 1, 2):
            out[f"{f}_0{i + 1}{s}"] = (side if i == 0 else np.eye(3)) @ turn(hinge, bend[i] - now[i])
    if f"thumb_03{s}" in J and any(thumb):
        U = np.linalg.norm((J["middle_01" + s] + J["ring_01" + s]) / 2 - h)
        t = J["thumb_03" + s] - J["thumb_01" + s]
        a = norm(np.cross(t, U * (.575 * x - .14 * y - .46 * z)))
        for i in (0, 1, 2):
            out[f"thumb_0{i + 1}{s}"] = turn(a, thumb[i])
    return out


def poses(J):
    out = dict(rest={})
    X, Y = np.array([1., 0, 0]), np.array([0, 1., 0])
    sides = [("_l", 1), ("_r", -1)]
    arm = lambda s: f"upperarm{s}" in J and f"lowerarm{s}" in J and f"hand{s}" in J
    flat, fist = lambda s: fingers(J, s, (-2, 2, 1), 4, (-14, -6, -4)), lambda s: fingers(J, s, (70, 98, 59), -1.5, (34, 30, 34))

    def lift(s, m, to):
        """arm sideways to so many degrees above hanging down"""
        d = J["lowerarm" + s] - J["upperarm" + s]
        now = np.degrees(np.arctan2(d[0] * m, -d[2]))
        return turn(Y, -m * (to(now) - now))
    if "thigh_l" in J:
        p = {k: turn(X, a) for k, a in dict(thigh_l=-24, calf_l=10, thigh_r=22, calf_r=22, foot_r=10, spine_01=4).items() if k in J}
        for s, m in sides:
            if arm(s):
                p["upperarm" + s] = turn(X, 20 * m) @ lift(s, m, lambda a: min(max(a - 14, 15), 40))
                hinge = norm(np.cross(J["lowerarm" + s] - J["upperarm" + s], -Y))
                p["lowerarm" + s] = turn(hinge, 24 - 6 * m)
        out["step"] = p
    if arm("_l"):
        p = {}
        for s, m in sides:
            c = 18 if "clavicle" + s in J else 0
            if c:
                p["clavicle" + s] = turn(Y, -m * c)
            p["upperarm" + s] = turn(Y, m * c) @ lift(s, m, lambda a: 163)
            p.update(flat(s))
        out["up"] = p
        # wave: upper arm level, forearm up, palm to the front. The elbow is a hinge: its axis has to come along, or the sleeve is wrung out
        s, u, f = "_l", J["lowerarm_l"] - J["upperarm_l"], J["hand_l"] - J["lowerarm_l"]
        c = turn(Y, -10) if "clavicle_l" in J else np.eye(3)
        u1, f1 = norm([.90, -.30, -.18]), norm([.16, -.22, .96])
        R = frame(u1, np.cross(u1, f1)) @ frame(u, np.cross(u, -Y)).T
        f_now = R @ norm(f)
        a = np.cross(u1, f1)
        Q = turn(a, np.degrees(np.arctan2(np.cross(f_now, f1) @ norm(a), f_now @ f1))) @ R
        p = {"clavicle_l": c, "upperarm_l": c.T @ R, "head": turn(Y, 5)}
        if "index_01_l" in J and "pinky_01_l" in J:
            palm = np.cross(J["middle_01_l"] - J["hand_l"], J["index_01_l"] - J["pinky_01_l"])
            q = Q @ norm(palm)
            q, want = norm(q - f1 * (q @ f1)), norm(-Y - f1 * (-Y @ f1))
            w = float(np.degrees(np.arctan2(np.cross(q, want) @ f1, q @ want)))
            T1, T2 = turn(f1, .6 * w), turn(f1, w)                             # the forearm takes more than half of the twist, as the two bones in it do
            p["lowerarm_l"], p["hand_l"] = R.T @ T1 @ Q, (T1 @ Q).T @ T2 @ Q
        else:
            p["lowerarm_l"] = R.T @ Q
        p.update(flat("_l"))
        out["wave"] = {k: v for k, v in p.items() if k in J}
    p = {**fist("_l"), **fist("_r")}
    if p:
        out["fist"] = p
    return out


def bend(J, P, pose):
    G = {}

    def get(k):
        if k not in G:
            m = np.eye(4)
            m[:3, :3] = pose.get(k, np.eye(3))
            m[:3, 3] = J[k] - m[:3, :3] @ J[k]
            G[k] = m if P[k] is None else get(P[k]) @ m
        return G[k]
    for k in J:
        get(k)
    return G


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("model"); a.add_argument("out"); a.add_argument("poses", nargs="*")
    a.add_argument("--follow", nargs="*", default=[], metavar="REGEX=WHAT"); a.add_argument("--pic"); a.add_argument("--camera", default=GAME); a.add_argument("--px", type=int, default=520)
    o = a.parse_args()
    rules = []
    for q in o.follow:
        if "=" not in q:
            stop(f"--follow {q}: write REGEX=WHAT, for example hat=head")
        rules.append(q.rsplit("=", 1))
    parts, points, images = read_glb(o.model)
    J, P = skeleton(points)
    lines, bad = report(J)
    print("\n".join(lines))
    follow = follows(parts, J, rules)
    W, names = weights(parts, J, P, follow)
    print("FOLLOW " + ", ".join(f"{p.name}: {follow[p.name]}" for p in parts))
    table = poses(J)
    for q in o.poses:
        if q not in table:
            stop(f"pose '{q}' is not possible here; there are: {', '.join(table)}. A pose is left out when its joints are missing")
    os.makedirs(o.out, exist_ok=True)
    pics = {}
    for k, b in images.items():
        pics[k] = os.path.join(o.out, f"_{k}.png")
        with open(pics[k], "wb") as h:
            h.write(b)
    done = {}
    for n in o.poses or table:
        G = bend(J, P, table[n])
        M = np.stack([G[k] for k in names])
        out, tell = [], []
        for p in parts:
            m = np.einsum("nk,kij->nij", W[p.name], M)
            v = np.einsum("nij,nj->ni", m[:, :3, :3], p.v.astype(float)) + m[:, :3, 3]
            out.append(Part(p.name, v, p.f, p.uv, p.mat, p.mats))
            e = np.concatenate([p.f[:, [0, 1]], p.f[:, [1, 2]], p.f[:, [2, 0]]])
            x, y = np.linalg.norm(p.v[e[:, 0]] - p.v[e[:, 1]], axis=1), np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1)
            ok = x > .15 * np.median(x)                                        # the tiny edges of a finger tip say nothing
            q = (y / np.maximum(x, 1e-9))[ok]
            if len(q) and np.percentile(q, 99) > 1.02:
                place = ", ".join(f"{x:.2f}" for x in p.v[e[ok][q.argmax()]].mean(0))
                tell.append(f"{p.name} {np.percentile(q, 99):.2f}/{q.max():.1f} at {place}")
        write_glb(f"{o.out}/{n}.glb", out, {"joint_" + k: (G[k] @ np.r_[J[k], 1])[:3] for k in names}, pics or None)
        print(f"STRETCH {n:5s} " + ("; ".join(tell) or "nothing"))
        done[n] = out
    if o.pic:
        import cv2
        from look import label, render, sample, tangents
        maps = {k: cv2.imread(f)[..., ::-1].astype(np.float32) / 255 for k, f in pics.items()}
        down = game_camera(o.camera)[0]
        rows = []
        for n, out in done.items():
            p = merge(out)
            nn, tan = vertex_normals(p.v, p.f), tangents(p) if "normal" in maps else None
            lo, hi = p.v.min(0), p.v.max(0)
            mid, size = (lo + hi) / 2, 1.05 * float((hi - lo).max())
            rows.append(np.concatenate([label(render(p, nn, y, e, mid, size, o.px, maps, mode="maps" if "color" in maps else "flat", tan=tan)[0], f"{n}  {y},{e:g}")
                                        for y, e in ((0, 0), (60, 5), (180, 0), (20, down))], 1))
        cv2.imwrite(o.pic, np.concatenate(rows)[..., ::-1])
        print(o.pic)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
