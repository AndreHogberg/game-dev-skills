"""Put finished sounds one after another into one file for the person who decides, with a list of times beside it.

  reel.py review/hits.wav weapon.hit ui           every variation of the cues that begin with these words, in the order of the recipes
  reel.py review/loop.wav engine.idle --loop 12   loops play 12 s (default 6), long enough to pass the seam if the loop is shorter
  reel.py review/moment.wav --script moment.txt   a scene in your own order, see example_moment.txt; one line per sound:

    seconds  file or cue[:variation]  [gain dB]  [pan -1..1]  [length s]  [st=semitones]  [in=fade s]  [out=fade s]
    = Words                 a heading: the list for the owner then has only the headings, the full list goes into <name>_all.txt

  gain, pan and st may move while the sound plays, times count from its own start:   -12>0  from start to end      0:-12,2.5:0,4:-6  points
  So a car can come nearer and its engine rev up. What follows rules (eight racers, coins that climb) wants a small program of its own: write the pieces
  with soundkit (bend, place, write) and set them into the script.

Levels are those of the game: a mono file is shared out between both speakers, as an engine does it, and not simply copied to both, which would be 3 dB too loud.
Quiet things may be raised in a script; the list then says so. A reel of 1 to 2 minutes gets listened to, one of 10 does not.
If ffmpeg (or the package imageio_ffmpeg) is there, an mp3 is written as well.
Needs: numpy scipy soundfile soxr.
"""

import argparse, json, pathlib, shutil, subprocess, sys

sys.dont_write_bytecode = True  # no __pycache__ in the folder of the skill
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, soundkit as K


def ffmpeg():
    if shutil.which('ffmpeg'):
        return shutil.which('ffmpeg')
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        return None


def table():
    p = K.ROOT / 'cues.json'
    return {c['id']: c for c in json.loads(p.read_text('utf8'))['cues']} if p.exists() else {}


def get(name, C):
    """-> (samples as in the file, label, is it a loop)"""
    if pathlib.Path(name).suffix.lower() in K.KINDS_OF_FILE:
        return K.read(name), pathlib.Path(name).stem, False
    id, _, v = name.partition(':')
    if id not in C:
        sys.exit(f'no cue "{id}" in cues.json')
    if int(v or 1) > len(C[id]['files']):
        sys.exit(f'{id} has only {len(C[id]["files"])} variations')
    return K.read(K.FINAL / C[id]['files'][int(v or 1) - 1]), f'{id} {v or 1}', C[id]['loop']


def points(w, sec):
    """'3' | '-12>0' | '0:-12,2.5:0'  -> what soundkit.curve() understands"""
    if '>' in w:
        a, b = w.split('>')
        return [(0, float(a)), (sec, float(b))]
    if ':' in w:
        return [tuple(float(v) for v in p.split(':')) for p in w.split(',')]
    return float(w)


def script(path, C, loop=6.0):
    """-> [(start, stereo samples, label, raised by dB, plays round and round)], [(start, heading)]"""
    J, H, wait = [], [], []
    for n, l in enumerate(K.where(path).read_text('utf8').splitlines(), 1):
        l = l.split('#')[0].strip()
        if l.startswith('='):
            wait.append(l.strip('= '))
        if not l or l.startswith('='):
            continue
        w = l.split()
        try:
            t = float(w[0])
            more = dict(p.split('=') for p in w[2:] if '=' in p)
            g, pan, sec = ([p for p in w[2:] if '=' not in p] + ['0', '0', '0'])[:3]
            sec = float(sec)
            if set(more) - {'st', 'in', 'out'}:
                raise ValueError
            x, lab, lp = get(w[1], C)
            lp = lp or sec > len(x) / K.SR
            sec = sec or (loop if lp else len(x) / K.SR)
            st = points(more.get('st', '0'), sec)
            if lp or st != 0:
                x = K.bend(x, st, sec if lp else None)
            x = x[: int(sec * K.SR)]
            x = K.fade(x, float(more.get('in', 0.15 if lp else 0)), float(more.get('out', 0.4 if lp else 0)))
            s = np.arange(len(x)) / K.SR
            g = K.curve(points(g, sec), s)
            x = K.place(x, K.curve(points(pan, sec), s)) * K.db(g)[:, None].astype(np.float32)
        except (ValueError, TypeError, IndexError):
            sys.exit(f'{path}, line {n}: "{l}" is not: seconds name [gain] [pan] [length] [st=..] [in=..] [out=..]')
        up = float(g[0]) if len(g) and np.ptp(g) == 0 else 0.0  # a level that moves belongs to the scene, only a steady one is a correction
        J.append((t, x, lab + (f' ({up:+g} dB)' if up else ''), up, lp))
        H += [(t, h) for h in wait]
        wait = []
    return J, H


