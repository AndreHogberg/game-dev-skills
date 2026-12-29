"""List what is inside the recordings, so that a recipe can say take=3 instead of guessing seconds.

  takes.py                     every recording in raw/
  takes.py door ice            only those whose name contains one of the words
  takes.py door --max 30       more takes per file (default 12)
  takes.py --jobs 8            processes at once (default 4)

One line per recording: length, sample rate, mono or stereo, number of takes, then for each take
  number:length / level of its loudest moment in dBFS / brightness (spectral centroid, kHz) / time to the loudest moment in ms
A take that needs 150 ms to its loudest moment is no impact; a set of takes of equal length and brightness is a good set of variations.
Takes are split where it gets quiet. In a rattling tin or a bag of coins it never does; if there are more single strikes than takes, a second line gives them as
  number:start in seconds / level in dB            and a recipe uses them with hit=3 instead of take=3
Strikes more than 12 dB under the loudest are left out. In footage of gravel or rain the numbers mean little; there cut by seconds.
Results are kept in work/takes.json (a file is measured again when it changed).
Needs: numpy scipy soundfile soxr.
"""

import argparse, json, pathlib, sys
from concurrent.futures import ProcessPoolExecutor

sys.dont_write_bytecode = True  # no __pycache__ in the folder of the skill
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, soundkit as K


def one(s):
    try:
        x, r = K.native(s)
        n = len(x) / r
        T = []
        if n < 300:
            m = K.seg(s)
            for a, b, l in K.events(s)[:60]:
                c = m[int(a * K.SR) : int(b * K.SR)][: 2 * K.SR]
                S = np.abs(np.fft.rfft(c[:, 0] * np.hanning(len(c)))) ** 2
                f = np.fft.rfftfreq(len(c), 1 / K.SR)
                T.append(
                    [round(a, 3), round(b - a, 3), round(l, 1), int((S * f).sum() / (S.sum() + 1e-12)), round(1000 * K.loudest_at(c, 4))]
                )
        return s, dict(
            sec=round(n, 2),
            rate=r,
            channels=x.shape[1],
            takes=T,
            long=n >= 300,
            hits=[[round(a, 3), round(l)] for a, _, l in K.hits(s)[:200]] if n < 300 else [],
        )
    except Exception as e:
        return s, dict(error=f'{type(e).__name__}: {e}')
    finally:
        K.native.cache_clear()
        K.events.cache_clear()
        K.hits.cache_clear()


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('words', nargs='*')
    p.add_argument('--max', type=int, default=12)
    p.add_argument('--jobs', type=int, default=K.JOBS)
    a = p.parse_args()
    P = K.WORK / 'takes.json'
    D = json.loads(P.read_text('utf8')) if P.exists() else {}
    I = K._raw_index()
    stems = [s for s in I if not a.words or any(w.lower() in s.lower() for w in a.words)]
    if not stems:
        sys.exit(f'no recording in {K.RAW} matches')
    stamp = {s: [I[s].stat().st_size, int(I[s].stat().st_mtime)] for s in stems}
    todo = [s for s in stems if D.get(s, {}).get('stamp') != stamp[s] or not {'hits', 'error'} & D[s].keys()]
    if todo:
        with ProcessPoolExecutor(min(len(todo), a.jobs)) as ex:
            for s, o in ex.map(one, todo):
                D[s] = o | dict(stamp=stamp[s])
        K.WORK.mkdir(exist_ok=True)
        P.write_text(json.dumps(D), 'utf8')
    for s in stems:
        d = D[s]
        if 'error' in d:
            print(s, 'cannot be read:', d['error'])
            continue
        print(
            f"{s} | {d['sec']} s {d['rate'] / 1000:g}k {'stereo' if d['channels'] > 1 else 'mono'} {'too long for takes, cut by seconds' if d['long'] else str(len(d['takes'])) + ' takes'} | "
            + '  '.join(f'{i}:{t[1]:.2f}s/{t[2]:.0f}/{t[3] / 1000:.1f}k/{t[4]}' for i, t in enumerate(d['takes'][: a.max]))
        )
        if len(d['hits']) > len(d['takes']):
            h = d['hits'][: 2 * a.max]
            print(
                f"    {len(d['hits'])} strikes (hit=): "
                + '  '.join(f'{i}:{t:.2f}/{v}' for i, (t, v) in enumerate(h))
                + (' ...' if len(h) < len(d['hits']) else '')
            )
