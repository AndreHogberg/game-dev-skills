"""Checks the finished voice files, not the takes: what the effects or a cut have broken shows only here.

  python check_lines.py lines.json voice/final --ear-python EAR/python

Per line: is it there, silence before and after, holes, level against the others, peaks, clipping, pace, text as heard,
said twice. Lines are listed worst first; exit code 1 if something is wrong. --no-ear leaves the recogniser out.
Needs numpy, scipy, soundfile; for the text torch + transformers here or in --ear-python."""
import argparse, sys
from pathlib import Path
import numpy as np, soundfile as sf
from voicelib import active, agree, csv, db, doubled, ear, ear_options, envelope, file_name, get_lines, hear, load, plain, read_script, repeated


def measure(path):
    x, sr = sf.read(str(path), dtype="float32", always_2d=True); peak = float(np.abs(x).max()); m = x.mean(1); faults = []
    if peak < .001: return dict(seconds=len(x) / sr, level=-99., faults=["silent"])
    e = envelope(m, sr, 10); on = np.where(e > e.max() * .03)[0]; inner = e[on[0]:on[-1] + 1] > e.max() * .02
    edge = np.flatnonzero(np.diff(np.concatenate([[1], inner.astype(int), [1]]))); hole = max((edge[1::2] - edge[::2]), default=0) / 100
    top = np.abs(x) >= peak * .9999; run = max((int((top[i:i + 4].all(0)).any()) for i in np.flatnonzero(top.any(1))[:2000]), default=0)
    before, after = on[0] / 100, (len(e) - 1 - on[-1]) / 100
    if before > .08: faults.append(f"{before:.2f} s of silence before it")
    if after > .6: faults.append(f"{after:.2f} s of silence after it")
    if hole > .9: faults.append(f"a hole of {hole:.1f} s")
    if peak > .95: faults.append(f"peak {db(peak):.1f} dBFS")
    if run and peak > .5: faults.append("clipped")
    if abs(float(m.mean())) > .01: faults.append("not centred on zero")
    if sr != 48000: faults.append(f"{sr} Hz")
    return dict(seconds=len(x) / sr, spoken=(on[-1] - on[0] + 1) / 100, level=db(active(m, sr)), faults=faults)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("script"); p.add_argument("folder"); p.add_argument("--speaker"); p.add_argument("--cue"); p.add_argument("--max-seconds", type=float, default=7)
    p.add_argument("--no-ear", action="store_true"); p.add_argument("--good", type=float, default=.85); ear_options(p); a = p.parse_args()
    doc = read_script(a.script); L = get_lines(doc, csv(a.speaker), csv(a.cue)); folder = Path(a.folder); rows, there = [], {}
    if not folder.is_dir(): sys.exit(f"no folder {folder}")
    for l in L:
        f = folder / f"{file_name(l)}.wav"
        if f.exists(): there[l] = (f, measure(f))
        else: rows.append((0, file_name(l), ["missing"], plain(l.text), ""))
    heard = {} if a.no_ear or not there else hear([f for f, _ in there.values()], folder.parent / "heard.json", **ear(a))
    mid = float(np.median([m["level"] for _, m in there.values()])) if there else 0
    pace = [m["spoken"] / max(1, len(plain(l.text))) for l, (_, m) in there.items() if "spoken" in m and len(plain(l.text)) > 12]
    usual = float(np.median(pace)) if pace else 0
    for l, (f, m) in there.items():
        text, bad = plain(l.text), list(m["faults"]); r = 1.; h = heard.get(str(f), {}).get("text", "")
        if abs(m["level"] - mid) > 2: bad.append(f"{m['level'] - mid:+.1f} dB against the others")
        if m["seconds"] > a.max_seconds: bad.append(f"{m['seconds']:.1f} s long")
        if usual and len(text) > 12 and not usual / 2 < m.get("spoken", 0) / len(text) < usual * 2: bad.append(f"pace {m.get('spoken', 0) / len(text) / usual:.1f} times the usual")
        if repeated(text, load(f)): bad.append("much too long for its words: said twice?")
        if heard:
            r = agree(doc, text, h)
            if doubled(doc, text, h): bad.append("a phrase is said twice")
            if r < a.good: bad.append(f"text {r:.2f}")
        if bad: rows.append((r, f.stem, bad, text, h))
    for r, name, bad, text, h in sorted(rows): print(f"{name:36s} {', '.join(bad)} | {text}" + (f" | heard: {h}" if h and agree(doc, text, h) < 1 else ""))
    extra = sorted({f.stem for f in folder.glob("VO_*.wav")} - {file_name(l) for l in get_lines(doc)})
    if extra: print(f"{len(extra)} files without a line in the script: {', '.join(extra[:8])}")
    sec = sum(m["seconds"] for _, m in there.values()); print(f"{len(there)} of {len(L)} lines there, {sec / 60:.1f} minutes, level {mid:.1f} dBFS, {len(rows)} to look at")
    if a.no_ear: print("the words were NOT checked (--no-ear)")
    sys.exit(bool(rows))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8", errors="replace"); main()
