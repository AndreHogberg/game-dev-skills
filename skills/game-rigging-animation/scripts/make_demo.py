"""Makes a small figure out of capsules with ten fingers, a stick and a few clips, to try the other scripts on.

  python make_demo.py demo              writes figure.glb, stick.glb, yardstick.glb, webbed.glb, cuts.glb, blade.glb into demo
  python make_demo.py demo --handle 6   the same with a stick 6 cm thick (the good grip is solved anew)

figure.glb     clips thrust_good and thrust_bad; bad has the stick through the belly, the second hand beside
               the stick, one frame with a flipped elbow, and fingers closed by fixed angles
yardstick.glb  six calm clips of the same figure; stands in for a set of clips by real animators
webbed.glb     two faults of the skin that no rest pose shows: webs between the fingers of the right hand, and a left
               sleeve that ends before the hand, so that one looks into an empty tube; clip spread
cuts.glb       for edge.py, with blade.glb: the same blow three times. cut_good, the edge leads; cut_flat, the blade is
               turned by 60 degrees in the hands; cut_flip, it turns over during the blow and hits with the edge again
Worth reading: close_finger, solve_thumb, arm and cut show the order of work described in references/grips.md and
references/arms-and-weapon.md in their smallest form. The hand is a set of constants below: for another hand put its
own numbers there. Needs numpy.
"""
import argparse
import json
import os
import struct

import numpy as np

from rigio import about, angle, matq, swing, turn_of, unit

LEAN = np.radians(22)                       # the shaft lies askew in the palm
SPLAY = np.radians(40)                      # arms of the rest pose, away from hanging down
R_FINGER, PALM = .0085, .012
PHALANX = {"index": (.043, .026, .020), "middle": (.047, .029, .021), "ring": (.043, .027, .020), "pinky": (.034, .020, .018)}
ACROSS = {"index": .030, "middle": .010, "ring": -.010, "pinky": -.029}
THUMB = (.040, .032, .026)
STOPS = (92, 105, 70)                       # how far a finger joint folds


def capsule(a, b, ra, rb=None, n=12, rings=4):
    rb = rb or ra
    a, b = np.array(a, float), np.array(b, float)
    d = unit(b - a) if np.linalg.norm(b - a) > 1e-6 else np.array([0, 1., 0])
    x = unit(np.cross(d, [1, 0, 0] if abs(d[0]) < .8 else [0, 0, 1]))
    y = np.cross(d, x)
    u = np.arange(n) * 2 * np.pi / n
    circle = np.cos(u)[:, None] * x + np.sin(u)[:, None] * y
    V = [a - d * ra]
    for k in range(1, rings + 1):
        w = np.pi / 2 * k / rings
        V += list(a - d * ra * np.cos(w) + circle * ra * np.sin(w))
    for k in range(rings, 0, -1):
        w = np.pi / 2 * k / rings
        V += list(b + d * rb * np.cos(w) + circle * rb * np.sin(w))
    V.append(b + d * rb)
    F, R = [], 2 * rings
    for i in range(n):
        j = (i + 1) % n
        F.append((0, 1 + j, 1 + i))
        for r in range(R - 1):
            p, q = 1 + r * n, 1 + (r + 1) * n
            F += [(p + i, p + j, q + j), (p + i, q + j, q + i)]
        F.append((1 + (R - 1) * n + i, 1 + (R - 1) * n + j, len(V) - 1))
    return np.array(V), np.array(F)


# ------------------------------------------------ the grip, in hand space: x to the knuckles, y to the thumb, z out of the palm
def gap(a, b, r, point, axis, handle):
    """Air between a finger piece a-b of radius r and an endless handle; negative = inside."""
    t = np.linspace(0, 1, 9)[:, None]
    p = np.asarray(a) + (np.asarray(b) - a) * t - point
    return float(np.linalg.norm(p - (p @ axis)[:, None] * axis, axis=1).min() - r - handle)


