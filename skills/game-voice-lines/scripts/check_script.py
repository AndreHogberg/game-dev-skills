"""Reads the script file before anything is bought: size, cost, lines that are too long, will tire, or hold a fact.

  python check_script.py lines.json --usd-per-1000 0.08 --max-words 12

The file format stands in the head of voicelib.py. Needs numpy (through voicelib). It judges form, not wit: read every
line aloud once yourself, one after another, per cue."""
import argparse, collections, fnmatch, re, sys
from voicelib import get_lines, line_id, plain, prompt, read_script, words

FACT = re.compile(r"\b(first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|twelfth|\w+teenth|\w+tieth|"                      # places
                  r"zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|\w+teen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|"
                  r"hundred|half|double|twice|both|all|every|each|none|everyone|everybody|nobody|no one|only|alone|single|"        # numbers, how many
                  r"last|final|finally|next|new|another|more|again|still|already|yet|never|always|ever|once|soon|almost|nearly|"      # time and before
                  r"lead|leads|leader|leading|ahead|behind|top|bottom|best|worst|fastest|slowest|most|least|record|streak|in a row|by a nose|by a hair|"       # order
                  r"win|wins|winner|won|champion|lose|loses|loser|lost|beat|beaten|left|dead|alive|gone|is out|are out|"                              # results
                  r"night|morning|evening|today|tonight|tomorrow)\b|\b(open|closed|ready|empty|full)(?=[.!])", re.I)                       # state of the world


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("script"); p.add_argument("--usd-per-1000", type=float, default=.08); p.add_argument("--max-words", type=int, default=12)
    p.add_argument("--chars-per-second", type=float, default=17, help="reading speed for subtitles")
    p.add_argument("--repeats", type=float, default=4, help="how often one take may be heard in an hour")
    a = p.parse_args(); doc = read_script(a.script); L = get_lines(doc); found = collections.OrderedDict()
    def note(kind, who, why): found.setdefault(kind, []).append(f"  {who:34s} {why}")

    asked = sum(len(prompt(doc, l)) for l in L); said = sum(len(plain(l.text)) for l in L)
    count = [len(plain(l.text).split()) for l in L]; sec = [1.2 + .29 * k for k in count]      # measured on 430 short lines
    cost = asked * a.usd_per_1000 / 1000
    print(f"{len(doc['speakers'])} speakers, {len(L)} lines, {said} characters said, {asked} with directions")
    print(f"words per line: median {sorted(count)[len(count) // 2]}, most {max(count)}; about {sum(sec) / 60:.1f} minutes of speech")
    print(f"one take of everything ${cost:.2f}; with auditions and retakes plan 1.5 times that, ${cost * 1.5:.2f}\n")
    for sp, s in doc["speakers"].items(): print(f"  {sp:18s} {len(s['lines']):3d} cues {sum(map(len, s['lines'].values())):4d} lines")

    seen = {}
    for l, k, t in zip(L, count, sec):
        who, text, w = line_id(l), plain(l.text), words(l.text)
        if w in seen: note("same words twice", who, f"= {seen[w]}: {text}")
        seen.setdefault(w, who)
        if k > a.max_words: note(f"more than {a.max_words} words", who, f"{k}: {text}")
        if len(text) / t > a.chars_per_second: note("too fast to read as a subtitle", who, text)
        if re.search(r"[\d&%$€£#@*_/\\<>~^=+|{}]|http", text): note("digits or signs that a voice reads in its own way; write them as words", who, text)
        if l.text.count("[") != l.text.count("]"): note("bracket not closed", who, l.text)
        f = list(dict.fromkeys(m[0].lower() for m in FACT.finditer(text)))
        if f: note("may state a fact; is it always true when this cue fires?", who, f"\"{', '.join(f)}\" in: {text}")
    for sp, s in doc["speakers"].items():
        for cue, texts in s["lines"].items():
            for start, k in collections.Counter(" ".join(words(t).split()[:2]) for t in texts).items():
                if k > 1: note("takes of one cue that begin alike", f"{sp}.{cue}", f"{k} times \"{start} ...\"")
            for pattern, per_hour in doc.get("plays_per_hour", {}).items():
                if not (fnmatch.fnmatch(cue, pattern) or fnmatch.fnmatch(f"{sp}.{cue}", pattern)): continue
                if per_hour / len(texts) > a.repeats:
                    more = int(-(-per_hour // a.repeats)) - len(texts)
                    note(f"each take heard more than {a.repeats:g} times an hour", f"{sp}.{cue}", f"{per_hour / len(texts):.0f} times; write {more} more or say it less often")
                break
    for kind, rows in found.items(): print(f"\n{kind} ({len(rows)})\n" + "\n".join(rows))
    if not found: print("\nnothing to remark")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8", errors="replace"); main()
