"""Contact sheet of one clip: nine moments from four cameras at once, how deep weapon and arms are in the body burnt in.

  python clip_sheet.py demo/figure.glb --clip thrust_bad --weapon demo/stick.glb --socket weapon_r --second-hand l --hit 0.47 --out sheet

Writes sheet/sheet.jpg, sheet/hands.jpg, sheet/numbers.json and with --film sheet/film.webp (all frames, twice at speed,
once at a quarter). Every sheet carries name, date and fingerprint of the files it was made from.
Red dots: weapon inside the body. Orange dots: forearm or hand inside the body. Both are drawn through everything, so
that a fault behind the back is seen from every side. The red frame is the worst moment of the whole clip, chosen by the
numbers; a clip without a fault has none.
hands.jpg: both hands large, from the game camera, from the back of the hand, and along the forearm into the sleeve.
RED skin = pulled longer than --pull allows against the bind pose (webs between fingers). MAGENTA = one looks at the
inside of a surface (an empty sleeve, a hole).

--anims FILE        clips from another .glb whose bones have the same names (packs often ship figure and clips apart)
--weapon FILE       a .glb of the weapon, its zero point in the hand; hangs on the bone --socket (default: right hand).
                    One in each hand: --socket weapon_r,weapon_l with one file or with two (a.glb,b.glb).
                    An unskinned mesh below a hand bone is found without this. One that hangs elsewhere in the figure's
                    file (an oar in its lock, a wheel) is measured with --weapon NAME; else it is drawn, not measured
--second-hand l|r   hand that also has to stay on the shaft. Middle of the palm to the weapon is measured for both
                    hands; the hand that carries the weapon shows what a good number is for this figure
--hit SECONDS       moment of contact; the nine moments crowd round it. Without it they are spread evenly
--pitch, --yaw      the game camera: how steeply it looks down (50; 0 = shoulder height, 90 = straight down), and from
                    where (25; 0 = before the face, 90 = the figure's left side, 180 = behind its back)
--near              the frame fits the figure, not a long weapon, which may run out of the picture
--alarm CM          test of the measure: arms and weapon are pushed so far back into the body. With 10 it HAS to turn red
--pull PERCENT      how much longer than in the bind pose an edge of the hand's skin may get, in % of the hand's length (3)
--skip WORDS        meshes that are not solid flesh (cloth, hair, cape), comma separated parts of their names
--every N           measure every Nth frame only; for figures above some 40,000 triangles
--map hand_r=Bone   when the bones are not found by name
Needs numpy and Pillow. What it does not see: references/seeing.md
"""
import argparse
import json
import os

import numpy as np
from PIL import Image, ImageDraw

import rigio as R

COLOR = dict(trunk=(176, 176, 182), head=(196, 186, 176), upperarm_l=(120, 158, 200), forearm_l=(120, 158, 200),
             hand_l=(96, 140, 196), upperarm_r=(206, 164, 116), forearm_r=(206, 164, 116), hand_r=(208, 150, 90))
LEGS = (150, 154, 162)


