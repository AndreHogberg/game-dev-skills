---
name: game-voice-lines
description: Voices for a game and the sound mix while it runs. Use it to cast, write, generate, clean, check and trigger announcers, commentators, heroes, shopkeepers, bosses, radio voices and subtitles, with cost, licence and shop rules for AI speech, and for ducking, priorities, voice limits, distance and measuring the finished mix, in any engine. Also when the owner says "give them voices", "I can't understand what he says", "too much echo", "she repeats herself", "they talk over each other", "I never hear the warning", "that sound plays twice", "the fight drowns everything". Recording and designing effects, ambience and music files belongs to game-sound-design.
---

# Voice lines, and the mix they live in

Two jobs in one skill: making speech files, and deciding at run time who is heard. They belong together, because most
complaints about voices ("I can't understand him", "he never shuts up") are half a file problem and half a rules problem.

This comes from one production: 25 speakers, 430 lines, 18 minutes of generated speech, played in Unreal 5.9 in a loud arena
game seen from above. What is a measurement is given as one. The owner heard the auditions and reels, then played, and corrected the
announcer twice: first his effects, then his acting. **Nobody has yet played for hours and judged how fast the lines tire**, so everything about
repetition is calculation and judgement, not proof.

## What good looks like

- With closed eyes one knows who speaks and what has just happened, over the loudest moment of the game.
- The first two or three words carry the news, the rest the character.
- One voice at a time. A line that would come too late does not come.
- After an hour one has heard new lines, and no line was ever wrong ("You came second" to the one who came fifth).
- Nobody talks over the moment everybody waited for (the last blow, the finish line).
- With the sound off, the subtitles tell the same, word for word, and vanish with the voice.
- The owner chose the voices from samples before anything was produced, and there is a paper trail for the licence.

## The way

Work in this order. The steps 1 to 4 cost cents, step 5 costs dollars, and each step finds faults that would be dearer in the next.

**1. Three questions, then roles and moments.** Ask the owner: will the game be sold, may the voices be generated, which languages? The answers decide
about service, plan and declaration, and some speech cannot be made legal afterwards (see *rights*). Then list who speaks and for which moments of the game (a *cue*: `lap`, `crash`, `shop_greet`). For each cue:
how often per hour, how important (0 to 100), what must be true when it fires, and whether somebody comes to harm who misses it (*urgent*). Give facts to one voice only, usually the
announcer or the radio; everybody else is colour. Our size: announcer 48 cues and 84 lines, a playable character 10 cues and
17 lines, a shopkeeper 6 and 11, a boss 5 and 7.

**2. Cast with samples.** Write one test text of 25 to 40 words that goes through the moods the role needs, let 8 to 10 voices
say it, and give the owner one reel with a time list: `scripts/cast_reel.py voices`. Ten voices cost under 20 cents. Then, for each
character with the voice you would take, the same three moments (chosen, triumph, defeat): `cast_reel.py cast`. **Play them dry, and
once over the loudest scene** (`--bed loud.wav` puts both into the reel). We sent the announcer's auditions with a big hall on them. Alone, in a quiet room, that sounded
magnificent and nobody objected; the complaint came when 73 lines were done. Name your favourite and why, and ask closed questions: "Which two
would you keep? Which one must go? Who is too similar?" **Cast the direction together with the voice:** the same five lines (a title, a start, a first success, the climax, a
victory) in two or three ways, over a real fight and once without. Fifteen lines cost under 10 cents, and our second correction would have been found here. Ours did not answer the open question at all; we said "if I hear
nothing I take this one" and went on, which is fair as long as a change stays cheap. A rule of thumb for voices that meet: a third
apart in pitch, or a clearly different pace.

**3. Write all lines in one file**, with the format in the head of `scripts/voicelib.py`. Median 5 words, 12 to 13 at most, news first,
twist second. Frequent cues get 3 to 4 takes, rare ones 1; the most frequent cue gets no joke at all. "Last lap" and "one more lap" are two facts and therefore two cues. Read `references/writing-lines.md` before writing: it holds the rules
against tiring and the trap of lines that state a fact. Then `scripts/check_script.py`.

**4. Try the rules without the engine.** Read section 3 of `references/mix-in-engine.md` first: the values for the table and the rules between the lines are there. `scripts/director.py` plays
game moments through such a table and prints what would be said, which important line is lost and how often each take is heard per hour. Without a list of real moments, describe one round
(`hour.json`) and it draws an evening by lot. This is the cheapest moment to notice that a cue fires forty
times an hour and has two takes, or that two people want to speak at the start of every round.

