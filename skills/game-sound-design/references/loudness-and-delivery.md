# Loudness per kind, names, and what goes to the engine

## The full table

Measured on 830 finished files of one action game. M = loudest 400 ms, I = integrated, both LUFS. "Files" = variations per cue, usual value and range. "Seconds" = median, in brackets the middle 80 %.
Bands = share of energy (%) under 80 Hz / 80 to 250 / 250 to 1k / 1k to 4k / over 4k, averaged. "Layers" = recordings per file. The names are those of `scripts/cues.py`.

| Kind | Target | Files | Seconds | Bands | Layers |
|---|---|---|---|---|---|
| `swing_light` | −27 M | 6 | 0.20 | 0 / 0 / 8 / 31 / 61 | 3 |
| `swing` | −25 M | 6 (4 to 6) | 0.37 (0.28 to 0.56) | 7 / 11 / 39 / 39 / 4 | 4 |
| `swing_heavy` | −23 M | 5 | 0.58 (0.29 to 0.74) | 11 / 34 / 37 / 17 / 2 | 4 |
| `hit` | −19 M | 4 (4 to 6) | 0.43 (0.21 to 0.75) | 16 / 13 / 15 / 37 / 18 | 4 |
| `hit_heavy` | −17 M | 4 (3 to 5) | 0.91 (0.48 to 1.94) | 28 / 18 / 25 / 21 / 8 | 4 |
| `hit_crit` | −15.5 M | 4 | 0.66 (0.55 to 0.78) | 36 / 33 / 12 / 12 / 8 | 6 |
| `shot` (thrown, released) | −22 M | 4 (4 to 5) | 0.59 (0.45 to 0.71) | 8 / 13 / 38 / 31 / 10 | 4 |
| `cast` (an ability starts) | −19 M | 2 (2 to 4) | 1.17 (0.72 to 2.56) | 18 / 20 / 29 / 24 / 9 | 5 |
| `impact` (an ability arrives) | −16 M | 3 (2 to 5) | 0.99 (0.44 to 1.59) | 6 / 13 / 20 / 33 / 28 | 6 |
| `blast` | −13.5 M | 3 (3 to 4) | 1.81 (1.35 to 2.23) | 25 / 15 / 28 / 26 / 6 | 7 |
| `power_loop` | −20 to −29 I | 1 | 4 (3 to 13) | 21 / 38 / 25 / 15 / 2 | 5 |
| `step_light` | −34 M | 6 | 0.23 (0.20 to 0.43) | 10 / 30 / 37 / 19 / 4 | 5 |
| `step_heavy` | −31 M | 6 | 0.32 (0.31 to 0.42) | 17 / 26 / 34 / 16 / 6 | 7 |
| `cloth` (gear, weapon drawn) | −29 to −26 M | 4 (3 to 5) | 0.57 (0.38 to 1.14) | 5 / 11 / 36 / 25 / 23 | 3 |
| `fall` (a body, a crate) | −22 M | 4 | 1.11 (0.74 to 1.36) | 18 / 21 / 19 / 23 / 19 | 5 |
| `effort`, `pain` | −23, −21 M | 4 | 0.40 (0.20 to 0.75) | 0 / 15 / 52 / 31 / 2 | 1 |
| `death`, triumph | −19, −20 M | 1 | 1.93 (1.0 to 2.65) | 0 / 8 / 49 / 41 / 2 | 1 |
| `creature` | −21 to −23 M | 4 (2 to 6) | 0.65 (0.40 to 1.74) | 5 / 17 / 46 / 25 / 8 | 3 |
| `creature_big` | −18 M | 3 (2 to 4) | 1.32 (0.86 to 3.2) | 18 / 33 / 33 / 13 / 2 | 4 |
| `boss` | −15 M (−12 to −20) | 3 (1 to 4) | 1.77 (0.9 to 6) | 14 / 26 / 44 / 15 / 1 | 3 |
| `ui_tiny` | −35 M | 4 | 0.32 | 0 / 4 / 10 / 34 / 52 | 2 |
| `ui`, `ui_big` | −31 to −21, −20 M | 2 (1 to 8) | 0.68 (0.17 to 1.8) | 7 / 13 / 23 / 33 / 24 | 4 |
| `announce`, `stinger` | −17.5, −17 M | 2 (1 to 4) | 3.4 (2.2 to 5.6) | 8 / 18 / 56 / 17 / 1 | 8 |
| `music` | −19 to −23 I | 1 | 44 to 180 | 23 / 40 / 32 / 5 / 1 | 1 |
| `bed` | −30 to −33 I | 1 | 60 to 120 | 12 / 28 / 52 / 9 / 0 | 11 |
| `spot_loop` | −27 to −34 I | 1 | 18 (8 to 33) | 9 / 44 / 34 / 10 / 3 | 4 |
| `far` (thunder, bell) | −24 to −33 M | 3 (1 to 5) | 3.1 (2 to 6.7) | 3 / 11 / 43 / 38 / 5 | 1 |

Five more kinds are not from that game but from a trial with a cheerful race, or guessed from its neighbours in the table. Nobody has listened to them:

| Kind | Target | Files | Seconds | Remarks |
|---|---|---|---|---|
| `engine` | −25 I | 1 per speed | 3 to 6 | the player's own; the others 8 to 12 dB lower by distance and fader |
| `boost` | −18 M | 3 | 0.6 to 1.2 | its loop: `power_loop` at −24, its end: `shot` at −23 |
| `bump` | −19 M | 4 | 0.45 | a jump 1 dB less, a big landing is a `hit_heavy` |
| `bounce` | −22 M | 4 to 6 | 0.2 to 0.4 | springs, balls, rubber; softer with every bounce |
| `pickup` | −23 M | 8 | 0.3 | one by one. In streams of several a second −30 (from our game, liked), the softer set after them −35 (ours too, unheard) |

Use the bands to notice a stranger in your own set, not as a goal. Ours are the bands of a dark game; a cheerful one lies an octave higher.

**The least certain number** is the distance between fight and interface or music: in our first listening reels mono files played 3 dB too loud beside stereo ones, and with that error they were accepted.

**On what the numbers depend.** On how much plays at once. The game had 10 to 30 sounds at a time with music, which needs 20 dB between steps and explosions. Fewer sounds: shrink the distance from below. Night mode or phone: the engine compresses, not the files.
The table is relative; the finished mix gets its own target from the guidelines of the console or shop (look it up; around −24 LUFS for television play and −16 to −18 for handhelds are common), set with one master fader in the engine.

**Speech** is not in the table. Whoever makes the lines brings their own number; put one line beside `announce` and `hit_crit` and listen that the words win.

**Changing it for a project,** `kinds.json`:

```json
{ "hit":    {"target": -17},
  "engine": {"like": "power_loop", "target": -24, "radius_m": 60, "at_once": 8},
  "skid":   {"like": "power_loop", "target": -22} }
```

## How a file is brought to its level (`build.py`)

0. A mono file is measured as one channel. That is its loudness when an engine shares it out between two speakers with equal power, −3 dB on each side in the middle; so it can be compared with a stereo file of the same number. Check that your engine does it that way.
1. Mono or stereo by kind; high-pass at 28 Hz; bass shelved down if more than the share allowed for the kind lies under 80 Hz (12 % for light steps, 30 % for hits, 45 % for explosions).
2. Front cut at −34 dB under the peak; hits aligned with the first strong moment at 5 ms, swings with the loudest at 70 ms; tail cut at −46 to −55 dB under the loudest moment. `trim=False` or `align=None` for sounds with a deliberate lead-in.
3. Gain to the target. If more than 7 dB (hits 9.5) of limiting would be needed, peaks are rounded first; after that the file stays quieter. It is then reported as off target: decide whether another take with less crest is better.
4. Peak limit −1.2 dBFS true peak, because packing for the shop adds up to 1 dB.

Why loudest 400 ms: the ear judges short sounds roughly by energy over that time. Two sounds with the same peak can differ by 15 dB in loudness, so peak normalising, the usual habit, makes a mess of a library.

## Names

- **Cue id** `area.thing.moment[.detail]`, lower case, for the game: `weapon.hit.wood`, `ui.buy`, `ambience.beach`. The id says what happens, not what it sounds like; the sound may change, the event stays.
- **File** `SFX_WeaponHitWood_03.wav`: name of the cue, number of the variation from 01, always two digits.
- **Alias:** let the game ask for the finer distinction early (`weapon.hit.fence` → `weapon.hit.wood`). Later it gets its own files, without a change in the game.
- **Recording** in `raw/`: the short number of the source, not a nice name. `f43215` leads back to its page; `cool_boom_final2` leads nowhere. When ids look alike, copy them, never type them: we once edited the wrong actor's shout because two numbers looked alike.

## Format

48 kHz WAV. 24 bit for effects, 16 bit for music and ambience (they are levelled to −20 to −33 LUFS and hiss is far below). Mono if it has a place in the world, stereo if not. No loop markers in the file; whether it loops stands in the table.

## The table for the engine (`cues.json`)

| Field | Meaning |
|---|---|
| `id`, `files`, `alias_of` | what the game asks for, and the variations |
| `kind`, `group` | which row of the table, and which fader (`sfx`, `voice`, `ui`, `music`, `ambience`) |
| `loop`, `length_s` | whether it repeats, longest variation |
| `positional`, `radius_m` | has a place; distance at which it is gone |
| `peak_ms` | time from the start of the file to its loudest moment. **To land it on a picture, start it that much earlier** |
| `pitch_random`, `volume_random_db` | range for each playback, ± |
| `at_once`, `cooldown_ms` | suggestions for limits |
| `target_lufs` | how loud it is; sorted, this is the ranking of the game |
| `bpm`, `entry_points_s`, `intro` | for music |
| `goes_with`, `notes` | what a person has to know |

What the engine side must answer back, and nobody thinks of until it is wrong: Who starts the sound, and only one place? Is it started at the contact or before? Does a loop stop in every way the thing can end (killed, left, paused, round over)? What happens to it in slow motion?

## Handing over

1. `sources.py check` is clean, `build.py` reports no errors, `check.py files` is read line by line.
2. Folder `final/`, `cues.json`, `CREDITS_AUDIO.md`. Not `raw/`.
3. A note of what is new, removed or renamed. The engine keeps old files if nobody says so.
4. One sentence on what has been heard by a person and what has not.