def bones_of(name, angles):
    at, total, out = np.array([.088, ACROSS[name], 0]), 0.0, []
    for length, deg in zip(PHALANX[name], angles):
        total += np.radians(deg)
        end = at + length * np.array([np.cos(total), 0, np.sin(total)])
        out.append((at, end))
        at = end
    return out


def close_finger(name, point, axis, handle):
    """Close each joint until its own piece touches - from many first positions, and keep the one whose PADS lie on best.
    Closing only once, base first, stops at the first touch near the knuckle and leaves the tip pointing away."""
    def touch(angles, k):
        for deg in np.arange(0, STOPS[k] + 1, 2.0):
            a, b = bones_of(name, angles + [deg])[k]
            if gap(a, b, R_FINGER, point, axis, handle) <= -.0005:
                break
        return deg
    best = (1e9, None)
    first = touch([], 0)
    for less in range(0, 41, 4):
        one = [max(first - less, 0)]
        second = touch(one, 1)
        for less2 in range(0, 41, 4):
            two = one + [max(second - less2, 0)]
            three = two + [touch(two, 2)]
            pads = [abs(gap((a + b) / 2, b, R_FINGER, point, axis, handle)) for a, b in bones_of(name, three)]
            price = pads[0] + pads[1] + 3 * pads[2]
            if price < best[0]:
                best = (price, three)
    return best[1]


def solve_thumb(point, axis, handle):
    """The thumb comes round the other side. It is searched from many directions, or it stops behind the handle."""
    base, best = np.array([.022, .030, .004]), (1e9, None)
    want = np.array([.088, ACROSS["index"], 0]) @ axis
    far = unit(np.array([-.35, 0, 1]) - axis * (np.array([-.35, 0, 1]) @ axis))     # away from the palm, a little to the wrist
    for flat in range(-60, 91, 10):
        for out in range(-10, 91, 10):
            first = about([0, 0, 1], flat) @ about([0, 1, 0], -out)
            d = first[:, 0]
            k = unit(np.cross(d, point + axis * (want - point @ axis) - base))      # it folds towards the handle
            for fold in range(0, 76, 8):
                M = [first, about(k, fold * .8) @ first, about(k, fold * 1.7) @ first]
                p, price = base, 0.0
                for j, length in enumerate(THUMB):
                    q = p + M[j] @ np.array([length, 0, 0])
                    price += 9000 * max(-gap(p, q, R_FINGER + .001, point, axis, handle), 0)
                    a, p = p, q
                pad = (a + p) / 2
                price += 1000 * abs(gap(pad, p, R_FINGER + .001, point, axis, handle)) + 150 * abs(pad @ axis - want)
                off = pad - point
                price += 12 * (1 - unit(off - axis * (off @ axis)) @ far)
                if price < best[0]:
                    best = (price, M)
    return best[1]


def grip(handle):
    axis = np.array([np.sin(LEAN), np.cos(LEAN), 0])
    point = np.array([.058, 0, PALM + handle])
    return dict(axis=axis, point=point, thumb=solve_thumb(point, axis, handle),
                **{f: close_finger(f, point, axis, handle) for f in PHALANX})


