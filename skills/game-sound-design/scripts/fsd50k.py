"""Search and fetch free recordings without an account: FSD50K, 51,197 clips from Freesound with descriptions, tags and a licence for each single clip.

  fsd50k.py index                              once: fetch the list (7 MB from Zenodo) into work/fsd50k/
  fsd50k.py find "cork pop" "tin rattl"        every word must occur in title, tags, labels or description (the beginning of a word is enough)
  fsd50k.py find "sewing machine" --max 30 --by      also clips that ask for a credit (CC BY); without --by only CC0
  fsd50k.py get 72674 410616                   fetch these clips into raw/f<number>.wav and write their papers into sources.json at once

The clips come one by one from a public copy at huggingface.co (the original is 25 GB in parts of 3 GB). What they are: at most 30 s, 44.1 kHz, mono, quality from excellent to poor.
Licences are those of the day the collection was made (2020), as its makers list them; non-commercial ones (7,818 clips) are never shown.
In December 2026 the rules of both sites allowed this. It fetches one file at a time with a pause; keep it that way, and look at robots.txt again if it is refused.
Project folder: SOUND_PROJECT or the current folder. Needs only Python and a connection.
"""

import argparse, io, json, re, sys, time, urllib.request, zipfile

sys.dont_write_bytecode = True  # no __pycache__ in the folder of the skill
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import sources

LIST = 'https://zenodo.org/records/4060432/files/FSD50K.{}.zip?download=1'
CLIP = 'https://huggingface.co/datasets/Fhrozen/FSD50k/resolve/main/clips/{}/{}.wav'
INDEX = sources.ROOT / 'work' / 'fsd50k' / 'index.json'
LICENCE = {'publicdomain/zero': 'CC0 1.0', 'licenses/by/3.0': 'CC BY 3.0'}


def fetch(url, most):
    q = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (compatible; sound-fetch)'})
    with urllib.request.urlopen(q, timeout=90) as r:
        b = r.read(most + 1)
    if len(b) > most:
        raise ValueError(f'more than {most / 1e6:.0f} MB')
    return b


def index():
    info = zipfile.ZipFile(io.BytesIO(fetch(LIST.format('metadata'), 30_000_000)))
    time.sleep(10)  # the pause Zenodo asks for
    truth = zipfile.ZipFile(io.BytesIO(fetch(LIST.format('ground_truth'), 30_000_000)))
    read = lambda z, end: z.read(next(n for n in z.namelist() if n.endswith(end) and '__MACOSX' not in n)).decode('utf8')
    d = {}
    for s in ('dev', 'eval'):
        labels = {
            l.split(',')[0]: re.findall(r'[\w ]+', l.split(',', 1)[1].replace('_', ' ')) for l in read(truth, f'/{s}.csv').splitlines()[1:]
        }
        for k, v in json.loads(read(info, f'{s}_clips_info_FSD50K.json')).items():
            lic = next((n for w, n in LICENCE.items() if w in v['license']), None)
            if lic:
                text = re.sub(r'\s+', ' ', re.sub(r'<[^>]*>', '', v['description']))
                d[k] = dict(
                    set=s,
                    title=v['title'],
                    by=v['uploader'],
                    licence=lic,
                    url=v['license'],
                    text=text[:600],
                    tags=v['tags'] + labels.get(k, []),
                )
    INDEX.parent.mkdir(parents=True, exist_ok=True)
    INDEX.write_text(json.dumps(d, ensure_ascii=False), 'utf8')
    n = sum(v['licence'].startswith('CC0') for v in d.values())
    print(f'{INDEX}: {n} clips under CC0, {len(d) - n} with credit')


def find(d, a):
    for q in a.what:
        W = [re.compile(r'\b' + re.escape(w), re.I) for w in q.split()]
        F = []
        for k, v in d.items():
            head, full = ' '.join([v['title'].replace('_', ' '), *v['tags']]), v['text']
            if (a.by or v['licence'].startswith('CC0')) and all(w.search(head) or w.search(full) for w in W):
                F.append((-sum(bool(w.search(v['title'].replace('_', ' '))) * 2 + bool(w.search(head)) for w in W), k))
        print(f'== {q}: {len(F)} clips')
        for _, k in sorted(F)[: a.max]:
            v = d[k]
            print(f"{k:>7s} | {v['title'][:48]} | {v['by'][:20]} | {v['licence']} | {v['text'][:110]}")


def get(d, a):
    raw = sources.ROOT / 'raw'
    raw.mkdir(parents=True, exist_ok=True)
    bad = 0
    for k in dict.fromkeys(a.id):
        f = raw / f'f{k}.wav'
        if k not in d:
            print(f'{k}: not in the list, or its licence forbids a game that is sold')
            bad += 1
            continue
        v = d[k]
        if not f.exists():
            try:
                b = fetch(CLIP.format(v['set'], k), 8_000_000)
                if b[:4] != b'RIFF' or b[8:12] != b'WAVE':
                    raise ValueError('no WAV file came back')
            except (OSError, ValueError) as e:
                print(f'{k}: {e}')
                bad += 1
                continue
            f.write_bytes(b)
            time.sleep(1)
        note = 'clip of the FSD50K collection, https://zenodo.org/records/4060432; licence as listed there for this clip'
        print(
            f'raw/{f.name}  {v["title"][:60]}  ->',
            *sources.add(f.stem, v['title'], v['by'], f'https://freesound.org/s/{k}/', v['licence'], v['url'], note),
        )
    return bad


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(errors='replace')
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q = p.add_subparsers(dest='cmd', required=True)
    q.add_parser('index')
    s = q.add_parser('find')
    s.add_argument('what', nargs='+')
    s.add_argument('--max', type=int, default=12)
    s.add_argument('--by', action='store_true')
    s = q.add_parser('get')
    s.add_argument('id', nargs='+')
    a = p.parse_args()
    if a.cmd == 'index':
        sys.exit(index())
    if not INDEX.exists():
        sys.exit('no list yet: run  fsd50k.py index  first')
    D = json.loads(INDEX.read_text('utf8'))
    sys.exit(bool(find(D, a) if a.cmd == 'find' else get(D, a)))
