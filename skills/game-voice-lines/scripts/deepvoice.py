"""Makes a voice deeper, larger or rougher without losing its words. Used by the chain steps "deeper", "throat" and "growl"
of voicelib.treat; as a command it treats one file, for trying:

  python deepvoice.py take.wav out.wav --deeper -8 --rough 0.4 --throat -2 --growl 0.4

An ordinary pitch shifter moves pitch, resonances and consonants together and smears them; from about two semitones down a
listener begins to lose words. These steps change one thing each:

  deeper  the vocal folds beat more slowly; resonances and consonants stay where they are (pitch-synchronous overlap-add)
  throat  only the resonances move: a larger body. More than two semitones begins to change vowels
  growl   every second beat is weaker and a little irregular: heard as an octave below, and as age

For one voice at a time, dry: music, echo or a second speaker confuse the pitch finder. Needs numpy, scipy, soundfile."""
import argparse, sys
import numpy as np
from scipy.signal import butter, medfilt, resample_poly, sosfiltfilt


def _yin(s, rate, low, high):
    """Pitch of one frame in Hz, 0 if there is none."""
    n = len(s) // 2; d = np.array([((s[:n] - s[t:t + n]) ** 2).sum() for t in range(int(rate / low) + 1)])
    c = d[1:] * np.arange(1, len(d)) / np.maximum(np.cumsum(d[1:]), 1e-9); a = int(rate / high); k = np.where(c[a:] < .18)[0]
    if not len(k): return 0.
    t = int(k[0]) + a
    while t + 1 < len(c) and c[t + 1] < c[t]: t += 1
    return rate / (t + 1)


def pitch_track(x, sr, low=60, high=400):
    """(pitch every 5 ms with gaps filled, whether there is voice, samples per step)"""
    y = resample_poly(x, 1, 6); r = sr // 6; n = int(.045 * r); hop = int(.005 * r); level = np.sqrt((y ** 2).mean()); y = np.pad(y, (n // 2, n)); f = []
    for i in range(0, len(x) // 6, hop):
        s = y[i:i + n]; f.append(_yin(s - s.mean(), r, low, high) if np.sqrt((s ** 2).mean()) > level * .25 else 0)
    f = np.array(f); v = f > 0; usual = float(np.median(f[v])) if v.any() else 120.
    smooth = medfilt(np.where(v, f, usual), 9); return smooth, medfilt(v.astype(float), 5) > .5, hop * 6


def deeper(x, sr, semitones, rough=0., seed=5):
    q = 2 ** (semitones / 12); f, voiced, hop = pitch_track(x, sr); at = lambda t: min(int(t / hop), len(f) - 1)
    low = sosfiltfilt(butter(3, 900, "low", fs=sr, output="sos"), x); low = low if abs(low.max()) > abs(low.min()) else -low
    marks = []; t = 0.; step = int(.004 * sr)                    # one mark on every beat where there is voice, every 4 ms elsewhere
    while t < len(x):
        if voiced[at(t)]:
            p = sr / f[at(t)]; first = not marks or not marks[-1][2]
            a, b = int(t - (0 if first else .2 * p)), int(t + (p if first else .2 * p)) + 1; a = max(a, marks[-1][0] + 1 if marks else 0)
            c = a + int(np.argmax(low[a:b])) if len(low[a:b]) else int(t); marks.append((c, p, True)); t = c + p
        else: marks.append((int(t), step, False)); t += step
    place = np.array([m[0] for m in marks]); out = np.zeros(len(x) + sr); rng = np.random.default_rng(seed); t = 0.
    while t < len(x):                                            # the same beats once more, further apart
        c, p, v = marks[int(np.argmin(np.abs(place - t)))]; w = int(p); a = c - w; s = np.zeros(2 * w); i, j = max(0, -a), min(2 * w, len(x) - a)
        if j > i: s[i:j] = x[a + i:a + j]
        o = int(t) - w; k = max(0, -o); loud = 1 - rough * abs(rng.normal(0, .5)) if v else 1.
        out[o + k:o + 2 * w] += (s * np.hanning(2 * w + 1)[:-1] * loud)[k:]; t += p / q * (1 + rng.normal(0, .06 * rough)) if v else step
    return out[:len(x)].astype(np.float32)


def throat(x, sr, semitones):
    k = 2 ** (semitones / 12); n, h = 2048, 512; w = np.hanning(n + 1)[:-1]; y = np.concatenate([np.zeros(n), x, np.zeros(2 * n)]); m = (len(y) - n) // h
    spec = np.fft.rfft(np.stack([y[i * h:i * h + n] * w for i in range(m)]), axis=1); cep = np.fft.irfft(np.log(np.abs(spec) + 1e-7), axis=1)
    keep = np.zeros(n); q = int(sr * .0022); keep[:q] = 1; keep[-q + 1:] = 1        # the smooth outline of the spectrum without the harmonics
    env = np.fft.rfft(cep * keep, axis=1).real; b = np.arange(env.shape[1]); src = np.minimum(b / k, b[-1]); lo = src.astype(int); hi = np.minimum(lo + 1, b[-1]); part = src - lo
    y2 = np.fft.irfft(spec * np.exp(np.clip(env[:, lo] * (1 - part) + env[:, hi] * part - env, -3, 3)), axis=1) * w; out = np.zeros(len(y)); norm = np.zeros(len(y))
    for i in range(m): out[i * h:i * h + n] += y2[i]; norm[i * h:i * h + n] += w ** 2
    return (out / np.maximum(norm, 1e-3))[n:n + len(x)].astype(np.float32)


def growl(x, sr, amount, seed=7):
    f, voiced, hop = pitch_track(x, sr)
    if not voiced.any(): return x
    t = np.arange(len(x)); at = np.arange(len(f)) * hop; f = np.interp(t, at, f); on = np.interp(t, at, np.convolve(voiced.astype(float), np.ones(9) / 9, "same"))
    k = np.arange(0, len(x) + 480, 480); wobble = np.interp(t, k, np.random.default_rng(seed).normal(0, .06, len(k)))
    return (x * (1 - amount * on * (.5 + .5 * np.sin(2 * np.pi * np.cumsum(f / 2 * (1 + wobble)) / sr)))).astype(np.float32)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("take"); p.add_argument("out"); p.add_argument("--deeper", type=float, default=0); p.add_argument("--rough", type=float, default=0); p.add_argument("--throat", type=float, default=0); p.add_argument("--growl", type=float, default=0); a = p.parse_args()
    import soundfile as sf
    from voicelib import SR, load
    x = load(a.take); before = pitch_track(x, SR)
    if a.deeper: x = deeper(x, SR, a.deeper, a.rough)
    if a.throat: x = throat(x, SR, a.throat)
    if a.growl: x = growl(x, SR, a.growl)
    x = x * min(1, .89 / max(float(np.abs(x).max()), 1e-9)); sf.write(a.out, x, SR); after = pitch_track(x, SR); mid = lambda t: np.median(t[0][t[1]]) if t[1].any() else 0
    print(f"{a.out}: pitch {mid(before):.0f} Hz -> {mid(after):.0f} Hz")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8", errors="replace"); main()
