"""Cuts a gripping hand open: does the hand hold the handle, or is it only near it?

  python grip_cut.py demo/figure.glb --clip thrust_good --weapon demo/stick.glb --socket weapon_r --hand r --out cut

Writes cut/cut_r.png and cut/cut_r.json. Top row: slices across the handle, one at each finger. Bottom row: slices along
each finger. Arm light, handle brown, RED where both are in the same place, grey = the rest of the body. An ordinary picture hides exactly that red,
because the wood covers it. The two pictures on the left show the hand as the eye sees it.
The last number of a finger is its pad, the far half of the last bone, not the crease before it.
Printed per finger and per finger bone: air to the handle in mm, negative = inside; and how far round the handle the hand
touches it (360 = closed all round); "round" = where the pad of a finger lies, 0 the palm, 180 the far side of the handle.

--clip, --time      pose to look at (default: first clip, second 0); without clips the pose saved in the file
--weapon, --socket  as in clip_sheet.py; --anims, --map too
--hand l|r          the second hand of a two-handed weapon is worth its own run
--axis x,y,z        direction of the handle in the weapon's own space, when the guess is wrong (guard, short hilt)
--round             degrees a pad has to come round to count as holding (150); up to 10 less is "nearly"
--easy              the loose grip for standing and carrying: the index finger may stand 2 to 8 mm off, on purpose
--deep, --off       what counts as inside and as off, in mm for a real hand of 19 cm; grows with the hand (2.5 and 3)
Needs numpy and Pillow.
"""
import argparse
import json
import os

import numpy as np
from PIL import Image, ImageDraw

import rigio as R
from clip_sheet import Scene

INK = dict(index=(30, 90, 200), middle=(0, 140, 90), ring=(190, 120, 0), pinky=(150, 40, 160), thumb=(200, 30, 60), palm=(60, 60, 70))


def section(V, F, at, n, e1, e2):
    """Lines in which a plane cuts a mesh, in plane coordinates, all running the same way round; and their faces."""
    h = (V - at) @ n
    s = h[F] > 0
    hit = np.flatnonzero(s.any(1) & ~s.all(1))
    out = np.zeros((len(hit), 2, 2))
    P = np.stack([(V - at) @ e1, (V - at) @ e2], 1)
    for k in range(3):
        i, j = F[hit, k], F[hit, (k + 1) % 3]
        t = h[i] / np.where(h[i] == h[j], 1, h[i] - h[j])
        x = P[i] + (P[j] - P[i]) * t[:, None]
        down, up = (h[i] > 0) & (h[j] <= 0), (h[i] <= 0) & (h[j] > 0)
        out[down, 0], out[up, 1] = x[down], x[up]
    return out, hit


