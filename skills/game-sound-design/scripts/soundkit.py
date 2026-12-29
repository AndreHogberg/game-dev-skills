"""Editing toolkit for game sounds that are built from recordings: cut, pitch, shape, layer, loop, measure, master.

Nothing in here makes a sound by itself; every function works on something that was loaded from the project's raw/ folder.
Used by recipe files (see example_recipes.py) and by the other scripts in this folder.

    from soundkit import *
    x = mix(L('door_slam', pk=(.01, .4)),                      # 0.41 s round the loudest moment of raw/door_slam.wav
            L('ice_crack', take=2, st=-3, g=-6, at=.02))       # third take in the file, 3 semitones down, 6 dB under, 20 ms later
    write('test.wav', level(x, -18))

Project folder: the environment variable SOUND_PROJECT, otherwise the current folder. File names without a full path are meant from there.
Recordings live in raw/ (subfolders are fine) and are named by their file name without ending ("stem"). Audio inside is float32, 48 kHz, shape (samples, channels).

Needs: numpy scipy soundfile soxr.  Only for stretch() and voice(): pedalboard.
"""

import functools, os, pathlib, sys

sys.dont_write_bytecode = True  # no __pycache__ in the folder of the skill
import numpy as np, scipy.signal as sg, soundfile as sf, soxr
from scipy.ndimage import minimum_filter1d

SR = 48000
ROOT = pathlib.Path(os.environ.get('SOUND_PROJECT', '.')).resolve()
RAW, WORK, FINAL = ROOT / 'raw', ROOT / 'work', ROOT / 'final'
KINDS_OF_FILE = ('.wav', '.flac', '.aif', '.aiff', '.ogg', '.mp3')
USED = set()  # stems touched since the last reset, so the credits follow what was really used
db = lambda g: 10 ** (g / 20)  # decibels -> factor
JOBS = min(
    4, max(1, (os.cpu_count() or 2) - 1)
)  # processes at once unless --jobs says otherwise: somebody else is working on this machine, too


def where(p):
    """A file name as the user means it: a full path as it is, anything else inside the project folder."""
    p = pathlib.Path(p)
    return p if p.is_absolute() or (p.exists() and not (ROOT / p).exists()) else ROOT / p


# ------------------------------------------------------------------ loading
@functools.lru_cache(maxsize=1)
def _raw_index():
    d = {}
    for p in sorted(RAW.rglob('*')):
        if p.suffix.lower() in KINDS_OF_FILE:
            if p.stem in d:
                raise ValueError(f'two recordings are both called "{p.stem}": {d[p.stem]} and {p}. Rename one.')
            d[p.stem] = p
    return d


def path_of(stem):
    try:
        return _raw_index()[stem]
    except KeyError:
        raise FileNotFoundError(f'no recording "{stem}" in {RAW}') from None


@functools.lru_cache(maxsize=60)
def native(stem):
    """A recording at its own sample rate. Kept that way until it has been pitched: a 96 kHz file still has real treble an octave down."""
    x, r = sf.read(str(path_of(stem)), dtype='float32', always_2d=True)
    return x[:, :2], r


def read(path):
    x, r = sf.read(str(where(path)), dtype='float32', always_2d=True)
    return x if r == SR else np.asarray(soxr.resample(x, r, SR, 'VHQ'), np.float32).reshape(-1, x.shape[1])


def write(path, x, bits=24):
    sf.write(str(where(path)), x, SR, f'PCM_{bits}')


def seg(stem, a=0.0, b=None, st=0.0, mono=True, ch=None):
    """Seconds a..b of a recording at 48 kHz, pitched like tape by st semitones (lower = also longer)."""
    USED.add(stem)
    x, r = native(stem)
    x = x[int(max(0, a) * r) : None if b is None else int(b * r)]
    if len(x) < 8:
        raise ValueError(f'{stem}: nothing between {a} s and {b} s')
    if ch is not None:
        x = x[:, [min(ch, x.shape[1] - 1)]]
    elif mono and x.shape[1] == 2:
        l, q = x[:, 0], x[:, 1]
        m = (l + q) / 2
        pw = lambda v: float((v**2).mean())
        if pw(m) < 0.36 * (pw(l) + pw(q)) / 2:
            m = l if pw(l) > pw(q) else q  # wide stereo cancels itself when summed: take the louder side
        x = m[:, None]
    rate = r * 2 ** (st / 12)
    y = x if abs(rate - SR) < 1e-6 else soxr.resample(x, rate, SR, 'VHQ')
    return np.asarray(y, np.float32).reshape(len(y), -1)


# ------------------------------------------------------------------ finding takes
def env(x, ms=5):
    """Loudness curve: RMS over ms."""
    m = np.abs(x).max(1) if x.ndim == 2 else np.abs(x)
    n = max(1, int(SR * ms / 1000))
    return np.sqrt(np.maximum(sg.fftconvolve(m**2, np.ones(n) / n, 'same'), 1e-14))


