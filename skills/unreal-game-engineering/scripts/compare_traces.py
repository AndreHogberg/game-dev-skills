"""Compares two text records of the same matches, line by line, and says where they part for the first time. For ports (old game against new one)
and for changes that should change nothing.

  python compare_traces.py old/trace.txt new/trace.txt
  python compare_traces.py old.txt new.txt --abs 1e-3 --rel 1e-5 --angle face --context 12

Numbers may differ by abs + rel * size; everything else must be equal. A number that follows a word given with --angle may also differ by full turns.
Only the first difference of a match means anything: what comes after it are its consequences. So the record is cut at lines that begin with
the --cut word ("match" if you do not say otherwise) and each piece gives its first difference. Exit code 0 = the same, 1 = different, 2 = cannot compare."""
import argparse, collections, itertools, math, re, sys

NUMBER = re.compile(r"[-+]?(\d+\.?\d*|\.\d+)([eE][-+]?\d+)?$")

def same(a, b, o):
    """None, or what differs"""
    if a == b: return None
    x, y = a.split(), b.split()
    if len(x) != len(y): return "another number of words"
    for i, (p, q) in enumerate(zip(x, y)):
        if p == q: continue
        if not (NUMBER.match(p) and NUMBER.match(q)): return f"{p} / {q}"
        d = float(p) - float(q)
        if i and x[i - 1] in o.angle: d = math.remainder(d, 2 * math.pi)
        if abs(d) > o.abs + o.rel * max(abs(float(p)), abs(float(q))): return f"{p} / {q} (off by {abs(d):.3g})"
    return None

def pieces(path, cut):
    """[(title, first line number, lines)]"""
    try: text = open(path, encoding="utf-8-sig").read().splitlines()
    except OSError as e: print(f"cannot read {path}: {e.strerror}", file=sys.stderr); sys.exit(2)
    out = []
    for n, l in enumerate(text, 1):
        if not out or l.split(" ", 1)[0] == cut: out.append((l, n, []))
        out[-1][2].append(l)
    if not out: print(f"{path} is empty", file=sys.stderr); sys.exit(2)
    return out

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("a"); p.add_argument("b"); p.add_argument("--abs", type=float, default=1e-4); p.add_argument("--rel", type=float, default=2e-6)
    p.add_argument("--angle", action="append", default=[]); p.add_argument("--cut", default="match"); p.add_argument("--context", type=int, default=6)
    o = p.parse_args(); A, B = pieces(o.a, o.cut), pieces(o.b, o.cut); equal = lines = 0; kinds = collections.Counter()
    for one, two in itertools.zip_longest(A, B):
        if not one or not two: print(f"only in {o.a if one else o.b}: {(one or two)[0]}"); kinds["missing"] += 1; continue
        for i, (l, r) in enumerate(itertools.zip_longest(one[2], two[2])):
            why = "one record ends here" if l is None or r is None else same(l, r, o)
            if why: break
            lines += 1
        else: equal += 1; continue
        kinds[re.sub(r"[-+.\d]+", "#", l or r)[:60]] += 1
        if sum(kinds.values()) > 5: continue # the rest is counted only
        print(f"\n{one[0]}: first difference at line {one[1] + i} / {two[1] + i}: {why}")
        for k in range(max(0, i - o.context), i): print(f"      {one[2][k]}")
        print(f"  A   {l}\n  B   {r}")
    print(f"\n{equal} of {max(len(A), len(B))} pieces are the same, {lines} lines compared up to the first difference")
    if kinds: print("first differences by kind of line:"); [print(f"  {n:4} x {k}") for k, n in kinds.most_common(10)]
    sys.exit(1 if kinds else 0)

if __name__ == "__main__": main()
