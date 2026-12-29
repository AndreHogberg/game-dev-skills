"""The paper trail: who recorded what, under which licence, and what the game has to say about it.

  sources.py add raw/door.wav --title "Door slam" --author "Jane Doe" --url https://... --licence "CC BY 4.0" [--licence-url URL] [--note "..."]
  sources.py check                 every file in raw/ has a complete entry, and no licence forbids a game that is sold (exit code 1 otherwise)
  sources.py credits               CREDITS_AUDIO.md, made from what build.py really used (build.py calls this itself)

Project folder: SOUND_PROJECT or the current folder. The register is sources.json: {"stem of the file": {title, author, url, licence, ...}}.
This sorts licences by their name. It is a net for mistakes, not legal advice: read the text of every licence once yourself.
Needs only Python.
"""

import argparse, collections, datetime, json, os, pathlib, re, sys

ROOT = pathlib.Path(os.environ.get('SOUND_PROJECT', '.')).resolve()
REG = ROOT / 'sources.json'
ENDINGS = ('.wav', '.flac', '.aif', '.aiff', '.ogg', '.mp3')
MUST = ('title', 'author', 'url', 'licence')


def load():
    return json.loads(REG.read_text('utf8')) if REG.exists() else {}


def save(d):
    t = REG.with_suffix('.tmp')
    t.write_text(json.dumps(d, indent=1, ensure_ascii=False), 'utf8')
    t.replace(REG)


def add(stem, title, author, url, licence, licence_url='', note=''):
    d = load()
    d[stem] = dict(
        title=title, author=author, url=url, licence=licence, licence_url=licence_url, note=note, got=datetime.date.today().isoformat()
    )
    save(d)
    return verdict(licence)


def verdict(licence):
    """-> ('free' | 'credit' | 'read' | 'no', reason). Whole words only: a search for "nc" also finds "licence"."""
    t = re.sub(r'[\s_\-]+', ' ', licence.lower())
    w = set(re.findall(r'[a-z0-9+]+', t))
    if w & {'nc', 'noncommercial'} or 'non commercial' in t:
        return 'no', 'not for commercial use'
    if w & {'nd', 'noderivs', 'noderivatives'} or 'no deriv' in t:
        return 'no', 'may not be edited, and a game sound is an edit'
    if w & {'editorial', 'personal', 'educational', 'research'}:
        return 'no', 'limited to private, teaching or research use'
    if 'sa' in w or 'share alike' in t or 'sharealike' in w or 'gpl' in w:
        return 'read', 'share-alike: your edit may have to go under the same licence; ask the owner or take another recording'
    if 'sampling' in w or 'sampling+' in w:
        return 'no', 'retired licence; Freesound reads it as non-commercial'
    if 'cc0' in w or 'public domain' in t:
        return 'free', 'nothing asked'
    if re.search(r'\bcc by\b|creative commons attribution|^by \d', t):
        return 'credit', 'credit in the game'
    if 'royalty' in w or w & {'purchased', 'commissioned', 'own'} or 'self recorded' in t:
        return 'free', 'as long as you keep the licence text or the receipt'
    return 'read', 'unknown licence: read it, then write "royalty-free, ..." or "own recording" into the entry'


def check():
    d = load()
    bad = 0
    count = collections.Counter()
    files = {p.stem: p for p in sorted((ROOT / 'raw').rglob('*')) if p.suffix.lower() in ENDINGS}
    for s, p in files.items():
        if s not in d:
            print(f'NO ENTRY   {p.relative_to(ROOT)}')
            bad += 1
            continue
        gone = [k for k in MUST if not str(d[s].get(k) or '').strip()]
        if gone:
            print(f'INCOMPLETE {s}: {", ".join(gone)}')
            bad += 1
            continue
        v, why = verdict(d[s]['licence'])
        count[v] += 1
        if v in ('no', 'read'):
            print(f'{"FORBIDDEN " if v == "no" else "READ FIRST"} {s}: {d[s]["licence"]} ({why})')
            bad += 1
    for s in d:
        if s not in files:
            print(f'(entry without a file: {s})')
    print(f'{len(files)} recordings: {count["free"]} free, {count["credit"]} with credit, {bad} to look at')
    return bad


