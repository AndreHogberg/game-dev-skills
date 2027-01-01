# Checking a sound you cannot hear

You see numbers and pictures. They find faults of craft: too late, too long, too dull, too loud, broken. They do not find ugly, cheap or annoying. So use them to bring a person as few and as finished sounds as possible, not to replace the person.

## Words of an owner, and what to measure first

| They say | Look at | Usual cure |
|---|---|---|
| "weak", "no punch" | time to the loudest moment; crest under 12 dB; energy between 1 and 4 kHz | harder, shorter attack layer; less limiting; cut what plays before it |
| "no weight" | bands 80 to 400 Hz, not under 80 | body 2 to 5 st down, bell +4 dB at 250 to 350 Hz |
| "cheap", "like a phone game" | number of layers, one clear tone, missing tail, the same take everywhere | second and third layer, a short real room, more takes |
| "muddy" | share under 250 Hz over 60 %, rooms on top of rooms | shelf −5 dB at 110 Hz, shorter tails |
| "harsh", "hurts" | share over 4 kHz above 30 %, spikes at 3 to 6 kHz | round the attack, bell −3 dB at 3.2 kHz, low-pass at 9 kHz |
| "annoying", "always the same" | how often per minute; number of variations; strongest note | fewer calls, more takes, softer. Often a rule in the game, not a sound |
| "late" | silence before the first strong moment | cut the front, align |
| "I don't hear it" | what plays at the same time, in the same band | other band or earlier, rarely louder |
| "too loud" | the list of all sounds sorted by loudness | move the kind, not the file |

Compare with something: `check.py compare weak.wav strong.wav`, where the strong one is a sound from your own game that was praised. One difference usually stands out.

Typical values of finished sounds: normal hit crest 18 dB, loudest at 8 ms, 20 dB down after 0.15 to 0.4 s; heavy hit 0.3 to 0.6 s; explosion crest 17 dB, 20 dB down after 0.8 to 1.3 s; step crest 20 dB, 20 dB down after 0.12 to 0.2 s; shout crest 13 dB.

## Reading the picture (`sheet.py`)

- **A bright vertical line at the left** and a fast fade to the right: a hit. No line: it will feel soft.
- **A second vertical line** later in the cut: a second event. Our most frequent fault, and invisible in all numbers.
- **Little islands at the end:** scraps of the noise reduction. Cut before them.
- **A hard horizontal edge** with black above: the recording ends there (old mp3, telephone, pitched down too far).
- **Straight horizontal lines** through everything: hum, a machine, a monitor. At 50 or 60 Hz and multiples: mains.
- **Wavy horizontal lines:** voices, animals. Two bundles crossing: two animals, or an echo.
- Put variations side by side. If one cannot see a difference, nobody hears one.

Each picture is scaled to its own peak. Loudness is in the numbers, not in the brightness.

## Listening models (`ears.py`)

CLAP compares a sound with descriptions, Whisper writes down words. We used both as an alarm, not as a judge.

- Offer six to ten descriptions, among them the wrong ones it could be confused with ("water splash" beside "fire burst"). Look at the order, not the number.
- Useful: whether a mixture still reads as the thing (a fire that is called "waterfall" needs crackle), finding the right take in a file of 40, catching speech.
- Not useful: anything shorter than 0.5 s, ice against gravel against slime, metal against glass, and every question of quality. Dull sounds become "underwater", which is often a fair hint at missing treble.
- Whisper answers with a phrase even to wind ("So, we're going to go ahead and take a look at this"). When a grunt "contains words", run a sound that certainly has none; if similar phrases come, ignore both.

## A blind test with a model that hears

Some language models accept wav files and really hear them (we used Gemini through its command line; ask for the audio to be opened as a file, and forbid programs, otherwise it may compute instead of listen). It is the best second opinion we found for the one question that matters most: **does the sound say what happened?** Four of our four newest sounds failed it although every measurement was fine.

1. Six to nine files with neutral names (`x1.wav`), each with three or four variations and pauses between them. Mix in sounds you are sure of, the old version beside the new one, and **one silent file as a trap**: a model that describes it is not listening, and the whole answer goes in the bin.
2. Force a choice: one word per file from a closed list of events that could be confused (whoosh, thud, zap, release, clash, burst), how sure, one plain sentence.
3. Ask twice, in another order, in a new conversation. **Count only what comes twice.**
4. Change the recipe, test again with the old version still in it. Three rounds were enough for us.