# ------------------------------------------------ the figure
def skeleton(palm):
    """palm: middle of the closed hand, in hand space. The bones weapon_r and weapon_l stand there."""
    B = [("pelvis", None, (0, .95, 0)), ("spine", "pelvis", (0, 1.08, 0)), ("chest", "spine", (0, 1.22, 0)),
         ("neck", "chest", (0, 1.47, 0)), ("head", "neck", (0, 1.56, 0))]
    H = {}
    for s, k in (("l", 1), ("r", -1)):
        d = np.array([k * np.sin(SPLAY), -np.cos(SPLAY), 0])
        H[s] = np.stack([d, [0, 0, 1], [-k * np.cos(SPLAY), -np.sin(SPLAY), 0]], 1)
        sh = np.array([k * .185, 1.42, 0])
        el, wr = sh + .29 * d, sh + .55 * d
        B += [("clavicle_" + s, "chest", (k * .03, 1.43, 0)), ("upperarm_" + s, "clavicle_" + s, sh),
              ("forearm_" + s, "upperarm_" + s, el), ("hand_" + s, "forearm_" + s, wr), ("weapon_" + s, "hand_" + s, wr + H[s] @ palm)]
        for f in PHALANX:
            p, up = np.array([.088, ACROSS[f], 0]), "hand_" + s
            for i, length in enumerate(PHALANX[f]):
                B.append((f"{f}_0{i + 1}_{s}", up, wr + H[s] @ p))
                up, p = f"{f}_0{i + 1}_{s}", p + [length, 0, 0]
        p, up = np.array([.022, .030, .004]), "hand_" + s
        for i, length in enumerate(THUMB):
            B.append((f"thumb_0{i + 1}_{s}", up, wr + H[s] @ p))
            up, p = f"thumb_0{i + 1}_{s}", p + [length, 0, 0]
        B += [("thigh_" + s, "pelvis", (k * .10, .92, 0)), ("calf_" + s, "thigh_" + s, (k * .11, .50, .01)),
              ("foot_" + s, "calf_" + s, (k * .12, .08, 0))]
    names = [b[0] for b in B]
    return names, [names.index(b[1]) if b[1] else -1 for b in B], np.array([b[2] for b in B], float), H


def flesh(names, P, H):
    at = {n: P[i] for i, n in enumerate(names)}
    C = [("pelvis", (0, .96, 0), (0, 1.02, 0), .145, .135), ("spine", (0, 1.05, 0), (0, 1.15, 0), .13, .13),
         ("chest", (0, 1.2, 0), (0, 1.34, 0), .14, .13), ("chest", (-.12, 1.40, 0), (.12, 1.40, 0), .07, .07),
         ("neck", (0, 1.44, 0), (0, 1.56, .01), .055, .05), ("head", (0, 1.62, .015), (0, 1.66, .01), .095, .1)]
    for s, k in (("l", 1), ("r", -1)):
        w = at["hand_" + s]
        C += [("upperarm_" + s, at["upperarm_" + s], at["forearm_" + s], .052, .042),
              ("forearm_" + s, at["forearm_" + s], w, .042, .029),
              ("thigh_" + s, at["thigh_" + s], at["calf_" + s], .085, .058),
              ("calf_" + s, at["calf_" + s], at["foot_" + s], .056, .04),
              ("foot_" + s, at["foot_" + s] - [0, .035, .03], at["foot_" + s] + [0, -.05, .15], .043, .03)]
        for f in PHALANX:
            C.append(("hand_" + s, w + H[s] @ [.012, ACROSS[f] * .7, 0], w + H[s] @ [.088, ACROSS[f], 0], .0125, PALM))
        C.append(("hand_" + s, w + H[s] @ [.014, .018, .002], w + H[s] @ [.024, .030, .004], .013, .012))
        for f, L in list(PHALANX.items()) + [("thumb", THUMB)]:
            for i, length in enumerate(L):
                a = at[f"{f}_0{i + 1}_{s}"]
                C.append((f"{f}_0{i + 1}_{s}", a, a + H[s] @ [length, 0, 0], R_FINGER + (.001 if f == "thumb" else 0),) * 1)
    V, F, J, n = [], [], [], 0
    for c in C:
        v, f = capsule(c[1], c[2], c[3], c[4] if len(c) > 4 else None)
        V.append(v)
        F.append(f + n)
        J += [names.index(c[0])] * len(v)
        n += len(v)
    return np.concatenate(V), np.concatenate(F), np.array(J)


# ------------------------------------------------ poses: the stick leads, the arms follow
def upper(d, d1, d2):
    """Turn of the upper arm. Its roll comes from the hinge of the elbow, which folds forwards in the bind pose; the shortest
    turn from d to d1 would spin when the arm goes over the head."""
    n0, n1 = unit(np.cross(d, [0, 0, 1.])), unit(np.cross(d1, d2))
    return np.stack([d1, n1, np.cross(d1, n1)], 1) @ np.stack([d, n0, np.cross(d, n0)])