def _runs(files):
    """SFX_Hit_01, _02, _04 -> SFX_Hit_01-02, 04"""
    g = collections.OrderedDict()
    r = []
    for f in sorted(files):
        m = re.match(r'(.+)_(\d+)\.wav$', f)
        g.setdefault(m.group(1), []).append(int(m.group(2)))
    for n, v in g.items():
        p, a = [], v[0]
        for x, y in zip(v, v[1:] + [None]):
            if y != x + 1:
                p.append(f'{a:02d}' if a == x else f'{a:02d}-{x:02d}')
                a = y
        r.append(f'{n}_{", ".join(p)}')
    return '; '.join(r)


def credits():
    built = json.loads((ROOT / 'work' / 'built.json').read_text('utf8'))
    d = load()
    use = collections.defaultdict(list)
    esc = lambda t: re.sub(r'\s+', ' ', str(t or '').replace('|', '/')).strip()
    for f, q in built.items():
        for s in q['used']:
            use[s].append(f)
    lost = sorted(s for s in use if s not in d)
    V = {s: verdict(d[s]['licence'])[0] for s in use if s in d}
    o = [
        '# Sound credits and licences',
        '',
        'Written by sources.py from the render log: exactly the recordings that are inside the finished files. Do not edit by hand.',
        '',
    ]
    if lost:
        o += ['**WITHOUT PAPERS (must not ship):** ' + ', '.join(lost), '']
    by = collections.OrderedDict()
    for s in sorted((s for s in V if V[s] == 'credit'), key=lambda s: esc(d[s]['author']).lower()):
        by.setdefault(esc(d[s]['author']), []).append(f'"{esc(d[s]["title"])}", {d[s]["url"]} ({esc(d[s]["licence"])})')
    if by:
        text = [
            'Contains edited recordings by the following people, used under Creative Commons Attribution licences. Changes were made.',
            '',
        ]
        text += [f'{a}: ' + '; '.join(t) for a, t in by.items()]
    else:
        text = ['Made from recordings. None of them asks for a credit.']
    o += ['## Text for the credits screen', '', '```text', 'SOUND', *text] + [
        '```',
        '',
        '## All recordings',
        '',
        '| Id | Title | Author | Licence | Used in |',
        '|---|---|---|---|---|',
    ]
    for s in sorted(V, key=lambda s: (V[s], s)):
        o.append(f'| {s} | [{esc(d[s]["title"])}]({d[s]["url"]}) | {esc(d[s]["author"])} | {esc(d[s]["licence"])} | {_runs(use[s])} |')
    (ROOT / 'CREDITS_AUDIO.md').write_text('\n'.join(o) + '\n', 'utf8')
    print(f'CREDITS_AUDIO.md: {len(V)} recordings, people to credit: {len(by)}' + (f'; WITHOUT PAPERS: {lost}' if lost else ''))
    return len(lost)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q = p.add_subparsers(dest='cmd', required=True)
    a = q.add_parser('add')
    a.add_argument('file', type=pathlib.Path)
    for k in MUST:
        a.add_argument('--' + k, required=True)
    a.add_argument('--licence-url', default='')
    a.add_argument('--note', default='')
    q.add_parser('check')
    q.add_parser('credits')
    z = p.parse_args()
    if z.cmd == 'check':
        sys.exit(bool(check()))
    if z.cmd == 'credits':
        sys.exit(bool(credits()))
    if not z.file.exists() and not (ROOT / z.file).exists():
        sys.exit(f'{z.file} does not exist, neither here nor in {ROOT}')
    print(z.file.stem, '->', *add(z.file.stem, z.title, z.author, z.url, z.licence, z.licence_url, z.note))
