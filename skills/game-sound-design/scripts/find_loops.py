"""Find where a piece of music repeats itself, and cut a loop (and an intro) there.

  find_loops.py shape theme.mp3                              loudness every 5 s: shows intro, quiet parts, breaks, ending
  find_loops.py find theme.mp3 --min 45 [--from 8] [--to 180] [--bpm 90]    pairs of times where the music is the same, best first
  find_loops.py cut theme.mp3 12.345 77.8912 out_loop.wav [--intro out_intro.wav] [--target -21]

How it works: 3 s of music around one point are compared with every other point (a mel spectrogram), then the second point is moved until the
waveforms lie on each other. Last two numbers of a line: likeness of the sound picture, likeness of the waveform (1 = identical).
The sign of a true repeat is that several lines show the SAME LENGTH; the numbers alone say little (in four pieces with known repeats the first was 0.63 to 0.97, the second 0.2 to 0.85).
If the second is under about 0.5, the end may be off by up to 50 ms. Then give the tempo with --bpm: the last column is the end moved to a whole number of beats; use that one.
The cut cross-fades 40 ms; the law of the fade follows from how alike the two waveforms are there (equal gain if identical, equal power if unrelated),
so the level neither bumps nor sinks. Intro and loop get one common gain, so the step from one to the other is not heard.
Needs: numpy scipy soundfile soxr.
"""

import argparse, pathlib, sys

sys.dont_write_bytecode = True  # no __pycache__ in the folder of the skill
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, scipy.signal as sg, soundkit as K


def picture(x):
    """Mel spectrogram, 25 columns per second."""
    y = sg.resample_poly(x, 1, 2)
    f, t, Z = sg.stft(y, 24000, nperseg=2048, noverlap=2048 - 240, boundary=None)
    P = np.abs(Z) ** 2
    e = np.geomspace(60, 9000, 73)
    M = np.stack([P[(f >= a) & (f < b)].sum(0) if ((f >= a) & (f < b)).any() else P[np.argmin(np.abs(f - a))] for a, b in zip(e, e[1:])])
    M = 10 * np.log10(M + 1e-9)
    M = M - M.mean(0, keepdims=True) * 0.5
    return M[:, : M.shape[1] // 4 * 4].reshape(72, -1, 4).mean(2)


def find(x, least, lo=0.0, hi=None, win=3.0, top=8):
    m = x.mean(1)
    M = picture(m)
    fps = 25
    w = int(win * fps)
    V = np.lib.stride_tricks.sliding_window_view(M, w, axis=1).transpose(1, 0, 2).reshape(M.shape[1] - w + 1, -1)
    V = V - V.mean(1, keepdims=True)
    V /= np.linalg.norm(V, axis=1, keepdims=True) + 1e-9
    a, b = int(lo * fps), min(int((hi or 1e9) * fps), len(V))
    I, J = np.triu_indices(max(0, b - a), int(least * fps))
    if not len(I):
        sys.exit(f'the piece is too short for a loop of {least} s in that range')
    v = np.einsum('ij,ij->i', V[a + I], V[a + J]) if len(I) < 2e5 else (V[a:b] @ V[a:b].T)[I, J]
    r = []
    for k in np.argsort(-v):
        p, q = (I[k] + a) / fps, (J[k] + a) / fps
        if all(abs(p - u) > 2 or abs(q - z) > 2 for u, z, _ in r):
            r.append((p, q, float(v[k])))
        if len(r) >= top:
            break
    out = []
    for p, q, s in r:
        i, j = int(p * K.SR), int(q * K.SR)
        g, W = int(0.06 * K.SR), int(1.5 * K.SR)
        A = m[i : i + W]
        B = m[max(0, j - g) : j + W + g]
        c = sg.fftconvolve(B, A[::-1], 'valid') / (np.sqrt(np.maximum(sg.fftconvolve(B**2, np.ones(W), 'valid'), 0) * (A**2).sum()) + 1e-6)
        k = int(c.argmax())
        out.append((p, (max(0, j - g) + k) / K.SR, s, float(c[k])))
    return out


def cut(x, a, b, xf=0.04):
    """Loop a..b: the last xf seconds before b are blended into the last xf seconds before a, so the end leads exactly to the start."""
    i, j, n = int(round(a * K.SR)), int(round(b * K.SR)), int(xf * K.SR)
    if i < n:
        sys.exit(f'the loop must start at least {xf} s into the file')
    y = x[i:j].copy()
    old, new = x[j - n : j], x[i - n : i]
    r = float(np.clip((old * new).sum() / (np.sqrt((old**2).sum() * (new**2).sum()) + 1e-9), 0, 1))
    u = np.sin(np.linspace(0, np.pi / 2, n))[:, None] ** 2
    y[-n:] = (old * (1 - u) + new * u) / np.sqrt((1 - u) ** 2 + u**2 + 2 * r * u * (1 - u))
    return y


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q = p.add_subparsers(dest='cmd', required=True)
    s = q.add_parser('shape')
    s.add_argument('file')
    f = q.add_parser('find')
    f.add_argument('file')
    f.add_argument('--min', type=float, default=45)
    f.add_argument('--from', dest='lo', type=float, default=0.1)
    f.add_argument('--to', type=float)
    f.add_argument('--bpm', type=float)
    c = q.add_parser('cut')
    c.add_argument('file')
    c.add_argument('start', type=float)
    c.add_argument('end', type=float)
    c.add_argument('out')
    c.add_argument('--intro')
    c.add_argument('--target', type=float, default=-21)
    a = p.parse_args()
    x = K.read(a.file)[:, :2]
    if a.cmd == 'shape':
        k = 5 * K.SR
        print(
            f'{len(x) / K.SR:.1f} s, {K.lufs_i(x):.1f} LUFS-I; loudest 400 ms in every 5 s:\n'
            + ' '.join(f'{i // K.SR}s:{K.lufs_m(x[i:i + k]):.0f}' for i in range(0, len(x) - k // 4, k))
        )
    if a.cmd == 'find':
        print('  start       end    length  picture  waveform' + ('    beats  end on the beat' if a.bpm else ''))
        for u, v, s1, s2 in find(x, a.min, a.lo, a.to):
            n = (v - u) * a.bpm / 60 if a.bpm else 0
            print(
                f'{u:8.3f} {v:10.4f} {v - u:8.2f} {s1:7.3f} {s2:8.3f}' + (f' {n:9.2f} {u + round(n) * 60 / a.bpm:13.4f}' if a.bpm else '')
            )
    if a.cmd == 'cut':
        y = K.stereo(cut(x, a.start, a.end))
        g = a.target - K.lufs_i(y)
        over = max(K.tpeak(y) + g + 1.2, 0)
        g -= max(0, over - 3)
        go = lambda z: K.limit(z * K.db(g))
        n = len(y)
        K.write(a.out, go(np.vstack([y, y, y]))[n : 2 * n], 16)
        print(
            f'{a.out}: {n / K.SR:.4f} s, {K.lufs_i(y) + g:.1f} LUFS-I'
            + (' (peaks too high for the target, kept quieter)' if over > 3 else '')
        )
        if a.intro:
            i = int(round(a.start * K.SR))
            z = K.stereo(x[:i])
            K.write(a.intro, go(np.vstack([z, y[: K.SR]]))[:i], 16)
            print(f'{a.intro}: {i / K.SR:.4f} s, same gain; start the loop on the sample after its end')
