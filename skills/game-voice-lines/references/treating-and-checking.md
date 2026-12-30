# Treating voices, choosing takes, asking the owner

## Effects that keep the words

A chain is a list of steps in the script file (`"chain"`, see the head of `scripts/voicelib.py`). Start from this one, and leave it alone unless the character needs more:

```
[["highpass", 70], ["compressor", -24, 3, 8, 160], ["lowshelf", 140, 1.5], ["peak", 300, -2, 0.9], ["peak", 3200, 3, 0.8], ["highshelf", 8000, 1.5], ["room", 0.3, 0.045, 20, 250]]
```

| Step | Why |
|---|---|
| high-pass 55 to 70 Hz | rumble costs level and is never heard |
| compressor 3:1, 8 ms, 150 ms | a whispered end of a sentence survives the fight |
| small lifts and cuts (−2 dB at 300 Hz, +3 dB at 3.2 kHz) | taste: less boxy, a little closer. They do **not** make words clearer, see below |
| room amount .045 | a voice completely without a room sounds pasted on; that much is felt and not heard |

### What each step costs

We changed one thing at a time on the same 83 announcer takes, all brought to the same loudness, over a fight with music. Share of lines the recogniser understood; differences under 5 points are chance.

| Version | as loud as the fight | 6 dB below |
|---|---|---|
| **the chain above** | **88 %** | **63 %** |
| without the small room | 88 | 63 |
| without the lifts and cuts | 87 | 67 |
| not lowered at all | 90 | 73 |
| without the compressor | 80 | 55 |
| no treatment at all | 82 | 58 |
| octave below mixed in at .16 | 87 | 59 |
| room amount .10 | 87 | 61 |
| room amount .20 | 83 | 53 |
| lowered by 2.5 semitones instead of 1 | 75 | 51 |
| lowered by 4.5 semitones | 54 | 12 |
| **large hall, amount .36** | **48** | **22** |

So: the hall first, the pitch shifter second, nothing else comes near. If a voice should be deeper, cast a deeper one, or lower it with the tool of the next section.

That was a quiet, close voice at moderate compression. Later, with 84 strongly spoken takes, we pushed further, 6 dB below a fight with music:

| Version | understood | chest 150 to 800 Hz |
|---|---|---|
| compressor 3:1 from −20 dB, +1.5 dB at 2.7 kHz | 72 % | 62 % |
| 5:1 from −26 dB, +4 dB at 2.7 kHz | 84 % | 53 % |
| **6:1 from −30 dB, +4 dB at 2.7 kHz, +5 dB at 330 Hz** | **82 %** | **61 %** |

The hard compressor lifts the consonants and word ends out of the noise. It needs takes without breaths: gate them out first (everything 24 dB below the loudest part goes, except 55 ms before and 90 ms
after a word), otherwise it lifts those too. The presence alone makes a voice thin, so give back as much chest.

An equaliser does nothing for a voice that is clear already, and a good deal for a dull one: a languid nobleman (−3 dB below 250 Hz, +6 dB at 1.7 kHz) went from 56 to 71 % at the loudness of the fight,
a preacher behind a mask (−4 dB below 300 Hz, +7 dB at 2.6 kHz) from 63 to 79 %.

### Deep voices that keep their words

A pitch shifter moves pitch, resonances and consonants together. We took a boss apart step by step: distortion, bass, small hall, growl, each alone cost no line; the pitch shifter alone lost most of them.
`scripts/deepvoice.py` moves one thing at a time, and is there as chain steps:

| Step | What moves | How far |
|---|---|---|
| `["deeper", -3, 0]` | how fast the vocal folds beat; the second number is roughness | down to −10 no line of ours was lost |
| `["throat", -2]` | the resonances, that is the size of the body | −2 costs nothing, from −3 on "Lie down" became "My done" |
| `["growl", 0.4]` | every second beat weaker: an octave below, and age | 0.4 |

The boss: `deeper -8, 0.4`, `throat -2`, `growl 0.4`, `drive 4`, very little room. Measured pitch 133 → 66 Hz, understood alone 2 → 7 of 7 lines, as loud as the fight 1 → 18 of 28.
A gentle giant at −3.2: 50 → 88 % at the same pitch, by exchanging the one step. Use them on dry, single voices only, before any room.

Then the character, one thing per voice:

| Wanted | Steps that worked | Limit |
|---|---|---|
| bigger, older | `deeper` −1 to −4 | with the ordinary `pitch` every semitone costs words, and no filter brings them back |
| giant, monster | `deeper` −6 to −8, `throat` −2, `growl` .4, `drive` 2 to 4 | test over noise; a slow voice needs slow lines |
| small, imp, robot child | `pitch` +3 to +4 | above, it is a joke |
| helmet, mask, tin | `cavity` 3 to 8 ms, feedback .3 to .55, mix .2 to .4, `peak` 700 to 900 +5 | two cavities at most |
| radio, intercom | `highpass` 300, `lowpass` 3400, `drive` 4 | our helmets were close to this; a real radio voice is untried |
| ghost, spirit | `layer` ±3 to 7 semitones at .08 to .18, 10 to 60 ms late, `room` amount .10 to .20 | the most dangerous one: check over noise |
| hoarse | `drive` 3 to 4 and `gain` −2 to −3 after it | |