class Scene:
    def __init__(self, a):
        self.g = R.Glb(a.figure)
        self.b = R.Body(self.g, R.pairs(a.map))
        src = R.Glb(a.anims) if a.anims else None
        if (src or self.g).clips or a.clip:
            self.clip = R.pick((src or self.g).clips, a.clip, a.anims or a.figure)
            self.time, self.W = self.g.play(self.clip, a.fps, src)
        else:                               # a figure without clips: the pose it was saved in
            self.clip, self.time, self.W = "saved pose", np.zeros(1), self.g.world()
        g, b = self.g, self.b
        if not b.skin:
            R.stop(f"{a.figure} holds no skinned mesh; name the file with the figure first and give the clips with --anims")
        skip = [w for w in a.skip.lower().split(",") if w]
        self.solid = [m for m in b.skin if not any(w in m["name"].lower() for w in skip)]
        self.cloth = [m for m in b.skin if any(w in m["name"].lower() for w in skip)]
        self.push = getattr(a, "alarm", 0) / 100
        self.weapon, self.around, self.note = [], [], ""        # (node that carries it, points, triangles); the same for things not measured
        inside = a.weapon if a.weapon in {m["name"] for m in b.rigid} else None
        if a.weapon and not inside:
            files = [R.Glb(p) for p in a.weapon.split(",")]
            keys = (a.socket or g.names[b.bone.get("palm_r") or b.bone["hand_r"]]).split(",")
            files = files * len(keys) if len(files) == 1 else files
            if len(files) != len(keys):
                R.stop(f"{len(files)} weapons, but {len(keys)} bones in --socket")
            for w, key in zip(files, keys):
                if key not in g.names:
                    R.stop(f"--socket {key}: no such bone. Bones: {', '.join(g.names)}")
                self.weapon += [(g.names.index(key), w.bend(m, w.world()[0]), m["F"]) for m in w.meshes]
        for m in b.rigid:
            held = m["name"] == inside if a.weapon else self.hand_of(m["node"])
            if held or not any(w in m["name"].lower() for w in skip):
                (self.weapon if held else self.around).append((m["node"], m["V"], m["F"]))
        if not self.weapon:
            others = sorted({g.names[n] for n, _, _ in self.around})
            self.note = "NO WEAPON MEASURED" + (f": {', '.join(others[:6])} in the file, but not below a hand bone. Name it: --weapon {others[0]}"
                                                if others else ": none in the file, none given with --weapon")
        if self.weapon:
            self.probe = [(n, V, F, *R.sample(V, F, 500)) for n, V, F in self.weapon]
        off = 0
        self.F, self.fpart = [], []
        for m in self.solid:
            own = np.array(b.part)[m["own"]]
            self.F.append(m["F"] + off)
            self.fpart.append(own[m["F"][:, 0]])
            off += len(m["V"])
        self.F, self.fpart = np.concatenate(self.F), np.concatenate(self.fpart)
        self.vown = np.concatenate([m["own"] for m in self.solid])
        self.vpart = np.array(b.part)[self.vown]
        self.isarm, self.varm = (np.isin(x, [p + s for p in ("upperarm_", "forearm_", "hand_") for s in "lr"]) for x in (self.fpart, self.vpart))
        self.palm = {s: R.thin(np.flatnonzero((self.vpart == "hand_" + s) & ~np.isin(self.vown, list(b.which))), 250) for s in "lr"}
        # edges of the hands' skin and their length in the bind pose, the shape before any clip
        bind = np.concatenate([m["V"] * self.size_of(m) for m in self.solid])
        self.edge, self.long, self.hand_m = {}, {}, {}
        for s in "lr":
            H = self.F[(self.vpart[self.F] == "hand_" + s).all(1)]
            E = np.unique(np.sort(np.concatenate([H[:, [0, 1]], H[:, [1, 2]], H[:, [2, 0]]]), 1), axis=0) if len(H) else np.zeros((0, 2), int)
            self.edge[s], self.long[s] = E, np.linalg.norm(bind[E[:, 0]] - bind[E[:, 1]], axis=1)
            p = bind[self.vpart == "hand_" + s]
            self.hand_m[s] = float(np.linalg.norm(p.max(0) - p.min(0))) if len(p) else 0.0
            chain = [b.bone["hand_" + s]] + b.finger.get("middle_" + s, [])
            if len(chain) > 2:
                self.hand_m[s] = float(np.linalg.norm(np.diff(b.rest[chain, :3, 3], axis=0), axis=1).sum()) * 1.12
        self.arm = {s: R.thin(np.flatnonzero(np.isin(self.vpart, ["forearm_" + s, "hand_" + s])), 700) for s in "lr"}

    def hand_of(self, k):
        """l or r when a node hangs below that hand, else nothing."""
        while k >= 0 and k not in (self.b.bone["hand_l"], self.b.bone["hand_r"]):
            k = self.g.parent[k]
        return "" if k < 0 else "l" if k == self.b.bone["hand_l"] else "r"

    def back(self, i):
        """--alarm: how far arms and weapon are pushed back in frame i, against the way the shoulders look."""
        w = self.b.spot(self.W[i], "upperarm_l") - self.b.spot(self.W[i], "upperarm_r")
        return -self.push * R.unit(np.cross(w, [0, 1, 0]))

    def size_of(self, m):
        """The file may keep its points in other units than its bones."""
        a, b = m["V"][m["F"][:, 0]] - m["V"][m["F"][:, 1]], self.g.bend(m, self.b.rest)
        b = b[m["F"][:, 0]] - b[m["F"][:, 1]]
        a = np.linalg.norm(a, axis=1)
        return float(np.median(np.linalg.norm(b, axis=1)[a > 0] / a[a > 0]))

    def pulled(self, V, s):
        """How much longer than in the bind pose each edge of a hand's skin is, in metres."""
        E = self.edge[s]
        return np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1) - self.long[s]

    def finger_of(self, v):
        return self.b.which.get(self.vown[v], "palm").split("_")[0]

    def pose(self, i):
        V = np.concatenate([self.g.bend(m, self.W[i]) for m in self.solid])
        if self.push:
            V[self.varm] += self.back(i)
        return V

    def place(self, i, n, V):
        """Points of a weapon in frame i."""
        return R.Glb.bend(self.g, dict(V=V, node=n), self.W[i]) + (self.back(i) if self.push else 0)

    def everything(self, i):
        """All there is to draw in frame i: points, triangles, a colour for each; and how many triangles are skin or cloth."""
        L = [(self.pose(i), self.F, np.array([COLOR.get(p, LEGS) for p in self.fpart], float))]
        L += [(self.g.bend(m, self.W[i]), m["F"], np.tile([150, 130, 160.0], (len(m["F"]), 1))) for m in self.cloth]
        flesh = sum(len(f) for _, f, _ in L)
        L += [(self.place(i, n, v), f, np.tile([92, 74, 52.0], (len(f), 1))) for n, v, f in self.weapon]
        L += [(R.Glb.bend(self.g, dict(V=v, node=n), self.W[i]), f, np.tile([172, 186, 172.0], (len(f), 1))) for n, v, f in self.around]
        off = np.cumsum([0] + [len(v) for v, _, _ in L])
        return np.concatenate([v for v, _, _ in L]), np.concatenate([f + o for (_, f, _), o in zip(L, off)]), np.concatenate([c for _, _, c in L]), flesh

    def arms_of(self, i):
        """Weapon points and triangles of frame i."""
        P, T = [], []
        for n, V, F, f, bary in self.probe:
            v = self.place(i, n, V)
            P += [R.thin(v, 400), np.einsum("nk,nkj->nj", bary, v[F[f]])]
            T.append(v[F])
        return np.concatenate(P), np.concatenate(T)

    def measure(self, i, a):
        V, out = self.pose(i), dict(frame=int(i), time=round(float(self.time[i]), 3))
        flesh = V[self.F[~self.isarm]]
        parts = self.fpart[~self.isarm]
        red, orange = np.zeros((0, 3)), np.zeros((0, 3))
        if self.weapon:
            P, T = self.arms_of(i)
            d = R.depth(P, flesh)
            k = int(d.argmax())
            out["weapon_in_body_cm"] = round(d[k] * 100, 1)
            if d[k] > 0:
                near = parts[np.linalg.norm(flesh.mean(1) - P[k], axis=1).argmin()]
                out["weapon_in"] = str(near)
            red = P[d > .003]
            arm = V[self.F[self.isarm & ~np.char.startswith(self.fpart.astype(str), "hand")]]
            out["weapon_in_arm_cm"] = round(float(R.depth(P, arm).max()) * 100, 1)
            out["weapon_under_floor_cm"] = round(max(0.0, -float(P[:, 1].min())) * 100, 1)
            for s in "lr":
                if len(self.palm[s]):
                    out[f"palm_{s}_to_weapon_cm"] = round(float(R.distance(V[self.palm[s]].mean(0)[None], T)[0][0]) * 100, 1)
        for s in "lr":
            q = V[self.arm[s]]
            d = R.depth(q, flesh)
            out[f"arm_{s}_in_body_cm"] = round(float(d.max()) * 100, 1)
            orange = np.concatenate([orange, q[d > .003]])
            w, t, f = self.b.joints(self.W[i:i + 1], s)
            if len(self.edge[s]):
                p = self.pulled(V, s)
                k = int(p.argmax())
                out[f"skin_pull_{s}_cm"] = round(max(float(p[k]), 0) * 100, 2)
                out[f"skin_pull_{s}"] = "-".join(sorted({self.finger_of(v) for v in self.edge[s][k]}))
            out[f"wrist_{s}"], out[f"twist_{s}"], out[f"elbow_{s}"] = (int(round(float(x[0]))) for x in (w, t, f))
        return out, red, orange


