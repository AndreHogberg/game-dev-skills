"""joints.py MODEL.glb     which joints does this file have, in whose names, and are left and right the right way round?

    python joints.py low.glb                 table of the joints found, what is missing, exit 1 when a hand sits on the wrong arm
    from joints import standard, FINGERS     {any style: xyz} -> {our names: xyz}

Reads empties (joint_index_01_l), or the bones of a rigged .glb: Unreal (index_01_l), Unity and Godot humanoid (LeftIndexProximal), Mixamo (mixamorig:LeftHandIndex1),
Blender's Rigify (f_index.01.L). Everything in this kit then speaks Unreal's names, because they are the shortest.
Frame: metres, Z up, the figure looks to -Y, its OWN left is +X. Needs numpy."""
import re
import sys

import numpy as np

sys.dont_write_bytecode = True
from common import norm, read_glb, stop

FINGERS = ("thumb", "index", "middle", "ring", "pinky")
# ours = (how Mixamo, Unity, Godot, Rigify say it)
_LIMBS = dict(clavicle=("shoulder", "clavicle"), upperarm=("arm", "upperarm"), lowerarm=("forearm", "lowerarm"), hand=("hand",),
              thigh=("upleg", "upperleg", "thigh"), calf=("leg", "lowerleg", "shin", "calf"), foot=("foot",), ball=("toebase", "toes", "toe", "ball"), eye=("eye",))
_PHALANX = dict(metacarpal=0, proximal=1, intermediate=2, distal=3)
PARENT = dict(pelvis=None, spine_01="pelvis", spine_02="spine_01", spine_03="spine_02", spine_04="spine_03", spine_05="spine_04", neck="spine", head="neck", clavicle="spine",
              upperarm="clavicle", lowerarm="upperarm", hand="lowerarm", thigh="pelvis", calf="thigh", foot="calf", ball="foot", eye="head",
              **{f"{f}_0{i}": (f"{f}_0{i - 1}" if i > 1 else "hand") for f in FINGERS for i in (1, 2, 3)})
CORE = ("pelvis", "spine_01", "neck", "head", "clavicle_l", "upperarm_l", "lowerarm_l", "hand_l", "thigh_l", "calf_l", "foot_l")


def _one(name):
    """one name -> ours, or None"""
    s = re.sub(r"^joint_|^mixamorig\d*[:_]?|^def-|^org-|^.*:", "", name.strip(), flags=re.I)
    side = ""
    m = re.match(r"(left|right)[ _.]?(?=.)", s, re.I)
    if m:
        side, s = "_" + m[1][0].lower(), s[m.end():]
    else:
        m = re.search(r"[ _.\-](l|r|left|right)$", s, re.I)
        if m:
            side, s = "_" + m[1][0].lower(), s[:m.start()]
    k = re.sub(r"[ _.\-]", "", s).lower()
    k = re.sub(r"^f(?=index|middle|ring|pinky)", "", k).replace("little", "pinky")
    m = re.match(r"(?:hand)?(thumb|index|middle|ring|pinky)(metacarpal|proximal|intermediate|distal|\d+)$", k)
    if m and side:
        f, i = m[1], m[2]
        if i.isdigit():
            i = int(i)
        elif f == "thumb":                                                     # Unity says proximal, intermediate, distal; Godot says metacarpal, proximal, distal: sorted out in standard()
            return f"thumb_{i}{side}"
        else:
            i = _PHALANX[i]
        return f"{f}_0{i}{side}" if 1 <= i <= 3 else None                      # the bones inside the palm and the tips are not needed here
    if side:
        for ours, all_ in _LIMBS.items():
            if k in all_:
                return ours + side
        return None
    if k in ("pelvis", "hips"):
        return "pelvis"
    if k in ("head", "neck"):
        return k
    if k in ("neck01", "neck1"):
        return "neck"
    m = re.match(r"spine0*(\d*)$", k)
    if m:
        return f"spine#{int(m[1] or 0)}"
    return {"chest": "spine#1", "upperchest": "spine#2"}.get(k)