Amount of room for everybody else: .05 to .10. The first version had .36 for the announcer, and that was most of the complaint.

The room belongs neither in the file nor in the game: if the engine adds its own reverb to speech, the two add up. Leave speech out of the reverb send.

## How a take is chosen

`make_lines.py` goes through these steps for every line:

1. Buy one take. The recogniser writes down what it hears; the texts are compared letter by letter without punctuation, numbers as words. From .93 a take is right.
2. Is it wrong, the take is split at pauses of 0.28 s and longer, and every version with one phrase left out is heard again. That repairs "Go go go! Go go go!".
3. Still wrong: another take with another seed, up to `--takes`.
4. Among the takes with the best words: untouched before cut, then the one nearest to the median length.
5. Is acting the point, `scripts/strength.py` over the takes: breath at most about 25 %, chest at least about 50 %, as a gate or for choosing between two takes with the right words. Treat all takes the same before comparing.
6. Everything that stays under .93 is listed as LISTEN. In our 430 lines these were 14, and all were harmless on reading: homophones ("Kneel" / "Neil"), "Hah" / "Ha", "Re-forged".

**Without a recogniser** (`--no-ear`) steps 1 to 4 become: buy one take, take it. Only a line far too long for its words is noticed. In our production one line in six was wrong at the first attempt, so such files are for trying out the game;
the manifest carries `"checked": false` until a later run has listened.

The recogniser is a small English model (Whisper base.en). It does not know invented names, and it is *helpful*: it writes what was probably meant. So a slurred but guessable word passes. It
hears no wrong stress, no wrong mood, and on silence it invents "Thank you." or "you". And it tidies up: "The ring is closing", spoken three times in a row, was written down once. Only the length gave it away (5.9 s for
four words). `check_lines.py` therefore also looks at the pace; believe it.

**The ear has the last word.** If the owner prefers another take: `"choose": {"announcer.last_lap.2": "last_lap_02_t3"}` in the script file, then `--remix`.

## Human recordings

The same script without `--tts`. Name the files `voice/takes/<speaker>/<cue>_<nn>_t<k>.wav`. Ask the actor for three takes in a row of every line, a second of silence between, always the same
distance to the microphone, in a room with curtains rather than in a big one: a room that is in the recording cannot be taken out.

## Over the noise

`over_the_noise.py` mixes the lines with a bed: record 30 to 60 s of the loudest scene without speech, add the music. Three levels say enough:

- **+6 dB** (speech above the rest, what ducking should give you): nearly everything should be understood.
- **0 dB** (just as loud): the announcer about 9 of 10.
- **−6 dB** (somebody shouting while everything explodes): 6 to 7 of 10 for the announcer; colour lines may fail.

**What nobody may miss is judged line by line, not in percent:** `--must "danger,order_*"` shows every warning at every level. One that is lost at 0 dB gets other words or a longer beginning ("Grenade! Get down!" instead of "Down!").
What the effects cost shows in a second folder: `make_lines.py --dry voice/dry`, then `--against voice/dry`. Reckon with 2 s per line and level.

Compare speakers and versions with each other; do not take the percentages as what a player understands. A player knows the game's words, but also has their hands full.

## The owner's ear

- **What to send:** one MP3 per question, at most two minutes, with a time list. Always once dry and once over the loudest scene; `cast_reel.py` with `--bed` makes exactly that.
- **What to ask:** "At 0:14 and 0:31 it is the same line in two versions, which one?" People who are not sound engineers answer that quickly and surely. "How do you like the voices?" brings "good".
- **How to read the answer:** they name the symptom in their own words ("echo", "effects", "far away", "too much"). Take it seriously for *all* voices, not only for the one they named. After "too much reverb on the
  announcer" we lowered it for the whole cast, the effects and the engine. The complaint has not come back; but the owner has not played a long evening with it either.
- **Then in the game.** A reel says whether a voice is good; only the game says whether it is too often, too late or in the way. Write honestly which of the two they have heard.

## Files for the engine

48 kHz, 16 bit; one channel for everybody who stands somewhere (engines place mono sounds, stereo ones often stay in the middle of the head), two only for the announcer. No silence before the first word: 30 ms, so
that a trigger is a trigger. `speech_seconds` in the manifest is the length of the words without the tail; subtitles and queues use that number, not the length of the file.