def fault(n, second=None):
    """One number for how bad a frame is, only to find the worst one."""
    off = 0
    if second and "palm_l_to_weapon_cm" in n and "palm_r_to_weapon_cm" in n:
        off = n[f"palm_{second}_to_weapon_cm"] - n[f"palm_{'r' if second == 'l' else 'l'}_to_weapon_cm"]
    return (n.get("weapon_in_body_cm", 0) + .5 * n.get("weapon_in_arm_cm", 0) + .7 * (n["arm_l_in_body_cm"] + n["arm_r_in_body_cm"])
            + max(0, off - 1) + .1 * sum(max(0, n["wrist_" + s] - 55) for s in "lr"))


def draw(sc, i, cams, box, size, dots):
    """All cameras of one frame side by side."""
    V, F, C, _ = sc.everything(i)
    n = R.unit(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]))
    big, out = size * 2, []
    for cam in cams:
        lo, hi = box[id(cam)]
        zoom = big * .94 / max(hi[0] - lo[0], hi[1] - lo[1])
        mid = (lo + hi) / 2

        def flat(p):
            q = p @ cam.T
            return np.stack([(q[:, 0] - mid[0]) * zoom + big / 2, big / 2 - (q[:, 1] - mid[1]) * zoom, q[:, 2]], 1)
        img, z = np.full((big, big, 3), 232.0), np.full((big, big), -np.inf)
        g = np.array([[x, 0, y] for x in (-6, 6) for y in (-6, 6)], float)
        if cam[2][1] > .05:
            R.raster(img, z, flat(g), np.array([[0, 1, 2], [1, 3, 2]]), np.full((2, 3), 214.0))
        R.raster(img, z, flat(V), F, R.lit(n, C, cam))
        im = Image.fromarray(img.astype("uint8"))
        d = ImageDraw.Draw(im)
        for pts, col in zip(dots, ((225, 20, 20), (240, 140, 0))):
            for x, y, _ in flat(pts) if len(pts) else ():
                d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=col)
        out.append(im.resize((size, size), Image.LANCZOS))
    return out