**5. Produce.** Dry run and price to the owner, then one speaker, listen, test over noise, then the rest:

```
python scripts/make_lines.py lines.json --out voice --tts tts.json --ear-python EAR/python --dry-run
python scripts/make_lines.py lines.json --out voice --tts tts.json --ear-python EAR/python --speaker announcer
```

It buys one take per line, lets a local speech recogniser write down what it hears, repairs doubled phrases by cutting, buys
again only what is still wrong, treats every voice with its own effects and one loudness, and writes a manifest. To try all of it
before spending anything, start `scripts/fake_tts.py`. Works the same with a human actor: put the recordings in `voice/takes/`
and leave `--tts` out. No recogniser on the machine: `--no-ear` finishes the files and says in the manifest that nobody has checked them; pass that sentence on. Settings, cost and prompts: `references/generating-and-licences.md`.

**6. Check by machine, then by ear.**

| Check | Script | Finds | Misses |
|---|---|---|---|
| Files | `check_lines.py` | missing, silence, holes, level, clipping, wrong or doubled words | acting, wrong stress, mispronounced names |
| Over noise | `over_the_noise.py` | effects that eat the words, voices that vanish in a fight; `--must` shows every warning at every level | whether it is pleasant |
| Repetition | `director.py` | takes heard too often, lines that never get a turn | whether a joke is good twice |
| In the game | `check_mix.py`, `sound_log.py` | loudness, speech against the rest, doubled, missing and late sounds | taste |

**A second ear for the acting.** Some models can hear sound files (we used a Gemini model through its command line; one minute of reel took it about four minutes). Give it the
reel in game loudness under a neutral name, tell it to stop if it cannot really hear, and ask: write down the lines with their seconds; breathy, seductive or full-chested; which lines are
weakest; which words get lost under what; one thing to change. The written-down lines prove that it heard. Without being told of the owner's complaint, it confirmed that our second announcer no longer sounded
breathless and named two flat lines and four words buried under blows, which no number had shown. It does not replace the owner's ear; it saves them the obvious ones.

Read every line the recogniser disagrees with; most are harmless ("Kneel!" becomes "Neil."). Then the owner's ear: the finished
lines of one speaker over a fight, two minutes at most, with a time list (`cast_reel.py cast --takes 3 --bed`). What to do with the answers:
`references/treating-and-checking.md`.

**7. Bring it into the game** with the rest of `references/mix-in-engine.md`: two mouths, priorities, urgent calls, shuffled takes, ducking, subtitles
that end with the voice, everything loaded beforehand.

**8. Record the finished mix from inside the game**, measure it, let the recogniser listen to it, and read the log of started sounds. Our
worst faults (two death cries per kill, a bell that never rang) were found in the log, not by listening.

## The correction that counted

The first announcer had pitch −2.5 semitones, an octave doubled below, a bass shelf of +4 dB and a cathedral of reverb. The owner:
too much reverb and effects, one can barely make him out. Afterwards we measured both versions of the same 83 takes:

| Understood by the recogniser | alone | as loud as a fight with music | 6 dB below it |
|---|---|---|---|
| first version | 60 % | 18 % | 4 % |
| second version, close and dry | 98 % | 89 % | 76 % |

Then we changed one step at a time: the hall costs 40 points, lowering by 2.5 semitones instead of 1 costs 13, leaving out the compressor 8. The octave
layer, a small room and the well-known lift at 3 kHz change nothing that can be measured (table in `references/treating-and-checking.md`). Three lessons:

- **Character comes from the casting and the acting, not from effects.** The second version is the voice nearly as it was recorded, one semitone
  lower, with a small room 27 dB below it. In the game speech gets no reverb and no filter at all: the room tail fills the gaps between
  syllables, and those gaps are what the ear uses to separate words.
- **The machine would have caught it before the owner did.** `over_the_noise.py` takes minutes. Run it on the first speaker, before the
  other lines are bought or treated.
- **Keep takes and treatment apart.** The correction of all 25 voices cost nothing, because only the effects were run again
  (`make_lines.py --remix`). Never keep only the treated file.

