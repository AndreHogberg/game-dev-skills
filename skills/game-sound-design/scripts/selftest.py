"""Does the tool chain work on this machine? Builds a throw-away project and runs every script of this folder on it
(except ears.py, which needs two models, and fsd50k.py, which needs the internet).

  selftest.py               in a temporary folder that is deleted afterwards
  selftest.py some_folder   keeps the project there to look at (the folder must be empty or new)

The "recordings" here are computed test signals. They exist to test the programs and must not end up in a game: they sound like what they are.
Also checks that the checks work: a loop with a click, a loop with a hole and a forbidden licence have to be found.
Needs: numpy scipy soundfile soxr Pillow.
"""

import json, os, pathlib, shutil, subprocess, sys, tempfile

sys.dont_write_bytecode = True  # no __pycache__ in the folder of the skill
import numpy as np, scipy.signal as sg, soundfile as sf

HERE = pathlib.Path(__file__).resolve().parent
SR = 48000
R = np.random.default_rng(1)


def noise(n, lo, hi):
    return sg.sosfilt(sg.butter(2, (lo, hi), 'bp', fs=SR, output='sos'), R.standard_normal(n))


def decay(n, t):
    return np.exp(-np.arange(n) / SR / t)


def takes(make, k=6, gap=0.35):
    return np.concatenate(
        [np.concatenate([(lambda x: x / np.abs(x).max() * R.uniform(0.5, 0.8))(make(j)), np.zeros(int(gap * SR))]) for j in range(k)]
    )