def arm(S, d, H, G, u, c, last, trunk, roll=0.0, lead=None):
    """Hands on the stick exactly, then price every roll of the fist and every height of the elbow.
    lead: the way of the edge. Then the fist has no roll to choose, its knuckles go where the edge goes."""
    best = (1e9, None)
    base = swing(H @ G["axis"], u)
    side = np.sign(H[0, 0])
    rolls = range(-180, 180, 10)
    if lead is not None:
        k = base @ H[:, 0]
        rolls = [np.degrees(np.arctan2(np.cross(k, lead) @ u, k @ lead - (k @ u) * (lead @ u)))]
    for phi in rolls:
        R = about(u, phi + .01) @ base
        w = c - R @ H @ G["point"]
        n = np.linalg.norm(w - S)
        if not .12 < n < .549:
            continue
        line, x = (w - S) / n, (n * n + .29 ** 2 - .26 ** 2) / (2 * n)
        h = np.sqrt(max(.29 ** 2 - x * x, 0))
        down = unit(np.array([side * .35, -1, -.25]) - line * (np.array([side * .35, -1, -.25]) @ line))
        for psi in range(-60, 61, 15):
            e = S + line * x + h * (about(line, psi) @ down)
            d1, d2 = unit(e - S), unit(w - e)
            Ru = upper(d, d1, d2)
            Rf = swing(d1, d2) @ Ru
            rest = Rf.T @ R
            twist = 2 * np.degrees(np.arctan2(np.array([rest[2, 1] - rest[1, 2], rest[0, 2] - rest[2, 0],
                                                        rest[1, 0] - rest[0, 1]]) @ d, 1 + np.trace(rest)))
            wrist = angle(d2, R @ H[:, 0])
            price = (wrist / 35) ** 2 + (twist / 80) ** 2 + (psi / 60) ** 2 * .3
            for q in (e, (e + w) / 2, w):       # room between arm and trunk, taken as an upright post
                price += (max(0, .20 - ((q[0] - trunk[0]) ** 2 + (q[2] - trunk[2]) ** 2) ** .5) / .03) ** 2
            if last is not None:
                price += (np.linalg.norm(e - last[0]) / .05) ** 2 * .4 + (turn_of(R @ last[1].T) / 25) ** 2 * .4
            if price < best[0]:
                best = (price, (Ru, about(d2, twist / 2) @ Rf, R, e))
    if best[1] is None:
        raise SystemExit("stopped: a hand place is out of reach of the arm; move the stick, not the shoulder")
    Ru, Rf, R, e = best[1]
    if roll:                                # only for the bad clip: the elbow swung to the wrong side
        w, line = c - R @ H @ G["point"], unit(c - R @ H @ G["point"] - S)
        e = S + about(line, roll) @ (e - S)
        Ru = upper(d, unit(e - S), unit(w - e))
        Rf = swing(unit(e - S), unit(w - e)) @ Ru
    return Ru, Rf, R, e


def cut(n=31):
    """Keys of a blow with a blade. The whole blow lies in one plane, from high right to low left; the edge lies in that plane.
    That is decided first. Returned: the keys and the axis the blow turns about."""
    ahead, up = np.array([0, 0, 1.]), unit([-.33, .9, 0])
    #     second, angle of the blade above the way ahead, right hand x y z, chest, hips forward
    K = np.array([(0, 74, 0, 1.17, .45, -22, 0), (.28, 114, -.12, 1.52, .39, -55, -.04), (.36, 117, -.12, 1.53, .39, -55, -.04),
                  (.47, 31, .03, 1.07, .54, 15, .08), (.60, -1, .07, .92, .51, 31, .09), (1, 74, 0, 1.17, .45, -22, 0)])
    t = np.arange(n) / 30
    x = np.stack([np.interp(t, K[:, 0], K[:, j]) for j in range(1, 7)], 1)
    a = np.radians(x[:, :1])
    return np.c_[t, x[:, 1:4], np.cos(a) * ahead + np.sin(a) * up, x[:, 4:]], np.cross(up, ahead)


