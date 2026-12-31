"""Compares two heaps of measurements, for example 1000 bot matches before and after a change, and says which differences are more than chance.

  python compare_samples.py before.txt after.txt
  python compare_samples.py before1.txt,before2.txt after.txt --min 30 --only wins

Each line of a file is "name value", one line for each time something was measured ("heavy.wins% 100"). A comma joins several files.
Sigma is the difference divided by its own chance error: below 2 it is noise, above 3 it is real, in between measure more.
"mean squared sigma" over all rows is about 1 when nothing changed at all; that is the number to look at after a port or a clean-up.
Values of one match depend on each other (somebody else has to lose), so take the errors as a good estimate, not as a proof."""
import argparse, collections, math, sys

class Mean:
    def __init__(s): s.n = s.sum = s.squares = 0
    def add(s, x): s.n += 1; s.sum += x; s.squares += x * x
    @property
    def mean(s): return s.sum / s.n
    @property
    def error(s): return math.sqrt(max(0, s.squares / s.n - s.mean ** 2) / (s.n - 1)) if s.n > 1 else math.inf

def load(paths):
    t = collections.OrderedDict()
    for path in paths.split(","):
        try: lines = open(path, encoding="utf-8-sig").read().splitlines()
        except OSError as e: sys.exit(f"cannot read {path}: {e.strerror}")
        for n, l in enumerate(lines, 1):
            if not l.strip() or l.startswith("#"): continue
            try: name, value = l.rsplit(None, 1); x = float(value)
            except ValueError: sys.exit(f"{path}, line {n} is not 'name value': {l[:80]}")
            t.setdefault(name, Mean()).add(x)
    return t

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("a"); p.add_argument("b"); p.add_argument("--min", type=int, default=20, help="rows with fewer values are left out"); p.add_argument("--only", default="")
    o = p.parse_args(); a, b = load(o.a), load(o.b); names = [k for k in a if k in b and o.only in k]; seen = []
    width = max([len(k) for k in names] + [4]); print(f"{'':{width}} {'before':>20} {'after':>20} {'change':>10}  sigma")
    for k in names:
        x, y = a[k], b[k]
        if min(x.n, y.n) < o.min: continue
        d = y.mean - x.mean; e = math.hypot(x.error, y.error); z = d / e if e else (0 if not d else math.copysign(math.inf, d)); seen.append(z)
        print(f"{k:{width}} {x.mean:11.2f} +-{x.error:<6.2f} {y.mean:11.2f} +-{y.error:<6.2f} {d:+10.2f} {z:6.1f}{'  <<<' if abs(z) > 3 else ''}")
    for k in [k for k in a if k not in b] + [k for k in b if k not in a]: print(f"only in one of the two: {k}")
    if not seen: sys.exit(f"no row has {o.min} values on both sides; measure more or say --min")
    finite = [z for z in seen if math.isfinite(z)]
    print(f"{len(seen)} rows, mean squared sigma {sum(z * z for z in finite) / max(1, len(finite)):.2f} (about 1 = nothing but chance), {sum(abs(z) > 3 for z in seen)} beyond 3 sigma")

if __name__ == "__main__": main()