def hands(sc, i, cam, size, limit):
    """Both hands of a frame large: as the game sees them; the hand alone from its back; and into the sleeve."""
    b, out = sc.b, []
    V, F, C, flesh = sc.everything(i)
    n = R.unit(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]))
    for s in "rl":
        far = sc.pulled(V, s) > limit * sc.hand_m[s] if len(sc.edge[s]) else np.zeros(0, bool)
        bad = set(map(tuple, sc.edge[s][far].tolist()))
        c = C.copy()
        if bad:
            mine = np.flatnonzero(sc.fpart == "hand_" + s)
            c[[k for k in mine if any(tuple(sorted((F[k, x], F[k, (x + 1) % 3]))) in bad for x in range(3))]] = (235, 30, 20)
        mid = V[:len(sc.vown)][sc.vpart == "hand_" + s].mean(0)
        f = b.pointing(sc.W[i], s)
        idx, pin = b.finger.get("index_" + s), b.finger.get("pinky_" + s)
        side = sc.W[i][idx[0], :3, 3] - sc.W[i][pin[0], :3, 3] if idx and pin else np.cross(f, [0, 1, 0]) + 1e-6
        side = R.unit(side - f * (side @ f))
        back = np.cross(f, side) * (-1 if s == "l" else 1)
        fore = R.unit(b.spot(sc.W[i], "hand_" + s) - b.spot(sc.W[i], "forearm_" + s))
        to = R.unit(fore + .6 * R.unit(back - fore * (back @ fore)))
        up = R.unit(back - to * (back @ to))
        for view, only in ((cam, False), (np.stack([np.cross(f, back), f, back]), True), (np.stack([np.cross(up, to), up, to]), True)):
            keep = np.ones(len(F), bool)
            if only:                        # the hand and its sleeve, nothing in front of them
                keep[:len(sc.F)] = np.isin(sc.fpart, ["hand_" + s, "forearm_" + s])
                keep[flesh:] = False
            big, zoom = size * 2, size * 2 / (1.5 * sc.hand_m[s] + 1e-9)
            q = (V - mid) @ view.T
            img, z = np.full((big, big, 3), 232.0), np.full((big, big), -np.inf)
            col = np.where((n @ view[2] < -.02)[:, None], np.array([[225, 0, 200.0]]), R.lit(n, c, view))
            R.raster(img, z, np.stack([q[:, 0] * zoom + size, size - q[:, 1] * zoom, q[:, 2]], 1), F[keep], col[keep])
            out.append(Image.fromarray(img.astype("uint8")).resize((size, size), Image.LANCZOS))
    return out