def clip(sk, G, keys, bad=False, length=1.0, fixed=None, apart=.42, plane=None, turn=None):
    """plane: axis the blow turns about, the edge leads in it. turn: degrees the weapon is turned in the hands, per frame."""
    names, par, P, H = sk
    ix = {n: i for i, n in enumerate(names)}
    n = int(round(length * 30)) + 1
    t = np.arange(n) / 30
    K = np.array([k for k in keys], float)
    x = np.stack([np.interp(t, K[:, 0], K[:, j]) for j in range(1, K.shape[1])], 1)
    for _ in range(3):                      # take the corners out of the straight lines between the keys
        x[1:-1] = (x[:-2] + 2 * x[1:-1] + x[2:]) / 4
    Q, T, last = np.zeros((n, len(names), 4)), np.zeros((n, 3)), {"l": None, "r": None}
    for i in range(n):
        rear, u, yaw, shift = x[i, :3], unit(x[i, 3:6]), x[i, 6], x[i, 7]
        A = np.tile(np.eye(3), (len(names), 1, 1))
        for b, part in (("pelvis", .35), ("spine", .65), ("chest", 1.0), ("neck", .5), ("head", .1)):
            A[ix[b]] = about([0, 1, 0], yaw * part)
        T[i] = P[0] + [0, -.02 - abs(shift) * .12, shift]
        world = {0: T[i]}
        for j in range(1, len(names)):
            if names[j].split("_")[0] in ("clavicle", "upperarm"):
                A[j] = A[ix["chest"]]
            world[j] = world[par[j]] + A[par[j]] @ (P[j] - P[par[j]])
        lead = None if plane is None else np.cross(plane, u)
        for s, c in (("r", rear), ("l", rear + u * apart)):
            off = np.array([.03, .075, .0]) if bad and s == "l" and i > n * .55 else 0
            d = H[s][:, 0]
            flip = 150 if bad and s == "l" and i == int(n * .3) else 0
            res = arm(world[ix["upperarm_" + s]], d, H[s], G, u, c + off, last[s], world[ix["chest"]], flip, lead)
            last[s] = (last[s][0], res[2]) if flip else (res[3], res[2])
            for b, R in zip(("upperarm_", "forearm_", "hand_"), res[:3]):
                A[ix[b + s]] = R
            A[ix["weapon_" + s]] = about(u, 0 if turn is None else turn[i]) @ res[2] @ swing([0, 1, 0], H[s] @ G["axis"])
            bend = np.cross(H[s][:, 0], H[s][:, 2])
            for f in PHALANX:
                total = 0
                for k, deg in enumerate(fixed or G[f]):
                    total += deg
                    A[ix[f"{f}_0{k + 1}_{s}"]] = res[2] @ about(bend, total)
            for k in range(3):
                A[ix[f"thumb_0{k + 1}_{s}"]] = res[2] @ H[s] @ G["thumb"][k] @ H[s].T
        for s in "lr":                      # feet stay, knees give way forwards
            hip = T[i] + A[0] @ (P[ix["thigh_" + s]] - P[0])
            foot = P[ix["foot_" + s]] + [0, 0, .2 if s == "l" else -.2]
            a, b = np.linalg.norm(P[ix["calf_" + s]] - P[ix["thigh_" + s]]), np.linalg.norm(P[ix["foot_" + s]] - P[ix["calf_" + s]])
            m = min(np.linalg.norm(foot - hip), a + b - .001)
            line = unit(foot - hip)
            q = (m * m + a * a - b * b) / (2 * m)
            fwd = unit(np.array([0, 0, 1.]) - line * line[2])
            knee = hip + line * q + fwd * np.sqrt(max(a * a - q * q, 0))
            A[ix["thigh_" + s]] = swing(P[ix["calf_" + s]] - P[ix["thigh_" + s]], knee - hip)
            A[ix["calf_" + s]] = swing(P[ix["foot_" + s]] - P[ix["calf_" + s]], hip + line * m - knee)
        for j in range(len(names)):
            Q[i, j] = matq(A[j] if par[j] < 0 else A[par[j]].T @ A[j])
            if i and Q[i, j] @ Q[i - 1, j] < 0:
                Q[i, j] *= -1
    return t, Q, T