What it is not good for: its marks for quality hardly move, and it calls untouched recordings "synthetic" and "filtered noise". Once it took a bow for a heavy crunch. It replaces nobody's ears; say "recognised correctly in a blind test, not yet heard by a person".
Send only the files with neutral names, nothing about the project, and only if the owner allows that service.

## Using a film or a game as a reference

**We have not worked this way ourselves**; the method is common practice, the legal line is plain, and the tool is tested only on our own files.

Allowed: listen and look at something you or the owner may lawfully watch, write down what is in it, measure it, and rebuild it from your own sources. Not allowed: a single second of it in the game, however changed. Do not rip or download from video sites for
this either; most forbid it in their terms. If the owner has the scene on their disk, `check.py compare` can measure it.

What to write down from a reference, instead of "like in that film":

1. How many events are there, and at what times? (Most "one" sounds are four.)
2. How long to the loudest moment, how long to half, how long until nothing?
3. Which band leads at the start, which at the end?
4. What is *not* there? (Films take the music away 0.2 s before the blow.)
5. How loud beside the voice in the same scene?

A film's mix has more room than a game: its sounds happen once, in a planned order, and nobody hears them forty times. Take the structure from it, not the length and not the bass.

## Things that happen many times at once

Single files lie about a fight. `check.py stack hit.wav*9@0.09 boom.wav+0.3` plays them as the game will.

- Nine equal small sounds add up by 6.5 dB when they come 90 ms apart, and by 9 dB at 30 ms (measured). If the sum is louder than the biggest single sound of the game, the small one needs a limit or a lower level from the fourth on.
- Same take twice within 30 ms: hollow and louder, like a comb. That needs a rule in the game, not another file.
- Look at the ranking after every new "biggest" sound: `cues.json`, sorted by `target_lufs`.

**Does one event get through?** Usually the more useful question. `check.py heard moment.txt` takes a scene as the reel plays it, and compares the loudest 20 ms of every short sound, octave by octave, with the usual level of everything else at that time.
Over 8 dB in one octave: it gets through. Under 3 dB everywhere: `LOST`. The two limits are a rule of thumb, nobody has tested them by ear. Read the row, not only the verdict: a landing with +17 at 200 Hz and nothing above is there on headphones and gone on a phone.
The cure is seldom "louder": give it the octave in which the row shows room, take 3 dB off the engine for 0.2 s, or move it by 50 ms.

## The listening reel

`reel.py out.wav weapon.hit creature` for all variations in a row, or a scene with `--script`. `scripts/example_moment.txt` is one to copy:

```
# seconds  what               gain            pan     length
= The boost over the bump
0          ambience.garage    0               0       20
0          kart.engine        0:0,2:0,2.4:-3  0       8       st=0:-2,2:-2,2.4:3
4.5        kart.boost:2
4.6        kart.engine        -20>-9          -1>0.6  3       in=0.5 out=0.8
```

Gain, pan and `st` (semitones) may move: `-20>-9` from start to end, `0:0,2:0,2.4:-3` through points in seconds. Lines with `=` are headings, and the owner's list then consists of them alone; the full list lies beside it.
What follows rules (seven rivals, coins that climb while they last) is easier as a small program that writes the pieces with `soundkit` (`bend`, `place`, `write`) and the script for `reel.py`.

One page goes with it: the times, **one** main question ("is this the right toy: A, B or neither?"), at most three small ones, what you doubt, what you need from the owner.

- 60 to 120 s. With the list of times beside it, so the answer can be "0:34 is too long".
- At game levels. If something quiet has to be raised to be judged, the list says by how much. One channel on two speakers needs −3 dB on each side, otherwise everything with a place in the world is 3 dB too loud beside menu, music and ambience; `reel.py` does that.
- mp3 at 256 kbit/s is good enough to judge everything but loops, which get a gap from the format.
- Ask on which speakers it was heard. "No bass" from a laptop is no finding.
- One question per reel. The first time: direction. The second: what stands out. The third: what tires.

## What we never found out

- How fast our sounds tire over hours. Nobody had played that long when this was written.
- Whether players tell our creatures apart with closed eyes. That was the plan, not a test.
- How it sounds on a television or a phone. We only measured the share of low energy.
