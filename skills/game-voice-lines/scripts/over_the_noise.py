"""Can the lines be understood while the game is loud? Mixes each finished line over a bed, lets the recogniser listen, and
compares speakers and treatments.

  python over_the_noise.py lines.json voice/final --bed fight.wav --bed music.wav --levels 6,0,-6 --ear-python EAR/python

--levels: how many dB the speech lies above everything else (negative: below it). The beds are made equally loud and added.
Give the untreated voices as a second folder (--against voice/dry) to see what the effects cost. A line counts as understood
from 0.85 of its letters. Read the differences, not the numbers themselves: the recogniser knows no game words, and an ear
that knows the line hears more. Needs numpy, scipy, soundfile, and torch + transformers here or in --ear-python."""
import argparse, collections, sys, tempfile
from pathlib import Path
import numpy as np, soundfile as sf
from voicelib import SR, active, csv, ear, ear_options, file_name, get_lines, hear, load, match, read_script


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("script"); p.add_argument("folder"); p.add_argument("--bed", action="append", required=True); p.add_argument("--against")
    p.add_argument("--levels", default="6,0,-6"); p.add_argument("--speaker"); p.add_argument("--good", type=float, default=.85); p.add_argument("--worst", type=int, default=3)
    ear_options(p); a = p.parse_args(); doc = read_script(a.script); L = get_lines(doc, csv(a.speaker)); levels = [float(v) for v in a.levels.split(",")]
    beds = [load(b) for b in a.bed]; n = max(map(len, beds)); bed = sum(np.resize(b / np.sqrt((b ** 2).mean()), n) for b in beds); bed /= np.sqrt((bed ** 2).mean())
    folders = [("treated" if a.against else "", Path(a.folder))] + ([("against", Path(a.against))] if a.against else []); jobs = {}
    with tempfile.TemporaryDirectory() as t:
        for tag, folder in folders:
            for i, l in enumerate(L):
                f = folder / f"{file_name(l)}.wav"
                if not f.exists(): continue
                x = np.concatenate([np.zeros(SR // 4, np.float32), load(f), np.zeros(SR // 4, np.float32)]); x /= active(x)
                b = np.resize(np.roll(bed, -i * 7 * SR // 3), len(x))                # another piece of the bed for every line
                for lv in levels:
                    y = x + b * 10 ** (-lv / 20); o = str(Path(t) / f"{tag}_{lv:g}_{f.stem}.wav"); sf.write(o, y / np.abs(y).max() * .8, SR); jobs[o] = (l, tag, lv)
        if not jobs: sys.exit("no finished lines found")
        got = hear(list(jobs), Path(t) / "heard.json", **ear(a))
    q = collections.defaultdict(list)
    for o, (l, tag, lv) in jobs.items(): q[(l.speaker, tag, lv)].append((match(l.text, got[o]["text"]), l.text, got[o]["text"]))
    print("speaker".ljust(28) + "".join(f"{f'{lv:+g} dB':>12s}" for lv in levels))
    for sp in dict.fromkeys(l.speaker for l in L):
        for tag, _ in folders:
            r = [q.get((sp, tag, lv), []) for lv in levels]
            if any(r): print(f"{sp + (' ' + tag if tag else ''):28s}" + "".join(f"{f'{sum(m >= a.good for m, _, _ in v)}/{len(v)}':>12s}" for v in r))
    print("\nhardest at", f"{levels[0]:+g} dB")
    for (sp, tag, lv), v in q.items():
        if lv == levels[0]:
            for m, text, h in sorted(v)[:a.worst]:
                if m < a.good: print(f"  {sp} {tag} {m:.2f} | {text} | heard: {h}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8", errors="replace"); main()
