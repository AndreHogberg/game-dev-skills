"""Second opinion for an editor without ears. Two listening models; they judge, they never make or change sound. Optional.

  ears.py score final/SFX_Splash_*.wav -- "water splash" "glass breaking" "a door closing" "applause"
  ears.py words raw/crowd_01.flac final/SFX_Hurt_*.wav         speech hiding in a grunt or a crowd

score prints the three descriptions that fit best (CLAP). Always offer wrong answers that sound alike; only the order counts, the number is no quality mark.
Known habits: sounds under 0.5 s are close to guessing; ice, gravel and slime are mixed up; anything dull becomes "underwater".
words transcribes (Whisper). On sounds without speech it invents phrases such as "thank you" or "see you next time", so try a sound that surely has none first.
Needs in an environment of its own: torch transformers soundfile soxr numpy. The first run downloads the models (about 1.5 GB); afterwards set HF_HUB_OFFLINE=1.
Runs on the processor by default, because a game engine usually has the graphics card.
"""

import argparse, glob, pathlib, sys, warnings

warnings.filterwarnings('ignore')
import numpy as np, soundfile as sf, soxr


def load(p, rate):
    x, r = sf.read(str(p), dtype='float32', always_2d=True)
    x = x.mean(1)
    return x if r == rate else soxr.resample(x, r, rate)


def score(files, prompts, name):
    import torch
    from transformers import ClapModel, ClapProcessor

    m, p = ClapModel.from_pretrained(name).eval(), ClapProcessor.from_pretrained(name)
    vec = lambda o: (lambda t: t / t.norm(dim=-1, keepdim=True))(o if torch.is_tensor(o) else o.pooler_output)
    with torch.no_grad():
        T = vec(m.get_text_features(**p(text=prompts, return_tensors='pt', padding=True)))
        for f in files:
            x = load(f, 48000)
            x = np.pad(x, (0, max(0, 24000 - len(x)))) / (np.abs(x).max() + 1e-6) * 0.7
            try:
                q = p(audio=[x], sampling_rate=48000, return_tensors='pt')
            except (TypeError, ValueError):
                q = p(audios=[x], sampling_rate=48000, return_tensors='pt')  # older transformers
            s = (vec(m.get_audio_features(**q)) @ T.T)[0].numpy()
            print(f'{pathlib.Path(f).stem:32s}', ' | '.join(f'{prompts[k]} {s[k]:.2f}' for k in np.argsort(-s)[:3]))


def words(files, name):
    from transformers import pipeline

    w = pipeline('automatic-speech-recognition', model=name, device='cpu')
    for f in files:
        print(f'{pathlib.Path(f).stem:32s}', '"' + w(load(f, 16000), generate_kwargs=dict(max_new_tokens=40))['text'].strip() + '"')


if __name__ == '__main__':
    argv = sys.argv[1:]
    k = argv.index('--') if '--' in argv else len(argv)
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('what', choices=['score', 'words'])
    p.add_argument('files', nargs='+')
    p.add_argument('--model')
    a = p.parse_args(argv[:k])
    prompts = argv[k + 1 :]
    F = [q for f in a.files for q in (sorted(glob.glob(f)) or [f])]
    try:
        import transformers, torch
    except ImportError as e:
        sys.exit(f'{e}. This script needs torch and transformers; everything else in this folder works without them.')
    if a.what == 'score' and len(prompts) < 2:
        p.error('give at least two descriptions after --')
    score(F, prompts, a.model or 'laion/larger_clap_general') if a.what == 'score' else words(F, a.model or 'openai/whisper-base.en')
