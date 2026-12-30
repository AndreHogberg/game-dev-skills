"""From the script file to finished voice files: record, compare with the text, repair, record again, choose, treat, name.

  python make_lines.py lines.json --out voice --tts tts.json --ear-python EAR/python --speaker announcer --takes 3 --dry-run
  python make_lines.py lines.json --out voice                       no --tts: only uses the takes that are there
  python make_lines.py lines.json --out voice --remix               new effect chains on the takes already chosen; costs nothing
  python make_lines.py lines.json --out voice --dry voice/dry       the same takes once more without effects, for over_the_noise.py --against
  python make_lines.py lines.json --out voice --tts tts.json --no-ear    no recogniser on this machine: finished files, but NOT CHECKED

  voice/takes/<speaker>/<cue>_<nn>_t<k>.*    every take, never deleted. Put recordings of a human actor here under such names.
  voice/cuts/                                takes with one phrase cut out
  voice/final/VO_<Speaker>_<Cue>_<nn>.wav    48 kHz, 16 bit; and voice/final/manifest.json: text, length, take, what was heard

One take per line at first. A line that came out wrong (services like to say very short lines twice) is repaired by cutting
out one phrase between two pauses; only if no cut gives the written text is it recorded again, up to --takes times.
--no-ear takes the first take of each line and sees only by its length whether it was said several times; the manifest says "checked": false.
A later run without --no-ear listens to everything that is there, and buys only what turns out wrong.
Needs numpy, scipy, soundfile, pedalboard (if there are chains), and torch + transformers here or in --ear-python."""
import argparse, json, re, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, soundfile as sf
from speak import LimitReached, Service
from voicelib import SR, agree, csv, ear, ear_options, file_name, get_lines, hear, line_id, load, match, phrases, plain, prompt, read_script, repeated, treat