def fill(seg, size, half):
    """Which pixels lie inside the lines."""
    m = np.zeros((size, size), int)
    y = (np.arange(size) + .5) / size * 2 * half - half
    a, b = seg[:, 0], seg[:, 1]
    for r in range(size):
        up, down = (a[:, 1] <= y[r]) & (b[:, 1] > y[r]), (b[:, 1] <= y[r]) & (a[:, 1] > y[r])
        k = np.flatnonzero(up | down)
        if len(k):
            x = a[k, 0] + (y[r] - a[k, 1]) / (b[k, 1] - a[k, 1]) * (b[k, 0] - a[k, 0])
            px = np.clip(np.ceil((x + half) / (2 * half) * size - .5), 0, size).astype(int)
            row = np.zeros(size + 1, int)
            np.add.at(row, px, np.where(up[k], 1, -1))
            m[r] = np.cumsum(row)[:size]
    return m[::-1] != 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("figure")
    ap.add_argument("--out", required=True)
    for k in ("clip", "anims", "weapon", "socket", "map", "axis"):
        ap.add_argument("--" + k)
    ap.add_argument("--hand", choices="lr", default="r")
    ap.add_argument("--time", type=float, default=0)
    ap.add_argument("--deep", type=float, default=2.5)
    ap.add_argument("--off", type=float, default=3)
    ap.add_argument("--round", type=float, default=150, help="degrees a pad has to come round the handle, 180 = the far side")
    ap.add_argument("--easy", action="store_true")
    ap.add_argument("--skip", default="")
    ap.add_argument("--fps", type=float, default=30)
    a = ap.parse_args()
    sc = Scene(a)
    b, s, i = sc.b, a.hand, int(round(a.time * a.fps))
    if not sc.weapon:
        R.stop(sc.note)
    if not 0 <= i < len(sc.time):
        R.stop(f"--time {a.time}: the clip lasts {sc.time[-1]:.2f} s")
    V, W = sc.pose(i), sc.W[i]
    wp = [(R.Glb.bend(sc.g, dict(V=v, node=n), W), f) for n, v, f, _, _ in sc.probe]
    off = np.cumsum([0] + [len(v) for v, _ in wp])
    X, G = np.concatenate([v for v, _ in wp]), np.concatenate([f + o for (_, f), o in zip(wp, off)])
    tri = X[G]
    # ---- the hand: length, frame, which skin belongs to which finger bone
    fingers = {f: b.finger[f + "_" + s] for f in R.FINGERS if f + "_" + s in b.finger}
    wrist = W[b.bone["hand_" + s], :3, 3]
    chain = [b.bone["hand_" + s]] + fingers.get("middle", [])
    hand = np.flatnonzero(sc.vpart == "hand_" + s)
    length = np.linalg.norm(np.diff(b.rest[chain, :3, 3], axis=0), axis=1).sum()
    length = length * 1.12 if len(chain) > 2 else float(np.linalg.norm(V[hand] - wrist, axis=1).max())
    grow = length / .19
    palm = V[sc.palm[s]].mean(0) if len(sc.palm[s]) else V[hand].mean(0)
    # ---- direction of the handle
    if a.axis:
        axis = R.unit(R.clean(W[sc.weapon[0][0]]) @ np.array([float(x) for x in a.axis.split(",")]))
    else:
        P = sc.arms_of(i)[0]
        near = P[np.linalg.norm(P - palm, axis=1) < .16 * grow]
        for cloud in (near, P):
            if len(cloud) > 12:
                _, z, vt = np.linalg.svd(cloud - cloud.mean(0), full_matrices=False)
                axis = vt[0]
                if z[0] > 2 * z[1]:
                    break
    f = b.pointing(W, s)
    if "index" in fingers and "pinky" in fingers:
        side = W[fingers["index"][0], :3, 3] - W[fingers["pinky"][0], :3, 3]
        axis = axis if axis @ side > 0 else -axis
        a_ = R.unit(side - f * (side @ f))
    else:
        a_ = R.unit(axis - f * (axis @ f))
    out_ = np.cross(f, a_) * (1 if s == "l" else -1)            # out of the palm
    # ---- numbers on the skin, never on the bones
    centre = V[sc.F].mean(1)
    fown = sc.vown[sc.F[:, 0]]
    seen, rows, touch, pads = np.concatenate([V, centre]), {}, [], {}
    own = np.concatenate([np.where(np.isin(sc.vown, list(b.which)) | (sc.vpart == "hand_" + s), sc.vown, -1),
                          np.where(np.isin(fown, list(b.which)) | (sc.fpart == "hand_" + s), fown, -1)])
    groups = {f_: [[j] for j in L[:3]] for f_, L in fingers.items()}
    for f_, L in fingers.items():
        groups[f_][-1] += L[3:]
    rest = [j for j in set(own.tolist()) if j >= 0 and b.part[j] == "hand_" + s and j not in b.which]
    groups["palm"] = [rest]
    for name, parts in groups.items():
        rows[name] = []
        for bones in parts:
            p = seen[np.isin(own, bones)]
            if not len(p):
                rows[name].append(None)
                continue
            p = R.thin(p, 500)
            d = R.distance(p, tri)[0]
            inside = R.depth(p, tri)
            d = np.where(inside > 0, -inside, d)
            worst = d.min()
            if name != "palm" and bones is parts[-1] and worst > -.001 * grow:     # the pad counts, not the crease before it
                root = W[bones[0], :3, 3]
                r = np.linalg.norm(p - root, axis=1)
                worst = d[r > r.max() * .55].min()
            if name != "palm" and bones is parts[-1]:
                pads[name] = p[np.argsort(d)[:12]].mean(0)
            rows[name].append(round(float(worst) * 1000, 1))
            touch.append(p[np.abs(d) < .004 * grow])
    touch = np.concatenate(touch)
    e1 = R.unit(f - axis * (f @ axis))
    e2 = np.cross(axis, e1)
    cut = section(X, G, palm, axis, e1, e2)[0].reshape(-1, 2)
    cut = cut[np.linalg.norm(cut, axis=1) < .12 * grow]
    if not len(cut):
        R.stop("no handle within 12 cm of the palm in this frame; look at clip_sheet.py first, or give --axis")
    turn = np.radians(np.arange(0, 180, 5))
    wide = np.ptp(cut @ np.stack([np.cos(turn), np.sin(turn)]), axis=0)
    thick, core = (float(wide.min()), float(wide.max())), (cut.min(0) + cut.max(0)) / 2
    around = 0
    if len(touch):
        t = np.stack([(touch - palm) @ e1, (touch - palm) @ e2], 1) - core
        ang = np.sort(np.degrees(np.arctan2(t[:, 1], t[:, 0])))
        around = int(round(360 - np.diff(np.r_[ang, ang[0] + 360]).max()))
    # how far each finger comes round: 0 = the side of the palm, 90 = over the edge, 180 = the far side
    low_ = R.unit(axis * (out_ @ axis) - out_)
    fwd = R.unit(np.cross(axis, low_) * np.sign(np.cross(axis, low_) @ f))
    middle = palm + e1 * core[0] + e2 * core[1]
    reach = {}
    for name, p in pads.items():
        t = np.degrees(np.arctan2((p - middle) @ fwd, (p - middle) @ low_)) % 360
        reach[name] = int(round(360 - t if name == "thumb" else t))
    # ---- words
    deep, away, verdict = a.deep * grow, a.off * grow, {}
    for name, v in rows.items():
        v = [x for x in v if x is not None]
        if not v:
            continue
        verdict[name] = (f"inside {-min(v):.0f} mm" if min(v) < -deep else
                         f"easy, {v[-1]:.0f} mm off on purpose" if a.easy and name == "index" and 2 * grow <= v[-1] <= 8 * grow else
                         f"tip off {v[-1]:.0f} mm" if v[-1] > away and name != "palm" else f"off {min(v):.0f} mm" if min(v) > away else
                         f"only to the side, {reach[name]}" if name in reach and reach[name] < a.round - 10 else
                         f"nearly, {reach[name]} of {a.round:.0f}" if name in reach and reach[name] < a.round else "holds")
        if name == "thumb" and verdict[name] == "holds" and v[0] > 15 * grow:
            verdict[name] = f"holds, but its root stands {v[0]:.0f} mm off: a hoop?"
    print(f"{sc.clip}, {sc.time[i]:.2f} s, hand {s}: hand {length * 100:.1f} cm long"
          + f", handle {thick[0] * 100:.1f} x {thick[1] * 100:.1f} cm = {100 * np.mean(thick) / length:.0f} % of the hand")
    print(f"  the hand touches {around} of 360 degrees round the handle")
    for name, v in rows.items():
        print(f"  {name:7s} " + "  ".join("   -  " if x is None else f"{x:6.1f}" for x in v) + (f"   round {reach[name]:3d}" if name in reach else "")
              + f"   {verdict.get(name, '')}")
    # ---- picture
    size, half = 300, .085 * grow

    def slice_(title, at, n, up):
        n = R.unit(n)
        e2 = R.unit(up - n * (up @ n))
        e1 = np.cross(e2, n)
        skin, face = section(V, sc.F, at, n, e1, e2)
        wood, _ = section(X, G, at, n, e1, e2)
        arm = np.isin(sc.fpart[face], [q + s for q in ("hand_", "forearm_", "upperarm_")])
        A, B, C = fill(skin[arm], size, half), fill(wood, size, half), fill(skin[~arm], size, half)
        im = np.full((size, size, 3), 250, "uint8")
        im[C], im[A], im[B], im[A & B] = (222, 224, 230), (243, 218, 200), (176, 140, 100), (235, 40, 30)
        im = Image.fromarray(im)
        d = ImageDraw.Draw(im)
        px = lambda p: tuple(((p * (1, -1)) + half) / (2 * half) * size)
        for g, k in zip(skin, face):
            c = INK[b.which[fown[k]].split("_")[0]] if fown[k] in b.which and b.which[fown[k]].endswith("_" + s) else INK["palm"]
            d.line(px(g[0]) + px(g[1]), fill=c, width=3)
        for g in wood:
            d.line(px(g[0]) + px(g[1]), fill=(70, 45, 20), width=2)
        d.text((6, 4), title, font=R.font(14), fill=(0, 0, 0))
        d.line((size - 12 - size * .02 / (2 * half), size - 10, size - 12, size - 10), fill=(0, 0, 0), width=3)
        d.text((size - 48, size - 28), "2 cm", font=R.font(12), fill=(0, 0, 0))
        return im

    def eye(title, cam):
        keep = np.isin(sc.fpart, ["hand_" + s, "forearm_" + s]) & (np.linalg.norm(centre - palm, axis=1) < .25 * grow)
        near = np.linalg.norm(tri.mean(1) - palm, axis=1) < 3
        Y = np.concatenate([V, X])
        FF = np.concatenate([sc.F[keep], G[near] + len(V)])
        base = np.concatenate([np.tile([224, 190, 168.0], (keep.sum(), 1)), np.tile([120, 90, 60.0], (near.sum(), 1))])
        nn = R.unit(np.cross(Y[FF[:, 1]] - Y[FF[:, 0]], Y[FF[:, 2]] - Y[FF[:, 0]]))
        pt = (Y - palm) @ cam.T
        big = size * 2
        img, z = np.full((big, big, 3), 238.0), np.full((big, big), -np.inf)
        R.raster(img, z, np.stack([pt[:, 0] / half * size + size, size - pt[:, 1] / half * size, pt[:, 2]], 1), FF, R.lit(nn, base, cam))
        im = Image.fromarray(img.astype("uint8")).resize((size, size), Image.LANCZOS)
        ImageDraw.Draw(im).text((6, 4), title, font=R.font(14), fill=(0, 0, 0))
        return im
    top, low = [eye("seen from the fingers", np.stack([np.cross(f, out_), f, out_]))], [eye("seen from the thumb", np.stack([np.cross(f, a_), f, a_]))]
    mid = palm + out_ * .03 * grow
    order = [k for k in ("index", "middle", "ring", "pinky", "thumb") if k in fingers]
    for name in order or ["palm"]:
        if name == "palm":
            top.append(slice_("across, middle of the palm", mid, axis, f))
            low.append(slice_("along the hand", mid, a_, f))
            continue
        L = fingers[name]
        J = W[L, :3, 3]
        tip = seen[np.isin(own, groups[name][-1])]
        J = np.r_[J, [tip[np.linalg.norm(tip - J[-1], axis=1).argmax()]]]
        at = J[1:3].mean(0) if name != "thumb" else J[-2:].mean(0)
        at = mid + axis * ((at - mid) @ axis)
        top.append(slice_(f"across, at the {name}", at, axis, f))
        _, z, vt = np.linalg.svd(J - J.mean(0))
        way = R.unit(J[-1] - J[0])
        n = vt[2] if z[1] > .004 * grow else axis - way * (axis @ way)
        n = n if n @ axis > 0 else -n
        low.append(slice_(f"along the {name}", (J.mean(0) + mid) / 2 - n * (((mid - J.mean(0)) / 2) @ n), n, f))
    sheet = Image.new("RGB", (size * len(top), size * 2 + 82), (250, 250, 250))
    for r, line in enumerate((top, low)):
        for k, im in enumerate(line):
            sheet.paste(im, (k * size, r * (size + 1)))
    d = ImageDraw.Draw(sheet)
    d.text((8, size * 2 + 8), f"{sc.clip} {sc.time[i]:.2f} s  hand {s}", font=R.font(14), fill=(0, 0, 0))
    d.text((size + 8, size * 2 + 60), "made from   " + "    ".join(R.stamp(a.figure, a.anims, *(a.weapon or "").split(","))), font=R.font(13), fill=(90, 90, 90))
    d.text((8, size * 2 + 30), f"touches {around} of 360 degrees\nhandle {100 * np.mean(thick) / length:.0f} % of the hand",
           font=R.font(14), fill=(0, 0, 0))
    for k, name in enumerate(order or ["palm"]):
        v = "  ".join("-" if x is None else f"{x:.0f}" for x in rows[name])
        d.text(((k + 1) * size + 8, size * 2 + 8), f"{name}: {v} mm" + (f", round {reach[name]}" if name in reach else ""), font=R.font(14), fill=INK[name])
        d.text(((k + 1) * size + 8, size * 2 + 30), verdict.get(name, ""), font=R.font(14),
               fill={"holds": (0, 120, 40), "easy,": (0, 120, 40), "holds,": (190, 120, 0), "nearly,": (190, 120, 0)}.get(
                   verdict.get(name, "").split(" ")[0], (200, 0, 0)))
    os.makedirs(a.out, exist_ok=True)
    sheet.save(os.path.join(a.out, f"cut_{s}.png"))
    json.dump(dict(clip=sc.clip, made_from=R.stamp(a.figure, a.anims, *(a.weapon or "").split(",")), time=float(sc.time[i]), hand=s, hand_cm=round(length * 100, 1), handle_cm=[round(x * 100, 2) for x in thick],
                   touches_degrees=around, air_mm=rows, round_degrees=reach, verdict=verdict), open(os.path.join(a.out, f"cut_{s}.json"), "w"), indent=1)
    print("look at", os.path.join(a.out, f"cut_{s}.png"))


if __name__ == "__main__":
    main()
