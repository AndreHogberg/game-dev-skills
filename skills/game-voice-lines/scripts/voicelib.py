"""Shared by the other scripts: the script file, text comparison, reading sound, treating a voice. Not a command.

Needs numpy, scipy, soundfile. An effect chain (see treat) needs pedalboard as well.

The script file is JSON and is the one place where lines are written:

{ "level_db": -19,                                   loudness of the spoken parts of every line, dBFS RMS (optional)
  "plays_per_hour": {"overtake": 40, "*.pick": 6},   optional, how often a cue is said; check_script.py uses it
  "choose": {"announcer.last_lap.2": "last_lap_02_t3"},   optional, a take the owner prefers to the one the machine picks
  "names": {"Caelwyn": "Kale-win",                   optional. Write the name right in the lines: that is the subtitle. The voice gets it
            "Zib": {"say": "Zibb", "heard": ["sub", "Zeb"]}},   as it sounds; "heard" is what the recogniser makes of it, so it is no fault
  "speakers": {
    "announcer": {
      "voice": "VOICE_ID",                           name or id at the speech service
      "direction": "close, quick, delighted",        put in front of every line in brackets
      "settings": {"stability": 0.4, "style": 0.5},  passed on to the service as they are
      "stereo": true,                                only for somebody who stands nowhere in the world
      "chain": [["highpass", 70], ["compressor", -24, 3, 8, 160]],
      "lines": { "last_lap": ["[teasing] Last lap. No pressure.", "Final lap! Make it count."], "overtake": ["Coming through!"] } } } }

A tag in brackets at the start of a line is acting for that line alone. Brackets are never shown or compared."""
import difflib, hashlib, json, os, re, subprocess, sys
from collections import namedtuple
from pathlib import Path
import numpy as np

SR = 48000
Line = namedtuple("Line", "speaker cue index text")

# ------------------------------------------------------------------ text
ONES = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
        "seventeen eighteen nineteen").split()
TENS = "zero ten twenty thirty forty fifty sixty seventy eighty ninety".split()