def standard(points, both=True):
    """{name: xyz} -> {ours: np.array}. both: a joint that is only there for one side is mirrored to the other"""
    out, spine = {}, {}
    for name, p in points.items():
        k = _one(name)
        if k is None:
            continue
        if k.startswith("spine#"):
            spine[int(k[6:])] = np.array(p, float)
        else:
            out.setdefault(k, np.array(p, float))
    if "pelvis" not in out and 0 in spine and len(spine) > 1:                  # Rigify: "spine" is the hip, .004 the neck, .006 the head
        out["pelvis"] = spine.pop(0)
        for i, k in ((4, "neck"), (6, "head")):
            if i in spine and k not in out:
                out[k] = spine.pop(i)
        spine.pop(5, None) if "head" in out else None
    for i, k in enumerate(sorted(spine)[:5]):
        out[f"spine_0{i + 1}"] = spine[k]
    for s in ("_l", "_r"):
        t = {k: out.pop(f"thumb_{k}{s}") for k in _PHALANX if f"thumb_{k}{s}" in out}
        order = [k for k in ("metacarpal", "proximal", "intermediate", "distal") if k in t]
        for i, k in enumerate(order[:3]):
            out[f"thumb_0{i + 1}{s}"] = t[k]
    if both:
        for k in list(out):
            if k[-2:] in ("_l", "_r"):
                out.setdefault(k[:-1] + ("r" if k[-1] == "l" else "l"), out[k] * [-1, 1, 1])
    return out


def parents(J):
    """{ours: parent or None}, parents that are missing are skipped"""
    spine = sorted(k for k in J if k.startswith("spine"))
    out = {}
    for k in J:
        s = k[-2:] if k[-2:] in ("_l", "_r") else ""
        b = k[:-2] if s else k
        while True:
            b = PARENT.get(b)
            if b is None:
                out[k] = None
                break
            if b == "spine":
                b = spine[-1] if spine else "pelvis"
            q = b + s if b + s in J else b
            if q in J:
                out[k] = q
                break
    return out


def hand_side(J, s):
    """'l' or 'r' as the hand is BUILT, whatever arm it sits on; None when the fingers are too straight to tell. On a left hand, fingers x (index minus little finger) points to the
    palm, and the palm is where the fingers bend to. A mirrored hand looks perfect in every picture of a hand: the only sign is a thumb that points backwards"""
    try:
        a = {f: np.array([J[f"{f}_0{i}{s}"] for i in (1, 2, 3)]) for f in ("index", "middle", "pinky")}
        wrist, thumb = J["hand" + s], np.array([J[f"thumb_0{i}{s}"] for i in (1, 2, 3)])
    except KeyError:
        return None
    x = norm(a["middle"][0] - wrist)
    y = a["index"][0] - a["pinky"][0]
    size = np.linalg.norm(a["middle"][0] - wrist)
    down = sum(norm(p[2] - p[1]) - norm(p[1] - p[0]) for p in a.values()) / 3                                # where the fingers curl to
    down = down + .5 * (thumb.mean(0) - (wrist + a["index"][0]) / 2) / size                                   # and the thumb lies a little to the palm side
    n = norm(np.cross(x, y))
    q = float(n @ down)
    return None if abs(q) < .02 else ("l" if q > 0 else "r")


def report(J):
    """-> lines, number of faults"""
    lines, bad = [], 0
    n = sum(f"{f}_0{i}_l" in J for f in FINGERS for i in (1, 2, 3))
    miss = [k for k in CORE if k not in J]
    lines.append(f"JOINTS {len(J)} known, {n} of 15 in the left hand" + (f"; missing: {', '.join(miss)}" if miss else ""))
    if "head" in J and "hand_l" in J and J["hand_l"][0] < 0:
        lines.append("SIDES  hand_l lies at x < 0: left is the figure's OWN left, +x"); bad += 1
    for s in ("_l", "_r"):
        q = hand_side(J, s)
        if q and q != s[1]:
            lines.append(f"HANDS  hand{s} is built as a {dict(l='LEFT', r='RIGHT')[q]} hand: the thumb points to the wrong side. Mirror the hand, not the figure"); bad += 1
    return lines, bad


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__); sys.exit(0 if len(sys.argv) == 2 else 2)
    pts = read_glb(sys.argv[1])[1]
    J = standard(pts, both=False)
    if not J:
        stop(f"{sys.argv[1]} has no joint this script knows; its empties and bones are: {', '.join(list(pts)[:12]) or 'none'}")
    lines, bad = report(standard(pts))
    print("\n".join(lines))
    for k in sorted(J):
        print(f"  {k:14s} {J[k].round(3).tolist()}")
    lost = [k for k in pts if _one(k) is None]
    if lost:
        print("  not used:", ", ".join(lost[:12]) + (" ..." if len(lost) > 12 else ""))
    sys.exit(1 if bad else 0)
