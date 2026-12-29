# Loops, ambience and music

## A loop without a seam

Do not repair seams, make loops that have none.

1. **Mix on a circle** (`loopmix(length, ...)`). What rings past the end continues at the start. All single events may lie anywhere, even across the end.
2. **Steady layers are made circular first** (`bed(stem, a, b, length=...)`): the end is cross-faded into the beginning with equal power, 1 to 4 s long. Short fades on wind and water are heard as a dent.
3. **Anything with a memory** (filter, compressor, room) has to run on the circle, or it starts from silence and makes a click at the seam. `L(loop, fo=0, hpf=..., drive=...)` does that by itself;
   over a whole mix use `wrap(x, fn)`: several passes, a middle one is kept.
4. **Mastering the same way.** `build.py` limits three copies in a row and keeps the middle.

Mark layers that are already loops with `fo=0`; otherwise the tool puts a short fade at both ends, and there is your gap. Such a layer has to be as long as the whole loop or fit into it a whole number of times; `loopmix` refuses the rest.

The check (`check.py loop`) is a net with wide meshes. On 28 finished loops it raised a false alarm at 0.3 % of places, but of planted jumps as big as the sound itself it found only two thirds; crackling, bright material
hides them. It looks for two faults, because each one passes the test for the other: a click, and a hole in the level (silence at both ends joins perfectly).

Loops that belong together (a whirl and the fire that joins it) get the same length to the sample, or one is a whole multiple of the other. Then they can start together and stay together.

mp3 and other packed formats add silence at both ends. Never cut a loop from an mp3 by its full length, and deliver loops as WAV.

## Loops with a beat: engines, clockwork, trains

A cross-fade of 2 s over a motor lays two rows of strokes over each other. If they happen to fall together, luck; if not, the engine stumbles or doubles its speed once per round. On a sewing machine and a small boat engine the beat
sank by 5 to 15 dB inside the fade of `bed()`. `cycle(stem, a, b, length)` looks for two places where strokes and waveform are the same and joins them there within 30 ms; the missing 3 % at most are made up by tape speed. There it was 1 to 6 dB.

- `tell=True` prints how alike the two places are, for the beats and for the waveform. One of the two over 0.6 is a good join. Both under 0.4: another stretch or another length, unless it is a whirr without strokes, where it does not matter.
- Pitch first (`st=` in `cycle`), then the loop. Give all layers of one engine the same length, then the whole engine is one loop.
- Take 3 to 6 s. Shorter ones are recognised by one odd stroke that keeps coming back.
- In the game one loop per speed: pitch by at most 4 semitones, then cross-fade with equal power to the next one. In a reel, `st=0:-2,2.3:3` lets it rev up.
- A machine that cannot hold its speed in the recording cannot be saved by any join. Look at it first: `sheet.py`, 4 s, strokes at even distances.

## Ambience

Two parts: a bed that never draws attention, and single events that the game scatters.

- **Bed:** stereo, 60 to 120 s, −30 to −33 LUFS integrated, 8 to 17 layers. Build from far to near: air or room tone; wind with movement; one thing that belongs only to this place; two or three faint landmarks.
- **No stereo recording?** Never copy one mono clip to both sides, or shift it by some milliseconds: it sits in the middle of the head, or turns hollow on a phone. Take several clips of the same sort of place and give left and right
  different pieces of them: `loopmix(n, L(scatter(C, n, 1), fo=0, pan=-.75), L(scatter(C, n, 2), fo=0, pan=.75), ...)`. `scatter` lays pieces of 2.5 to 4.5 s over each other in random order, so a minute can be made of 25 s of material: things come back, but not in a rhythm.
  Low things (rumble, room tone) stay in the middle. Voices from a street clip: check for words.
