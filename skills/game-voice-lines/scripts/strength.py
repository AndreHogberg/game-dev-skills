"""Does a voice sound strong or breathy? Numbers for comparing takes, voices and directions.

  python strength.py voice/takes/announcer/*.mp3 voice/final/VO_Announcer_*.wav [--each]

breath  share of the spoken frames that are whispered. Frames with most of their energy above 2.5 kHz are left out:
        those are S, SH, CH, T and F, which a strong voice has as well
chest   share of the energy between 150 and 800 Hz
ring    1 to 4 kHz against 60 to 1000 Hz in dB: a projected voice does not fall away there
pitch   median in Hz; a shouted line goes up to twice the usual pitch of the voice, beyond that it sounds shrill

Compare only files with the same treatment: a strong compressor lifts the quiet frames and flatters "breath". Lines of one or two
words jump about by ten points. Without --each the files of a folder count as one voice. Needs numpy, scipy, soundfile."""
import argparse, collections, glob, sys
from pathlib import Path
import numpy as np
from scipy.signal import resample_poly
from voicelib import SR, load


def _frame(s, rate, low=55, high=420):
    """(pitch, share of the frame that does not repeat with that pitch)"""
    n = len(s) // 2; d = np.array([((s[:n] - s[t:t + n]) ** 2).sum() for t in range(int(rate / low) + 1)]); c = d[1:] * np.arange(1, len(d)) / np.maximum(np.cumsum(d[1:]), 1e-9)
    a = int(rate / high); k = np.where(c[a:] < .15)[0]; t = int(k[0]) + a if len(k) else a + int(np.argmin(c[a:]))
    while t + 1 < len(c) and c[t + 1] < c[t]: t += 1
    return rate / (t + 1), float(min(1, c[t]))


def look(x, sr=SR):
    y = resample_poly(x, 1, 4); r = sr // 4; n, h = int(.04 * r), int(.01 * r); big = n * 4; hz = np.fft.rfftfreq(big, 1 / sr); w = np.hanning(big)
    level = np.array([np.sqrt((y[i:i + n] ** 2).mean()) for i in range(0, len(y) - n, h)]); top = np.percentile(level, 97); pitch, whisper, hiss = [], 0, 0; spec = np.zeros(len(hz))
    for j, i in enumerate(range(0, len(y) - n, h)):
        if level[j] < top * .1: continue
        s = y[i:i + n]; f, rough = _frame(s - s.mean(), r); p = np.abs(np.fft.rfft(np.resize(x[i * 4:i * 4 + big], big) * w)) ** 2
        if level[j] > top * .25: spec += p
        if rough < .35: pitch.append(f)
        elif p[hz > 2500].sum() > .5 * p[hz > 80].sum(): hiss += 1
        elif level[j] < top * .45: whisper += 1
    band = lambda a, b: spec[(hz >= a) & (hz < b)].sum() + 1e-12; voiced = len(pitch)
    return dict(breath=100 * whisper / max(1, whisper + voiced), chest=100 * band(150, 800) / band(60, 12000), ring=10 * np.log10(band(1000, 4000) / band(60, 1000)), pitch=float(np.median(pitch)) if pitch else 0, hiss=100 * hiss / max(1, hiss + whisper + voiced))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("files", nargs="+"); p.add_argument("--each", action="store_true"); a = p.parse_args()
    files = [f for g in a.files for f in (sorted(glob.glob(g)) or [g])]; groups = collections.OrderedDict()
    for f in files:
        if not Path(f).is_file(): sys.exit(f"no such file: {f}")
        groups.setdefault(f if a.each else str(Path(f).parent), []).append(f)
    print(f"{'':44s} breath  chest    ring   pitch")
    for name, fs in groups.items():
        d = look(np.concatenate([load(f) for f in fs])); print(f"{(Path(name).name if a.each else name)[-40:]:40s}{'' if a.each else f'{len(fs):4d}':4s} {d['breath']:4.0f} %  {d['chest']:4.0f} %  {d['ring']:5.1f}  {d['pitch']:4.0f} Hz")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8", errors="replace"); main()
