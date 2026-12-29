"""See sounds: waveform above, spectrogram below, many on one picture. The main way to choose takes and check edits without hearing them.

  sheet.py out.png door_slam ice_crack final/SFX_Hit_*.wav [--cols 4] [--sec 6] [--width 380] [--height 120]

Names without a path are recordings in raw/; there the detected takes are numbered in yellow, the same numbers as take= in a recipe,
or, if there are more single strikes than takes, the strikes with an h (h3 = hit=3).
How to read it: time runs to the right, the ticks at the left edge of the spectrogram are 100 Hz, 1 kHz and 10 kHz, brightness covers 75 dB.
Vertical line = sharp attack; horizontal lines = a pitch (voice, ring, hum); a haze all along = background noise; a hard top edge = the recording has no treble above it.
Each picture is scaled to its own peak, so it says nothing about how loud the files are beside each other.
Needs: numpy scipy soundfile soxr Pillow.
"""

import argparse, glob, pathlib, sys

sys.dont_write_bytecode = True  # no __pycache__ in the folder of the skill
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, scipy.signal as sg
from PIL import Image, ImageDraw, ImageFont
import soundkit as K

_c = np.array(
    [(0, 0, 4), (40, 11, 84), (101, 21, 110), (159, 42, 99), (212, 72, 66), (245, 125, 21), (250, 193, 39), (252, 255, 164)], float
)
LUT = np.stack([np.interp(np.linspace(0, 7, 256), range(8), _c[:, k]) for k in range(3)], 1).astype(np.uint8)
FONT = ImageFont.load_default()


def tile(x, label, w=380, hs=120, marks=(), hw=44):
    m = x.mean(1) if x.ndim == 2 else x
    n = len(m)
    im = Image.new('RGB', (w, hw + hs + 15), (18, 18, 22))
    d = ImageDraw.Draw(im)
    b = np.linspace(0, n, w + 1).astype(int)
    pk = np.abs(m).max() + 1e-9
    for i in range(w):
        s = m[b[i] : max(b[i] + 1, b[i + 1])] / pk
        d.line([(i, 15 + hw / 2 - s.max() * hw / 2), (i, 15 + hw / 2 - s.min() * hw / 2)], fill=(130, 200, 255))
    m = np.pad(m, (0, max(0, 4096 - n)))
    hop = int(np.clip(len(m) // (w * 2), 32, 2000))
    f, t, Z = sg.stft(m, K.SR, nperseg=2048, noverlap=2048 - hop)
    S = 20 * np.log10(np.abs(Z) + 1e-9)
    fr = np.geomspace(20000, 30, hs)
    yi = np.clip((fr / f[1]).round().astype(int), 0, len(f) - 1)
    ti = np.clip(np.linspace(0, n / K.SR, w) / t[-1] * (len(t) - 1), 0, len(t) - 1).round().astype(int)
    P = np.clip((S[np.ix_(yi, ti)] - S.max() + 75) / 75, 0, 1)
    im.paste(Image.fromarray(LUT[(P * 255).astype(int)]), (0, 15 + hw))
    for hz in (100, 1000, 10000):
        y = 15 + hw + int(np.argmin(np.abs(fr - hz)))
        d.line([(0, y), (5, y)], fill=(255, 255, 255))
    for s, c in marks:
        xx = int(s * K.SR / n * w)
        d.line([(xx, 15), (xx, 15 + hw)], fill=(255, 210, 60))
        d.text((xx + 1, 14), str(c), fill=(255, 210, 60), font=FONT)
    d.text((2, 1), label[: w // 6], fill=(235, 235, 235), font=FONT)
    return im


def sheet(items, out, cols=4, **k):
    """items: (samples, label, marks)"""
    T = [tile(x, l, marks=m, **k) for x, l, m in items]
    w, h = T[0].size
    cols = min(cols, len(T))
    S = Image.new('RGB', (cols * (w + 6), -(-len(T) // cols) * (h + 6)), (0, 0, 0))
    for i, t in enumerate(T):
        S.paste(t, ((i % cols) * (w + 6), (i // cols) * (h + 6)))
    S.save(out)
    print(f'{out}: {len(T)} sounds, {S.width} x {S.height}')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('out')
    p.add_argument('sounds', nargs='+')
    p.add_argument('--cols', type=int, default=4)
    p.add_argument('--sec', type=float, default=0)
    p.add_argument('--width', type=int, default=380)
    p.add_argument('--height', type=int, default=120)
    a = p.parse_args()
    items = []
    for s in [q for s in a.sounds for q in (sorted(glob.glob(str(K.where(s)))) or [s])]:
        isfile = pathlib.Path(s).suffix.lower() in K.KINDS_OF_FILE
        if not (K.where(s).exists() if isfile else s in K._raw_index()):
            sys.exit(f'no file or recording "{s}" (recordings are looked for in {K.RAW})')
        if isfile:
            x, name, mk = K.read(s), pathlib.Path(s).stem, []
        else:
            x, name = K.seg(s), s
            mk = [(e[0], i) for i, e in enumerate(K.events(s)[:25])]
            if len(K.hits(s)) > len(mk):
                mk = [(e[0], f'h{i}') for i, e in enumerate(K.hits(s)[:40])]
        n = len(x) / K.SR
        if a.sec:
            x = x[: int(a.sec * K.SR)]
            mk = [m for m in mk if m[0] < a.sec]
        items.append((x, f'{name}  {n:.2f} s', mk))
    sheet(items, K.where(a.out), a.cols, w=a.width, hs=a.height)
