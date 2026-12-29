"""Deals variants to places so that twins stand far apart: spectators in seats, tree kinds in a wood, crates in a hall.

  python spread.py places.json --kinds 8 --out dealt.json
  python spread.py places.json --kinds "oak:3,birch:1,pine:1" --rare "dead_tree:2"

places.json: a list of [x, y] or [x, y, z] in metres (more numbers per entry are kept but not used). --kinds: a number, or names with weights.
--rare: kinds that may appear only so many times in all; use it for the one figure everybody remembers.
Writes {"kind": [..one name per place..]} and prints the distance between the nearest twins, for a random deal and for this one.
Distance is measured straight, so "one row up, same column" counts as near, which is what the eye sees too. Needs numpy, scipy."""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.dont_write_bytecode = True
from lookcommon import stop


def twins(P, k):
    """nearest distance between two of the same kind, per place"""
    d = np.full(len(P), np.inf)
    for q in set(k):
        i = np.nonzero(k == q)[0]
        if len(i) > 1:
            d[i] = cKDTree(P[i]).query(P[i], k=2)[0][:, 1]
    return d


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("places"); ap.add_argument("--kinds", required=True); ap.add_argument("--rare", default=""); ap.add_argument("--seed", type=int, default=1); ap.add_argument("--rounds", type=int, default=6); ap.add_argument("--out")
    a = ap.parse_args()
    if not Path(a.places).is_file():
        stop(f"no such file: {a.places}")
    P = np.array([p[:3] for p in json.loads(Path(a.places).read_text(encoding="utf-8"))], float); n = len(P); r = np.random.default_rng(a.seed)
    pairs = lambda t: {q.split(":")[0].strip(): float(q.split(":")[1]) if ":" in q else 1. for q in t.split(",") if q.strip()}
    kinds = {str(i): 1. for i in range(int(a.kinds))} if a.kinds.isdigit() else pairs(a.kinds); rare = {k: int(v) for k, v in pairs(a.rare).items()}
    if not kinds or sum(rare.values()) > n:
        stop("no kinds, or more rare ones than places")
    names = list(kinds) + list(rare); w = np.array(list(kinds.values())); want = np.floor(w / w.sum() * (n - sum(rare.values()))).astype(int)
    while want.sum() < n - sum(rare.values()):
        want[np.argmax(w / w.sum() * n - want)] += 1
    k = np.repeat(np.arange(len(names)), [*want, *rare.values()]); r.shuffle(k); before = twins(P, k)
    # swap: the place with the nearest twin changes its kind with the place where both gain most
    near = [cKDTree(P)] ; m = min(n, 1 + 6 * len(names))
    dist, idx = near[0].query(P, k=m); dist, idx = dist.reshape(n, -1), idx.reshape(n, -1)
    def own(i, kind, without):
        j = (k[idx[i]] == kind) & (idx[i] != i) & (idx[i] != without); return dist[i][j].min() if j.any() else dist[i][-1]
    for _ in range(a.rounds):
        moved = 0
        for i in np.argsort(twins(P, k)):
            now = own(i, k[i], i); best, gain = -1, 1e-6
            for j in r.permutation(n)[:min(n, 120)]:
                if k[j] == k[i]:
                    continue
                g = min(own(i, k[j], j), own(j, k[i], i)) - min(now, own(j, k[j], j))
                if g > gain:
                    best, gain = j, g
            if best >= 0:
                k[i], k[best] = k[best], k[i]; moved += 1
        if not moved:
            break
    after = twins(P, k); f = lambda d: f"nearest twins {d.min():.2f} m apart, one place in ten has a twin nearer than {np.percentile(d, 10):.2f} m"
    print(f"{n} places, {len(names)} kinds\n  random deal  {f(before)}\n  this deal    {f(after)}"); print("  " + ", ".join(f"{q} {int((k == i).sum())}" for i, q in enumerate(names)))
    if a.out:
        Path(a.out).write_text(json.dumps({"kind": [names[i] for i in k]}), encoding="utf-8"); print("wrote", a.out)


if __name__ == "__main__":
    main()