def mixdown(J):
    y = np.zeros((max(int(j[0] * K.SR) + len(j[1]) for j in J), 2), np.float32)
    for j in J:
        i = int(j[0] * K.SR)
        y[i : i + len(j[1])] += j[1]
    return y


clock = lambda t: f'{int(t // 60)}:{t % 60:04.1f}'


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('out', type=pathlib.Path)
    p.add_argument('cues', nargs='*')
    p.add_argument('--script', type=pathlib.Path)
    p.add_argument('--loop', type=float, default=6)
    p.add_argument('--gap', type=float, default=0.45)
    a = p.parse_args()
    C = table()
    w = K.where(a.out).with_suffix('.wav')
    w.parent.mkdir(parents=True, exist_ok=True)
    full = w.with_name(w.stem + '_all.txt')
    if a.script:
        J, H = script(a.script, C, a.loop)
        if not J:
            sys.exit(f'{a.script} has no sounds in it')
        rows = [f'{clock(t)}  {n}' for t, _, n, *_ in sorted(J, key=lambda j: j[0])]
        if H:
            full.write_text('\n'.join(rows) + '\n', 'utf8')
            rows = [f'{clock(t)}  {h}' for t, h in H]
        up = sorted({f'{n.split(" (")[0]} {g:+g} dB' for _, _, n, g, _ in J if g > 0})
        rows += ['', 'Louder than in the game, so that it can be judged: ' + ', '.join(up)] if up else []
    else:
        J, rows, t = [], [], 0.0
        ids = [i for i in C if 'alias_of' not in C[i] and any(i.startswith(w) for w in a.cues)]
        if not ids:
            sys.exit('no cue begins with ' + ' or '.join(a.cues or ['(nothing given)']))
        for id in ids:
            at = []
            for v in range(len(C[id]['files'])):
                x, lab, lp = get(f'{id}:{v + 1}', C)
                x = K.place(K.fade(K.bend(x, 0, a.loop), 0.15, 0.4) if lp else x)
                J.append((t, x, lab, 0, lp))
                at.append(t)
                t += len(x) / K.SR + a.gap
            t += a.gap
            rows.append(f'{clock(at[0])}  {id}' + (f'   {len(at)} versions: ' + '  '.join(clock(s) for s in at) if len(at) > 1 else ''))
    y = mixdown(J)
    y = K.limit(y, -1)
    K.write(w, y)
    w.with_suffix('.txt').write_text('\n'.join(rows) + '\n', 'utf8')
    f = ffmpeg()
    if f:
        subprocess.run([f, '-y', '-loglevel', 'error', '-i', str(w), '-b:a', '256k', str(w.with_suffix('.mp3'))], check=True)
    print(
        f'{w}: {len(y) / K.SR:.1f} s, {len(J)} sounds, {w.with_suffix(".txt").name} has the times'
        + ('' if f else '; no ffmpeg found, so no mp3')
    )
    if a.script and not H and len(J) > 25:
        print(f'{len(J)} lines are too many for an owner: put headings ("= The first jump") into the script, then the list has only those')
