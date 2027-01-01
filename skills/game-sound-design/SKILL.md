---
name: game-sound-design
description: Makes a game's sound files by editing and layering real recordings, not by synthesis. Covers hits, weapons, footsteps, creatures, grunts, magic, explosions, vehicles, interface, ambience, crowds and music loops, with licences safe for a game that is sold. Use it for a whole sound set or a repair, also when the owner says "it needs sound", "the hits sound weak", "sounds like a cheap phone game", "always the same sound", "the loop clicks", "too loud", "are we allowed to use this?". Spoken lines and mixing inside the running engine belong to game-voice-lines.
---

# Game sound from real recordings

Recordings are cut, pitched, layered and brought to a fixed loudness by small scripts. What comes out is a folder of files
that can be played at 0 dB and already sit right beside each other, a table for the engine, and a list of who has to be credited.

**What this rests on.** One production: 303 cues, 830 files, about 610 source recordings, a loud melee arena seen from above, Unreal 5.9.
The owner heard that library and liked it as a whole; the one complaint concerned a voice with too much reverb. Nobody has gone through it
sound by sound, and later additions had not been heard when this was written. Read the numbers as "this was accepted", not "this is best".
Cosy games and science fiction are carried over from the same principles and marked as such. Engines, boosts, bumps and pick-ups were built once more for the trial of this skill,
a cheerful race: eleven cues and one reel, measured, and not listened to by anybody either.

**When it is the wrong way.** If the style wants a console chip of 1988, synthesis is right; then only loudness, variation and checking from here apply.

## What to read, and when

About 5,500 words are enough for a first finished moment. The rest pays off later.

| For the first moment | Later |
|---|---|
| this file up to "The owner's ears" | "Traps", as soon as the first sounds exist; "In Unreal" before anybody mixes there |
| `references/sources-and-licences.md` up to "Where else to look" | the rest of it before the big collection, and before release |
| `references/recipes-by-kind.md`: "How to read these" and the kinds in your moment | every other kind when its turn comes |
| `references/loops-ambience-music.md` up to "Music", if something repeats: engine, machine, ambience | the part on music |
| the head of each script you run | `references/checking-without-ears.md` when something measures well and you doubt it, or the owner says "weak", "cheap", "annoying" |
| | `references/loudness-and-delivery.md` for the full table, names, formats, and the talk with the engine side |

## What good looks like

- With closed eyes one knows what happened, to what material, how big it was and how near.
- The sound is there in the same instant as the picture. A hit has its first strong moment within 5 to 10 ms of the file's start.
- Twenty in a row do not sound like a machine gun or a tune.
- The ranking of loudness is the ranking of importance: the biggest moment of the game is the loudest sound, and steps are felt, not noticed.
- It still works on a laptop and a phone. What makes a sound heavy there is not the bass but the 150 to 400 Hz above it.
- Loops have no beginning. Nobody can say after five minutes how long the ambience is.
- For every file one can say who recorded what in it, and under which licence.

## Before the first sound

Find these out from the game and its design papers, and ask the owner only what is missing:

1. **How near is the ear?** Camera at 15 m over the scene, or in the eyes of the player? This decides how much detail and how much bass a step may have.
2. **How often is each thing heard?** Per minute, in the busiest minute. This decides the number of variations and how soft a sound has to be.
3. **What is the world made of?** Three or four materials (iron, oak, wet stone; or rubber, plastic, sun-warm asphalt). Interface and rewards
   use the same materials. This, more than any effect, makes a game sound like itself.
4. **Where will it be sold?** Consoles and app stores make CC BY doubtful, because they add copy protection (`references/sources-and-licences.md`).
5. **Real or drawn?** For a cheerful game we would take the same way with other recordings (rubber, wood, tin), 2 to 5 semitones up, shorter, without bass, dirt and tail. That is
   an informed guess; our own game was dark. More on styles at the end of `references/recipes-by-kind.md`.