def recordings():
    N = lambda s: int(s * SR)
    yield 'whoosh', takes(
        lambda j: noise(N(0.4), 300 + 60 * j, 3000 + 300 * j) * np.hanning(N(0.4)) ** (1.5 + 0.5 * j) * np.linspace(1, 3 - j, N(0.4))
    )
    yield 'metal_ring', takes(
        lambda j: sum(
            np.sin(2 * np.pi * f * (1 + 0.02 * j) * np.arange(N(0.7)) / SR) * decay(N(0.7), t)
            for f, t in ((2100, 0.2), (3370, 0.12), (5230, 0.08), (810, 0.1))
        )
        + noise(N(0.7), 2000, 9000) * decay(N(0.7), 0.004)
    )
    yield 'wood_knock', takes(
        lambda j: noise(N(0.25), 300 + 50 * j, 6000) * decay(N(0.25), 0.015 + 0.003 * j)
        + 0.5 * np.sin(2 * np.pi * (420 + 30 * j) * np.arange(N(0.25)) / SR) * decay(N(0.25), 0.03)
    )
    yield 'thud', takes(lambda j: noise(N(0.5), 60, 260 + 30 * j) * decay(N(0.5), 0.07 + 0.01 * j))
    yield 'debris', takes(lambda j: noise(N(0.6), 600 + 100 * j, 9000) * np.repeat(R.random(60) ** 3, N(0.01)) * decay(N(0.6), 0.15))
    yield 'wind', noise(N(14), 80, 2500) * 0.15
    yield 'motor', motor(N(9))
    t = np.zeros(N(3))  # a tin that never gets quiet: seven strikes over a rattle
    for k, at in enumerate(STRIKES):
        x = noise(N(0.5), 900 + 150 * k, 8000) * decay(N(0.5), 0.04) + noise(N(0.5), 700, 5000) * decay(N(0.5), 0.2) * 0.12
        i = N(at)
        t[i : i + len(x)] += x[: len(t) - i]
    yield 'tin', 0.6 * (t / np.abs(t).max() + 0.03 * noise(len(t), 500, 6000))
    for k, n in enumerate(('chatter_a', 'chatter_b')):
        x = noise(N(7), 200, 3000 + 1000 * k)
        yield n, 0.1 * x * (0.4 + np.interp(np.arange(len(x)), np.arange(0, len(x) + 9600, 9600), R.random(len(x) // 9600 + 1)))
    yield 'room_clap', np.concatenate([np.zeros(N(0.1)), noise(N(0.9), 200, 7000) * decay(N(0.9), 0.12)]) * 0.5


STRIKES = (0.02, 0.2, 0.41, 0.72, 0.95, 1.4, 1.9)
BEAT = 11.0  # strokes per second


def motor(n):
    """Strokes at a steady rate, no two quite alike, over a whirr."""
    y = noise(n, 300, 5000) * 0.03
    for k in range(int(n / SR * BEAT) - 1):
        i = int((k / BEAT + R.normal(0, 0.0008)) * SR) + 200
        x = noise(3000, 100, 2500) * decay(3000, 0.012) * 0.1 + np.sin(2 * np.pi * 140 * np.arange(3000) / SR) * decay(3000, 0.015)
        y[i : i + 3000] += x * R.uniform(0.8, 1)
    return y * 0.5


def beat(x, per_second):
    """How far the beat sinks somewhere in a loop, in dB under its usual strength."""
    import soundkit as K

    n = len(x) // 48
    e = K.env(np.vstack([x, x, x]), 4)[::48]
    w = np.hanning(int(5000 / per_second))
    z = np.abs(np.convolve((e / e.mean() - 1) * np.exp(-2j * np.pi * np.arange(len(e)) * per_second / 1000), w, 'same'))[n : 2 * n]
    return 20 * np.log10(z.min() / np.median(z))


def tune(bars=14):
    """Music that repeats after 8 s: notes on a fixed pattern, with an intro of 2 s and an ending that differs."""
    n = bars * SR
    y = np.zeros(n + SR)
    f = [220, 262, 330, 392, 349, 330, 294, 262]
    for k in range(bars * 2):
        p = 110 if k < 4 else f[(k - 4) % 16 % 8] * (1.5 if (k - 4) % 16 > 7 else 1) if k < bars * 2 - 2 else 147
        i = k * SR // 2
        t = np.arange(SR // 2) / SR
        y[i : i + SR // 2] += np.sin(2 * np.pi * p * t) * np.exp(-t * 6) + 0.4 * np.sin(4 * np.pi * p * t) * np.exp(-t * 9)
    return y[:n] * 0.3


def toolkit():
    """The functions the example recipes do not use: right length, finite, and doing what they say."""
    import soundkit as K

    x = K.seg('whoosh', 0, 0.4)
    w = K.seg('wind')
    f = K.L
    r = {}
    r['denoise'] = len(K.denoise(w)) == len(w)
    r['glide'] = len(K.glide(x, 0, -12)) > 1.3 * len(x)
    r['automate'] = abs(20 * np.log10(np.abs(K.automate(x, [(0, -6), (1, -6)])).max() / np.abs(x).max()) + 6) < 0.1
    r['seamless'] = len(K.seamless(w, 2)) == len(w) - 2 * SR
    b = K.bed('wind', length=3.0)
    r['bed'] = len(b) == 3 * SR
    r['wrap'] = len(K.wrap(b, lambda v: K.lp(v, 800))) == len(b)
    r['swell'] = abs(K.swell(b, 2, 6)[0, 0] - b[0, 0]) < 1e-4
    r['pan'] = K.mix(f('thud', take=0, pan=0.5)).shape[1] == 2
    r['tame_lows'] = K.bands(K.tame_lows(K.lp(w, 70) + 0.1 * w, 0.2))[0] < 40
    seam = lambda v: float(np.abs(v[0] - v[-1]).max() / (np.abs(np.diff(v, axis=0)).max() + 1e-9))
    low = K.bed('wind', length=2.0, lpf=300)
    r['filters over a loop'] = seam(K.render(f(low, fo=0, hpf=200, drive=6, st=2))) < 1.5 and len(K.render(f(low, fo=0, st=12))) == SR
    r['loops of other lengths'] = len(K.loopmix(4, f(low, fo=0, hpf=100))) == 4 * SR
    try:
        K.loopmix(3, f(low, fo=0))
        r['a gap in a loop is refused'] = False
    except ValueError:
        pass
    c = K.cycle('motor', length=3.0)
    r['cycle keeps the beat'] = len(c) == 3 * SR and beat(c, BEAT) > -3 and beat(K.bed('motor', length=2.5), BEAT) < -6
    at = [h[0] for h in K.hits('tin')]
    r['strikes in a rattle'] = (
        len(K.events('tin')) < 4 and len(at) == len(STRIKES) and max(abs(a + 0.004 - b) for a, b in zip(at, STRIKES)) < 0.01
    )
    s = [K.scatter([('chatter_a', 0, None), ('chatter_b', 0, None)], 12.0, k)[:, 0] for k in (1, 2)]
    r['scatter'] = len(s[0]) == 12 * SR and abs(np.corrcoef(*s)[0, 1]) < 0.1
    r['bend'] = abs(len(K.bend(x, 12)) / len(x) - 0.5) < 0.01 and len(K.bend(b, [(0, -3), (2, 4)], 2.0)) == 2 * SR
    r['mono is not louder than stereo'] = (
        abs(K.lufs_m(K.place(x)) - K.lufs_m(x)) < 0.05 and abs(K.lufs_m(K.place(x, -0.8)) - K.lufs_m(x)) < 0.05
    )
    r['by loudness'] = K.ev('thud', 'max') != K.ev('thud', 'r1')
    r['reverse, tape, eq'] = np.isfinite(
        K.mix(f('thud', take=1, rev=True, st=-5, gl=(0, -3), eqb=[('b', 300, 4), ('ls', 100, -3), ('hs', 5000, 3)], dn=0.5))
    ).all()
    r['loudness meter'] = (
        abs(K.lufs_i(np.repeat(np.sin(2 * np.pi * 997 * np.arange(5 * SR) / SR)[:, None] * 10 ** (-23 / 20), 2, 1)) + 23) < 0.1
    )
    r['limiter'] = K.tpeak(K.limit(x / np.abs(x).max() * 4, -1.2)) < -1.1  # EBU test tone: 997 Hz, -23 dBFS in both channels = -23 LUFS
    try:
        import pedalboard

        r['voice'] = abs(len(K.voice(x, -3, -2, 1.2)) / len(x) - 1.2) < 0.05
    except ImportError:
        print('       (pedalboard is not installed: stretch() and voice() not tried)')
    return [k for k, v in r.items() if not v]


def main():
    keep = len(sys.argv) > 1
    P = pathlib.Path(sys.argv[1]).resolve() if keep else pathlib.Path(tempfile.mkdtemp(prefix='soundtest_'))
    if keep and P.exists() and any(P.iterdir()):
        sys.exit(f'{P} is not empty')
    for d in ('raw', 'recipes'):
        (P / d).mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, SOUND_PROJECT=str(P), PYTHONIOENCODING='utf8')
    fails = []

    def run(what, *a, want=0, says=()):
        r = subprocess.run(
            [sys.executable, str(HERE / a[0]), *map(str, a[1:])], cwd=P, env=env, capture_output=True, text=True, encoding='utf8'
        )
        t = r.stdout + r.stderr
        ok = r.returncode == want and all(s in t for s in says)
        fails.append(what) if not ok else None
        print(('ok    ' if ok else 'FAILED'), what)
        print('\n'.join('         ' + l for l in (t.splitlines()[-25:] if not ok else t.splitlines()[-2:])))
        return t

    names = []
    for n, x in recordings():
        sf.write(str(P / 'raw' / f'{n}.wav'), np.asarray(x, np.float32), SR, 'PCM_24')
        names.append(n)
    try:
        run('a file without papers is found', 'sources.py', 'check', want=1, says=('NO ENTRY',))
        for n in names:
            run(
                f'papers for {n}',
                'sources.py',
                'add',
                f'raw/{n}.wav',
                '--title',
                f'Test signal {n}',
                '--author',
                'Nobody',
                '--url',
                'https://example.org/' + n,
                '--licence',
                'CC BY 4.0' if n == 'wind' else 'CC0 1.0',
            )
        run(
            'papers complete', 'sources.py', 'check', says=(f'{len(names)} recordings: {len(names) - 1} free, 1 with credit, 0 to look at',)
        )
        run(
            'a licence against sale is found',
            'sources.py',
            'add',
            'raw/wind.wav',
            '--title',
            't',
            '--author',
            'a',
            '--url',
            'u',
            '--licence',
            'CC BY-NC 4.0',
            says=('no not for commercial',),
        )
        run('and stops the check', 'sources.py', 'check', want=1, says=('FORBIDDEN',))
        run(
            'put right again',
            'sources.py',
            'add',
            'raw/wind.wav',
            '--title',
            'Test signal wind',
            '--author',
            'Nobody',
            '--url',
            'https://example.org/wind',
            '--licence',
            'CC BY 4.0',
            says=('credit credit',),
        )
        run('takes are found', 'takes.py', says=('whoosh', '6 takes'))
        shutil.copy(HERE / 'example_recipes.py', P / 'recipes')
        run('strikes are found', 'takes.py', 'tin', '--jobs', 2, says=(f'{len(STRIKES)} strikes',))
        run('render', 'build.py', '--jobs', 3, says=('24 rendered, 0 errors, 0 more than 1 dB off',))
        run('render one cue again', 'build.py', 'tool.hit', says=('4 rendered, 0 errors',))
        q = json.loads((P / 'cues.json').read_text('utf8'))['cues']
        ok = (
            len(q) == 10
            and 55 < next(c for c in q if c['id'] == 'world.blast')['peak_ms'] < 80
            and next(c for c in q if c['id'] == 'tool.swing')['peak_ms'] == 70
            and 'Nobody' in (P / 'CREDITS_AUDIO.md').read_text('utf8')
        )
        fails.append('cues.json') if not ok else None
        print('ok    ' if ok else 'FAILED', 'cues.json and credits')
        os.environ['SOUND_PROJECT'] = str(P)
        sys.path.insert(0, str(HERE))
        t = toolkit()
        fails.extend(t)
        print('ok    ' if not t else 'FAILED', 'functions of the toolkit', *t)
        run('files are measured', 'check.py', 'files', '--table', says=('24 files, 0 remarks',))
        run('sheet of recordings', 'sheet.py', 'raw.png', 'whoosh', 'wood_knock', 'debris', '--cols', 3)
        run('sheet of results', 'sheet.py', 'final.png', 'final/SFX_*.wav', '--cols', 5, '--width', 280)
        run(
            'many at once',
            'check.py',
            'stack',
            'final/SFX_ToolHitWood_01.wav*9@0.09',
            'final/SFX_Blast_01.wav+0.3-3dB',
            says=('10 sounds together',),
        )
        run('compare two', 'check.py', 'compare', 'final/SFX_Blast_01.wav', 'final/SFX_ToolHitWood_01.wav', says=('strongest note',))
        run('reel', 'reel.py', 'review/all.wav', 'tool', 'world', says=('13 sounds',))
        shutil.copy(HERE / 'example_moment.txt', P)
        run('a moment as a reel', 'reel.py', 'review/moment.wav', '--script', 'example_moment.txt', says=('12 sounds',))
        ok = len((P / 'review/moment.txt').read_text('utf8').strip().splitlines()) == 5 and (P / 'review/moment_all.txt').exists()
        fails.append('list for the owner') if not ok else None
        print('ok    ' if ok else 'FAILED', 'a short list for the owner, a long one beside it')
        run('everything in it is heard', 'check.py', 'heard', 'example_moment.txt', '--to', 8.5, says=('item.pickup 3',))
        (P / 'lost.txt').write_text('0 world.square 0 0 5\n0 final/SFX_Blast_01.wav\n0.1 item.pickup:1 -30\n', 'utf8')
        run('a sound that is drowned is found', 'check.py', 'heard', 'lost.txt', want=1, says=('LOST',))
        (P / 'order.txt').write_text(
            '0 tool.swing:2\n0.07 tool.hit.wood -2 0.4   # contact\n1 world.stream 6 0 3\n1.5 final/SFX_Blast_02.wav\n', 'utf8'
        )
        run('reel after a script', 'reel.py', 'review/own.wav', '--script', 'order.txt', says=('4 sounds',))
        x = sf.read(str(P / 'final/SFX_StreamLoop_01.wav'))[0]
        c = x.copy()
        c[-1] = c[-1] + 0.05
        sf.write(str(P / 'click.wav'), c, SR)
        h = x.copy()
        h[: SR // 2] *= 0.003
        h[-SR // 2 :] *= 0.003
        sf.write(str(P / 'hole.wav'), h, SR)
        run('a click in a loop is found', 'check.py', 'loop', 'click.wav', want=1, says=('click',))
        run('a hole in a loop is found', 'check.py', 'loop', 'hole.wav', want=1, says=('hole',))
        sf.write(str(P / 'tune.wav'), np.asarray(tune(20), np.float32), SR)
        run('shape of a tune', 'find_loops.py', 'shape', 'tune.wav')
        t = run('loop points of a tune', 'find_loops.py', 'find', 'tune.wav', '--min', 6, '--from', 2.1, '--bpm', 120)
        u = [l.split() for l in t.splitlines()[1:]]
        good = bool(u) and min(abs(float(u[0][2]) / 8 - k) for k in (1, 2)) < 0.001
        fails.append('loop length') if not good else None
        print('ok    ' if good else 'FAILED', 'the true repeat (8 s) comes first')
        if good:
            run('cut the loop', 'find_loops.py', 'cut', 'tune.wav', u[0][0], u[0][1], 'loop.wav', '--intro', 'intro.wav')
            run('its seam', 'check.py', 'loop', 'loop.wav')
        left = sorted(p.name for p in HERE.parent.rglob('__pycache__'))
        fails.append('__pycache__ in the skill') if left else None
        print('FAILED' if left else 'ok    ', 'nothing is left behind in the folder of the skill')
    finally:
        if not keep:
            shutil.rmtree(P, ignore_errors=True)
    print('\neverything works' if not fails else f'\nFAILED: {", ".join(fails)}')
    sys.exit(bool(fails))


if __name__ == '__main__':
    main()