@functools.lru_cache(maxsize=4000)
def events(stem, thr=-32, gap=0.12, minlen=0.03, pre=0.004):
    """Separate takes in a file as (start, end, level): louder than thr dB under the peak, split where it is quiet for gap seconds."""
    had = stem in USED
    e = env(seg(stem), 8)
    if not had:
        USED.discard(stem)
    on = e > max(e.max() * db(thr), 3e-4)
    d = np.flatnonzero(np.diff(np.r_[0, on.astype(np.int8), 0]))
    out = []
    for s, t in zip(d[::2], d[1::2]):
        if out and s - out[-1][1] < gap * SR:
            out[-1][1] = t
        else:
            out.append([s, t])
    return [(max(0, s / SR - pre), t / SR, float(20 * np.log10(e[s:t].max()))) for s, t in out if t - s > minlen * SR]


def ev(stem, n, thr=-32, gap=0.12, tail=0.0, of=None):
    """n-th take as (start, end); 'max' is the loudest, 'r1' the second loudest... of = another list, for instance hits(stem)"""
    E = events(stem, thr, gap) if of is None else of
    if not E:
        raise ValueError(f'{stem}: nothing found to cut')
    if isinstance(n, str):
        E = sorted(E, key=lambda t: -t[2])
        n = 0 if n == 'max' else int(n[1:])
    s = E[n % len(E)]
    return s[0], s[1] + tail


