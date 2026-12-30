"""Finds doubled, missing and late sounds in a log of everything the game started, with no ear and no recording.

  python sound_log.py log.csv --rules rules.json

log.csv, one row per event and per sound start, in seconds and metres; x and y empty for a sound without a place:
  time,id,x,y
  12.40,event.lap_end,,
  12.45,sound.bell,,
  12.52,say.announcer.lap,,
x and y are the two directions on the ground; where the height is called y, as in Unity, write x and z.
Write the triggers (what happened) into the same log as the sounds (what was played): only then can a missing one be found.

rules.json, everything optional; names may contain *:
{ "ignore": ["sound.ambience.*"],                                         not looked at for doubles
  "once": {"sound.bell": 3, "sound.door": [0.5, 4]},                      never twice within so many seconds, anywhere or within so many metres;
                                                                          for a quick weapon a number below its own rhythm: "sound.rifle": 0.05
  "after": [["event.lap_end", "sound.bell", 1.0]],                        must follow within so many seconds
  "not_both": [["sound.crash", "sound.crash_final", 0.3, 2.0]] }          not both within seconds and metres

Exit code 1 if something was found. Needs only the standard library."""
import argparse, collections, csv, json, math, statistics, sys
from fnmatch import fnmatch
from pathlib import Path


def near(a, b, metres):
    if (a["x"] is None) != (b["x"] is None): return False
    return a["x"] is None or math.hypot(a["x"] - b["x"], a["y"] - b["y"]) <= metres


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("log"); p.add_argument("--rules"); p.add_argument("--same-seconds", type=float, default=.12); p.add_argument("--same-metres", type=float, default=1.5)
    p.add_argument("--show", type=int, default=5); a = p.parse_args(); rules = json.loads(Path(a.rules).read_text(encoding="utf-8-sig")) if a.rules else {}; E = []
    with open(a.log, encoding="utf-8-sig", newline="") as f:
        for n, r in enumerate(csv.DictReader(f), 2):
            try: E.append(dict(t=float(r["time"]), id=r["id"].strip(), x=float(r["x"]) if r.get("x") else None, y=float(r["y"]) if r.get("y") else 0.))
            except (KeyError, ValueError, AttributeError): sys.exit(f"{a.log} line {n}: needs time,id,x,y and has {r}")
    if not E: sys.exit(f"{a.log} is empty")
    E.sort(key=lambda e: e["t"]); total = collections.Counter(e["id"] for e in E); found = 0
    where = lambda e: f"{e['t']:8.2f} s {e['id']}" + (f" at {e['x']:.1f} {e['y']:.1f}" if e["x"] is not None else "")
    def report(title, rows, of):
        nonlocal found
        if not rows: return
        found += len(rows); print(f"\n{title}: {len(rows)} of {of}"); print("\n".join("  " + r for r in rows[:a.show])); print(f"  ... and {len(rows) - a.show} more") if len(rows) > a.show else None

    def pairs(xs, ys, seconds, metres):
        """for every x the ys up to `seconds` later, near it"""
        for e in xs:
            for f in ys:
                if f is not e and 0 <= f["t"] - e["t"] <= seconds and near(e, f, metres): yield e, f

    by = collections.defaultdict(list)
    for e in E: by[e["id"]].append(e)
    for id_, es in by.items():
        if any(fnmatch(id_, g) for g in rules.get("ignore", [])): continue
        once = next((s for g, s in rules.get("once", {}).items() if fnmatch(id_, g)), None); rows = []
        once, reach = once if isinstance(once, list) else (once, 1e9)
        for i, e in enumerate(es[1:], 1):
            for f in reversed(es[max(0, i - 40):i]):
                if e["t"] - f["t"] > (once if once is not None else a.same_seconds): break
                if near(e, f, a.same_metres if once is None else reach) or once is not None and reach == 1e9: rows.append(f"{where(f)}, again {e['t'] - f['t']:.3f} s later"); break
        report(f"twice{'' if once is None else ' within ' + format(once, 'g') + ' s'}: {id_}", rows, len(es))
    pick = lambda g: [e for k, es in by.items() if fnmatch(k, g) for e in es]
    for g, h, s, m in rules.get("not_both", []):
        xs, ys = pick(g), pick(h); hit = list(pairs(xs, ys, s, m)) + ([] if g == h else list(pairs(ys, xs, s, m)))
        report(f"both {g} and {h} within {s:g} s and {m:g} m", [f"{where(e)}, {f['id']} {f['t'] - e['t']:.3f} s later" for e, f in hit], len(xs) + len(ys))
    for g, h, s in rules.get("after", []):
        xs, ys = pick(g), sorted(pick(h), key=lambda e: e["t"]); lost, late = [], []
        if not xs: print(f"\n{g} never happened, so nothing is known about {h}"); continue
        for e in xs:
            f = next((f for f in ys if 0 <= f["t"] - e["t"] <= s), None)
            if f: late.append(f["t"] - e["t"])
            else: lost.append(where(e))
        report(f"{h} missing within {s:g} s after {g}", lost, len(xs))
        if late: print(f"\n{h} follows {g} after {statistics.median(late):.3f} s (median), {max(late):.3f} s at most, {len(late)} of {len(xs)} times")
    span = E[-1]["t"] - E[0]["t"]; print(f"\n{len(E)} entries, {len(total)} different, {span:.0f} s; most often: " + ", ".join(f"{k} {n}" for k, n in total.most_common(6))); print(f"{found} to look at" if found else "nothing doubled or missing"); sys.exit(bool(found))


if __name__ == "__main__": main()
