"""Measures a recording of what left the game's mixer: loudness, peaks, holes, dropouts, clicks; with a table of bus
levels also how far speech stood out; with the script file also which spoken lines a recogniser understood.

  python check_mix.py mix.wav --levels mix.csv --script lines.json --ear-python EAR/python

mix.csv is written by the game while it records, one row per second, levels in dB (RMS of that second, -120 for silence):
  second,phase,music,ambience,effects,ui,speech
  0,menu,-31.0,-40.2,-120,-60.1,-120
Every column except second and phase is a bus; the one named by --speech-bus (speech) is compared with the rest.
Record 32-bit float before the limiter if you can: then a level above full scale shows. Needs numpy, scipy, soundfile, pyloudnorm."""
import argparse, csv, sys, tempfile
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
from voicelib import db, ear, ear_options, get_lines, hear, line_id, match, plain, read_script


def stereo(x):
    """The sound device decides how many channels there are; most players hear two. The bass channel is left out."""
    if x.shape[1] <= 2: return x if x.shape[1] == 2 else np.repeat(x, 2, 1)
    y = x[:, :2] + .7071 * x[:, 2:3]
    for i in range(4, x.shape[1] - 1, 2): y = y + .7071 * x[:, i:i + 2]
    return y


def lufs(x, sr):
    import pyloudnorm
    if len(x) < .5 * sr or np.abs(x).max() < 1e-5: return -70.
    v = pyloudnorm.Meter(sr).integrated_loudness(x.astype(np.float64)); return float(v) if np.isfinite(v) else -70.


def true_peak(x): return max(float(np.abs(resample_poly(x[i:i + 480000], 4, 1, axis=0)).max()) for i in range(0, len(x), 480000))


def clicks(x, sr):
    """Single jumps in the wave. A hard attack can look like one: zoom in before you go hunting."""
    d = np.abs(np.diff(x.mean(1), 2)); w = int(.004 * sr); near = np.convolve(d, np.ones(w) / w, "same"); out = []
    for h in np.where((d > .03) & (d > 14 * (near - d / w) + 1e-5))[0]:
        if not out or h - out[-1] > .02 * sr: out.append(int(h))
    return [round(h / sr, 3) for h in out]


def holes(x, sr):
    on = np.where(np.abs(x).max(1) > 1e-4)[0]; k = sr // 50; e = np.sqrt((x[:len(x) // k * k].reshape(-1, k, 2) ** 2).mean((1, 2))); quiet = e < 10 ** (-62 / 20)
    z = np.flatnonzero(np.diff(np.concatenate([[0], quiet.view(np.int8), [0]]))).reshape(-1, 2)
    gaps = [(round(float(a) * .02, 2), round(float(b - a) * .02, 2)) for a, b in z if (b - a) * .02 >= .15 and a * k > on[0] and b * k < on[-1]]
    z = np.flatnonzero(np.diff(np.concatenate([[0], (np.abs(x).max(1) == 0).view(np.int8), [0]]))).reshape(-1, 2)
    return gaps, [(round(float(a) / sr, 3), int(b - a)) for a, b in z if b - a >= 64 and a > on[0] and b < on[-1]]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("mix"); p.add_argument("--levels"); p.add_argument("--speech-bus", default="speech"); p.add_argument("--script"); ear_options(p); a = p.parse_args()
    if not Path(a.mix).exists(): sys.exit(f"no file {a.mix}")
    full, sr = sf.read(a.mix, dtype="float32", always_2d=True); x = stereo(full); n = len(x)
    if np.abs(x).max() < 1e-4: sys.exit(f"{a.mix} is silent: was the game started with sound, and was its window allowed to play in the background?")
    print(f"{a.mix}: {n / sr:.1f} s, {full.shape[1]} channels, {sr} Hz\nintegrated {lufs(x, sr):.1f} LUFS, true peak {db(true_peak(x)):.1f} dBTP")
    st = [lufs(x[i:i + 3 * sr], sr) for i in range(0, n - 3 * sr, sr)]
    if st: print(f"3-second loudness: quietest {min(st):.1f}, median {np.median(st):.1f}, loudest {max(st):.1f} LUFS")
    gaps, drops = holes(x, sr); c = clicks(x, sr)
    print(f"holes of 0.15 s and more (second, length): {gaps[:10] or 'none'}\ndropouts to exact zero (second, samples): {drops[:10] or 'none'}\nsuspicious jumps: {len(c)} {c[:15]}")
    if not a.levels: return
    rows = list(csv.DictReader(open(a.levels, encoding="utf-8-sig"))); bus = [k for k in rows[0] if k and k not in ("second", "phase")] if rows else []
    if a.speech_bus not in bus: sys.exit(f"{a.levels} has no column {a.speech_bus}; it has {', '.join(bus) or 'nothing'}")
    lin = lambda r, k: 10 ** (float(r[k]) / 10); mean = lambda rs, k: 10 * np.log10(np.mean([lin(r, k) for r in rs]) + 1e-12)
    for ph in dict.fromkeys(r.get("phase", "") for r in rows):
        rs = [r for r in rows if r.get("phase", "") == ph]; seg = np.concatenate([x[int(float(r["second"]) * sr):int((float(r["second"]) + 1) * sr)] for r in rs])
        print(f"  {ph or 'all':12s}{len(rs):4d} s {lufs(seg, sr):6.1f} LUFS | " + " ".join(f"{k} {mean(rs, k):.0f}" for k in bus))
    rest = lambda r: 10 * np.log10(sum(lin(r, k) for k in bus if k != a.speech_bus) + 1e-12); on = [float(r[a.speech_bus]) > -50 for r in rows]
    talk = [r for r, o in zip(rows, on) if o]; still = [r for r, o in zip(rows, on) if not o]
    if not talk: print("nobody spoke"); return
    over = [float(r[a.speech_bus]) - rest(r) for r in talk]
    print(f"speech over everything else: median {np.median(over):+.1f} dB, worst {min(over):+.1f} dB at second {talk[int(np.argmin(over))]['second']}")
    if still: print(f"everything else is {np.median([rest(r) for r in talk]) - np.median([rest(r) for r in still]):+.1f} dB while somebody speaks (rough: other scenes count as well)")
    if not a.script: return
    L = get_lines(read_script(a.script)); pieces, i = [], 0
    while i < len(on):
        if on[i]:
            j = i
            while j + 1 < len(on) and on[j + 1] and j - i < 5: j += 1                # a line or two; the recogniser gets lost in longer ones
            pieces.append((float(rows[i]["second"]) - .5, float(rows[j]["second"]) + 1.3)); i = j
        i += 1
    with tempfile.TemporaryDirectory() as t:
        files = []
        for k, (s, e) in enumerate(pieces): f = str(Path(t) / f"{k}.wav"); sf.write(f, x[max(0, int(s * sr)):int(e * sr)], sr); files.append(f)
        got = hear(files, Path(t) / "h.json", **ear(a))
    for f, (s, e) in zip(files, pieces):
        h = got[f]["text"]; best = max(L, key=lambda l: match(l.text, h)); print(f"  {s:6.1f} s  {match(best.text, h):.2f} {line_id(best)} \"{plain(best.text)}\" | heard: {h}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8", errors="replace"); main()