@functools.lru_cache(maxsize=4000)
def hits(stem, rise=9, under=12, gap=0.07, pre=0.004):
    """Separate strikes as (start, end, level), also where it never gets quiet between them: a rattling tin, footsteps in gravel, a bag of coins.
    A strike is where the level jumps by `rise` dB within 12 ms; those more than `under` dB below the loudest are left out (take 30 to see every little bounce).
    """
    had = stem in USED
    x = np.abs(hp(seg(stem), 150)[:, 0])
    if not had:
        USED.discard(stem)
    l = 20 * np.log10(x[: len(x) // 48 * 48].reshape(-1, 48).max(1) + 1e-5)  # one value per millisecond
    if len(l) < 20:
        return []
    c = np.cumsum(np.r_[0, np.full(40, -100.0), l])
    n = len(l)
    before = np.maximum((c[34 : n + 34] - c[:n]) / 34, (c[34 : n + 34] - c[20 : n + 20]) / 14)  # mean of 40..6 and of 20..6 ms earlier
    after = np.lib.stride_tricks.sliding_window_view(np.r_[l, np.full(11, -100.0)], 12).max(1)
    jump = after - before
    on = (jump > rise) & (after > l.max() - under)
    d = np.flatnonzero(np.diff(np.r_[0, on.astype(np.int8), 0]))
    out = []
    for s, t in zip(d[::2], d[1::2]):
        k = s + int(np.argmax(jump[s:t]))
        p = k + int(np.argmax(l[k : k + 12]))
        a = p
        while a > 0 and p - a < 30 and l[a - 1] > max(before[k] + 0.6 * rise, l[p] - 24):
            a -= 1
        if not out or a - out[-1][0] > gap * 1000:
            out.append((a, float(l[p])))
    q = events(stem)
    last = lambda a: next(
        (e for s, e, _ in q if s <= a / 1000 + 0.01 <= e + 0.02), n / 1000
    )  # a strike ends with the next one or with its take
    return [
        (float(max(0, a / 1000 - pre)), float(min(last(a), out[i + 1][0] / 1000 - 2 * pre if i + 1 < len(out) else 1e9)), v)
        for i, (a, v) in enumerate(out)
    ]


# ------------------------------------------------------------------ processing
def stereo(x):
    """Both sides alike. Good inside a mix. For a finished mono file that is to sound as in the game take place(), or it is 3 dB too loud."""
    x = x.reshape(len(x), -1)
    return x if x.shape[1] == 2 else np.repeat(x, 2, 1)


def place(x, pan=0.0):
    """A finished file on two speakers as an engine with equal-power panning plays it: mono is shared out, -3 dB on each side in the middle, and is
    then as loud as its number in the table; stereo stays as it is. pan -1..1, a number or a curve as long as x."""
    x = x.reshape(len(x), -1)
    q = (np.broadcast_to(pan, len(x)) + 1) * np.pi / 4
    return (stereo(x) * np.stack([np.cos(q), np.sin(q)], 1) * (1 if x.shape[1] == 1 else 2**0.5)).astype(np.float32)


def monof(x):
    return x if x.shape[1] == 1 else x.mean(1, keepdims=True)


def pad(x, n):
    return x if len(x) >= n else np.vstack([x, np.zeros((n - len(x), x.shape[1]), np.float32)])


def hp(x, f, o=2):
    return sg.sosfilt(sg.butter(o, f, 'hp', fs=SR, output='sos'), x, axis=0).astype(np.float32)


def lp(x, f, o=2):
    return sg.sosfilt(sg.butter(o, min(f, 23000), 'lp', fs=SR, output='sos'), x, axis=0).astype(np.float32)


def eq(x, bands):
    """bands: ('b', Hz, dB, q) bell, ('ls', Hz, dB) low shelf, ('hs', Hz, dB) high shelf."""
    for t in bands:
        k, f, g = t[:3]
        q = t[3] if len(t) > 3 else 0.7
        a = 10 ** (g / 40)
        w = 2 * np.pi * min(f, 23000) / SR
        c = np.cos(w)
        al = np.sin(w) / (2 * q)
        if k == 'b':
            B, D = [1 + al * a, -2 * c, 1 - al * a], [1 + al / a, -2 * c, 1 - al / a]
        else:
            r = 2 * np.sqrt(a) * al
            m = 1 if k == 'ls' else -1
            B = [a * ((a + 1) - m * (a - 1) * c + r), m * 2 * a * ((a - 1) - m * (a + 1) * c), a * ((a + 1) - m * (a - 1) * c - r)]
            D = [(a + 1) + m * (a - 1) * c + r, -m * 2 * ((a - 1) + m * (a + 1) * c), (a + 1) + m * (a - 1) * c - r]
        x = sg.lfilter(np.array(B) / D[0], np.array(D) / D[0], x, axis=0)
    return x.astype(np.float32)


def sat(x, drive, bias=0.0):
    """Soft clip like tape or a valve, 4x oversampled, level matched. 3 to 5 dB thickens, 8 to 10 dB growls. Also lowers tall peaks."""
    p = np.abs(x).max() + 1e-9
    u = sg.resample_poly(x / p, 4, 1, axis=0) * db(drive)
    y = np.tanh(u + bias) - np.tanh(bias)
    y = sg.resample_poly(y, 1, 4, axis=0)[: len(x)]
    return (y * np.sqrt((x**2).mean() / ((y**2).mean() + 1e-12))).astype(np.float32)


def _follow(m, att, rel):
    d = 8
    e = np.maximum.reduceat(m, np.arange(0, len(m), d))
    n = len(e)
    k = lambda ms: np.exp(-1 / (SR / d * ms / 1000 + 1e-9))
    ca, cr = k(att), k(rel)
    out = np.empty(n)
    s = 0.0
    for i, v in enumerate(e):
        c = ca if v > s else cr
        s = c * s + (1 - c) * v
        out[i] = s
    return np.interp(np.arange(len(m)), np.arange(n) * d, out)


def comp(x, thr=-18, ratio=4, att=5, rel=80, knee=6):
    e = 20 * np.log10(_follow(np.abs(x).max(1), att, rel) + 1e-9)
    o = e - thr
    g = np.where(o < -knee / 2, 0, np.where(o > knee / 2, o, (o + knee / 2) ** 2 / (2 * knee))) * (1 / ratio - 1)
    return (x * db(g)[:, None]).astype(np.float32)


def transient(x, attack=0, sustain=0):
    """+ attack sharpens the first milliseconds, - sustain dries out what follows (dB; 3 to 6 is plenty)."""
    m = np.abs(x).max(1)
    f, s, l = _follow(m, 0.5, 40), _follow(m, 15, 60), _follow(m, 2, 350)
    k = 1e-5
    a = np.clip(20 * np.log10((f + k) / (s + k)), 0, 12) / 12
    u = np.clip(20 * np.log10((l + k) / (f + k)), 0, 18) / 18
    return (x * db(attack * a + sustain * u)[:, None]).astype(np.float32)


def denoise(x, amount=1.0, pct=12, floor=-24):
    """Spectral gate; the quietest part of the recording itself is the noise print. Look at the tail afterwards: it can end in chopped scraps."""
    out = []
    for c in x.T:
        n = min(2048, len(c))
        _, _, Z = sg.stft(c, SR, nperseg=n, noverlap=n * 3 // 4)
        M = np.abs(Z)
        q = np.percentile(M, pct, axis=1, keepdims=True) * 1.9 * amount
        g = sg.medfilt2d(np.clip(1 - (q / (M + 1e-9)) ** 1.5, db(floor), 1), (3, 5))
        y = sg.istft(Z * g, SR, nperseg=n, noverlap=n * 3 // 4)[1]
        out.append(pad(y[:, None], len(x))[: len(x), 0])
    return np.stack(out, 1).astype(np.float32)


def stretch(x, factor=1.0, semis=0.0, formants=False):
    """Length and pitch apart from each other (Rubber Band). formants=True keeps the size of a throat."""
    try:
        import pedalboard as pb
    except ImportError:
        raise ImportError('stretch() and voice() need the package "pedalboard"') from None
    y = pb.time_stretch(
        np.ascontiguousarray(x.T),
        SR,
        stretch_factor=1 / factor,
        pitch_shift_in_semitones=float(semis),
        high_quality=True,
        preserve_formants=formants,
    )
    return y.T.astype(np.float32)


def voice(x, pitch=0.0, size=0.0, length=1.0):
    """Recast a throat: pitch in semitones; size in semitones, negative = bigger body, positive = smaller."""
    n = len(x)
    if abs(size) > 1e-3:
        x = soxr.resample(x, SR * 2 ** (size / 12), SR, 'VHQ').reshape(-1, x.shape[1]).astype(np.float32)
    return stretch(x, length * n / len(x), pitch - size, formants=True)


@functools.lru_cache(maxsize=20)
def impulse(stem):
    """A recorded room (balloon, clap, starter pistol): from its bang to where it sinks into the noise, energy 1."""
    x = seg(stem, mono=False)
    k = int(np.argmax(np.abs(x).max(1)))
    x = x[max(0, k - 48) :]
    e = env(x, 20)
    fl = max(np.percentile(e, 5) * 2.2, e.max() * db(-62))
    n = max(int(0.15 * SR), int(np.flatnonzero(e > fl)[-1]) + 1)
    x = stereo(x[:n] * (np.linspace(1, 0, len(x[:n]))[:, None] ** 0.7))
    return hp(x / np.sqrt((x**2).sum(0).mean()), 90)


def room(x, stem, wet=-21, tail=0.22, dry=0, lpf=6000):
    """Put a sound into a recorded room. wet in dB under the input, tail = seconds kept after the sound.
    Keep it short (0.2 to 0.3 s) on everything that plays in the middle of action: the engine adds its own room, and two rooms make mud."""
    USED.add(stem)
    h = impulse(stem)
    s = stereo(x)
    w = lp(np.stack([sg.fftconvolve(s[:, c], h[:, c]) for c in (0, 1)], 1), lpf)
    w = w if x.shape[1] == 2 else w.mean(1, keepdims=True) * 1.2
    y = pad(x, len(w)) * db(dry)
    y[: len(w)] += w * db(wet)
    return fade(y[: len(x) + int(tail * SR)], 0, max(0.01, min(tail, 0.5)))


def fade(x, i=0.0, o=0.0, curve=1.6):
    x = x.copy()
    n, m = min(len(x), int(i * SR)), min(len(x), int(o * SR))
    if n > 1:
        x[:n] *= (np.linspace(0, 1, n) ** curve)[:, None]
    if m > 1:
        x[-m:] *= (np.linspace(1, 0, m) ** curve)[:, None]
    return x


def automate(x, points):
    """Volume curve: [(seconds, dB), ...]"""
    t, g = zip(*points)
    return (x * db(np.interp(np.arange(len(x)) / SR, t, g))[:, None]).astype(np.float32)


def glide(x, st0, st1):
    """Tape speed sliding from st0 to st1 semitones: a dying breath sags (0, -4), a charge rises (-3, 5)."""
    n = len(x)
    when = np.r_[0, np.cumsum(2 ** (-(st0 + (st1 - st0) * np.linspace(0, 1, n)) / 12))[:-1]]
    p = np.interp(np.arange(int(when[-1])), when, np.arange(n))
    return np.stack([np.interp(p, np.arange(n), c) for c in x.T], 1).astype(np.float32)  # slower = longer: nothing is lost at the end


def curve(points, t):
    """A value over time. points: a number, [(seconds, value), ...] or a function of the seconds."""
    if callable(points):
        return np.broadcast_to(points(t), t.shape)
    return np.interp(t, *zip(*points)) if isinstance(points, (list, tuple)) else np.full(t.shape, float(points))


def bend(x, st, sec=None):
    """Tape speed that follows a curve in semitones, see curve(). With sec, x is a loop that is played round and round for that long: an engine that revs up.
    A rubber band that lets go: bend(x, lambda t: 3 * np.sin(2 * np.pi * 9 * t) * np.exp(-t / .2))"""
    n = len(x)
    t = np.arange(int((sec or 4 * n / SR) * SR)) / SR
    p = np.cumsum(2 ** (curve(st, t) / 12))
    p = np.r_[0, p[:-1]]
    if sec:
        p, x = p % n, np.vstack([x, x[:1]])
    else:
        p = p[p < n - 1]
    return np.stack([np.interp(p, np.arange(len(x)), c) for c in x.T], 1).astype(np.float32)


# ------------------------------------------------------------------ layers
def L(
    src,
    a=0.0,
    b=None,
    at=0.0,
    g=0.0,
    st=0.0,
    take=None,
    hit=None,
    pk=None,
    thr=-32,
    gap=0.12,
    hpf=None,
    lpf=None,
    eqb=None,
    tr=None,
    drive=None,
    cp=None,
    vox=None,
    ts=1.0,
    ps=0.0,
    dn=None,
    rev=False,
    gl=None,
    auto=None,
    fi=0.0,
    fo=None,
    pan=0.0,
    mono=True,
    ch=None,
    fn=None,
):
    """One layer of a sound. src is the stem of a recording, or an array from another function.
    Which part:  a, b seconds; take = n-th take ('max', 'r1'... by loudness), a/b then count from its start; hit = the same for single strikes (see hits()): without b it ends before the next one, with b it takes the little bounces along;
                 pk = (before, after) seconds round the loudest moment
    Where:       at = seconds on the timeline; g = dB. Every layer is first normalised (loudest 8 ms = 0 dB), so g is the balance between layers and not the level of the recordist
    Pitch:       st = tape semitones; ps, ts = pitch, length independently; vox = (pitch, size[, length]); gl = (from, to) glide
    Shape:       hpf, lpf Hz; eqb = bands for eq(); tr = (attack, sustain) dB; drive = dB for sat(); cp = arguments for comp(); dn = denoise amount; rev = backwards
    Ends:        fi, fo fades in seconds. fo=0 marks a layer that is already a loop: no fades, and filters, drive and the like run on the circle, so that no seam appears
    Else:        auto = volume curve; pan -1..1 (makes it stereo); fn = your own function on the layer"""
    return dict(locals())


def _shape(x, l):
    """Everything in a layer that has a memory and keeps the length."""
    if l['hpf']:
        x = hp(x, l['hpf'])
    if l['lpf']:
        x = lp(x, l['lpf'])
    if l['eqb']:
        x = eq(x, l['eqb'])
    if l['tr']:
        x = transient(x, *l['tr'])
    if l['drive']:
        x = sat(x, l['drive'])
    x = x / (env(x, 8).max() * 1.41 + 1e-9)
    if l['cp']:
        x = comp(x, *l['cp'])
    return l['fn'](x) if l['fn'] else x


def render(l):
    a, b, ring = l['a'], l['b'], l['fo'] == 0
    if ring and (l['vox'] or l['ps'] or l['ts'] != 1 or l['gl']):
        raise ValueError(
            f'fo=0 says this layer is a loop, and vox, ps, ts and gl would break it. Use them on the recording, then make the loop: {l["src"]!r:.40}'
        )
    if isinstance(l['src'], np.ndarray):
        x = l['src'].astype(np.float32).reshape(len(l['src']), -1)[int(a * SR) : None if b is None else int(b * SR)]
        if l['st']:
            n, r = len(x), SR * 2 ** (l['st'] / 12)
            m = int(round(n * SR / r))
            x = soxr.resample(np.vstack([x, x, x]), n, m, 'VHQ')[m : 2 * m] if ring else soxr.resample(x, r, SR, 'VHQ')
            x = np.asarray(x, np.float32).reshape(len(x), -1)
    else:
        if l['take'] is not None or l['hit'] is not None:
            s, e = ev(l['src'], l['take'], l['thr'], l['gap']) if l['hit'] is None else ev(l['src'], l['hit'], of=hits(l['src']))
            a, b = s + a, (e if b is None else s + b if l['hit'] is not None else min(e, s + b))
        if l['pk']:
            k = env(seg(l['src'], a, b), 10).argmax() / SR
            a, b = a + max(0, k - l['pk'][0]), a + k + l['pk'][1]
        x = seg(l['src'], a, b, l['st'], l['mono'], l['ch'])
    if l['dn']:
        x = wrap(x, lambda v: denoise(v, l['dn'])) if ring else denoise(x, l['dn'])
    if l['vox']:
        x = voice(x, *l['vox'])
    if l['ps'] or l['ts'] != 1:
        x = stretch(x, l['ts'], l['ps'])
    if l['rev']:
        x = x[::-1].copy()
    if l['gl']:
        x = glide(x, *l['gl'])
    x = wrap(x, lambda v: _shape(v, l)) if ring else _shape(x, l)
    if l['auto']:
        x = automate(x, l['auto'])
    cut = l['pk'] or l['hit'] is not None or l['b'] is not None
    auto_fo = min(
        0.14 if cut else 0.03, len(x) / SR * (0.45 if cut else 0.25)
    )  # cut out of the middle of something: a longer fade, or one hears the scissors
    x = x if ring and not l['fi'] else fade(x, l['fi'] if ring else max(l['fi'], 0.0008), auto_fo if l['fo'] is None else l['fo'])
    if l['pan']:
        t = (l['pan'] + 1) * np.pi / 4
        x = stereo(x) * np.array([np.cos(t), np.sin(t)], np.float32) * 1.414
    return x * db(l['g'])


def mix(*layers):
    """Sum layers on a timeline. Stereo as soon as one layer is."""
    r = [(int(round(l['at'] * SR)), render(l)) for l in layers if l]
    c = max(x.shape[1] for _, x in r)
    y = np.zeros((max(i + len(x) for i, x in r), c), np.float32)
    for i, x in r:
        y[i : i + len(x)] += stereo(x) if c == 2 else x
    return y


# ------------------------------------------------------------------ loops
def seamless(x, xf=2.0):
    """Turn a stretch of steady sound into a loop: its end is cross-faded into its beginning (equal power)."""
    n = int(xf * SR)
    t = np.linspace(0, np.pi / 2, n)[:, None]
    y = x[:-n].copy()
    y[:n] = x[:n] * np.sin(t) + x[-n:] * np.cos(t)
    return y.astype(np.float32)


def bed(stem, a=0.0, b=None, length=None, st=0.0, xf=2.0, mono=True, hpf=None, lpf=None, eqb=None, dn=None):
    """A loop of exactly `length` seconds from a longer recording (repeated with cross-fades if it is too short), at -24 dB RMS.
    For wind, water, fire, rooms. Anything with a beat (engine, clockwork, a train) needs cycle(): two beats in one cross-fade stumble.
    Use inside loopmix as L(bed(...), fo=0)."""
    x = seg(stem, a, b, st, mono=mono)
    if dn:
        x = denoise(x, dn)
    if hpf:
        x = hp(x, hpf)
    if lpf:
        x = lp(x, lpf)
    if eqb:
        x = eq(x, eqb)
    xf = min(xf, len(x) / SR * 0.3)
    x = seamless(x, xf)
    x = x / (np.sqrt((x**2).mean()) + 1e-9) * db(-24)
    if length:
        n = int(round(length * SR))
        x = seamless(np.take(x, np.arange(n + int(xf * SR)) % len(x), axis=0), xf)[:n]
    return x


def cycle(stem, a=0.0, b=None, length=None, st=0.0, times=1, win=0.15, xf=0.03, tell=False):
    """A loop from something with a beat: motor, clockwork, train, footsteps on a treadmill. A cross-fade anywhere, as in bed(), doubles the beats at the seam.
    Here two places are looked for where the waveform is the same, and joined there. length = seconds of the finished loop; `times` = how often the found piece goes into it;
    what is missing to the exact length (at most 3 %) is made up by tape speed. Without length the piece keeps its natural length (up to the whole stretch a..b).
    tell=True prints how alike the two places are, once for the beats (the loudness curve) and once for the waveform. One of them over 0.6 was a clean join on a sewing machine and a small
    boat engine; with both under 0.4 try another stretch or length, unless it is a whirr without a beat. Measured on those two: bed() let the beat sink by 5 to 15 dB inside its fade, a matter of luck; this by 1 to 6.
    """
    x = seg(stem, a, b, st)
    w, f = int(win * SR), int(xf * SR)
    want = length / times * SR if length else (len(x) - w - f) / 1.04
    y = hp(x, 150)[:, 0]
    m = env(y[:, None], 4)[::48]  # the beats: the loudness curve, one value per millisecond
    v = int(np.clip(len(x) - want * 1.02 - f, w, 0.6 * SR)) // 48  # how much of it is compared

    def like(z, q):
        n = len(q)
        s = np.sqrt(
            np.maximum(np.convolve(z**2, np.ones(n), 'valid') - np.convolve(z, np.ones(n), 'valid') ** 2 / n, 1e-9)
            * ((q - q.mean()) ** 2).sum()
            + 1e-12
        )
        return sg.fftconvolve(z, (q - q.mean())[::-1], 'valid') / s

    best = (-9.0, 0, 0, 0.0, 0.0)  # sum of both, start, end, waveform, beats
    for i in range(0, max(1, len(x) - int(want * 0.97) - w - f), int(0.05 * SR)):
        lo, hi = i + int(want * 0.97), min(i + int(want * 1.03), len(x) - max(w + f, v * 48))
        if hi - lo < 100:
            continue
        c = like(y[lo : hi + w], y[i : i + w])
        e = like(m[lo // 48 : hi // 48 + v + 1], m[i // 48 : i // 48 + v])
        e = np.interp(np.arange(len(c)), np.arange(len(e)) * 48, e)
        k = int((c + e).argmax())
        best = max(best, (float(c[k] + e[k]), i, lo + k, float(c[k]), float(e[k])))
    found, i, j, s, beat = best
    if found < -8:
        raise ValueError(
            f'{stem}: {len(x) / SR:.2f} s are not enough for a loop of {want / SR:.2f} s; take a shorter length, a longer stretch or times={times + 1}'
        )
    r = x[i:j].copy()
    u = np.linspace(0, 1, f)[:, None]
    r[:f] = (x[i : i + f] * u + x[j : j + f] * (1 - u)) / np.sqrt(
        u**2 + (1 - u) ** 2 + 2 * max(s, 0) * u * (1 - u)
    )  # no dent, however alike they are
    if tell:
        print(
            f'{stem}: {i / SR:.2f} to {j / SR:.2f} s of the stretch, beats alike {beat:.2f}, waveform {s:.2f}'
            + (f', tuned by {1200 * np.log2((j - i) / want):+.0f} cents' if length else '')
        )
    if not length:
        return r
    n = int(round(want))
    r = soxr.resample(np.vstack([r, r, r]), len(r), n, 'VHQ').reshape(-1, 1)[n : 2 * n]
    r = np.vstack([r] * times)
    n = int(round(length * SR))
    return np.asarray(pad(r, n)[:n], np.float32)


def scatter(clips, length, seed, sec=(2.5, 4.5), xf=0.9, hpf=None, lpf=None):
    """A bed from many short clips of the same sort of place, each at -24 dB RMS: pieces in random order, laid over each other round the circle, so that nothing comes back in a rhythm.
    clips = [(stem, from, to), ...]. For a wide stereo bed out of mono clips make two with different seeds and set them left and right:
    loopmix(n, L(scatter(C, n, 1), fo=0, pan=-.75), L(scatter(C, n, 2), fo=0, pan=.75))"""
    R = np.random.default_rng(seed)
    n, f = int(round(length * SR)), int(xf * SR)
    P = []
    for s, a, b in clips:
        x = seg(s, a, b)
        x = hp(x, hpf) if hpf else x
        P.append((s, lp(x, lpf) if lpf else x))
    y = np.zeros((n, 1), np.float32)
    t, last = 0, None
    while t < n:
        k = int(R.integers(len(P)))
        x = P[k][1]
        d = int(min(R.uniform(*sec) * SR, len(x)))
        if n - t < 1.5 * d:
            d = min(n - t + f, len(x))
        g = min(f, d // 2)
        a = int(R.integers(0, len(x) - d + 1))
        if len(P) > 1 and last == k:  # not the same clip twice running
            continue
        last = k
        p = x[a : a + d]
        w = np.ones(d)
        w[:g], w[d - g :] = np.sin(np.linspace(0, np.pi / 2, g)), np.cos(np.linspace(0, np.pi / 2, g))
        np.add.at(y, np.arange(t, t + d) % n, (p / (np.sqrt((p**2).mean()) + 1e-9) * db(-24) * w[:, None]).astype(np.float32))
        t += max(d - g, 1)
    return y


def loopmix(length, *layers):
    """Mix on a circle: what rings past the end continues at the start, so there is no seam to hide.
    Layers with fo=0 must be as long as the loop, or go into it a whole number of times; then they are repeated."""
    n = int(round(length * SR))
    r = []
    for l in layers:
        if l:
            x = render(l)
            if l['fo'] == 0 and abs(len(x) - n) > 2:
                k = round(n / len(x))
                if k < 1 or abs(len(x) * k - n) > 2 * k:
                    raise ValueError(f'a loop of {len(x) / SR:.3f} s does not fit into one of {length} s: there would be a gap at the seam')
                x = np.vstack([x] * k)
            r.append((int(round(l['at'] * SR)), pad(x, n)[:n] if l['fo'] == 0 else x))
    c = max(x.shape[1] for _, x in r)
    y = np.zeros((n, c), np.float32)
    for i, x in r:
        x = stereo(x) if c == 2 else x
        while len(x):
            i %= n
            k = min(n - i, len(x))
            y[i : i + k] += x[:k]
            x = x[k:]
            i += k
    return y


def wrap(x, fn, pre=1.0):
    """Run something with a memory (filter, room, compressor) over a loop without making a seam: fn sees the loop several times, the middle one is kept."""
    n = len(x)
    k = int(np.ceil(pre * SR / n))
    return fn(np.vstack([x] * (k + 2)))[k * n : (k + 1) * n]


def swell(x, cycles, depth, phase=0.0):
    """Let the level of a loop breathe: whole numbers of cycles per loop, depth in dB."""
    t = np.arange(len(x)) / len(x)
    return (x * db(-depth * (0.5 - 0.5 * np.cos(2 * np.pi * (cycles * t - phase))))[:, None]).astype(np.float32)


# ------------------------------------------------------------------ measuring
_K = [
    ([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, 0.73248077421585]),
    ([1.0, -2.0, 1.0], [1, -1.99004745483398, 0.99007225036621]),
]


def _power(x, hop):
    w = int(0.4 * SR)
    y = np.vstack([np.zeros((w, x.shape[1])), x, np.zeros((w, x.shape[1]))]) if hop < 0 else x
    hop = abs(hop)
    for b, a in _K:
        y = sg.lfilter(b, a, y, axis=0)
    c = np.r_[0, np.cumsum((y**2).sum(1))]
    return (c[w::hop] - c[: len(c) - w : hop]) / w


def lufs_m(x):
    """Loudest 400 ms (momentary LUFS). The right measure for effects: they are too short for the integrated one."""
    return float(-0.691 + 10 * np.log10(_power(x, -480).max() + 1e-12))


def lufs_i(x):
    """Integrated loudness with gating (ITU-R BS.1770-4). For loops, ambience and music."""
    if len(x) < 0.4 * SR:
        return float('nan')
    p = _power(x, int(0.1 * SR))
    l = lambda v: -0.691 + 10 * np.log10(v + 1e-12)
    p = p[l(p) > -70]
    return float(l(p[l(p) > l(p.mean()) - 10].mean())) if len(p) else -70.0


def tpeak(x):
    return float(20 * np.log10(np.abs(sg.resample_poly(x, 4, 1, axis=0)).max() + 1e-12))


BANDS = ((20, 80), (80, 250), (250, 1000), (1000, 4000), (4000, 24000))


def bands(x):
    """Share of the energy (%) in <80, 80-250, 250-1k, 1-4k, >4k Hz."""
    m = monof(x)[:, 0]
    n = max(len(m), 24000)
    P = np.abs(np.fft.rfft(m, n)) ** 2
    f = np.fft.rfftfreq(n, 1 / SR)
    T = P[f >= 20].sum() + 1e-20
    return [100 * float(P[(f >= a) & (f < b)].sum() / T) for a, b in BANDS]


def tonal(x):
    """Share of the energy (%) in the strongest narrow line above 120 Hz, and its frequency. Over 30 % one hears a note; repeated often, a tune."""
    m = monof(x)[:, 0]
    n = max(len(m), 48000)
    P = np.abs(np.fft.rfft(m, n)) ** 2
    f = np.fft.rfftfreq(n, 1 / SR)
    j = int(np.argmax(np.where(f > 120, P, 0)))
    return 100 * float(P[abs(f / f[j] - 1) < 0.015].sum() / (P.sum() + 1e-20)), float(f[j])


def loudest_at(x, ms=12):
    return float(env(x, ms).argmax() / SR)


# ------------------------------------------------------------------ mastering
def head(x, thr=-34, pre=0.0015):
    """Cut everything before the sound: silence in front is felt as a slow game."""
    m = np.abs(x).max(1)
    k = np.flatnonzero(m > m.max() * db(thr))
    return fade(x[max(0, int(k[0]) - int(pre * SR)) :], 0.0006)


def tailtrim(x, thr=-55, fo=0.22):
    e = env(x, 12)
    n = min(len(x), int(np.flatnonzero(e > e.max() * db(thr))[-1]) + int(0.02 * SR))
    return fade(x[:n], 0, min(fo, n / SR * 0.3))


def limit(x, ceil=-1.2, rel=60):
    """True-peak limiter with 2 ms look-ahead, both channels together."""
    c = db(ceil)
    m = np.abs(sg.resample_poly(x, 4, 1, axis=0)).max(1)[: len(x) * 4].reshape(-1, 4).max(1)
    if m.max() <= c:
        return x
    la = 96
    g = 20 * np.log10(minimum_filter1d(np.minimum(1, c / np.maximum(m, 1e-9)), 2 * la + 1))
    d = 8
    q = np.minimum.reduceat(g, np.arange(0, len(g), d))
    k = np.exp(-1 / (SR / d * rel / 1000))
    s = 0.0
    o = np.empty(len(q))
    for i, v in enumerate(q):
        s = v if v < s else k * s + (1 - k) * v
        o[i] = s
    g = db(np.minimum(np.interp(np.arange(len(x)), np.arange(len(q)) * d, o), g))
    w = np.hanning(la + 2)[1:-1]
    g = np.minimum(sg.fftconvolve(np.pad(g, (la, la), 'edge'), w / w.sum(), 'same')[la:-la], g)
    return (x * g[:, None]).astype(np.float32)


def level(x, target, mode='m', ceil=-1.2, most=7.0):
    """Bring a sound to its target loudness ('m' loudest 400 ms, 'i' integrated). If that took more than `most` dB of limiting,
    the peaks are first rounded like tape, and after that it rather stays quieter than being squashed."""
    left = most
    for _ in range(8):
        g = target - (lufs_m(x) if mode == 'm' else lufs_i(x))
        over = tpeak(x) + g - ceil
        if over > left + 1 and left < most:
            x = sat(x, 5)
            left += 2.5
            continue
        if over > left:
            g -= over - left
        left -= max(0, min(over, left))
        x = limit(x * db(g), ceil)
        if abs(g) < 0.15:
            break
    return x * db(min(0, ceil + 0.15 - tpeak(x)))


def tame_lows(x, share, f=85):
    """If more than `share` (0..1) of the energy lies below 80 Hz, shelve it down until it does not: laptops do not play it, and under music it is mud."""
    for _ in range(4):
        lo = bands(x)[0] / 100
        if lo <= share + 0.02:
            break
        x = eq(x, [('ls', f, -min(10 * np.log10(lo / max(1 - lo, 1e-6) * (1 - share) / share), 14) - 1)])
    return x