**No game code yet?** Then assume the times, write them down under "Assumed, please correct" at the top of the list of cues, and keep them in one scene file, so that a correction costs one line.
Guesses to start from: press to contact 0.3 s; a jump 0.6 s; extra speed 2 s; pick-ups in a row 0.15 to 0.25 s apart; steps 0.3 to 0.5 s; a round 3 minutes; what others do 8 to 12 dB under what the player does;
camera 5 m behind a vehicle, 15 m above an arena. Ask for the real ones or for a video of the moment, together with the first reel.

## The way

Python 3.10 or newer with numpy, scipy, soundfile, soxr, Pillow; pedalboard for throats and time-stretching.

**Where things lie.** The scripts stay in the folder of this skill, the project is a folder of its own. Set `SOUND_PROJECT` to the full path of the project and call every script by its full path;
then it does not matter where you stand, and file names without a full path are meant from the project folder.

```
export SOUND_PROJECT=/work/racer/sound          # PowerShell: $env:SOUND_PROJECT = 'C:\work\racer\sound'
python <this skill>/scripts/selftest.py         # once: a throw-away project from test signals, the whole chain, one to two minutes
```

```
raw/            recordings as downloaded; never edited, never shipped, not in the repository
sources.json    their papers
recipes/*.py    the sounds, one small function each (start with a copy of scripts/example_recipes.py)
kinds.json      optional: other loudness targets, new kinds
*.txt           scenes for reel.py (start with a copy of scripts/example_moment.txt)
final/          SFX_<Name>_<nn>.wav            written by build.py
cues.json       the table for the engine       written by build.py
CREDITS_AUDIO.md                               written by build.py
```

**1. Write the list of cues.** Walk through the game as the player: everything they do, get, lose, and need to know without looking. One line per cue:
id (`weapon.hit.wood`), kind, number of variations, longest length, in the world or not, what the picture does and when. If animation or effects
already exist, take their times from there; a sound for a 0.75 s flight is cut to 0.75 s. Agree the ids with whoever plays them before anything is made: the id
is the contract, files can change behind it.

**2. Collect recordings, papers first.** Read `references/sources-and-licences.md`; it also says which sites a program may fetch from and where the owner has to. The quickest start without an account is
`scripts/fsd50k.py`: 19,873 clips under CC0, searchable, with their papers. Only CC0, public domain, CC BY, royalty-free or your own. Every file gets its entry
with `scripts/sources.py add` in the same minute it is downloaded; searching for the author later costs more than the sound. Get 5 to 10 times more takes
than you need, and look for the *behaviour*, not the name: our walking skeleton is dominoes, dice and Scrabble tiles, a breaking bone is a leek, a monster's grunt a camel, and the breath before an explosion a vacuum hose.

**3. Look at them.** `scripts/takes.py` lists the separate takes in every file (and the single strikes, where it never gets quiet between them), `scripts/sheet.py` draws them. This is where the quality is decided: choose takes with a clean start,
no second event behind them, treble above 8 kHz, and little room.

**4. One complete moment first.** One action from start to end: the swing, the hit, the reaction, a step, the reward, over the ambience. Build it, play it as a scene
(`scripts/reel.py --script`), and let the owner hear it before the other 95 %. We made everything first and were lucky; a wrong direction would have cost all of it.

**5. Build in layers.** A recipe chooses takes, pitch and balance; it never sets the final loudness. See "How a sound is built" and, per kind, `references/recipes-by-kind.md`.
Everything that repeats works differently, engines and machines as well as ambience and music: `references/loops-ambience-music.md`.

**6. Render.** `scripts/build.py` trims, aligns, sets loudness from the kind of the cue, writes files, table and credits, and removes files no recipe makes any more. The full library took 2 to 3 minutes with 12 processes (`--jobs`; without it 4), so
render all of it rather than remembering what changed.

**7. Check by machine.** `scripts/check.py files`, then a sheet of the results, `check.py stack` for everything that happens many times at once, and `check.py heard` for every scene of a reel.

**8. Somebody listens.** The owner has to; see "The owner's ears".

**9. Hand over** the folder with `cues.json`. What each field means and what the engine side needs beyond the files: `references/loudness-and-delivery.md`.

