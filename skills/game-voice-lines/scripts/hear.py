"""Writes down what a speech recogniser (Whisper, runs on this machine) hears in sound files.

  python hear.py voice/final/*.wav --out heard.json

Needs torch, transformers, soundfile, scipy, numpy; the model (150 MB for base.en) is fetched once from Hugging Face.
It is an ear that never tires and has no taste: it hears words, not acting. On silence it likes to invent "Thank you."."""
import argparse, glob, json, os, sys, warnings
from math import gcd
from pathlib import Path


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("files", nargs="*")
    p.add_argument("--list", help="JSON list of files")
    p.add_argument("--out", help="JSON file; without it the text is printed")
    p.add_argument("--model", default="openai/whisper-base.en")
    p.add_argument("--language", help="for example german; only with a model without .en")
    p.add_argument("--threads", type=int, default=max(1, (os.cpu_count() or 4) // 2))
    a = p.parse_args()
    files = json.loads(Path(a.list).read_text(encoding="utf8")) if a.list else [f for g in a.files for f in (sorted(glob.glob(g)) or [g])]
    if not files: p.error("no files")
    missing = [f for f in files if not os.path.exists(f)]
    if missing: sys.exit("no such file: " + ", ".join(missing[:5]))
    if a.language and a.model.endswith(".en"): p.error("--language needs a model without .en")
    warnings.filterwarnings("ignore")
    try:
        import numpy as np, soundfile as sf, torch
        from scipy.signal import resample_poly
        from transformers import WhisperForConditionalGeneration, WhisperProcessor
        import transformers; transformers.logging.set_verbosity_error(); transformers.logging.disable_progress_bar()
    except ImportError as e: sys.exit(f"missing package: {e.name} (needs torch, transformers, soundfile, scipy, numpy)")
    torch.set_num_threads(a.threads)
    proc = WhisperProcessor.from_pretrained(a.model); net = WhisperForConditionalGeneration.from_pretrained(a.model).eval()
    opt = {"language": a.language, "task": "transcribe"} if a.language else {}
    out = {}; piece = 28 * 16000                                                     # the model hears 30 s at once
    for f in files:
        x, r = sf.read(f, dtype="float32", always_2d=True); x = x.mean(1); sec = len(x) / r; text = []
        if r != 16000: g = gcd(r, 16000); x = resample_poly(x, 16000 // g, r // g).astype(np.float32)
        for i in range(0, max(1, len(x)), piece):
            part = x[i:i + piece]
            if len(part) < 1600 and text: break
            with torch.no_grad(): t = net.generate(proc(part, sampling_rate=16000, return_tensors="pt").input_features, max_new_tokens=200, **opt)
            text.append(proc.batch_decode(t, skip_special_tokens=True)[0].strip())
        out[f] = {"text": " ".join(text).strip(), "seconds": round(sec, 2)}
        if not a.out: print(f"{sec:6.2f} s  {f}  {out[f]['text']}", flush=True)
    if a.out: Path(a.out).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf8"); print(len(out), "files heard")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8", errors="replace"); main()
