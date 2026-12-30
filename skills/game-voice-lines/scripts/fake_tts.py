"""A stand-in for the paid speech service: a small local web server that speaks with the voice of the operating system.
Use it to try the whole way (recording, repairing, checking, importing) before the first cent is spent.

  python fake_tts.py --port 8777 --stumble

and a tts.json with  {"url": "http://127.0.0.1:8777/{voice}", "body": {"text": "{text}"}, "format": "wav",
                      "usd_per_1000_chars": 0.08, "cap_usd": 5}

--stumble says short texts twice at the first request, as real services do now and then, so that the repair has something
to do. The voices are the ones installed in the system; the server names them when it starts. A voice called like one of them ("Zira") gets it, a number at
the end of the name counts through them ("granny2"), any other name gets one of them, always the same. The voice sounds like a machine on purpose: nobody will mistake it for the finished game. Tried on Windows
(System.Speech); on Linux it calls espeak-ng and on macOS say, both untried. Needs only the standard library."""
import argparse, json, os, re, shutil, subprocess, sys, tempfile, threading, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

WINDOWS = ("Add-Type -AssemblyName System.Speech; $s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
           "$v = @($s.GetInstalledVoices() | Where-Object Enabled | ForEach-Object { $_.VoiceInfo.Name }); if ($env:FAKE_LIST) { $v; exit }; "
           "$w = @($v | Where-Object { $_ -like ('*' + $env:FAKE_NAME + '*') }); if (-not $w.Count) { $w = @($v[[int]$env:FAKE_VOICE % $v.Count]) }; $s.SelectVoice($w[0]); "
           "$s.Rate = [int]$env:FAKE_RATE; $s.SetOutputToWaveFile($env:FAKE_OUT); $s.Speak($env:FAKE_TEXT); $s.Dispose()")
at_once, asked, lock = threading.Semaphore(4), {}, threading.Lock()


def say(text, voice):
    n = re.search(r"(\d+)$", voice); h = int(n[1]) - 1 if n and int(n[1]) else sum(voice.encode()); folder = Path(tempfile.mkdtemp()); out = folder / "a.wav"
    env = dict(os.environ, FAKE_TEXT=text, FAKE_OUT=str(out), FAKE_VOICE=str(h), FAKE_NAME=re.sub(r"[^\w -]", "", voice) if len(voice) > 3 else "-none-", FAKE_RATE=str(h % 5 - 1))
    try:
        if os.name == "nt": cmd = ["powershell", "-NoProfile", "-NonInteractive", "-Command", WINDOWS]
        elif shutil.which("espeak-ng"): cmd = ["espeak-ng", "-s", str(150 + h % 40), "-p", str(30 + h % 40), "-w", str(out), "--", text]
        elif shutil.which("say"): cmd = ["say", "-o", str(out), "--data-format=LEI16@22050", "--", text]
        else: raise RuntimeError("no voice on this system (install espeak-ng)")
        with at_once: r = subprocess.run(cmd, env=env, capture_output=True, text=True, errors="replace", timeout=60)
        if r.returncode or not out.exists(): raise RuntimeError(r.stderr[-300:] or "no sound")
        return out.read_bytes()
    finally: shutil.rmtree(folder, ignore_errors=True)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def do_POST(self):
        try:
            d = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
            text = re.sub(r"\s+", " ", re.sub(r"\[[^\]]*\]", " ", d.get("text") or d.get("input") or "")).strip()
            if not text: return self.answer(400, b'{"error":"no text"}', "application/json")
            with lock: n = asked[text] = asked.get(text, 0) + 1
            if self.server.stumble and n == 1 and len(text.split()) <= 3: text = f"{text} ... {text}"
            self.answer(200, say(text, d.get("voice") or urllib.parse.unquote(self.path.split("?")[0].rstrip("/").split("/")[-1])), "audio/wav")
        except Exception as e: self.answer(500, json.dumps({"error": str(e)}).encode(), "application/json")

    def answer(self, code, data, kind):
        self.send_response(code); self.send_header("Content-Type", kind); self.send_header("Content-Length", str(len(data)))
        self.end_headers(); self.wfile.write(data)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--port", type=int, default=8777); p.add_argument("--stumble", action="store_true"); a = p.parse_args()
    s = ThreadingHTTPServer(("127.0.0.1", a.port), Handler); s.stumble = a.stumble
    if os.name == "nt": print("installed voices, in order: " + ", ".join(subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", WINDOWS], env=dict(os.environ, FAKE_LIST="1"), capture_output=True, text=True).stdout.split("\n")).strip(", "), flush=True)
    print(f"speaking on http://127.0.0.1:{a.port}, stop with Ctrl+C", flush=True)
    try: s.serve_forever()
    except KeyboardInterrupt: sys.exit(0)
