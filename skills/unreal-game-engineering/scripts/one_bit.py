"""Is this one flipped bit? For absurd numbers in a crash, and for two files that should be equal.

  python one_bit.py 288230376169309659                  a number, decimal or 0x..., read as a 64-bit value
  python one_bit.py 0x040001e583ac94b0
  python one_bit.py first.bin second.bin [--word 4]     where two files of the same size differ, and in which bit of each word (4 or 8 bytes, default 8)

A single wrong bit, and above all the same bit again and again in different programs, points to the computer's memory and not to your code.
Exit code 0: no difference; 1: explained by single bits; 2: something else. Needs only Python 3.9."""
import collections, sys
from pathlib import Path

def number(text):
    v = int(text, 0)
    if not 0 < v < 1 << 64: sys.exit("give a number between 1 and 2^64 - 1")
    top = v.bit_length() - 1; rest = v & ~(1 << top)
    print(f"{v} = {v:#018x}, highest bit set: {top}, without it: {rest} = {rest:#x}")
    pointer = 0x10000 <= rest < 1 << 47
    if not rest: print(f"Exactly bit {top} and nothing else. " + ("A 0 with one flipped bit looks like this; so does a constant that somebody wrote on purpose." if top >= 40 else "An ordinary power of two.")); return 1 if top >= 40 else 2
    if top >= 40 and rest < 1 << 32: print(f"Looks like one flipped bit: bit {top} on top of the ordinary number {rest}."); return 1
    if top >= 48 and pointer: print(f"Looks like one flipped bit: bit {top} on top of an ordinary address."); return 1
    print("Not obviously a single bit. If you know the right value, write both into two files and compare them."); return 2

def files(a, b, word):
    x, y = Path(a).read_bytes(), Path(b).read_bytes()
    if len(x) != len(y): print(f"different sizes: {len(x)} and {len(y)} bytes, so this is not a matter of single bits"); return 2
    if x == y: print(f"equal, {len(x)} bytes"); return 0
    if x.lower() == y.lower(): print(f"only upper and lower case of letters differ, {sum(p != q for p, q in zip(x, y))} times. That is also one bit each, but somebody wrote the word in two ways: no damage"); return 2
    bits, words, many = collections.Counter(), 0, 0
    for at in range(0, len(x), 1 << 16):
        if x[at:at + (1 << 16)] == y[at:at + (1 << 16)]: continue
        for i in range(at, min(at + (1 << 16), len(x)), word):
            p, q = (int.from_bytes(z[i:i + word], "little") for z in (x, y))
            if p == q: continue
            words += 1; d = p ^ q; n = bin(d).count("1"); many += n > 1
            if n == 1: bits[d.bit_length() - 1] += 1
            if words <= 20: print(f"  byte {i}: {p:#0{word * 2 + 2}x} and {q:#0{word * 2 + 2}x}, " + (f"bit {d.bit_length() - 1} is {'set' if q > p else 'cleared'} in the second" if n == 1 else f"{n} bits differ"))
    print(f"{words} of {(len(x) + word - 1) // word} words differ" + ("; single bits: " + ", ".join(f"bit {k} x {c}" for k, c in bits.most_common()) if bits else "") + (f"; {many} with more than one bit" if many else ""))
    if not many and words <= 8: print("Explained by single flipped bits. Make the file again from its source, compare three times, and note time, program and bit."); return 1
    print("Too much for single bits: another version, another compression, or a damaged copy."); return 2

if __name__ == "__main__":
    a = sys.argv[1:]; word = 8
    if "--word" in a: i = a.index("--word"); word = int(a[i + 1]); del a[i:i + 2]
    if a in ([], ["--help"], ["-h"]) or len(a) > 2 or word not in (4, 8): print(__doc__); sys.exit(0 if a in (["--help"], ["-h"]) else 64)
    if len(a) == 2: sys.exit(files(*a, word))
    try: sys.exit(number(a[0]))
    except ValueError: sys.exit(f"{a[0]} is not a number; to compare, name two files")
