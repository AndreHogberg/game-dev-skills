"""Render the recipes of a project: final/*.wav at the right loudness, cues.json for the engine, CREDITS_AUDIO.md for the credits.

  build.py                     everything
  build.py weapon ui.buy       only cues whose id begins with one of these
  build.py --jobs 12           number of processes (default 4; more when nothing else needs the machine)

Project folder (SOUND_PROJECT or the current folder):
  raw/            untouched recordings, never edited, never shipped
  sources.json    their papers (sources.py)
  recipes/*.py    the sounds: one small function per cue (example_recipes.py shows how)
  kinds.json      optional: other loudness targets or new kinds (see cues.py)
Written: final/SFX_<name>_<nn>.wav, cues.json, CREDITS_AUDIO.md, work/built.json (measurements and sources of every file).
The level is set here and not in the recipe: a recipe only decides the balance between its layers.
Needs: numpy scipy soundfile soxr.
"""

import argparse, importlib.util, json, pathlib, sys, traceback
from concurrent.futures import ProcessPoolExecutor

sys.dont_write_bytecode = True  # no __pycache__ in the folder of the skill
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
import cues as C, soundkit as K, sources


def load():
    """Every worker process reads the recipes itself, because functions cannot be sent to it."""
    if C.CUES:
        return
    C.load_kinds(K.ROOT / 'kinds.json')
    files = sorted((K.ROOT / 'recipes').glob('*.py'))
    if not files:
        sys.exit(f'no recipes in {K.ROOT / "recipes"}. Copy example_recipes.py there and change it.')
    for p in files:
        s = importlib.util.spec_from_file_location('recipes_' + p.stem, p)
        m = importlib.util.module_from_spec(s)
        s.loader.exec_module(m)


def names(c):
    return [f"SFX_{c['name']}_{i + 1:02d}.wav" for i in range(c['n'])]


def master(x, c):
    m = c['meta']
    x = np.asarray(x, np.float32)
    x = K.monof(x) if m['positional'] else K.stereo(x)
    most = m.get('most', 7.0)  # a sound with a place in the world is mono: engines cannot place stereo properly
    if m.get('loop'):
        x = x - x.mean(0)
        n = len(x)
        return K.level(np.vstack([x, x, x]), m['target'], m['mode'], most=most)[
            n : 2 * n
        ]  # mastered three times in a row, so the limiter does not know where the seam is
    x = K.tame_lows(K.hp(x, 28), m['lows'])
    if c['trim']:
        x = K.head(x)
        al = m.get('align')
        if al == 'peak':
            k = int(K.env(x, 12).argmax()) - int(m['peak_ms'] / 1000 * K.SR)
            if k > 0:
                x = K.fade(x[k:], m['peak_ms'] / 2000)
        if al == 'hit':
            e = K.env(x, 3)
            k = int(np.flatnonzero(e > e.max() * 0.45)[0]) - int(0.005 * K.SR)
            if k > 0:
                x = K.fade(x[k:], 0.003)
        x = K.tailtrim(x, m['tail'])
    return K.fade(K.level(x, m['target'], m['mode'], most=most), 0.0004, 0.006)


def one(job):
    id, i = job
    c = C.CUES[id]
    f = names(c)[i]
    try:
        K.USED.clear()
        x = master(c['fn'](i), c)
        m = c['meta']
        K.write(K.FINAL / f, x, 16 if m['group'] in ('music', 'ambience') else 24)
        b = [round(v) for v in K.bands(x)]
        return f, dict(
            cue=id,
            sec=round(len(x) / K.SR, 4),
            channels=x.shape[1],
            lufs=round(K.lufs_m(x) if m['mode'] == 'm' else K.lufs_i(x), 1),
            true_peak=round(K.tpeak(x), 1),
            loudest_ms=round(K.loudest_at(x) * 1000),
            bands=b,
            used=sorted(K.USED),
        )
    except Exception:
        return f, dict(cue=id, error=traceback.format_exc(limit=-3))


def table(built):
    """cues.json: what the engine side needs to know. Limits, cooldowns and random ranges are suggestions; whoever mixes the game decides."""
    out = []
    for id, c in C.CUES.items():
        fs = [f for f in names(c) if f in built]
        m = c['meta']
        e = dict(
            id=id,
            files=fs,
            kind=c['kind'],
            group=m['group'],
            positional=m['positional'],
            loop=bool(m.get('loop')),
            length_s=max([built[f]['sec'] for f in fs] or [0]),
            target_lufs=m['target'],
        )
        e['peak_ms'] = (
            m['peak_ms'] if m.get('align') == 'peak' else round(np.median([built[f]['loudest_ms'] for f in fs])) if fs else None
        )  # time from the start of the file to the loudest moment
        out.append(
            e
            | {k: m[k] for k in ('radius_m', 'at_once', 'cooldown_ms', 'pitch_random', 'volume_random_db')}
            | {k: v for k, v in m.items() if k in ('notes', 'intro', 'bpm', 'entry_points_s', 'goes_with')}
        )
    for id, of in C.ALIAS.items():
        out.append(dict(next(e for e in out if e['id'] == of), id=id, alias_of=of))
    (K.ROOT / 'cues.json').write_text(
        json.dumps(
            dict(
                format='48 kHz WAV; mono = has a place in the world. The files are balanced against each other: play them at 0 dB.',
                cues=out,
            ),
            indent=1,
            ensure_ascii=False,
        ),
        'utf8',
    )
    return len(out)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('only', nargs='*')
    p.add_argument('--jobs', type=int, default=K.JOBS)
    a = p.parse_args()
    load()
    K.FINAL.mkdir(exist_ok=True)
    K.WORK.mkdir(exist_ok=True)
    B = K.WORK / 'built.json'
    built = json.loads(B.read_text('utf8')) if B.exists() else {}
    ids = [k for k in C.CUES if not a.only or any(k.startswith(o) for o in a.only)]
    jobs = [(k, i) for k in ids for i in range(C.CUES[k]['n'])]
    built = {f: q for f, q in built.items() if q['cue'] in C.CUES and q['cue'] not in ids}
    bad = 0
    if not jobs:
        sys.exit(f'no cue begins with {a.only}')
    with ProcessPoolExecutor(min(a.jobs, len(jobs)), initializer=load) as ex:
        for f, q in ex.map(one, jobs):
            if 'error' in q:
                bad += 1
                print('ERROR', f, '\n', q['error'])
            else:
                built[f] = q
    B.write_text(json.dumps(built, indent=0), 'utf8')
    want = {f for c in C.CUES.values() for f in names(c)}
    for w in K.FINAL.glob('SFX_*.wav'):
        if w.name not in want:
            w.unlink()
            print('removed, no recipe makes it any more:', w.name)
    off = [
        f"{f} {q['lufs']} instead of {C.CUES[q['cue']]['meta']['target']}"
        for f, q in built.items()
        if q['cue'] in ids and abs(q['lufs'] - C.CUES[q['cue']]['meta']['target']) > 1
    ]
    print(f'{len(jobs) - bad} rendered, {bad} errors, {len(off)} more than 1 dB off target', *off, sep='\n  ')
    print(f'cues.json: {table(built)} cues')
    lost = sources.credits()
    sys.exit(bool(bad or lost))


if __name__ == '__main__':
    main()
