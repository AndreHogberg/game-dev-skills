"""Measure finished sounds and complain about what is out of line.

  check.py files [cue ...] [--table]           every rendered file: clicks, silence, hum, loudness, bass nobody hears, whistling notes,
                                               sharp treble, peaks that startle, variations that are the same, loop seams
  check.py loop some.wav ...                   only the seam test, for any wav
  check.py stack hit.wav*9@0.09 boom.wav+0.3   play several at once as the game will: 9 copies 0.09 s apart, plus one at 0.3 s; prints the sum
  check.py heard moment.txt [--from 2 --to 9]  does every short sound of a scene get through the others? The scene is a script as reel.py plays it. For each sound: its
                                               loudest 20 ms in every octave against the usual level of everything else at that time, in dB
  check.py compare mine.wav other.wav          two sounds beside each other in numbers (other may be a reference you only listen to; it is read, never copied)

Mono files count as an engine places them, shared out between both speakers. --jobs 8: processes at once (default 4).
"files" works on what build.py wrote (project folder: SOUND_PROJECT or the current folder). Exit code 1 if something was found.
It finds technical faults. It cannot say whether a sound is good, fits the picture or annoys after an hour: for that somebody has to listen.
Needs: numpy scipy soundfile soxr.
"""

import argparse, collections, json, pathlib, re, sys
from concurrent.futures import ProcessPoolExecutor

sys.dont_write_bytecode = True  # no __pycache__ in the folder of the skill
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, scipy.signal as sg, soundfile as sf, build, cues as C, reel, soundkit as K

dB = lambda v: 20 * np.log10(v + 1e-12)


