"""Makes what the owner listens to before anything is produced.

  python cast_reel.py voices audition.json --tts tts.json --out audition --dry-run
      one and the same text in many voices: one file per voice, all equally loud and dry, and reel.mp3 with a time list
      audition.json: {"text": "[amused] The gates are open. [calm] One lap left.", "settings": {}, "voices": {"VOICE_ID": "why it is on the list"}}
      The voice may be the name or the id that goes into {voice} of tts.json.

  python cast_reel.py cast lines.json voice/final --cues pick,overtake,crash --out casting
      the same few moments from every character, already treated as in the game: one file per character, and reel.mp3

Pitch is the median of the voice in Hz: two characters who meet should be some 30 percent apart or differ in pace.
Needs numpy, scipy, soundfile (with MP3, version 0.12 or newer)."""
import argparse, json, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, soundfile as sf
from speak import Service
from voicelib import SR, csv, file_name, get_lines, load, plain, read_script, treat


def pitch(x, sr=SR):
    n = 2048; found = []; loud = np.sqrt((x ** 2).mean())
    for i in range(0, len(x) - n, n):
        w = x[i:i + n] - x[i:i + n].mean()
        if np.sqrt((w ** 2).mean()) < loud * .7: continue
        c = np.correlate(w, w, "full")[n - 1:]; lo, hi = sr // 400, sr // 60; s = c[lo:hi]
        if s.max() < .45 * c[0]: continue
        top = np.flatnonzero((s[1:-1] >= s[:-2]) & (s[1:-1] >= s[2:]) & (s[1:-1] > .85 * s.max())) + 1
        if len(top): found.append(sr / (lo + int(top[0])))                           # the first strong peak: later ones are octaves below
    return float(np.median(found)) if found else 0.


def reel(parts, out, gap=1.):
    """parts: [(name, samples, remark)]. Writes reel.mp3 and reel.txt with the second at which each begins."""
    y, rows, t = [], [], 0.
    for name, x, remark in parts:
        rows.append(f"{int(t // 60)}:{t % 60:04.1f}  {name}  {remark}"); y += [x, np.zeros(int(gap * SR), np.float32)]; t += len(x) / SR + gap
    sf.write(out / "reel.mp3", np.concatenate(y), SR); (out / "reel.txt").write_text("\n".join(rows) + "\n", encoding="utf8"); print("\n".join(rows)); print(out / "reel.mp3")


def voices(a):
    d = json.loads(Path(a.audition).read_text(encoding="utf-8-sig")); tts = Service(a.tts); names = d["voices"]; out = Path(a.out); text = d["text"]
    if a.dry_run: print(f"{len(names)} voices, {len(text)} characters each: ${tts.price(text) * len(names):.2f}; ${tts.spent():.2f} of ${tts.cap} spent"); return
    out.mkdir(parents=True, exist_ok=True); safe = lambda v: "".join(c if c.isalnum() else "_" for c in v)
    def one(v):
        p = out / f"{safe(v)}_raw.{tts.format}"
        try: tts.speak(text, v, p, seed=1, settings=d.get("settings"))
        except RuntimeError as e: return v, None, str(e)
        x, sec = treat(load(p)); x = x[:, 0]; sf.write(out / f"{safe(v)}.mp3", x, SR); return v, x, f"{pitch(x):.0f} Hz, {sec:.1f} s, {names[v]}"
    with ThreadPoolExecutor(tts.at_once) as pool: done = list(pool.map(one, names))
    for v, x, why in done:
        if x is None: print("FAILED", v, why)
    good = [d for d in done if d[1] is not None]
    if not good: sys.exit("no voice at all")
    reel(good, out); print(f"${tts.spent():.2f} of ${tts.cap} spent")


def cast(a):
    doc = read_script(a.script); out = Path(a.out); parts = []; out.mkdir(parents=True, exist_ok=True)
    for sp in csv(a.speaker) or doc["speakers"]:
        y, texts = [], []
        for cue in csv(a.cues):
            for l in get_lines(doc, [sp], [cue])[:1]:
                f = Path(a.folder) / f"{file_name(l)}.wav"
                if f.exists(): y += [load(f), np.zeros(int(.45 * SR), np.float32)]; texts.append(plain(l.text))
        if not y: print(f"{sp}: none of these cues is recorded"); continue
        x = np.concatenate(y[:-1]); sf.write(out / f"{sp}.mp3", x, SR); parts.append((sp, x, f"{pitch(x):.0f} Hz  " + " / ".join(texts)))
    if not parts: sys.exit("nothing to join")
    reel(parts, out)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8", errors="replace")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = p.add_subparsers(required=True)
    v = s.add_parser("voices"); v.add_argument("audition"); v.add_argument("--tts", required=True); v.add_argument("--out", required=True); v.add_argument("--dry-run", action="store_true"); v.set_defaults(run=voices)
    c = s.add_parser("cast"); c.add_argument("script"); c.add_argument("folder"); c.add_argument("--cues", required=True); c.add_argument("--speaker"); c.add_argument("--out", required=True); c.set_defaults(run=cast)
    a = p.parse_args(); a.run(a)