# ------------------------------------------------ writing .glb
class Out:
    def __init__(self):
        self.bin, self.j = b"", dict(asset=dict(version="2.0", generator="make_demo.py"), scene=0, bufferViews=[], accessors=[])

    def acc(self, a, kind, comp):
        a = np.ascontiguousarray(a, {5126: "<f4", 5125: "<u4", 5123: "<u2"}[comp])
        self.j["bufferViews"].append(dict(buffer=0, byteOffset=len(self.bin), byteLength=a.nbytes))
        d = dict(bufferView=len(self.j["bufferViews"]) - 1, componentType=comp, count=len(a), type=kind)
        if kind in ("VEC3", "SCALAR") and comp == 5126:
            f = a.reshape(len(a), -1)
            d.update(min=f.min(0).tolist(), max=f.max(0).tolist())
        self.j["accessors"].append(d)
        self.bin += a.tobytes() + b"\0" * (-a.nbytes % 4)
        return len(self.j["accessors"]) - 1

    def save(self, path):
        self.j["buffers"] = [dict(byteLength=len(self.bin))]
        t = json.dumps(self.j).encode()
        t += b" " * (-len(t) % 4)
        with open(path, "wb") as f:
            f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(t) + len(self.bin)))
            f.write(struct.pack("<I4s", len(t), b"JSON") + t + struct.pack("<I4s", len(self.bin), b"BIN\0") + self.bin)


def spread(sk):
    """Arms down, fingers fan out and close again, the left hand bends out of its sleeve."""
    names, par, P, H = sk
    n = 31
    t = np.arange(n) / 30
    Q, T = np.zeros((n, len(names), 4)), np.repeat(P[:1], n, 0)
    for i in range(n):
        k = np.sin(np.pi * t[i]) ** 2
        A = np.tile(np.eye(3), (len(names), 1, 1))
        for j, name in enumerate(names):
            part, s = name.split("_")[0], name[-1]
            if part in PHALANX:
                fan = {"index": 14, "middle": 4, "ring": -7, "pinky": -20}[part]
                A[j] = about(np.cross(H[s][:, 0], H[s][:, 1]), fan * k) @ about(np.cross(H[s][:, 0], H[s][:, 2]), 12)
            if s == "l" and (part in PHALANX or part in ("hand", "thumb")):
                A[j] = about(H[s][:, 1], 55 * k) @ A[j]
        for j in range(len(names)):
            Q[i, j] = matq(A[j] if par[j] < 0 else A[par[j]].T @ A[j])
            if i and Q[i, j] @ Q[i - 1, j] < 0:
                Q[i, j] *= -1
    return t, Q, T


def bad_skin(names, P, H):
    """Sheets between the fingers of the right hand and an open sleeve on the left forearm."""
    V, F, J = [], [], []
    at = lambda name, x: P[names.index(name)] + H[name[-1]] @ [x, 0, 0]
    order = list(PHALANX)
    for a, b in zip(order, order[1:]):
        for lift, turn in ((.002, -1), (-.002, 1)):         # upper and lower side of the web
            n = len(V)
            for name in (a, b):
                for x in (0, .010, .020, .030):
                    V.append(at(name + "_01_r", x) - H["r"][:, 2] * lift)
                    J.append(names.index(name + "_01_r"))
            for k in range(3):
                F += [f[::turn] for f in ((n + k, n + k + 1, n + k + 5), (n + k, n + k + 5, n + k + 4))]
    d, x, y = H["l"].T
    u, n = np.arange(16) * 2 * np.pi / 16, len(V)
    for out in (-.12, .035):
        V += list(P[names.index("hand_l")] + d * out + (np.cos(u)[:, None] * x + np.sin(u)[:, None] * y) * .058)
        J += [names.index("forearm_l")] * 16
    F += [f for i in range(16) for f in ((n + i, n + (i + 1) % 16, n + 16 + (i + 1) % 16), (n + i, n + 16 + (i + 1) % 16, n + 16 + i))]
    V, F = np.array(V), np.array(F)
    tube = V[F[-1]]                         # turn the tube so that its outside looks outwards
    if np.cross(tube[1] - tube[0], tube[2] - tube[0]) @ (tube.mean(0) - P[names.index("hand_l")] - d * ((tube.mean(0) - P[names.index("hand_l")]) @ d)) < 0:
        F[-32:] = F[-32:, ::-1]
    return V, F, np.array(J)