## How a sound is built

Four jobs, each done by a different recording. Numbers are the balance after every layer was brought to the same peak level.

| Layer | Job | Typical | Level |
|---|---|---|---|
| Attack | says *when*, cuts through | 5 to 40 ms, hard, 1 to 5 kHz | 0 dB |
| Body | says *how heavy* | 80 to 400 ms, low-passed at 400 to 2500 Hz, 2 to 7 semitones down | −3 to −7 dB |
| Sweetener | says *what of* (wet, glass, coins, sparks) | high-passed at 900 to 2500 Hz, 20 to 50 ms late | −10 to −20 dB |
| Tail | says *where and how big* | debris, ring, a short recorded room (`room()`) | −14 to −20 dB |

- Count of layers in our finished files: steps 5 to 7, normal hits 4, big abilities 6, explosions 7, creature barks 3, shouts of people 1.
- Give each layer its own band. If two layers fight in the same octave, one goes; more layers do not make a sound bigger, contrast does.
- Pitch like tape (length changes with it) for things, and pitch and throat size apart for voices. Down 2 to 5 semitones = bigger. Beyond about 7 down the top is gone,
  unless the recording was made at 96 or 192 kHz: those stay bright an octave lower, so resample from the original rate.
- Bake in at most 0.2 to 0.3 s of room for anything that plays in the middle of action. The engine adds its own, and two rooms are mud.
- 4 variations that differ in the *take* beat 8 that differ in pitch. The game adds ±2 to ±6 % of random pitch on top.

How many variations, by how often it is heard:

| Heard | Variations | Examples |
|---|---|---|
| several times a second | 6 to 8, plus random pitch and volume | steps, coins, small hits |
| every few seconds | 4 to 6 | weapon hits, creature barks |
| once or twice a minute | 2 to 4 | abilities, deaths, doors |
| once a round | 1 or 2 | stingers, boss entrances |

## Loudness

One table, one meaning: **loudest 400 ms of the file, in LUFS**. The usual integrated value does not exist for sounds under 0.4 s. For loops, ambience and music it is the integrated one.

| Kind | LUFS | Kind | LUFS |
|---|---|---|---|
| explosion, the biggest thing | −13.5 | shout of effort, hurt | −23, −21 |
| boss roar | −15 | creature bark | −21 to −23 |
| critical hit, ability hit | −15.5, −16 | swing light, normal, heavy | −27, −25, −23 |
| round won or lost, announcement jingle | −17.5 | step light, heavy | −34, −31 |
| hit heavy, normal | −17, −19 | button, hover | −28, −35 |
| ability starts, boost | −19, −18 | the player's own engine (integrated) | −25 |
| bump, landing | −19 | music (integrated) | −19 to −23 |
| purchase, big reward | −20 | ambience (integrated) | −30 to −33 |
| pick-up, one by one | −23 | pick-up, in streams | −30 |

A mono file means these numbers when it is shared out between two speakers, −3 dB on each; copied to both at full level it is 3 dB louder than its number (`reel.py` and `check.py` do it right).
Engine, boost, bump and single pick-ups are from the trial. The table fits a game with 10 to 30 sounds at once. With one or two at a time (puzzle, cosy) the distance between loud and quiet can shrink to about half: lift steps, buttons and ambience by 4 to 6 dB and
leave the top. True peak stays at or under −1.2 dBFS. The full table with bands, lengths and limits is in `references/loudness-and-delivery.md`; change it for a project in `kinds.json`, not cue by cue.

## Judging without ears

You can measure a sound but not hear it. That finds most faults of craft and none of taste.