def seam(x):
    """-> (share of the file with corners as sharp as the seam, level near the seam against the median, and against the quietest percent elsewhere)
    Two tests, because a loop with 1 s of silence at both ends has a perfect seam and still a hole.
    A net with wide meshes: tried on 28 real loops it cried wolf at 0.3 % of good places, but found a jump as big as the sound itself only in two of three cases (bright, crackling material hides it).
    """
    h = len(x) // 2
    y = np.vstack([x[-h:], x[: h + 1]])
    d = np.abs(np.diff(y, 2, axis=0)).max(1)
    w = 48
    m = d[: len(d) // w * w].reshape(-1, w).max(1)
    k = (h - 1) // w
    s = m[max(0, k - 1) : k + 2].max()
    beside = np.r_[m[max(0, k - 10) : max(0, k - 1)], m[k + 2 : k + 11]].max()
    rare = float((m >= s).mean())
    corner = (
        0.0 if s > 4 * beside else rare if s > 2 * beside else 1.0
    )  # a click stands out from its neighbours; the file alone is no measure, right after a drum hit everything is sharp
    w = int(0.2 * K.SR)
    e = 10 * np.log10((x[: len(x) // w * w] ** 2).mean(1).reshape(-1, w).mean(1) + 1e-12)
    if len(e) < 24:
        return corner, 0.0, 0.0  # shorter than 4.8 s: only the corner test means something
    near = min(e[:6].min(), e[-6:].min())
    return corner, float(near - np.median(e)), float(near - np.percentile(e[6:-6], 1))


def seam_faults(x):
    c, a, b = seam(x)
    return (['click at the seam (much sharper than the sound round it)'] if c < 0.005 else []) + (
        [f'hole at the seam: {a:.0f} dB under the median level'] if a < -9 and b < -2 else []
    )


def hum(m):
    """Mains hum: narrow lines at multiples of 50 or 60 Hz in the quietest quarter."""
    n = 9600
    if len(m) < 24000:
        return None
    q = m[: len(m) // n * n].reshape(-1, n)
    q = q[np.argsort((q**2).mean(1))[: max(1, len(q) // 4)]]
    S = (np.abs(np.fft.rfft(q * np.hanning(n), axis=1)) ** 2).mean(0)
    for base in (50, 60):
        h = [10 * np.log10(S[base * k // 5] / (np.median(S[base * k // 5 - 4 : base * k // 5 + 5]) + 1e-20) + 1e-9) for k in (1, 2, 3, 5)]
        if sum(v > 9 for v in h) >= 3 and 10 * np.log10(S[base // 5 : base].max() + 1e-20) > -30:
            return base


def look(job):
    f, id, m, trim = job
    p = []
    i = sf.info(str(K.FINAL / f))
    x, r = sf.read(str(K.FINAL / f), always_2d=True)
    mo = x.mean(1)
    loop = bool(m.get('loop'))
    b = K.bands(x)
    L = K.lufs_m(x) if m['mode'] == 'm' else K.lufs_i(x)
    tp = K.tpeak(x)
    share, hz = K.tonal(x)
    e = K.env(x, 5)
    dead = 0
    if r != K.SR:
        p.append(f'{r} Hz')
    if x.shape[1] != (1 if m['positional'] else 2):
        p.append(f"{x.shape[1]} channels although positional={m['positional']}")
    if tp > -0.95:
        p.append(f'true peak {tp:.1f} dBFS')
    if abs(x.mean()) > 0.003:
        p.append('DC offset')
    if abs(L - m['target']) > 1.1:
        p.append(f"loudness {L:.1f}, wanted {m['target']}")
    if b[0] > 60:
        p.append(f'{b[0]:.0f} % of the energy is under 80 Hz')
    if b[2] + b[3] + b[4] < 12 and m['group'] != 'music':
        p.append(f'hardly anything above 250 Hz ({b[2] + b[3] + b[4]:.0f} %): silent on a phone or laptop')
    if share > 50 and m['group'] in ('sfx', 'ui') and not m.get('tonal_ok'):
        p.append(f'one note at {hz:.0f} Hz holds {share:.0f} % of the energy (tonal_ok=True in the recipe if meant)')
    if b[4] > 75:
        p.append(f'{b[4]:.0f} % of the energy is over 4 kHz: sharp when it is heard often')
    crest = dB(np.abs(x).max()) - dB(np.sqrt((x**2).mean()))
    if loop and m['group'] != 'music' and crest > 25:
        p.append(f'single peaks stick out of the loop (crest {crest:.0f} dB): they startle')
    h = hum(mo)
    if h:
        p.append(f'maybe {h} Hz mains hum')
    if loop:
        p += seam_faults(x)
    else:
        pk = np.abs(x).max()
        on = np.flatnonzero(np.abs(x).max(1) > pk * 0.03)[0] / 48
        t = K.env(x, 20)
        dead = (len(x) - np.flatnonzero(t > t.max() * 0.01)[-1]) / K.SR
        if on > 12 and trim:
            p.append(f'{on:.0f} ms of silence before the sound')
        if np.abs(x[-48:]).max() > 0.01 * pk:
            p.append('does not end in silence (click)')
        if dead > 0.5:
            p.append(f'{dead:.1f} s of nearly silent tail')
    y = K.pad(x.astype(np.float32), 24000)[:24000]
    sp = np.log10(np.abs(np.fft.rfft(K.fade(y, 0, 0.01).mean(1))) + 1e-4)[:8000].reshape(-1, 40).mean(1)
    en = K.env(y, 10)[::240]
    z = lambda v: (v - v.mean()) / (v.std() + 1e-9)
    return (
        f,
        id,
        p,
        f"{len(x) / K.SR:6.2f} s {L:6.1f} LUFS  peak {tp:5.1f}  crest {dB(np.abs(x).max()) - dB(np.sqrt((x ** 2).mean())):4.1f}  loudest at {K.loudest_at(x) * 1000:5.0f} ms  bands "
        + ' '.join(f'{v:3.0f}' for v in b)
        + f'  note {share:3.0f} % {hz:5.0f} Hz',
        np.r_[z(sp), 2 * z(en)],
    )


def files(a):
    build.load()
    B = json.loads((K.WORK / 'built.json').read_text('utf8'))
    sig = collections.defaultdict(list)
    bad = 0
    J = [
        (f, q['cue'], C.CUES[q['cue']]['meta'], C.CUES[q['cue']]['trim'])
        for f, q in B.items()
        if q['cue'] in C.CUES and (not a.names or any(q['cue'].startswith(n) for n in a.names))
    ]
    if not J:
        sys.exit('nothing rendered yet: run build.py first')
    with ProcessPoolExecutor(min(a.jobs, len(J))) as ex:
        for f, id, p, t, s in ex.map(look, J, chunksize=2):
            sig[id].append((f, s))
            bad += bool(p)
            if a.table:
                print(f'{f:36s}', t)
            if p:
                print(f'{f:36s} <-', '; '.join(p))
    for id, v in sig.items():
        if C.CUES[id]['meta'].get('loop'):
            continue
        for i in range(len(v)):
            for j in range(i):
                c = float((v[i][1] * v[j][1]).mean() / np.sqrt((v[i][1] ** 2).mean() * (v[j][1] ** 2).mean()))
                if c > 0.985:
                    print(f'{id}: {v[j][0]} and {v[i][0]} are nearly the same sound ({c:.3f})')
                    bad += 1
    print(f'{len(J)} files, {bad} remarks')
    return bad


def stack(a):
    ev = []
    note = 'loudest single sound'
    one = -99
    for s in a.names:
        m = re.fullmatch(r'(.+?\.\w+)(?:\*(\d+)(?:@([\d.]+))?)?(?:\+([\d.]+))?(?:(-[\d.]+)dB)?', s)
        if not m:
            sys.exit(f'cannot read "{s}"; write file.wav*COPIES@SPACING+START-3dB, all parts after the name optional')
        x = K.read(m[1])
        ev += [(float(m[4] or 0) + k * float(m[3] or 0.1), K.place(x) * K.db(float(m[5] or 0))) for k in range(int(m[2] or 1))]
    n = max(int(t * K.SR) + len(x) for t, x in ev)
    y = np.zeros((n, 2), np.float32)
    for t, x in ev:
        i = int(t * K.SR)
        y[i : i + len(x)] += x
        one = max(one, K.lufs_m(x))
    L, tp = K.lufs_m(y), K.tpeak(y)
    print(f'{len(ev)} sounds together: {L:.1f} LUFS-M, true peak {tp:.1f} dBFS ({note} {one:.1f} LUFS-M)')
    return tp > 6  # an engine mixes in floating point, so a little over 0 is the limiter's job; +6 dB is not


def heard(a):
    """The rest is the median and not the peak, because the ear uses the gaps. The limits (3 and 8 dB) are a rule of thumb, not a listening test."""
    bad = 0
    B = [(125, 250), (250, 500), (500, 1000), (1000, 2000), (2000, 4000), (4000, 8000)]
    F = [sg.butter(3, b, 'bp', fs=K.SR, output='sos') for b in B]
    level = lambda x: 20 * np.log10(np.sqrt(np.convolve((x**2).mean(1), np.ones(960) / 960, 'same')[::240]) + 1e-7)
    for name in a.names:
        J = [j for j in reel.script(name, reel.table())[0] if a.start <= j[0] < a.end]
        if len(J) < 2:
            sys.exit(f'{name}: fewer than two sounds in that time')
        J = [(j[0] - min(q[0] for q in J), *j[1:]) for j in J]
        y = reel.mixdown(J)
        print(f'{name}: {K.lufs_i(y):.1f} LUFS-I, loudest 400 ms {K.lufs_m(y):.1f}, true peak {K.tpeak(y):.1f} dBFS')
        print(f'{"dB above the rest":34s}' + ''.join(f'{b[0]:>5d}-{b[1]:<5d}' for b in B))
        for t, x, lab, _, ring in sorted(J, key=lambda j: j[0]):
            if ring or len(x) > 3 * K.SR:
                continue  # loops and beds are the rest
            i = int(t * K.SR)
            j = max(0, i - K.SR // 10)
            z = y[j : i + len(x)].copy()
            z[i - j :] -= x
            r = [level(sg.sosfilt(f, x, axis=0)).max() - np.median(level(sg.sosfilt(f, z, axis=0))) for f in F]
            say = 'LOST' if max(r) < 3 else 'thin' if max(r) < 8 else ''
            bad += say == 'LOST'
            print(f'{t:6.2f} {lab[:26]:27s}' + ''.join(f'{min(v, 99):+7.0f}    ' for v in r) + say)
    return bad


def compare(a):
    rows = []
    for f in a.names:
        x = K.read(f)
        e = K.env(x, 5)
        t = K.env(x, 25)
        k = int(e.argmax())
        fall = lambda d: (np.flatnonzero(t > t.max() * K.db(d))[-1] - k) / K.SR
        p = 20 * np.log10(np.percentile(t, (10, 50, 90)) + 1e-9)
        s, hz = K.tonal(x)
        rows.append(
            [
                pathlib.Path(f).stem[:24],
                f'{len(x) / K.SR:.2f}',
                f'{K.lufs_m(x):.1f}',
                f'{K.tpeak(x):.1f}',
                f'{dB(np.abs(x).max()) - dB(np.sqrt((x ** 2).mean())):.1f}',
                f'{1000 * k / K.SR:.0f}',
                f'{fall(-20):.2f}',
                f'{fall(-40):.2f}',
            ]
            + [f'{v:.0f}' for v in K.bands(x)]
            + [f'{s:.0f} % at {hz:.0f}', ' '.join(f'{v:.0f}' for v in p)]
        )
    names = [
        '',
        'seconds',
        'loudest 400 ms, LUFS',
        'true peak, dBFS',
        'crest, dB',
        'loudest moment, ms',
        'falls 20 dB in, s',
        'falls 40 dB in, s',
        '% under 80 Hz',
        '% 80-250',
        '% 250-1k',
        '% 1-4k',
        '% over 4k',
        'strongest note',
        'level p10 p50 p90, dB',
    ]
    for i, n in enumerate(names):
        print(f'{n:22s}', *(f'{r[i]:>24s}' for r in rows))


def loop(a):
    bad = 0
    for f in a.names:
        x = K.read(f)
        q = seam_faults(x)
        c = seam(x)
        bad += bool(q)
        print(f'{pathlib.Path(f).name}: ' + ('; '.join(q) if q else f'nothing found (level at the seam {c[1]:+.1f} dB against the median)'))
    return bad


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('what', choices=['files', 'loop', 'stack', 'heard', 'compare'])
    p.add_argument('names', nargs='*')
    p.add_argument('--table', action='store_true')
    p.add_argument('--jobs', type=int, default=K.JOBS)
    p.add_argument('--from', dest='start', type=float, default=0)
    p.add_argument('--to', dest='end', type=float, default=1e9)
    a = p.parse_args()
    if a.what != 'files' and not a.names:
        p.error('which files?')
    sys.exit(bool(dict(files=files, loop=loop, stack=stack, heard=heard, compare=compare)[a.what](a)))