def write_figure(path, sk, clips, more=None):
    names, par, P, H = sk
    V, F, J = flesh(names, P, H)
    if more:
        V, F, J = np.concatenate([V, more[0]]), np.concatenate([F, more[1] + len(V)]), np.concatenate([J, more[2]])
    o = Out()
    kids = lambda i: [k for k in range(len(names)) if par[k] == i]
    o.j["nodes"] = [dict(name=n, translation=(P[i] - (P[par[i]] if par[i] >= 0 else 0)).tolist(),
                         **({"children": kids(i)} if kids(i) else {})) for i, n in enumerate(names)]
    o.j["nodes"].append(dict(name="body", mesh=0, skin=0))
    o.j["scenes"] = [dict(nodes=[0, len(names)])]
    inv = np.tile(np.eye(4), (len(names), 1, 1))
    inv[:, 3, :3] = -P                      # written column by column, as glTF wants it
    J4, W4 = np.zeros((len(V), 4)), np.zeros((len(V), 4))
    J4[:, 0], W4[:, 0] = J, 1
    o.j["meshes"] = [dict(name="body", primitives=[dict(indices=o.acc(F.reshape(-1, 1), "SCALAR", 5125), attributes=dict(
        POSITION=o.acc(V, "VEC3", 5126), JOINTS_0=o.acc(J4, "VEC4", 5123), WEIGHTS_0=o.acc(W4, "VEC4", 5126)))])]
    o.j["skins"] = [dict(joints=list(range(len(names))), skeleton=0, inverseBindMatrices=o.acc(inv.reshape(-1, 16), "MAT4", 5126))]
    o.j["animations"] = []
    for name, (t, Q, T) in clips.items():
        ti, S, C = o.acc(t[:, None], "SCALAR", 5126), [], []
        for i in range(len(names)):
            S.append(dict(input=ti, output=o.acc(Q[:, i], "VEC4", 5126), interpolation="LINEAR"))
            C.append(dict(sampler=len(S) - 1, target=dict(node=i, path="rotation")))
        S.append(dict(input=ti, output=o.acc(T, "VEC3", 5126), interpolation="LINEAR"))
        C.append(dict(sampler=len(S) - 1, target=dict(node=0, path="translation")))
        o.j["animations"].append(dict(name=name, samplers=S, channels=C))
    o.save(path)


def write_thing(path, name, parts):
    """The thing stands along +Y; its zero point is where the palm closes round it, so it hangs in weapon_r without an offset."""
    off = np.cumsum([0] + [len(v) for v, _ in parts])
    V, F = np.concatenate([v for v, _ in parts]), np.concatenate([f + k for (_, f), k in zip(parts, off)])
    o = Out()
    o.j["nodes"], o.j["scenes"] = [dict(name=name, mesh=0)], [dict(nodes=[0])]
    o.j["meshes"] = [dict(name=name, primitives=[dict(indices=o.acc(F.reshape(-1, 1), "SCALAR", 5125),
                                                          attributes=dict(POSITION=o.acc(V, "VEC3", 5126)))])]
    o.save(path)


def stick(r):
    return [capsule((0, -.45, 0), (0, 1.15, 0), r, n=20), capsule((0, 1.15, 0), (0, 1.38, 0), r * 1.6, .004, n=20)]