| Check | Finds | Misses |
|---|---|---|
| `check.py files` | clicks, silence in front, wrong loudness, hum, one note holding the energy, only bass, sharp treble, twin variations, holes and startling peaks in loops | ugly, boring, wrong material |
| `sheet.py` | a second event in the cut, chopped tails, missing treble, bad alignment | timbre |
| `check.py compare` | why one sound is weaker than another: crest, fall time, bands | whether it should be the same |
| `check.py stack` | nine at once are too loud | whether it is chaos |
| `check.py heard` | which event of a scene is swallowed by engine, ambience and neighbours, and in which band it would have room | whether one *notices* it |
| `ears.py` (CLAP, Whisper) | "sounds like water although it should be fire", speech inside a grunt | anything under 0.5 s, all quality |
| a blind test with a language model that takes audio | a sound that says the wrong thing: a dodge that reads as a blow, a crossbow that reads as steel on steel. Works for short sounds too | quality; whether it annoys |

How to read numbers and pictures, what each complaint of an owner usually means, how to use a film or a game as a reference, and what the models get wrong: `references/checking-without-ears.md`.

## The owner's ears

Say plainly that you cannot hear, and that a sound is finished only when a person has listened. Make that cheap for them:

- One reel of 60 to 120 s, levels as in the game (`reel.py`), and one page: at most ten lines of times, one main question, what you doubt, what you need. Not a folder of 80 files, and not a list of 80 lines.
- Things in the order of the game, once alone and once over the busiest scene.
- Ask questions that can be answered: "Which of the three is the hammer? Which one annoys you after five times? Is anything louder than its importance?"
- Write in the list what you doubt. "The coin is my guess" gets a better answer than silence.
- In the running game, ask again after an hour of play. Tiring is the one fault that shows in no measurement and no reel.

Until then, report "measured and rendered, not yet heard by anybody".

## Decisions and their reasons

- **Loudness in the file, not in the engine.** With 800 files nobody sets 800 faders. All faders at 0 dB means the table above *is* the mix, and one number moves a whole kind.
- **Recipes as code, not a session in an audio editor.** Changing a take, a target or a licence means one new render of everything, and the credits follow from what was really used.
- **Mono for everything that has a place in the world**, stereo for interface, ambience and music. Engines cannot place a stereo file properly.
- **Limiter with a bound.** At most 7 to 9.5 dB of limiting, then rounding like tape, then rather quieter than the target. A squashed hit measures louder and feels smaller.
- **No generated audio.** Our owner wanted the craft of real recordings and had disliked an earlier, computed set. Apart from taste: shops ask about generated content, and bundles many recordings come from forbid using them to train such models.
- **Interface sounds from the world.** A latch, paper and a coin cost no more than a beep and tie the menus to the game.

## Traps

Every line happened to us or in the trial.