**Deep and clear do go together, with the right tool.** What costs the words is the ordinary pitch shifter, which smears consonants; distortion, bass, an octave
below and a growl cost next to nothing. A boss at −4.5 semitones was understood in 2 of 7 lines, alone, without any fight. Lowered by 8 semitones with the chain step
`deeper`, which slows the vocal folds and leaves the consonants alone, it was 7 of 7, and he sounds larger than before. A friendly giant at −3.2 went from 50 to 88 % in the
fight at the same pitch. Both cost nothing but a new run over the stored takes.

## The second correction: weak

Then the owner played. The effects were praised, the announcer was "weak, out of breath and seducing at the same time". The words were clear; the acting was wrong. The
direction in front of all his lines said "quietly, dry, amused, slow". The service did exactly that, and the close, dry mix made every breath audible.

| | whispered frames | energy 150 to 800 Hz |
|---|---|---|
| quiet direction | 40 % | 16 % |
| "arena master, full chest voice, firm", same voice | 13 to 20 % | about 60 % |

- **"Close and dry" is a wish for the recording, never for the acting.** Whoever has to be heard over a game needs a direction with *projection* in it: full chest voice, addressing a crowd, firm.
  "Quietly", "whispers", "breathless", "languid" make a weak line, however clear it looks in a quiet room. For one or two characters that is their nature: leave them, and give them no news.
- **Not everything is shouted.** Sort the lines into three or four levels (full power, calling, firm, calm) and direct each level. Otherwise the climax has nowhere to go.
- `scripts/strength.py` gives the two numbers per file. Use them as a gate for takes: at most about 25 % whispered, at least about 50 % chest. Two tries per line, then list what is left instead of buying on.

## Decisions and their reasons

- **Generated speech or actors.** Generated: 430 lines within hours for a few dollars, any line can be changed next week. Actors: better
  acting in long scenes, no disclosure in the shops, rights settled by a contract. The method here fits both; barks and announcers suit
  generated speech, dialogue scenes were never tried by us.
- **One take first, not three.** 84 % of our lines were right at the first attempt, and another 11 % could be repaired by cutting. Three takes
  of everything would have doubled the bill for nothing.
- **Judge takes by transcript, then by pace.** Of several takes with the right words we take the one of median length: the outliers are
  rushed or drawl. The owner's wish overrules the machine (`"choose"` in the script file).
- **One loudness for everybody in the file, differences in the game.** Speech parts at −19 dBFS RMS. A shout and a whisper equally loud sounds odd
  only on paper; the engine decides who is louder, and it can only do that when it knows what it gets.
- **Ducking instead of loud voices.** The announcer pushes music and effects down by 7 to 8 dB. Turning him up instead makes him
  a shout and costs headroom.
- **The text shown is the text spoken.** Subtitles come from the manifest, not from the script, so a line that was cut or changed cannot differ.

## Before it is sold: rights and declarations

As of December 2026, from the sources in `references/generating-and-licences.md`. Terms change; look again on the day you buy and
keep a copy of the terms with the date. This is not legal advice.

- **Ask before the first request: is this for friends, or will it be sold?** With us the question got lost under the samples and was
  still open at the end.
- **Speech made on a free plan may not be sold**, not even after subscribing later. Pay first, then generate.
- **Through a reseller or router it is not clear** whose commercial licence you hold. Get it in writing or buy directly from the maker.
- **Steam** asks in its content survey about content made with AI that players get to hear, speech included, and shows the answer on
  the store page. **itch.io** has an AI disclosure on the project page. For assets and soundtracks it is required, and leaving it out can cost the listing; games are asked to
  say it in their description. Declare it from the start in both.
- **Only stock voices or voices with written consent.** Never a voice "like" a known person, and no cloned colleague without a signature.
- Tell the owner before production, in one sentence, that the voices are generated and will be declared as such. It is their name on the page.

## Traps