def blade(r, G, H):
    """A handle, a guard and 80 cm of blade, 5.5 cm wide and 1 cm thick; the edge looks where the knuckles of hand H look."""
    edge = swing([0, 1, 0], H @ G["axis"]).T @ H[:, 0]
    edge = unit(edge * [1, 0, 1])
    flat = np.cross([0, 1., 0], edge)
    V = [np.array([0, y, 0]) + k for y, w in ((.08, 1), (.78, .85)) for k in (edge * .0275 * w, flat * .005 * w, -edge * .0275 * w, -flat * .005 * w)]
    V = np.array(V + [np.array([0, .88, 0])])
    F = [f for i in range(4) for j in [(i + 1) % 4] for f in ((i, i + 4, j + 4), (i, j + 4, j), (i + 4, 8, j + 4))] + [(0, 1, 2), (0, 2, 3)]
    return [capsule((0, -.23, 0), (0, .06, 0), r, n=20), capsule(edge * -.09 + [0, .075, 0], edge * .09 + [0, .075, 0], .009), (V, np.array(F))]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out")
    ap.add_argument("--handle", type=float, default=3.6, help="thickness of the stick in cm")
    a = ap.parse_args()
    if not 1.5 <= a.handle <= 12:
        raise SystemExit("stopped: --handle is the thickness in cm, 1.5 to 12")
    os.makedirs(a.out, exist_ok=True)
    r = a.handle / 200
    G = grip(r)
    sk = skeleton(G["point"])
    print("grip solved, joints in degrees:", {f: [int(x) for x in G[f]] for f in PHALANX})
    #        time, rear hand x y z,      direction of the stick, chest, hips forward
    thrust = [(0, -.25, 1.00, .02, .16, .14, 1, -38, 0), (.27, -.23, 1.06, -.11, .16, .06, 1, -50, -.05),
              (.36, -.23, 1.07, -.11, .16, .05, 1, -50, -.05), (.47, -.19, 1.15, .14, .12, .05, 1, -26, .10),
              (.57, -.19, 1.15, .14, .12, .05, 1, -26, .10), (1, -.25, 1.00, .02, .16, .14, 1, -38, 0)]
    wrong = [k[:1] + (k[1] + .15,) + k[2:] for k in thrust]
    write_figure(os.path.join(a.out, "figure.glb"), sk,
                 dict(thrust_good=clip(sk, G, thrust), thrust_bad=clip(sk, G, wrong, bad=True, fixed=(82, 86, 62))))
    write_figure(os.path.join(a.out, "webbed.glb"), sk, dict(spread=spread(sk)), bad_skin(sk[0], sk[2], sk[3]))
    write_thing(os.path.join(a.out, "stick.glb"), "stick", stick(r))
    write_thing(os.path.join(a.out, "blade.glb"), "blade", blade(r, G, sk[3]["r"]))
    keys, plane = cut()
    how = dict(apart=-.13, plane=plane)
    over = np.interp(np.arange(31), (9, 12), (0, 180))        # turns over in three frames, as the blow begins
    write_figure(os.path.join(a.out, "cuts.glb"), sk, dict(cut_good=clip(sk, G, keys, **how), cut_flat=clip(sk, G, keys, turn=np.full(31, 60), **how),
                                                           cut_flip=clip(sk, G, keys, turn=over, **how)))
    rng, calm = np.random.default_rng(4), {}
    for i in range(6):
        k = np.array(thrust)
        k[1:-1, 1:4] = k[0, 1:4] + (k[1:-1, 1:4] - k[0, 1:4]) * rng.uniform(.5, 1.0) + rng.normal(0, .004, 3)
        k[:, 7:] *= rng.uniform(.6, 1.0)
        f = rng.uniform(1.0, 1.5)
        k[:, 0] *= f
        calm[f"calm_{i + 1}"] = clip(sk, G, k, length=f)
    write_figure(os.path.join(a.out, "yardstick.glb"), sk, calm)
    print("written:", ", ".join(os.path.join(a.out, f) for f in ("figure.glb", "stick.glb", "yardstick.glb", "webbed.glb",
                                                                      "cuts.glb", "blade.glb")))


if __name__ == "__main__":
    main()