- **Events apart from the bed.** A crow that calls every 90 s in the same place gives the loop away. Keep what is recognisable (bell, dog, thunder, passing train) as single cues, 2 to 7 s, −24 to −33 LUFS, and let the game play one every 20 to 60 s from a random direction.
- **Loops with a place** (fire, fountain, generator): mono, 8 to 30 s, −27 to −34 LUFS, radius 6 to 18 m. If five of the same stand in one picture, start each at another position in the file or give them different lengths.
- **Far away** means less treble and more echo than sound: low-pass at 1.3 to 2.5 kHz, high-pass at 180, room at −3 dB against −7 dB of the dry sound. Turning it down alone gives a small thing nearby.
- **Wind that is audible as wind on small speakers** lives between 300 Hz and 2 kHz. Recordings of wind on a microphone are only rumble; take trees, reeds, keyholes.
- **Air under everything.** If a bed has nothing above 2 kHz it sounds as if under water. Listening models say so, too.
- **Hold single peaks** in quiet loops: crest under 18 dB for embers and air, up to 22 for an open fire (`check.py` speaks up at 25). `drive=` on the layer rounds them: every dB takes about 0.8 dB of crest. A raw recording of a camp fire had 35 dB, so 16 dB of drive brought it to 22; from there on listen whether it still crackles. A pop that stands out startles people.
- Compare two beds by the level at 10, 50 and 90 % of the time (`check.py compare`), not by loudness alone.
- Changes of place: let both beds fade over 1.5 to 3 s with equal power.

## Music from existing pieces

**Choose** by the loudness over time (`find_loops.py shape`): for a loop, a stretch of 60 to 150 s without a big drop is wanted; a piece that is only build-up is a trailer, not a loop.

**Find the loop points.** `find_loops.py find piece.wav --min 60` looks for two places where the same three seconds of music come back, and prints the most alike first. The sign of a true repeat is that
several lines show the same length. The likeness itself says little: in four finished pieces whose repeats we knew, the true ones scored 0.63 to 0.97 for the sound picture and only 0.2 to 0.85 for the waveform. With a waveform likeness under about 0.5 the end can be
off by 50 ms, which a drum makes audible. Give the tempo (`--bpm 90`), and the last column moves the end to a whole number of beats; that was right to the millisecond. Start on a bar line, after the intro.

**No true repeat?** Then let the piece ring out and start again under its last chord, or use it without a loop and pause for a minute. Silence is better than a bad join, and players welcome it.

**Intro and loop:** `find_loops.py cut` writes both with one common gain. Two gains make a step at the join. The engine has to start the loop on the sample at which the intro ends.

**Points of entry.** For music that changes with the game, write down the bar lines at which another piece may begin, for instance every 16 bars, as `entry_points_s`, and the tempo as `bpm`. Give these to whoever writes the player.

**Stems** (drums apart from strings) must have the same length to the sample, start together and only change in volume. They need their own check when both are full.

**Room for everything else:** −19 to −23 LUFS integrated; an equaliser dip of 1.5 dB at 2.8 kHz leaves space for voices and hits. Bass under 40 Hz can go.

**Keys.** Jingles and pieces that meet should share a key or lie a fifth apart. Shifting a piece by 1 or 2 semitones is allowed under CC BY and royalty-free terms, and hardly heard.

**Rights.** Say in the credits that it was changed. Pieces everybody knows from videos save nothing: they make a game look cheap.

## Traps

| Symptom | Cause | Cure |
|---|---|---|
| Click once per round although the file is right | the engine's packed format or a loop that is restarted by code | test the WAV in a player that repeats it; if fine there, look at the engine |
| Half a second of nothing at the seam, the seam test is happy | silent start of an mp3, or a ringing last chord, on both sides | measure the level near the seam; cut 0.5 s further in |
| Loop hums as a chord | the crossfade joined two pitches | take the join in a noisy part, or shorten the fade |
| Bed gets louder and quieter every 20 s | one layer is too short and its own fade is heard | longer source, or a second one of another length |
| Music jumps in volume when the fight starts | intro and loop were levelled apart | one gain for both |
| "We hear that crow again" | event in the bed | take it out, make it a cue |