| Symptom | Cause | Cure |
|---|---|---|
| "I can't understand him" | big room, voice lowered with a pitch shifter, no compressor | those three, in that order; test over noise; then a lift where words live for voices that are dull by nature |
| A warning is never heard, though it was asked for | it waited politely until a "Reloading!" was over, and by then it was stale | mark it *urgent*: it may cut short what somebody else is saying |
| "He sounds weak", "out of breath" | the direction asks for quiet | new direction and new takes; no effect repairs it |
| A giant nobody understands | the pitch shifter | chain step `deeper` instead of `pitch` |
| Laughter over the words, a thick accent | the direction for the whole character says "laughing, thick accent" | "light accent, clear words", and the laugh as a tag before or after the sentence |
| "Beep beep!" comes out four times | services like to say one- to three-word lines twice, or five times | cut one phrase between two pauses (`make_lines.py` does it); buying again often doubles again. A recogniser may tidy the repeats away and write the words once, so the scripts also compare the length with the number of words |
| It is said twice and no check says so | the recogniser writes a repeated line down once | compare the length with the usual pace as well (`check_lines.py` does) |
| "The market is open" in the middle of a fight | the line waited in the queue while the game went on | a line belongs to the scene it was asked in and is dropped with it; only news may be told one scene later |
| In the reel everything sat right, in the game voices and blows are too soft | the engine plays mono files 3 to 6 dB below stereo ones, the reel did not | measure with test tones, see `references/mix-in-engine.md`, section 8 |
| A line is a lie | it states a place, a number or "last" and sits in a general pool | own cue per fact; general pools hold opinions only |
| Announcer talks over the winning blow | his line reacts to the news, the picture is still in slow motion | lines wait for the picture; nothing starts during the blow, a running line fades in 0.25 s |
| First lines of the first match are missing | their files were still loading | load everything at program start; important lines wait up to 1.5 s for their file, chatter does not |
| Two cries at one death | hurt and death both fire on the last hit (125 of 381 kills) | the hurt cry waits 0.05 s and is dropped if the hit killed |
| The bell rings twice, or once at half volume and hollow | two systems both play it, or two players went out in one step | one owner per sound; the same unplaced sound only once within 0.04 s |
| A sound is missing in one case only | it hung on a condition that is usually true ("when monsters are left") | hang it on the event itself; count events against sounds with `sound_log.py` |
| The boss dies without a sound, but only in a crowd | the voice limit also counted voices that were fading out, and only the interface was allowed past it | important sounds get a reserve above the limit; the count "no voice free" must be 0 for them |
| Loops hum on forever, sounds stay behind | a `//` comment put into the middle of a long line swallowed the rest of it; it compiled | comments on their own line; after a change, look at the count of running loops |
| Only 32 sounds play whatever you set | the engine has its own limit | see `references/unreal.md`; ask the device for its number and log it |
| Recording has holes | the machine was at 100 % load | not a game fault; repeat on a quiet machine before searching |
| A measurement does not change after the fix | the old recording was read | check date and cue count of the file; delete recordings before each round |
| "41" is reported as wrong for "forty-one" | the recogniser writes digits | compare after turning numbers into words (`voicelib.words`) |

## Which file for what

| Read | When |
|---|---|
| `references/writing-lines.md` | before writing or judging lines |
| `references/generating-and-licences.md` | before buying: settings, directions, cost formula, terms with links, shop declarations |
| `references/treating-and-checking.md` | effect chains per kind of voice, deep voices, how takes are chosen, what the owner is asked |
| `references/mix-in-engine.md` | when building or repairing anything that plays sound in a running game, in any engine |
| `references/unreal.md` | the same in Unreal 5.9: import, submixes, limits, recording |

| Run | What it does |
|---|---|
| `scripts/check_script.py` | cost, length, facts, repetition in the text file |
| `scripts/cast_reel.py` | reels for the owner, with `--bed` also over the loud scene |
| `scripts/speak.py` | one line from a paid service, any service, with a spending limit |
| `scripts/make_lines.py` | the whole production; `--dry-run`, `--remix`, `--dry`, `--no-ear` |
| `scripts/check_lines.py` | finished files |
| `scripts/over_the_noise.py` | understood in a loud game? |
| `scripts/director.py` | the speaking rules as a readable model; draws an hour of play by lot |
| `scripts/check_mix.py` | a recording of the running game |
| `scripts/sound_log.py` | doubled, missing, late sounds in a log |
| `scripts/hear.py` | what a recogniser hears in any file |
| `scripts/strength.py` | breath and chest of takes, for choosing voices, directions and takes |
| `scripts/deepvoice.py` | deeper, larger, rougher without losing words; also as chain steps |
| `scripts/fake_tts.py` | a free stand-in for the paid service |

They need Python 3.10 or newer: `pip install numpy scipy soundfile pedalboard pyloudnorm`, and for the recogniser `pip install torch transformers scipy soundfile` (plus 290 MB for the model),
best in an environment of its own (`--ear-python`), which avoids most version quarrels. Ask before installing into an environment that others use. Every script was run once
on made-up lines on Windows; other systems and other languages than English are untried.