def number(n):
    if n < 20: return ONES[n]
    if n < 100: return TENS[n // 10] + (" " + ONES[n % 10] if n % 10 else "")
    if n < 1000: return ONES[n // 100] + " hundred" + (" " + number(n % 100) if n % 100 else "")
    if n < 1000000: return number(n // 1000) + " thousand" + (" " + number(n % 1000) if n % 1000 else "")
    return str(n)


def plain(text):
    """What is said and shown: the text without acting tags."""
    return re.sub(r"\s+", " ", re.sub(r"\[[^\]]*\]", "", text)).strip()


def words(text):
    """Lower case, no punctuation, numbers as English words, because a recogniser writes "41" for "forty-one"."""
    t = plain(text).lower().replace("’", "'").replace("-", " ")
    t = re.sub(r"(\d)[,.](\d{3})\b", r"\1\2", t)
    t = re.sub(r"[^\w' ]", " ", t).split()
    return " ".join(number(int(w)) if w.isdecimal() and len(w) < 7 else w for w in t)


def match(a, b):
    """1 = the same words. By letters, so that "Neil" for "Kneel" is a small mistake and not a wrong word."""
    return difflib.SequenceMatcher(None, words(a), words(b), autojunk=False).ratio()


def spellings(doc, text):
    """The text as written, with its names as they are sent to the voice, and as the recogniser is known to write them."""
    out = [text]
    for name, v in (doc.get("names") or {}).items():
        v = {"say": v} if isinstance(v, str) else v; at = re.compile(rf"\b{re.escape(name)}\b", re.I)
        if at.search(text): out += [at.sub(lambda m: w, t) for t in list(out) for w in [v.get("say"), *v.get("heard", [])] if w]
    return out


def agree(doc, text, heard): return max(match(t, heard) for t in spellings(doc, text))
def doubled(doc, text, heard): return any(said_twice(t, heard) for t in spellings(doc, text))


def said_twice(text, heard):
    """The heard text holds the whole written text twice, or one of its phrases more often than written."""
    w, h = (f" {words(t)} ".replace(" ", "  ") for t in (text, heard))              # doubled, so that neighbours do not share one
    for p in [plain(text)] + re.split(r"[.!?;:…]+", plain(text)):
        p = words(p); q = f" {p} ".replace(" ", "  ")[1:-1]
        if len(p) > 3 and h.count(q) > w.count(q): return True
    return False


# ------------------------------------------------------------------ script file
def pascal(s): return "".join(w[:1].upper() + w[1:] for w in re.split(r"[_\W]+", s))
def file_name(l): return f"VO_{pascal(l.speaker)}_{pascal(l.cue)}_{l.index:02d}"
def line_id(l): return f"{l.speaker}.{l.cue}.{l.index}"
def csv(text): return [s for s in (text or "").split(",") if s] or None


def read_script(path):
    try: doc = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    except FileNotFoundError: sys.exit(f"no script file {path}")
    except json.JSONDecodeError as e: sys.exit(f"{path} is not valid JSON: {e}")
    if not isinstance(doc.get("speakers"), dict) or not doc["speakers"]: sys.exit(f"{path} has no \"speakers\"")
    for name, s in doc["speakers"].items():
        if not isinstance(s.get("lines"), dict): sys.exit(f"{path}: speaker {name} has no \"lines\"")
        for cue, texts in s["lines"].items():
            if not isinstance(texts, list) or not all(isinstance(t, str) and plain(t) for t in texts):
                sys.exit(f"{path}: {name}.{cue} must be a list of texts with words in them")
    if not all(isinstance(v, (str, dict)) for v in (doc.get("names") or {}).values()): sys.exit(f"{path}: \"names\" needs for each name how it sounds, or {{\"say\": ..., \"heard\": [...]}}")
    names = {}
    for l in get_lines(doc):
        n = file_name(l)
        if n in names: sys.exit(f"{path}: {line_id(l)} and {line_id(names[n])} would both be called {n}")
        names[n] = l
    return doc


def get_lines(doc, speakers=None, cues=None):
    for s in speakers or []:
        if s not in doc["speakers"]: sys.exit(f"no speaker {s}; there are {', '.join(doc['speakers'])}")
    return [Line(sp, cue, i, t) for sp, s in doc["speakers"].items() if not speakers or sp in speakers
            for cue, texts in s["lines"].items() if not cues or cue in cues for i, t in enumerate(texts, 1)]


def prompt(doc, l):
    """[how this person always speaks, how this line is meant] text, its names as they sound"""
    d = doc["speakers"][l.speaker].get("direction", "").strip(); tag, said = re.match(r"(\s*(?:\[[^\]]*\])?)(.*)", l.text, re.S).groups()
    for name, v in (doc.get("names") or {}).items():
        v = v if isinstance(v, str) else v.get("say")
        if v: said = re.sub(rf"\b{re.escape(name)}\b", lambda m: v, said)
    l = l._replace(text=tag + said)
    m = re.match(r"\s*\[([^\]]+)\]\s*(.*)", l.text, re.S)
    if not d: return l.text.strip()
    return f"[{d}, {m[1]}] {m[2]}" if m else f"[{d}] {l.text.strip()}"


# ------------------------------------------------------------------ sound
def load(path, sr=SR):
    """Any sound file as one float channel."""
    import soundfile as sf
    x, r = sf.read(str(path), dtype="float32", always_2d=True)
    x = x.mean(1)
    if r != sr:
        from math import gcd
        from scipy.signal import resample_poly
        g = gcd(r, sr)
        x = resample_poly(x, sr // g, r // g).astype(np.float32)
    return x


def envelope(x, sr=SR, ms=20):
    k = max(1, int(sr * ms / 1000)); n = len(x) // k * k
    return np.sqrt((x[:n].reshape(-1, k) ** 2).mean(1)) if n else np.zeros(1, np.float32)


def db(v): return 20 * np.log10(max(float(v), 1e-9))


def active(x, sr=SR):
    """RMS of the parts where somebody speaks. With the pauses in it, a slow speaker would measure too quiet."""
    e = envelope(x, sr, 5)
    if e.max() > 0: e = e[e > e.max() * .08]
    return float(np.sqrt((e ** 2).mean()))


def phrases(x, sr=SR, pause=.28):
    """[(first sample, last sample)] of everything said between pauses of at least `pause` seconds."""
    e = envelope(x, sr); on = np.where(e > e.max() * .05)[0]; out = []; k = sr // 50; gap = round(pause * 50)
    for i in on:
        if out and i - out[-1][1] < gap: out[-1][1] = int(i)
        else: out.append([int(i), int(i)])
    return [(max(0, (a - 3) * k), min(len(x), (b + 6) * k)) for a, b in out if b - a > 4]


def repeated(text, x, sr=SR):
    """More phrases than sentences, and half as long again as English speech of that many words: probably said twice, even if the
    recogniser, which likes to tidy up, wrote it down once."""
    sentences = [s for s in re.split(r"[.!?;:…]+", plain(text)) if s.strip()]
    s = phrases(x, sr)
    return len(s) > len(sentences) and (s[-1][1] - s[0][0]) / sr > 1.5 * (1 + .29 * len(plain(text).split()))


def _effect(step):
    """One step of a chain as a function (samples, rate) -> samples. Mono stays mono except after "room"."""
    try: import pedalboard as pb
    except ImportError: sys.exit("an effect chain needs the package pedalboard (GPL-3.0; a tool here, it does not go into the game)")
    name, a = step[0], step[1:]
    run = lambda *fx: pb.Pedalboard(list(fx))
    simple = {
        "highpass": lambda hz: pb.HighpassFilter(hz),
        "lowpass": lambda hz: pb.LowpassFilter(hz),
        "lowshelf": lambda hz, gain: pb.LowShelfFilter(hz, gain),
        "highshelf": lambda hz, gain: pb.HighShelfFilter(hz, gain),
        "peak": lambda hz, gain, q=.8: pb.PeakFilter(hz, gain, q),
        "compressor": lambda threshold, ratio, attack=8, release=150: pb.Compressor(threshold, ratio, attack, release),
        "pitch": lambda semitones: pb.PitchShift(semitones),
        "drive": lambda decibel: pb.Distortion(decibel),
        "gain": lambda decibel: pb.Gain(decibel),
        "cavity": lambda ms, feedback, mix: pb.Delay(ms / 1000, feedback, mix)}      # helmet, mask, tin: 3 to 8 ms
    if name in simple:
        try: fx = simple[name](*a)
        except TypeError: sys.exit(f"effect {name}: wrong number of values in {step}")
        return lambda x, sr: run(fx)(x, sr)
    if name in ("deeper", "throat", "growl"):                                        # semitones and roughness; semitones; amount. Before any room
        import deepvoice
        return lambda x, sr: getattr(deepvoice, name)(x, sr, *a)
    if name == "layer":                                                              # semitones, amount, delay in ms
        semitones, amount, late = a[0], a[1], a[2] if len(a) > 2 else 0
        return lambda x, sr: x + np.roll(run(pb.PitchShift(semitones))(x, sr), int(late / 1000 * sr)) * amount
    if name == "room":                                                               # size 0-1, amount, pre-delay ms, cut below Hz
        size, amount, late, cut = a[0], a[1], a[2] if len(a) > 2 else 25, a[3] if len(a) > 3 else 200
        def room(x, sr):
            s = np.stack([x, x]) if x.ndim == 1 else x
            wet = run(pb.HighpassFilter(cut), pb.Reverb(room_size=size, damping=.5, wet_level=1, dry_level=0, width=1))(s, sr)
            return s + np.roll(wet, int(late / 1000 * sr), 1) * amount
        return room
    sys.exit(f"unknown effect {name!r}; there are {', '.join(list(simple) + ['deeper', 'throat', 'growl', 'layer', 'room'])}")


def treat(x, chain=(), level_db=-19, stereo=False, sr=SR):
    """Trim, chain, one loudness for everybody, soft peaks, short tail. Returns (samples, seconds without the tail)."""
    e = np.sqrt(np.convolve(x ** 2, np.ones(960) / 960, "same"))
    on = np.where(e > max(e.max() * .02, 1e-4))[0]
    if not len(on): raise ValueError("silent")
    x = x[max(0, on[0] - int(.03 * sr)):on[-1] + int(.1 * sr)]; x = x - x.mean(); n = len(x)
    x = np.concatenate([x, np.zeros(sr * 3, np.float32)])                            # room for tails and for np.roll
    for step in chain: x = np.asarray(_effect(step)(x, sr), np.float32)
    if x.ndim == 1: x = x[None]
    x = x * (10 ** (level_db / 20) / active(np.sqrt((x[:, :n] ** 2).mean(0)), sr))
    x = np.tanh(x * .9) / .9; x *= min(1, .89 / np.abs(x).max())                     # -1 dBFS at most
    end = np.where(np.abs(x).max(0) > .0012)[0][-1] + 1; x = x[:, :end]
    tail = any(s[0] in ("room", "layer") for s in chain)
    f = min(int((.35 if tail else .03) * sr), end // 3); x[:, -f:] *= np.linspace(1, 0, f) ** 1.5
    if stereo and len(x) == 1: x = np.repeat(x, 2, 0)
    if not stereo and len(x) == 2: x = x.mean(0, keepdims=True)
    return x.T, n / sr


# ------------------------------------------------------------------ recogniser
def hear(paths, cache, python=None, model="openai/whisper-base.en", language=None):
    """{path: {"text", "seconds"}}. Runs hear.py, if needed with another Python (torch often lives on its own)."""
    cache = Path(cache); known = json.loads(cache.read_text(encoding="utf8")) if cache.exists() else {}
    def stamp(p):
        s = os.stat(p)
        return hashlib.md5(f"{os.path.abspath(p)}|{s.st_size}|{s.st_mtime_ns}|{model}|{language}".encode()).hexdigest()
    paths = [str(p) for p in paths]; key = {p: stamp(p) for p in paths}; new = [p for p in paths if key[p] not in known]
    if new:
        cache.parent.mkdir(parents=True, exist_ok=True)
        ask, got = cache.with_suffix(".ask.json"), cache.with_suffix(".got.json")
        ask.write_text(json.dumps(new), encoding="utf8"); got.unlink(missing_ok=True)
        cmd = [python or sys.executable, str(Path(__file__).with_name("hear.py")), "--list", str(ask), "--out", str(got), "--model", model]
        r = subprocess.run(cmd + (["--language", language] if language else []), capture_output=True, text=True, encoding="utf8", errors="replace")
        if r.returncode or not got.exists():
            sys.exit("the recogniser failed (--ear-python must name a Python with torch and transformers):\n" + (r.stderr or r.stdout)[-1500:])
        for p, v in json.loads(got.read_text(encoding="utf8")).items(): known[key[p]] = v
        cache.write_text(json.dumps(known, ensure_ascii=False, indent=0), encoding="utf8"); ask.unlink(); got.unlink()
    return {p: known[key[p]] for p in paths}


def ear_options(parser):
    parser.add_argument("--ear-python", help="a Python that has torch and transformers, if this one has not")
    parser.add_argument("--model", default="openai/whisper-base.en", help="for other languages openai/whisper-small with --language")
    parser.add_argument("--language", help="for example german; only with a model without .en")


def ear(a): return dict(python=a.ear_python, model=a.model, language=a.language)
