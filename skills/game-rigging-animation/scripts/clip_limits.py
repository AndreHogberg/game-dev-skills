"""Takes the limits for wrists, elbows and speeds from clips made by animators, and holds your own clip against them.

  python clip_limits.py demo/yardstick.glb --out limits.json
  python clip_limits.py --limits limits.json --against demo/figure.glb --clip thrust_bad
  python clip_limits.py --against demo/figure.glb --clip thrust_bad        no set of clips? then the table in SKILL.md

First call: every clip of every file gives one number per question, its worst frame. Printed and saved: the middle clip,
the value under which 9 of 10 clips stay, and the largest. Lengths are brought to a figure of 1.80 m, angles are not.
Second call: every number of your clip that lies more than a tenth above "9 of 10", with the frame. That is a list of
places to look at, not a verdict: one of ten good clips is above it too.

--only WORDS   clips whose names hold one of these words (attack,slash). Take limits per kind: a run, a blow and a rest
               have different ones, and a mixed set gives limits that are too wide for the rest and too tight for the blow
--table        one line per source clip: length, how far the palms are apart (wrists, without finger bones), whether the second hand keeps its place
               beside the first (then both hold one thing all the time), thumbs the same way or against each other,
               moment of the fastest hand. The cheapest way to find a source for a two-handed weapon
--drop CLIP,.. clips to leave out (a T-pose, a clip you have seen to be broken)
--map hand_r=Bone,...   when the bones are not found by name
Needs numpy.

wrist   bend between forearm and hand, 0 = straight          elbow   fold, 0 = straight arm
twist   turn of the hand about the forearm, against the pose the figure was bound in
way     cm from one frame to the next                        jerk    cm the step differs from the step before
turn    degrees a bone turns from one frame to the next      (all at 30 frames a second)
"""
import argparse
import json

import numpy as np

import rigio as R

TURNS = ("upperarm", "forearm", "hand", "thigh", "calf", "foot")
# "Limits that held" in SKILL.md, for whoever has no clips by animators; at 30 frames a second
TABLE = {"wrist deg": 60, "twist deg": 110, "elbow deg": 140, "way hand cm": 48, "way pelvis cm": 4.3, **{f"turn {t} deg": 60 for t in TURNS}}


def questions(b, W):
    """Name -> value per frame. Lengths in cm for 1.80 m."""
    k, q = 100 * 1.8 / b.height, {}
    for s in "lr":
        q[f"wrist_{s} deg"], t, q[f"elbow_{s} deg"] = b.joints(W, s)
        q[f"twist_{s} deg"] = np.abs(t)
    for name in ("hand_l", "hand_r", "pelvis", "foot_l", "foot_r"):
        if name in b.bone and len(W) > 2:
            p = b.spot(W, name) * k
            step = np.diff(p, axis=0)
            q[f"way {name} cm"] = np.r_[0, np.linalg.norm(step, axis=1)]
            q[f"jerk {name} cm"] = np.r_[0, np.linalg.norm(np.diff(step, axis=0), axis=1), 0]
    for name in [t + "_" + s for t in TURNS for s in "lr"]:
        if name in b.bone and len(W) > 1:
            m = R.clean(W[:, b.bone[name]])
            q[f"turn {name} deg"] = np.r_[0, R.turn_of(m[1:] @ np.swapaxes(m[:-1], 1, 2))]
    return q


def both(d):
    """Left and right hand of a clip answer the same question: the larger one counts."""
    out = {}
    for k, v in d.items():
        key = k.replace("_l ", " ").replace("_r ", " ")
        out[key] = max(out.get(key, 0), v)
    return out


def palm(b, W, s):
    """Half way from the wrist to the knuckles; a wrist lies up to 10 cm beside the shaft and tells the distance of the hands wrong."""
    w, k = b.spot(W, "hand_" + s), b.finger.get("middle_" + s)
    return (w + W[:, k[0], :3, 3]) / 2 if k else w


