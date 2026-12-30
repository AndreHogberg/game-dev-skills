"""Does the blade cut, or does it slap? Holds the way a blade travels against its edge, and finds the frame where it flips.

  python edge.py demo/cuts.glb --clip cut_flat --weapon demo/blade.glb --socket weapon_r --hit 0.47

edge   angle between the way of the blade and its widest direction: 0 = the edge leads, 90 = the flat hits. Taken at 75 %
       of the way from the hand to the tip, and only from the part of the speed that goes across the blade.
       At the hit: under 20 degrees good, over 30 a fault
roll   how far the weapon turns round its own length from one frame to the next, the swing of the weapon taken out.
       Over 25 degrees in one frame at 30 frames a second is a flip that one can see
The edge is judged only while the blade moves fast across itself. A thrust has no edge to judge, and the print says so.
Every weapon that hangs below a hand is measured on its own, left and right. A hammer or an axe strikes with its head:
the same question, with --blade for the head.

--weapon, --socket  as in clip_sheet.py, also two weapons at once; --anims, --map too
--hit SECONDS       moment of contact; without it the fastest moment of each weapon is taken
--blade FROM,TO     where the blade is, in shares of the way from the hand to the tip (.45,.95; the head of an axe .8,1)
--axis x,y,z        direction from the hand to the tip in the weapon's own space, when the guess is wrong
--sharp x,y,z       direction of the only sharp side (axe, sabre) in the weapon's own space. Then a blow with the back counts
                    as 180 degrees; without it both sides are edges
--all               print every frame, not only the fast ones and the flips
--out FILE          the numbers of every frame as .json
Needs numpy. It says nothing about wrists, depth in the body or whether the blow looks strong.
"""
import argparse
import json

import numpy as np

import rigio as R
from clip_sheet import Scene


def vector(text):
    try:
        v = np.array([float(x) for x in text.split(",")])
        assert v.shape == (3,) and v.any()
        return R.unit(v)
    except (ValueError, AssertionError):
        R.stop(f"{text}: write a direction as x,y,z, for instance 0,1,0")


def shape(parts, axis=None, sharp=None, part=(.45, .95)):
    """Of a weapon at rest in the space of the bone it hangs on, zero point in the hand: direction to the tip, edge, flat,
    the point that is watched, how many times wider than thick, length from hand to tip."""
    P = np.concatenate([np.einsum("nk,nkj->nj", bary, V[F[f]]) for V, F in parts for f, bary in [R.sample(V, F, 6000)]])
    if axis is None:
        axis = np.linalg.eigh(np.cov(P.T))[1][:, 2]
        axis = axis if P[np.abs(P @ axis).argmax()] @ axis > 0 else -axis       # the far end is the tip
    x = np.cross(axis, np.eye(3)[np.abs(axis).argmin()])
    x = R.unit(x)
    y = np.cross(axis, x)
    along = P @ axis
    B = P[(along > along.max() * part[0]) & (along < along.max() * part[1])]
    if len(B) < 20:
        R.stop(f"nothing of the weapon lies between {part[0]:.0%} and {part[1]:.0%} of the way to its tip; see --blade and --axis")
    q = np.stack([B @ x, B @ y], 1)
    w, U = np.linalg.eigh(np.cov(q.T))
    edge = x * U[0, 1] + y * U[1, 1]
    if sharp is not None:
        edge = R.unit(sharp - axis * (sharp @ axis))
    at = part[0] + (part[1] - part[0]) * .6
    point = x * q[:, 0].mean() + y * q[:, 1].mean() + axis * along.max() * at
    return axis, edge, np.cross(axis, edge), point, float(np.sqrt(w[1] / max(w[0], 1e-12))), float(along.max())