def words(n):
    w = [f"frame {n['frame']}   {n['time']:.2f} s"]
    if "weapon_in_body_cm" in n:
        w.append(f"weapon in body {n['weapon_in_body_cm']} cm" + (f" ({n['weapon_in']})" if n.get("weapon_in") else ""))
        w.append(f"weapon in arm {n['weapon_in_arm_cm']} cm")
    w.append(f"arm in body  L {n['arm_l_in_body_cm']}  R {n['arm_r_in_body_cm']} cm")
    if "palm_r_to_weapon_cm" in n:
        w.append(f"palm to weapon  L {n.get('palm_l_to_weapon_cm', '-')}  R {n['palm_r_to_weapon_cm']} cm")
    if "skin_pull_l_cm" in n or "skin_pull_r_cm" in n:
        w.append(f"skin of hands pulled  L {n.get('skin_pull_l_cm', '-')}  R {n.get('skin_pull_r_cm', '-')} cm")
    w.append(f"wrist L {n['wrist_l']}  R {n['wrist_r']}   twist L {n['twist_l']}  R {n['twist_r']}")
    return w


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("figure")
    ap.add_argument("--out", required=True)
    for k in ("clip", "anims", "weapon", "socket", "map"):
        ap.add_argument("--" + k)
    ap.add_argument("--second-hand", choices="lr")
    ap.add_argument("--hit", type=float)
    ap.add_argument("--pitch", type=float, default=50)
    ap.add_argument("--yaw", type=float, default=25)
    ap.add_argument("--near", action="store_true")
    ap.add_argument("--alarm", type=float, default=0)
    ap.add_argument("--fps", type=float, default=30)
    ap.add_argument("--pull", type=float, default=3)
    ap.add_argument("--skip", default="")
    ap.add_argument("--every", type=int, default=1)
    ap.add_argument("--size", type=int, default=250, help="pixels per picture")
    ap.add_argument("--film", action="store_true")
    a = ap.parse_args()
    sc = Scene(a)
    if a.second_hand and not sc.weapon:
        R.stop(f"--second-hand: {sc.note}")
    last, hit = len(sc.time) - 1, None
    want = np.linspace(0, last, 9).round().astype(int).tolist()
    if a.hit is not None:
        hit = int(round(a.hit * a.fps))
        if not 0 <= hit <= last:
            R.stop(f"--hit {a.hit}: the clip lasts {sc.time[-1]:.2f} s")
        want = {0, int(hit * .4), int(hit * .75), hit - 2, hit, hit + 2, hit + 5, (hit + last) // 2, last}
    rows = sorted({i for i in want if 0 <= i <= last})
    done = {i: sc.measure(i, a) for i in sorted(set(range(0, last + 1, max(a.every, 1))) | set(rows))}
    worst = max(done, key=lambda i: fault(done[i][0], a.second_hand))
    if fault(done[worst][0], a.second_hand) <= 1:      # nothing above a graze: then no frame is the worst one
        worst = None
    elif worst not in rows:
        rows = sorted(rows + [worst])
    names = ["front", "left side", "back", f"game, {a.pitch:.0f} down, from {a.yaw:.0f}"]
    cams = [R.view(0, 4), R.view(90, 4), R.view(180, 4), R.view(a.yaw, a.pitch)]
    box = {}
    every = np.concatenate([np.concatenate([sc.pose(i)[::7]] + ([sc.arms_of(i)[0][::3]] if sc.weapon and not a.near else [])) for i in rows])
    for c in cams:
        q = every @ c.T
        box[id(c)] = (q[:, :2].min(0), q[:, :2].max(0))
    os.makedirs(a.out, exist_ok=True)
    f, small, s, left = R.font(15), R.font(13), a.size, 250
    made = R.stamp(a.figure, a.anims, *(a.weapon or "").split(","))
    sheet = Image.new("RGB", (left + 4 * s, 30 + len(rows) * s + 24), (250, 250, 250))
    d = ImageDraw.Draw(sheet)
    d.text((8, 34 + len(rows) * s), "made from   " + "    ".join(made), font=small, fill=(90, 90, 90))
    d.text((8, 2), f"{sc.clip}", font=f, fill=(0, 0, 0))
    warn = f"ALARM TEST: arms pushed back {a.alarm:.0f} cm" if a.alarm else sc.note.split(":")[0]
    d.text((8, 18), warn, font=R.font(10), fill=(200, 0, 0))
    for k, n in enumerate(names):
        d.text((left + k * s + 8, 7), n, font=f, fill=(0, 0, 0))
    for r, i in enumerate(rows):
        n, red, orange = done[i]
        y = 30 + r * s
        for k, im in enumerate(draw(sc, i, cams, box, s, (red, orange))):
            sheet.paste(im, (left + k * s, y))
        for k, t in enumerate((["CONTACT"] if i == hit else []) + (["WORST"] if i == worst else []) + words(n)):
            bad = t == "WORST" or (t.startswith(("weapon in", "arm in")) and max(
                float(x) for x in t.replace("(", " ").split() if x.replace(".", "").isdigit()) > 2)
            d.text((8, y + 10 + 21 * k), t, font=small, fill=(200, 0, 0) if bad else (20, 20, 20))
        if i == worst:
            d.rectangle((2, y + 1, left + 4 * s - 3, y + s - 2), outline=(215, 0, 0), width=4)
        else:
            d.line((0, y, left + 4 * s, y), fill=(200, 200, 200))
    sheet.save(os.path.join(a.out, "sheet.jpg"), quality=90)
    pull = {h: max((done[i][0].get(f"skin_pull_{h}_cm", 0), -i) for i in done) for h in "lr"}
    see = sorted(set(rows) | {-pull[h][1] for h in "lr" if pull[h][0] > a.pull * sc.hand_m[h]})[:14]
    two = Image.new("RGB", (len(see) * s, 6 * s + 48), (250, 250, 250))
    d = ImageDraw.Draw(two)
    titles = [f"{h} hand, {v}" for h in ("right", "left") for v in ("game camera", "from its back, alone", "into the sleeve")]
    for k, i in enumerate(see):
        for r, im in enumerate(hands(sc, i, cams[3], s, a.pull / 100)):
            two.paste(im, (k * s, 24 + r * s))
            h = "rl"[r // 3]
            ImageDraw.Draw(two).text((k * s + 5, 26 + r * s), titles[r] if k == 0 else f"pulled {done[i][0].get(f'skin_pull_{h}_cm', 0)} cm",
                                     font=small, fill=(0, 0, 0))
        d.text((k * s + 5, 4), f"{done[i][0]['time']:.2f} s", font=small, fill=(0, 0, 0))
    d.text((8, 6 * s + 28), f"{sc.clip}   made from   " + "    ".join(made), font=small, fill=(90, 90, 90))
    two.save(os.path.join(a.out, "hands.jpg"), quality=90)
    json.dump(dict(clip=sc.clip, made_from=made, height_m=round(sc.b.height, 3), worst_frame=worst, not_measured=sc.note or None, alarm_cm=a.alarm, frames=[done[i][0] for i in done]),
              open(os.path.join(a.out, "numbers.json"), "w"), indent=1)
    if a.film:
        film = []
        for i in range(last + 1):
            n, red, orange = done.get(i) or sc.measure(i, a)
            im = Image.new("RGB", (4 * s, s + 24), (250, 250, 250))
            for k, p in enumerate(draw(sc, i, cams, box, s, (red, orange))):
                im.paste(p, (k * s, 24))
            ImageDraw.Draw(im).text((6, 4), "   ".join(words(n)[:3]), font=small, fill=(0, 0, 0))
            film.append(im)
        ms = 1000 / a.fps
        film[0].save(os.path.join(a.out, "film.webp"), save_all=True, append_images=film[1:] + film + film, loop=0, quality=80,
                     duration=[int(round(ms))] * 2 * len(film) + [int(round(ms * 4))] * len(film))
    top = {k: max((done[i][0].get(k, 0), -i) for i in done) for k in ("weapon_in_body_cm", "weapon_in_arm_cm", "arm_l_in_body_cm",
                                                                    "arm_r_in_body_cm", "palm_l_to_weapon_cm", "palm_r_to_weapon_cm",
                                                                    "wrist_l", "wrist_r")}
    print(f"{sc.clip}: {last + 1} frames, " + ("nothing deeper than a graze" if worst is None else f"worst frame {worst}"))
    if a.alarm:
        print(f"  ALARM TEST: arms and weapon stand {a.alarm:.0f} cm further back than in the clip; from 10 cm on the depths below have to be red")
    if sc.note:
        print("  " + sc.note)
    for k, (v, i) in top.items():
        if any(k in done[j][0] for j in done):
            print(f"  {k:22s} most {v:6.1f}  at frame {-i}")
    for h, name in (("r", "right"), ("l", "left")):
        cm, i = pull[h]
        if sc.hand_m[h] and len(sc.edge[h]):
            share = cm / sc.hand_m[h]
            print(f"  skin of the {name} hand pulled by {cm:.2f} cm = {share:.1f} % of the hand, at {done[-i][0][f'skin_pull_{h}']}, frame {-i}"
                  + ("   <- webbed? look at hands.jpg" if share > a.pull else ""))
    e = sorted(len(sc.edge[h]) for h in "lr")
    if e[1] > 1.3 * e[0]:
        print(f"  the hands are not the same mesh: {len(sc.edge['l'])} edges left, {len(sc.edge['r'])} right; look at the poorer one")
    print("look at", os.path.join(a.out, "sheet.jpg"), "and hands.jpg")


if __name__ == "__main__":
    main()