def source_line(b, W, t):
    l, r = palm(b, W, "l"), palm(b, W, "r")
    what = "palms" if "middle_l" in b.finger and "middle_r" in b.finger else "wrists"
    d = np.linalg.norm(l - r, axis=1) * 100
    seen = np.einsum("nji,nj->ni", R.clean(W[:, b.bone["hand_r"]]), l - r) * 100
    loose = float(np.linalg.norm(seen - np.median(seen, 0), axis=1).max())
    thumbs = "-"
    if all(f"{f}_{s}" in b.finger for f in ("index", "pinky") for s in "lr"):
        side = {s: R.unit(W[:, b.finger["index_" + s][0], :3, 3] - W[:, b.finger["pinky_" + s][0], :3, 3]) for s in "lr"}
        c = float(np.median((side["l"] * side["r"]).sum(1)))
        thumbs = "same way" if c > .6 else "opposed" if c < -.6 else "across"
    v = np.maximum(*(np.linalg.norm(np.diff(x, axis=0), axis=1) for x in (l, r)))
    kind = "both hands on one thing" if loose < 4 else "nearly" if loose < 10 else ""
    return f"{t[-1]:5.2f} s   {what} {d.min():4.0f} to {d.max():4.0f} cm apart   second hand wanders {loose:5.1f} cm   thumbs {thumbs:9s} fastest at {t[v.argmax()]:.2f} s   {kind}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*")
    for k in ("only", "drop", "map", "out", "limits", "against", "clip"):
        ap.add_argument("--" + k)
    ap.add_argument("--table", action="store_true")
    ap.add_argument("--fps", type=float, default=30)
    a = ap.parse_args()
    if not (a.files or a.limits or a.against):
        R.stop("give .glb files with clips to learn from, or --against figure.glb for a clip of your own")
    only, drop = [w.lower() for w in (a.only or "").split(",") if w], (a.drop or "").split(",")
    if a.files:
        worst = []
        for path in a.files:
            b = R.Body(R.Glb(path), R.pairs(a.map))
            for c in b.g.clips:
                if c in drop or (only and not any(w in c.lower() for w in only)):
                    continue
                t, W = b.g.play(c, a.fps)
                if a.table:
                    print(f"{c[:38]:38s} " + source_line(b, W, t))
                worst.append(both({k: float(v.max()) for k, v in questions(b, W).items()}))
        if not worst:
            R.stop("no clip left after --only and --drop")
        keys = [k for k in worst[0] if all(k in w for w in worst)]
        lim = {k: [round(float(np.percentile([w[k] for w in worst], p)), 1) for p in (50, 90, 100)] for k in keys}
        print(f"\n{len(worst)} clips" + ("   (fewer than 20: take the numbers as a hint)" if len(worst) < 20 else ""))
        print(f"{'':22s}{'middle':>8s}{'9 of 10':>9s}{'largest':>9s}")
        for k, v in lim.items():
            print(f"{k:22s}{v[0]:8.1f}{v[1]:9.1f}{v[2]:9.1f}")
        if a.out:
            json.dump(dict(clips=len(worst), fps=a.fps, middle_9of10_largest=lim), open(a.out, "w"), indent=1)
    elif not a.limits:
        if a.fps != 30:
            R.stop("the table in SKILL.md holds for 30 frames a second; leave --fps out, or give --limits of your own")
        lim = {k: [v, v, v] for k, v in TABLE.items()}
    else:
        try:
            got = json.load(open(a.limits))
            lim = got["middle_9of10_largest"]
        except (OSError, ValueError, KeyError):
            R.stop(f"{a.limits} is no file written with --out")
        if got["fps"] != a.fps:
            R.stop(f"the limits were taken at {got['fps']} frames a second; use the same --fps")
    if a.against:
        b = R.Body(R.Glb(a.against), R.pairs(a.map))
        c = R.pick(b.g.clips, a.clip, a.against)
        t, W = b.g.play(c, a.fps)
        k = b.height / 1.8
        table = not (a.files or a.limits)
        print(f"\n{c} against {'the table in SKILL.md' if table else '9 of 10'} (your figure is {b.height:.2f} m; lengths shown for 1.80 m, times {k:.2f} for yours)")
        rows, slack = [], 1 if table else 1.1
        for name, v in questions(b, W).items():
            top = lim.get(name.replace("_l ", " ").replace("_r ", " "))
            if top and v.max() > max(top[1] * slack, 5 if name.endswith("deg") else 1):
                over = np.flatnonzero(v > top[1])
                rows.append((v.max() / max(top[1], .1), f"{name:22s}{v.max():8.1f}  limit {top[1]:6.1f}" + ("" if table else f"  largest seen {top[2]:6.1f}") +
                             f"   worst at frame {v.argmax()} ({t[v.argmax()]:.2f} s), {len(over)} frame{'s' * (len(over) > 1)} over"))
        for _, line in sorted(rows, reverse=True):
            print("  " + line)
        print(f"  {len(rows)} places to look at" if rows else "  nothing above the limits; look at the picture all the same")


if __name__ == "__main__":
    main()