def follow(W, form, fps):
    """Per step from frame to frame: speed across and along the blade in m/s, angle of the way from the edge towards the
    flat (signed, -180 to 180), roll in degrees."""
    M = R.clean(W)
    A, E, N = (np.einsum("nij,j->ni", M, v) for v in form[:3])
    P = np.einsum("nij,j->ni", W[:, :3, :3], form[3]) + W[:, :3, 3]
    v = np.diff(P, axis=0) * fps
    a, e, n = (R.unit(X[1:] + X[:-1]) for X in (A, E, N))
    along = (v * a).sum(1)
    across = v - along[:, None] * a
    way = np.degrees(np.arctan2((across * n).sum(1), (across * e).sum(1)))
    b = np.einsum("nij,nj->ni", R.swing(A[:-1], A[1:]), E[:-1])                 # the edge, had the weapon only swung
    roll = np.degrees(np.arctan2((np.cross(b, E[1:]) * A[1:]).sum(1), (b * E[1:]).sum(1)))
    return np.linalg.norm(across, axis=1), np.abs(along), way, roll


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("figure")
    for k in ("clip", "anims", "weapon", "socket", "map", "axis", "sharp", "out"):
        ap.add_argument("--" + k)
    ap.add_argument("--hit", type=float)
    ap.add_argument("--blade", default=".45,.95")
    ap.add_argument("--skip", default="")
    ap.add_argument("--fps", type=float, default=30)
    ap.add_argument("--all", action="store_true")
    a = ap.parse_args()
    try:
        part = tuple(float(x) for x in a.blade.split(","))
        assert len(part) == 2 and 0 <= part[0] < part[1] <= 1
    except (ValueError, AssertionError):
        R.stop(f"--blade {a.blade}: write two shares between 0 and 1, for instance .8,1")
    sc = Scene(a)
    if not sc.weapon:
        R.stop(sc.note)
    if len(sc.time) < 3:
        R.stop(f"{sc.clip} has fewer than three frames; there is no way to judge")
    groups = {}                             # the parts of one weapon hang on one hand
    for n, V, F in sc.weapon:
        groups.setdefault(sc.hand_of(n) or sc.g.names[n], []).append((n, V, F))
    report = {}
    for side, L in groups.items():
        home = L[0][0]
        back = np.linalg.inv(sc.W[0, home])
        parts = [(V @ (back @ sc.W[0, n])[:3, :3].T + (back @ sc.W[0, n])[:3, 3], F) for n, V, F in L]
        form = shape(parts, a.axis and vector(a.axis), None if a.sharp is None else vector(a.sharp), part)
        speed, along, way, roll = follow(sc.W[:, home], form, a.fps)
        name = {"l": "left hand", "r": "right hand"}.get(side, side)
        size = float(np.linalg.norm(sc.W[0, home, :3, 0]))
        print(f"{sc.clip}, {name}: {form[5] * size * 100:.0f} cm from hand to tip, blade {form[4]:.1f} times as wide as thick")
        if form[4] < 1.3 and a.sharp is None:
            print("  as thick as wide: no edge to judge. A hammer or an axe: give its head with --blade .8,1")
            continue
        off = np.abs(way) if a.sharp else 90 - np.abs(np.abs(way) - 90)
        fast = (speed > .35 * np.hypot(speed, along).max()) & (speed > along)
        k = int(np.clip(round(a.hit * a.fps) if a.hit is not None else speed.argmax() + 1, 1, len(speed) - 1))
        near = np.zeros(len(speed), bool)
        near[max(k - 2, 0):k + 1] = True    # two steps into the contact and one out of it
        near &= fast
        flips = np.flatnonzero(np.abs(roll) * a.fps / 30 > 25)
        print("   from-to s    across m/s   edge   roll")
        for i in range(len(speed)):
            if a.all or fast[i] or i in flips:
                say = "" if not fast[i] else "ok" if off[i] < 20 else "look" if off[i] <= 30 else "FLAT" if off[i] < 135 else "BACK"
                print(f"   {sc.time[i]:.2f}-{sc.time[i + 1]:.2f} {speed[i]:10.1f}   " + (f"{off[i]:4.0f} {say:5s}" if fast[i] else "   -      ") + f"{abs(roll[i]):6.0f}"
                      + (" FLIP" if i in flips else "") + ("   <- hit" if i in (k - 1, k) else ""))
        told = {}
        if near.any():
            told["edge_at_hit"] = round(float(np.average(off[near], weights=speed[near])), 1)
            word = "the edge leads" if told["edge_at_hit"] < 20 else "look at it" if told["edge_at_hit"] <= 30 else "THE FLAT HITS" if told["edge_at_hit"] < 135 else "THE BACK HITS"
            print(f"  at the hit ({sc.time[k]:.2f} s{'' if a.hit is not None else ', the fastest moment; better give --hit'}): {told['edge_at_hit']:.0f} degrees off the edge, {word}")
            if told["edge_at_hit"] >= 20:
                g = np.arange(-180, 180, 2) if a.sharp else np.arange(-90, 90, 2)
                x = (way[near][None] - g[:, None] + 180) % 360 - 180
                x = np.abs(x) if a.sharp else 90 - np.abs(np.abs(x) - 90)
                x = np.average(x, axis=1, weights=speed[near])
                told["best_turn"], told["edge_after_it"] = int(g[x.argmin()]), round(float(x.min()), 1)
                print(f"  one turn of the weapon in the hand by {told['best_turn']} degrees (right hand rule, thumb to the tip) would leave {x.min():.0f}")
        else:
            print(f"  at the hit ({sc.time[k]:.2f} s) the weapon goes along its own length or hardly moves: a thrust or a push, no edge to judge")
        if fast.any():
            sides = np.sign(np.cos(np.radians(way[fast])))
            print(f"  fast part: {np.average(off[fast], weights=speed[fast]):.0f} degrees on average, {off[fast].max():.0f} at worst"
                  + (";  first one side of the blade leads, then the other" if (sides != sides[0]).any() and not a.sharp else ""))
        i = int(np.abs(roll).argmax())
        print(f"  roll: {np.abs(roll[i]):.0f} degrees at most in one frame, at {sc.time[i + 1]:.2f} s" + (f"; {len(flips)} frames FLIP" if len(flips) else ""))
        report[name] = dict(told, hit_frame=k, most_roll=round(float(np.abs(roll).max()), 1), flips=(flips + 1).tolist(), fast=(np.flatnonzero(fast) + 1).tolist(),
                            across_m_s=speed.round(2).tolist(), edge_off=off.round(1).tolist(), roll=roll.round(1).tolist())
    if a.out:
        json.dump(dict(clip=sc.clip, made_from=R.stamp(a.figure, a.anims, *(a.weapon or "").split(",")), fps=a.fps, weapons=report), open(a.out, "w"), indent=1)


if __name__ == "__main__":
    main()
