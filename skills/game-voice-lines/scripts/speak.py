"""Asks a paid speech service for one line, with a spending limit that holds across several scripts and agents.

  python speak.py "[delighted] Last lap. No pressure." --voice VOICE_ID --tts tts.json --out lap.mp3 --seed 7 --dry-run

tts.json describes the service, so that another one needs no new code. {text} {voice} {seed} {settings} {key} are filled
in; the key comes from the environment variable named in "key_env" and is never printed or written anywhere.

{ "url": "https://api.elevenlabs.io/v1/text-to-speech/{voice}?output_format=mp3_44100_128",
  "headers": {"xi-api-key": "{key}"},
  "body": {"text": "{text}", "model_id": "eleven_v4", "seed": "{seed}", "voice_settings": "{settings}"},
  "key_env": "TTS_KEY", "usd_per_1000_chars": 0.08, "cap_usd": 5.0, "format": "mp3", "at_once": 4 }

Every request is written into tts_spend.jsonl beside tts.json BEFORE it is sent, so neither a crash nor a second process
can overspend. A file that exists is not bought again. Needs only the standard library."""
import argparse, http.client, json, os, re, sys, threading, time, urllib.error, urllib.parse, urllib.request
from contextlib import contextmanager
from pathlib import Path


class Refused(RuntimeError): pass


class LimitReached(RuntimeError): pass


class Service:
    def __init__(self, path):
        self.path = Path(path)
        try: self.c = json.loads(self.path.read_text(encoding="utf-8-sig"))
        except FileNotFoundError: sys.exit(f"no service description {path} (see the head of speak.py)")
        except json.JSONDecodeError as e: sys.exit(f"{path} is not valid JSON: {e}")
        for k in ("url", "body", "usd_per_1000_chars", "cap_usd"):
            if k not in self.c: sys.exit(f"{path} lacks \"{k}\"")
        self.ledger = self.path.with_name("tts_spend.jsonl"); self.cap = float(self.c["cap_usd"])
        self.format = self.c.get("format", "mp3"); self.at_once = int(self.c.get("at_once", 4)); self._thread = threading.Lock()

    def price(self, text): return len(text) * self.c["usd_per_1000_chars"] / 1000

    def spent(self):
        if not self.ledger.exists(): return 0.0
        return sum(json.loads(l)["usd"] for l in self.ledger.read_text(encoding="utf8").splitlines() if l.strip())

    @contextmanager
    def _lock(self):
        f = self.ledger.with_suffix(".lock"); t = time.time()
        with self._thread:
            while True:
                try: os.close(os.open(f, os.O_CREAT | os.O_EXCL)); break
                except (FileExistsError, PermissionError):
                    if time.time() - t > 30: raise RuntimeError(f"{f} is locked; delete it if no other script is running")
                    time.sleep(.05)
            try: yield
            finally: f.unlink(missing_ok=True)

    def _book(self, out, voice, text, usd):
        with self._lock():
            if usd > 0 and self.spent() + usd > self.cap:
                raise LimitReached(f"spending limit of ${self.cap} reached (${self.spent():.2f} spent); raise cap_usd in {self.path} only with the owner's word")
            with self.ledger.open("a", encoding="utf8") as f:
                f.write(json.dumps(dict(out=str(out), voice=voice, chars=len(text) if usd > 0 else -len(text), usd=round(usd, 6))) + "\n")

    def _fill(self, v, have):
        if isinstance(v, dict): return {k: w for k, w in ((k, self._fill(w, have)) for k, w in v.items()) if w is not None}
        if isinstance(v, list): return [self._fill(w, have) for w in v]
        if not isinstance(v, str): return v
        m = re.fullmatch(r"\{(\w+)\}", v)
        if m and m[1] in have: return have[m[1]]                                     # keeps numbers and objects as they are
        return re.sub(r"\{(\w+)\}", lambda m: str(have[m[1]]) if m[1] in have else m[0], v)

    def speak(self, text, voice, out, seed=None, settings=None):
        """Writes the sound to `out` and returns the price; 0 if the file was there already."""
        out = Path(out)
        if out.exists() and out.stat().st_size > 1000: return 0.0
        env = self.c.get("key_env"); key = os.environ.get(env, "").strip() if env else ""
        if env and not key: raise RuntimeError(f"the environment variable {env} is empty")
        have = dict(text=text, voice=voice, seed=seed, settings=settings or None, key=key); usd = self.price(text)
        url = self._fill(self.c["url"], {k: urllib.parse.quote(str(v), safe="") for k, v in have.items()})      # "Old Man 2" is a name too
        if re.search(r"[\s\x00-\x1f]", url): raise RuntimeError(f"{self.path}: the url must not contain a space")       # before anything is booked
        req = urllib.request.Request(url, data=json.dumps(self._fill(self.c["body"], have)).encode("utf8"),
                                     headers={"Content-Type": "application/json", **self._fill(self.c.get("headers", {}), have)}, method="POST")
        self._book(out, voice, text, usd)
        for n in range(4):
            try:
                with urllib.request.urlopen(req, timeout=180) as r: data, kind = r.read(), r.headers.get("Content-Type", "")
            except urllib.error.HTTPError as e:
                note = e.read()[:300].decode("utf8", "replace")
                if key: note = note.replace(key, "***")
                if e.code in (429, 500, 502, 503, 504) and n < 3: time.sleep(4 * (n + 1)); continue
                if 400 <= e.code < 500: self._book(out, voice, text, -usd)           # refused before anything was made: not paid
                raise Refused(f"HTTP {e.code}: {note}") from None
            except (OSError, http.client.HTTPException) as e:
                if n < 3: time.sleep(4 * (n + 1)); continue
                raise Refused(f"no answer: {e}") from None                           # stays booked, it may have been made
            if len(data) < 1000 or "json" in kind: raise Refused(f"no sound in the answer ({kind}, {len(data)} bytes): {data[:200]!r}")
            out.parent.mkdir(parents=True, exist_ok=True)
            part = out.with_suffix(out.suffix + ".part"); part.write_bytes(data); part.replace(out); return usd


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("text"); p.add_argument("--voice", required=True); p.add_argument("--tts", required=True); p.add_argument("--out", required=True)
    p.add_argument("--seed", type=int); p.add_argument("--settings", type=json.loads, help="JSON, for example {\"stability\": 0.4}")
    p.add_argument("--dry-run", action="store_true"); a = p.parse_args(); s = Service(a.tts)
    if a.dry_run: print(f"would cost ${s.price(a.text):.4f}; ${s.spent():.2f} of ${s.cap} spent"); return
    try: usd = s.speak(a.text, a.voice, a.out, a.seed, a.settings)
    except RuntimeError as e: sys.exit(str(e))
    print(f"{a.out} ${usd:.4f}, ${s.spent():.2f} of ${s.cap} spent")


if __name__ == "__main__": main()