class Work:
    def __init__(self, a):
        self.a, self.doc, self.out = a, read_script(a.script), Path(a.out)
        self.lines = get_lines(self.doc, csv(a.speaker), csv(a.cue)); self.heard = {}; self.twice = {}; self.stop = False
        if not self.lines: sys.exit("no lines for this choice")
        self.index_file = self.out / "takes.json"
        self.index = json.loads(self.index_file.read_text(encoding="utf8")) if self.index_file.exists() else {}

    # ---------------------------------------------------------------- takes
    def ask(self, l):
        """What a take depends on. A take made for an older wording, voice or direction does not count any more."""
        s = self.doc["speakers"][l.speaker]
        return [s.get("voice", ""), prompt(self.doc, l), s.get("settings") or {}]

    def takes(self, l):
        found = [p for p in sorted((self.out / "takes" / l.speaker).glob(f"{l.cue}_{l.index:02d}_t*.*")) if p.suffix.lower() in (".mp3", ".wav", ".flac", ".ogg")]
        return [p for p in found if self.index.get(f"{l.speaker}/{p.name}", self.ask(l)) == self.ask(l)]

    def next_take(self, l, ending):
        folder = self.out / "takes" / l.speaker; k = 1
        while list(folder.glob(f"{l.cue}_{l.index:02d}_t{k}.*")): k += 1
        return folder / f"{l.cue}_{l.index:02d}_t{k}.{ending}", k

    def record(self, tts, lines):
        def one(l):
            p, k = self.next_take(l, tts.format); voice, text, settings = self.ask(l)
            if not voice: return f"{line_id(l)}: speaker has no voice"
            try: tts.speak(text, voice, p, seed=1000 * k + l.index, settings=settings)
            except LimitReached as e: self.stop = True; return f"{line_id(l)}: {e}"
            except RuntimeError as e: return f"{line_id(l)}: {e}"
            self.index[f"{l.speaker}/{p.name}"] = self.ask(l)
        with ThreadPoolExecutor(tts.at_once) as pool: errors = [e for e in pool.map(one, lines) if e]
        self.out.mkdir(parents=True, exist_ok=True)
        self.index_file.write_text(json.dumps(self.index, ensure_ascii=False, indent=0), encoding="utf8")
        for e in errors[:5]: print("  FAILED", e)
        if len(errors) > 5: print(f"  ... and {len(errors) - 5} more")
        return len(lines) - len(errors)

    # ---------------------------------------------------------------- listening, cutting
    def listen(self, files):
        if self.a.no_ear: self.heard.update({str(p): dict(text=None, seconds=round(sf.info(str(p)).duration, 2)) for p in files})
        else: self.heard.update(hear(files, self.out / "heard.json", **ear(self.a)))

    def score(self, l, p):
        """1 = the right words. Without a recogniser only what the length betrays."""
        text = self.heard[str(p)]["text"]; r = 1. if text is None else agree(self.doc, l.text, text)
        if r > .5 and p not in self.twice: self.twice[p] = repeated(l.text, load(p))
        return .5 if r > .5 and self.twice[p] else r

    def cuts(self, l, p):
        """The take with one phrase left out, once for each phrase, and every run of neighbours about as long as the text (for "Go! Go! Go! Go! Go!")."""
        x = load(p); s = phrases(x); made = []
        if self.a.no_ear or not 2 <= len(s) <= 7: return made                        # nobody there to say which piece is the right one
        (self.out / "cuts").mkdir(parents=True, exist_ok=True)
        for i in range(len(s)):
            y = []
            for j, (a, b) in enumerate(s):
                if j == i: continue
                q = x[a:b].copy(); f = min(480, len(q) // 2); q[:f] *= np.linspace(0, 1, f); q[-f:] *= np.linspace(1, 0, f)
                y += [q, np.zeros(int(.22 * SR), np.float32)]
            o = self.out / "cuts" / f"{l.speaker}__{p.stem}__{i}.wav"
            if not o.exists() or o.stat().st_mtime < p.stat().st_mtime: sf.write(o, np.concatenate(y[:-1]), SR)
            made.append(o)
        many = len([t for t in re.split(r"[.!?;:…]+", plain(l.text)) if t.strip()])
        for i in range(len(s)):
            for j in range(max(i, i + many - 2), min(len(s), i + many + 1)):
                if j - i + 2 >= len(s): continue                                     # the whole take, or there already
                q = x[s[i][0]:s[j][1]].copy(); f = min(480, len(q) // 2); q[:f] *= np.linspace(0, 1, f); q[-f:] *= np.linspace(1, 0, f)
                o = self.out / "cuts" / f"{l.speaker}__{p.stem}__{i}to{j}.wav"; sf.write(o, q, SR); made.append(o)
        return made

    # ---------------------------------------------------------------- choosing and finishing
    def choose(self, l, pool):
        wish = self.doc.get("choose", {}).get(line_id(l))
        if wish:
            w = [p for p in list((self.out / "takes" / l.speaker).glob("*")) + list((self.out / "cuts").glob("*")) if p.stem == wish]
            if w: self.listen(w); return w[0]
            print(f"  {line_id(l)}: the wished take {wish} is not there")
        grade = lambda p: (round(self.score(l, p) * 20), p.parent.name != "cuts")       # right words first, then untouched ones
        top = max(map(grade, pool)); best = [p for p in pool if grade(p) == top]
        mid = float(np.median([self.heard[str(p)]["seconds"] for p in best]))           # then the ordinary pace
        return min(best, key=lambda p: abs(self.heard[str(p)]["seconds"] - mid))

    def finish(self, l, p, manifest):
        s = self.doc["speakers"][l.speaker]
        try: y, sec = treat(load(p), s.get("chain", ()), self.doc.get("level_db", -19), bool(s.get("stereo")))
        except ValueError as e: print(f"  {line_id(l)}: {p.name} is {e}"); return
        final = self.out / "final"; final.mkdir(parents=True, exist_ok=True); sf.write(final / f"{file_name(l)}.wav", y, SR, subtype="PCM_16")
        old = manifest.get(file_name(l), {}); known = str(p) in self.heard
        manifest[file_name(l)] = dict(speaker=l.speaker, cue=l.cue, index=l.index, text=plain(l.text), speech_seconds=round(sec, 2),
                                      take=p.relative_to(self.out).as_posix(), checked=self.heard[str(p)]["text"] is not None if known else old.get("checked", True),
                                      match=round(self.score(l, p), 2) if known and self.heard[str(p)]["text"] is not None else old.get("match"),
                                      heard=self.heard[str(p)]["text"] if known else old.get("heard"))

    def read_manifest(self):
        f = self.out / "final" / "manifest.json"
        return json.loads(f.read_text(encoding="utf8")) if f.exists() else {}

    def write_manifest(self, m):
        (self.out / "final" / "manifest.json").write_text(json.dumps(dict(sorted(m.items())), ensure_ascii=False, indent=1), encoding="utf8")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("script"); p.add_argument("--out", required=True); p.add_argument("--tts", help="service description, see speak.py")
    p.add_argument("--speaker", help="a,b"); p.add_argument("--cue", help="a,b"); p.add_argument("--takes", type=int, default=3)
    p.add_argument("--good", type=float, default=.93, help="match with the text from which a take counts as right")
    p.add_argument("--dry-run", action="store_true"); p.add_argument("--remix", action="store_true")
    p.add_argument("--dry", metavar="FOLDER", help="writes the chosen takes without effects into this folder"); p.add_argument("--no-ear", action="store_true", help="without a recogniser; nothing is checked"); ear_options(p); a = p.parse_args(); w = Work(a)
    if a.dry:
        m = w.read_manifest(); n = 0; folder = Path(a.dry); folder.mkdir(parents=True, exist_ok=True)
        for l in w.lines:
            v = m.get(file_name(l))
            if v and (w.out / v["take"]).exists(): sf.write(folder / f"{file_name(l)}.wav", treat(load(w.out / v["take"]), (), w.doc.get("level_db", -19))[0], SR, subtype="PCM_16"); n += 1
        print(f"{n} lines without effects in {folder}"); return
    if a.remix:
        m = w.read_manifest(); n = 0
        for l in w.lines:
            v = m.get(file_name(l))
            if not v or not (w.out / v["take"]).exists(): continue
            if v["text"] != plain(l.text): print(f"  {line_id(l)} still says \"{v['text']}\"; record the new wording first"); l = l._replace(text=v["text"])
            w.finish(l, w.out / v["take"], m); n += 1
        if n: w.write_manifest(m)
        print(f"{n} lines treated again"); return
    tts = Service(a.tts) if a.tts else None; new = [l for l in w.lines if not w.takes(l)]
    if a.dry_run:
        if not tts: p.error("--dry-run needs --tts")
        usd = sum(tts.price(prompt(w.doc, l)) for l in new)
        print(f"{len(w.lines)} lines, {len(new)} without a take: ${usd:.2f} for one take each; ${tts.spent():.2f} of ${tts.cap} spent")
        for l in new[:8]: print("  ", line_id(l), prompt(w.doc, l))
        return

    pool, todo = {l: [] for l in w.lines}, list(w.lines)
    for turn in range(a.takes):
        ask = [l for l in todo if len(w.takes(l)) <= turn]
        made = w.record(tts, ask) if tts and ask else 0
        got = [(l, q) for l in todo for q in w.takes(l) if q not in pool[l]]; w.listen([q for _, q in got])
        for l, q in got: pool[l].append(q)
        wrong = [(l, q) for l, q in got if max(w.score(l, r) for r in pool[l]) < a.good]
        cut = [(l, c) for l, q in wrong for c in w.cuts(l, q)]; w.listen([c for _, c in cut])
        for l, c in cut: pool[l].append(c)
        todo = [l for l in todo if not pool[l] or max(w.score(l, q) for q in pool[l]) < a.good]
        print(f"round {turn + 1}: {made} recorded, {len({l for l, _ in wrong})} wrong, {len(todo)} still wrong after cutting", flush=True)
        if not todo or not tts or w.stop: break

    m = w.read_manifest(); done = 0
    for l in w.lines:
        if not pool[l]: print("  MISSING", line_id(l), plain(l.text), "(the file with the old wording is still there)" if file_name(l) in m else ""); continue
        best = w.choose(l, pool[l]); w.finish(l, best, m); done += 1; r = w.score(l, best)
        if r < a.good: print(f"  LISTEN {file_name(l)} {r:.2f} | {plain(l.text)} | heard: {w.heard[str(best)]['text'] or 'nobody has listened; far too long for its words'}")
    if done: w.write_manifest(m)
    if a.no_ear and done: print(f"NOT CHECKED: no recogniser has heard these {done} lines. Wrong, missing and doubled words are still in them. Say so to whoever gets them, and listen to every one.")
    print(f"{done} of {len(w.lines)} lines finished" + (f", ${tts.spent():.2f} of ${tts.cap} spent" if tts else "")); sys.exit(done < len(w.lines))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8", errors="replace"); main()