| Symptom | Cause | Cure |
|---|---|---|
| The hit feels late although the code is right | silence or a soft start before the hit in the file | cut at 34 dB under the peak; first strong moment at 5 ms (`align='hit'`) |
| The swing sounds after the blow | its loudest moment sits anywhere | fix it at 70 ms in all swings and start the sound 70 ms before contact (`align='peak'`) |
| A dodge or a near miss sounds like being hit | the whoosh was aligned like a hit: its approach is cut off, it begins at its loudest moment | `align='peak'` at 70 to 90 ms, nothing under 250 Hz; only what touches something begins with its peak |
| A spell or a light bow sounds like clashing steel | glass splinters, bare sparks or the latch sit on a hard onset | fire, air or string first; splinters and sparks 50 ms later and 9 dB down |
| A boss's roar comes a second after his mouth opens | a deliberate quiet lead-in nobody was told about | `peak_ms` in the table tells it; write lead-ins into `notes` |
| Explosion is loud and still weak | its body is louder than its crack, 80 ms late | saturate and compress the body, 6 dB under; build the crack from 3 or 4 short transients; measure when the loudest moment is |
| No weight on a laptop | over half of the energy under 150 Hz | shelf −5 dB at 110 Hz, bell +4 dB at 340 Hz, high-pass at 85 |
| Somebody dies twice, a coin falls twice | a second event hidden in the recording | look at the sheet, cut before it |
| A tail ends in chopped scraps | leftovers of the noise reduction, 55 dB down | cut before them, or use less reduction and a longer fade |
| The end of a dying breath is missing | a pitch glide that slows down but keeps the old length | output has to grow, and the fade with it: with the old short fade the recovered end of a long scream swelled up again. Found only by a test that compared lengths |
| Coins in a row become a ringtone, or hurt | one clear note in the energy, sharp ticks at 5 kHz, and the game raising the pitch | choose takes without a common note, round the ticks; the climb ends after five, then a softer set (`recipes-by-kind.md`, rewards) |
| An engine stumbles once per round | a cross-fade puts two rows of strokes over each other | join it on the beat: `cycle()` instead of `bed()` |
| "One take" in a file with ten drops | the tin keeps rattling, it never gets quiet | `takes.py` lists the strikes, `hit=3` cuts one out |
| In the reel the hit is too loud beside the menu, in the game it is not | one channel was copied to both speakers | −3 dB on each side (`place()`). Several of our own first reels had this |
| Steps sound like punches | only impacts, no foot | put heel and roll from a real walk under the surface |
| The loop passes the test and still gasps | silence at both ends, often from mp3 or a last chord that rings out | test the level round the seam as well, not only for clicks |
| A loop as loud as its neighbour by the number, yet inaudible | loudness hides the shape: one has peaks, the other is even | compare the level at 10, 50 and 90 % of the time |
| A quiet fire startles people | one crackle sticks out 20 dB | hold single peaks in quiet loops: crest under 18 dB for embers, up to 22 for an open fire |
| Stereo recording turns thin in mono | the sides cancel each other | take the louder channel when the sum loses more than 4 dB (`soundkit` does) |
| Library sound feels like plastic, or is computed although you promised recordings | it was "designed" by its maker | read the description, search for the recorded thing, use designed ones at most as a third layer |
| The new biggest sound is not the biggest | an old one was already louder | keep the list sorted by loudness and look at it after every addition |
| Two people's downloads vanish from the register | two programs wrote the same file at once | one after the other |
| The licence filter throws out good files | the search for "nc" also hits "lice*nc*e" | whole words only |

## In Unreal 5.9

- 48 kHz WAV, 24 bit for effects and 16 bit for music and ambience, imported without trouble. Whether a sound loops was set on the asset by our import script, from the table; do not rely on marks in the file.
- **Set the panning law before anybody mixes.** Out of the box it is linear (read in the source of 5.9): a mono sound in the middle is 6 dB down on each side, so 3 dB quieter than at the edge, and 3 dB quieter than a stereo file with the same number.
  `PanningMethod=EqualPower` and `MonoChannelUpmixMethod=EqualPower` under `[/Script/Engine.AudioSettings]` in `DefaultEngine.ini` make the table above true. In a mix that is already set, measure before and after.
- Only mono files are placed in the world. We read `radius_m` as the distance at which the sound has faded out, not where it starts to fade.
- Intro and loop of a piece of music join without a gap when both are mixed in one stream or scheduled on the audio clock. Starting the loop from a "finished" event is late by a frame or more. Ours are mixed by a small player of our own.
- Limits on sounds at once, cooldowns, ducking and distance curves are the job of the running mix, see game-voice-lines if you have it.

## The scripts

| Run | What it does |
|---|---|
| `scripts/selftest.py` | proves that everything works on this machine |
| `scripts/fsd50k.py` | search and fetch free recordings, papers included; needs no account |
| `scripts/sources.py` | register of recordings, licence check, credits |
| `scripts/takes.py`, `scripts/sheet.py` | what is in a recording, in numbers and as a picture |
| `scripts/soundkit.py`, `scripts/cues.py` | what recipes are written with: editing tools, and the table of kinds |
| `scripts/example_recipes.py`, `scripts/example_moment.txt` | nine recipes and a scene to copy |
| `scripts/build.py` | render everything |
| `scripts/check.py` | `files`, `loop`, `stack`, `heard`, `compare` |
| `scripts/find_loops.py` | loop points in music, cutting intro and loop |
| `scripts/reel.py` | listening reel for the owner; a scene in which pitch, level and place may move |
| `scripts/ears.py` | optional second opinion by two listening models; needs torch and transformers |

All scripts were run on Windows with Python 3.12 on test signals, most of them also on real recordings and on our finished library. Other systems are untried.
