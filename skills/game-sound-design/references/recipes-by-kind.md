# Recipes by kind

Contents: [how to read](#how-to-read-these) · [swings](#swings-and-passes) · [hits](#hits) · [shots](#shots-and-things-that-fly) · [steps](#steps) · [creatures](#creatures) ·
[people without words](#people-without-words) · [magic and abilities](#magic-and-abilities) · [explosions](#explosions) · [interface](#interface) · [rewards](#rewards-and-pickups) ·
[jingles](#jingles-and-announcements) · [crowds](#crowds) · [vehicles](#vehicles-and-machines) · [boost](#boost-thruster-dash) · [bumps](#bumps-landings-bounces) · [cheerful, cosy, clean](#the-same-method-in-other-styles)

## How to read these

Levels are relative, after each layer was brought to the same peak (that is what `g=` means in `soundkit.L`). "hp 900" = high-pass at 900 Hz, "lp" = low-pass, "st" = semitones like tape.
Attack and sustain are the two values of `tr=`. They are starting points from sounds that were accepted in one game, not laws. Sections marked **unheard** come from a trial: built, measured, listened to by nobody.

One habit for all: write the recipe so that the variation number `i` changes the **take** of the leading layer. Change pitch by 1 to 3 semitones, timing by 5 to 30 ms and the choice of the sweetener on top.

## Swings and passes

Air first, material last.

| Layer | Level | Treatment |
|---|---|---|
| whoosh with a clear peak | 0 | attack +2 |
| second whoosh, other colour | −4 | 2 to 3 st lower, 10 to 30 ms later |
| third, body | −7 | lp 1500, only for heavy things |
| ring or creak of the material | −20 | hp 2500, at +50 ms |

- Length 0.2 s (small), 0.35 s (normal), 0.6 s (two-handed). Longer ones overlap the next swing.
- Loudest moment at a fixed 70 ms in every file. Then one rule in the game fits all: start 70 ms before contact.
- Energy sits between 250 Hz and 4 kHz; small blades above, clubs below.
- Sources: sticks, cables, fishing rods, cloth, a coat thrown past the microphone, a swung torch.

## Hits

| Layer | Level | Treatment |
|---|---|---|
| hard transient (knuckle, knock, latch) | 0 | attack +4, sustain −3 |
| material (wet, wood, metal, plastic) | −3 | hp 250 |
| thud | −5 | lp 400 |
| sweetener (splinter, gristle, sparks) | −13 | hp 900, +20 ms |
| recorded room | −21 | 0.2 s |

- Normal hit 0.45 s and four layers. Heavy: thud leads (0 dB, lp 2500), crack −1, material −5, debris −16 at +50 ms, 0.9 s.
- A critical hit is not only louder (+3.5 dB), it has something that is never heard otherwise (a breaking bone, a bell).
- Separate weapon and material: `hit.blade` × `on.wood` looks tidy and doubles the number of sounds at the worst moment. We used one file per weapon and a quiet second one only for armour.
- Blocked and missed need sounds of their own: they are what the player learns from.

## Shots and things that fly

- Release: a string, a latch or a puff (0) and a short whoosh (−6). 0.5 s, −22 LUFS. The arrival carries the weight, not the release.
- In flight: a loop only for things that take longer than 0.5 s. Cut it to the time of flight if that is fixed, with a fade of 30 ms.
- Arrival: a hit as above. For a volley, 8 shots within 0.2 s: 3 of them loud, the others 4 dB down, all with different starts.
- Firearms: not made by us. From the same logic: mechanism, crack, body, and most of the character in the tail of the place; the tail as a file of its own per kind of place.

## Steps

The layer that makes a step a step is **heel and roll from a recording of somebody walking**. Without it, surface sounds read as small punches.

- Light: surface 0 (gravel, planks, wet stone), heel and roll −5, cloth or leather −13. Heavy: heel and roll 0 and 2 st down, surface −3, leather −11, chain or gear −13, low thud −16 (lp 250). Whatever the surface lacks is raised by hand; one surface needed the walk 6 dB lower because it already was a walk.
- 0.2 to 0.3 s. Light −34, heavy −31 LUFS. 6 variations per surface and weight, played in random order without repeating the last one.
- At most 12 % of the energy under 80 Hz for light ones: thirty feet with bass are a rumble.
- Seen from far above, steps are texture. In first person they are a leading sound: lift them 6 to 8 dB and give left and right foot their own takes.
- Three surfaces were enough for a whole game.

## Creatures

Real animals and voice actors, resized. A growl from one recording is a dog; from three, it is yours.

1. **Leader** 0 dB: carries the emotion, usually a human or a big cat, pitch −1 to −5 st.
2. **Size** −4 to −7: camel, pig, bear, a bowed double bass, lp 2000, 3 to 7 st down. Pitch and size apart (`vox=(pitch, size)`): pitch says how it feels, size says how big it is.
3. **Texture** −8 to −15: teeth, slime, breath, insects, a rattle.

- One idea per creature, so that they are told apart with closed eyes: the dead one has no lungs, so mostly bone, with a voice through a small hollow impulse; the hound has a chest; the swarm has wings and no throat.
- Bark 0.4 s, hurt 0.35 s, spawn 1.1 s, death 1.4 s. Attack barks are short, because they fire on every blow.
- 4 to 6 variations for attack and hurt, 3 for spawn and death.
- Limit in the game: not every one of a pack calls. Three voices of a pack of thirty are a pack; thirty are noise.
- Look for one strong line in the picture: a growl with a clear note, repeated, becomes a melody.
- Creatures have nearly half of their energy between 250 Hz and 1 kHz, the same place as speech. When they come in packs, keep them short and few rather than quiet.

## People without words

Effort, pain, death, triumph. Speech has its own rules and is not covered here.

- **One performer per character.** Mixing two people for one hero is heard at once, even through effects. Freesound and game bundles have actors who recorded whole sets.
- Chain: cut on the breath, denoise lightly, pitch (ours −6 to +3 st) and throat size (−6 to +2) apart, saturation of 2 to 10 dB for grit, high-pass at 70 (giant) to 220 Hz (slight), one or two bells for character, compress 3:1. A helmet is a short metal room and less treble.
- The shout reaches full level within 120 ms, or it comes after the blow.
- Not on every action: about one swing in three. Hurt with a pause of 0.3 s. Our guess is that effort shouts tire players first; nobody has tested it.
- Death: pitch sagging by 3 to 4 st over the length, level falling 9 dB at 80 % of it, treble going. One take is enough if the character dies once per round.
- Look at the sheet: many "death" recordings contain a second groan 0.8 s later.
- Let a speech recogniser listen: actors mumble words. Read its answer with care, it invents phrases on pure noise.
- Efforts can be read as violence against women or as something sexual when taken out of context. Listen for that, or let the owner listen, before it is in a trailer.

## Magic and abilities

There is no recording of magic; there are recordings of what it *does*. Decide the behaviour first: does it burn, freeze, rot, tear, call? The first two rows are what we used, the others are ideas in the same manner.

| Idea | Real sources |
|---|---|
| fire | a torch being lit, a swung torch, a match close up, oil thrown on a camp fire |
| ice | a cracking ice field, chipped and crushed ice blocks, an icicle sliding, a breaking pint glass, frozen celery |
| lightning | welding, whip, a snapped branch, high-voltage lines |
| poison, slime | mud, a plunger, porridge, a wet cloth |
| ghosts, souls | breath backwards, wind through a keyhole, wine glasses rubbed |
| holy, light | small bells, a choir vowel, a bowed cymbal |
| earth | bricks, a stone lid, gravel in a barrow |

- Three parts with their own cues: start (−19, 0.7 to 1.2 s, tells everybody what is coming), hit (−16, 1.0 s, 6 layers), and if it stands, a loop (−20 to −29).
- The start is information, so its first 150 ms must already differ from all others.
- Backwards sounds pull towards the moment: 60 to 200 ms of reversed air before a hit. Declare the lead-in in the table.
- Let two abilities differ in *rhythm*, not only in material: one swells, one stutters, one falls.
- When effects combine (oil and fire), play a third sound of its own at the moment of the reaction, 1 to 2 dB above each of the two, and lower the two loops.

## Explosions

| Layer | At | Level | Treatment |
|---|---|---|---|
| air sucked in, backwards | 0 | −13 | 60 to 70 ms |
| crack: 3 or 4 short transients (door, whip, board, stone) | 65 ms | 0 to −2 | attack +5, below 5 kHz |
| body: thud or cannon | 65 ms | −6.5 | 7 st down, saturated 8 dB, compressed 4:1 |
| fire, dust, debris | 200 ms on | −14 to −18 | says what exploded |
| room outdoors | | −20 | 0.5 s or more, the one place where a long tail is right |

- 1.3 to 2.2 s, −13.5 LUFS, 7 layers. Measure that the loudest moment is the crack and not the body 80 ms later; ours had this wrong at first.
- Chains: from the third in a row on, 3 dB less for each. Five in 0.5 s add only 3 dB of peak then.
- Small ones are not quieter big ones: shorter (0.6 s), no bass, more crack.

## Interface

- Made of the world's three or four materials (ours: board-game pieces on wood, latches, paper, a coin bag). Hover: a fingertip on wood or a tick of plastic, 0.3 s with its fade, −35 LUFS. Click: latch or key, −28. Confirm: two events that belong together (seal and latch), a fifth upwards underneath if anything tonal, −25.
  Refuse: low, dull, twice, and no buzzer, −26. Tab: paper or cloth, −31. Buy: money first, then the thing put down 130 ms later, −21.
- 2 to 4 variations even for a click. One file is the machine gun of the menu.
- Confirm and refuse have to differ in *direction and rhythm*, not only in colour, so that they are told apart on bad speakers and by players who hear only part of the range.
- Pitch random 0 to 2 %, more sounds like a fault.
- No treble spikes at 5 to 8 kHz: headphones, a hundred times per hour.
- Hover sounds: 30 ms cooldown at least, or sweeping the mouse over a list sounds like a zip.

## Rewards and pickups

The sound heard most in many games, and the easiest to hate.

- **How loud:** −23 LUFS (`pickup`) where things are picked up one by one; −30 where they come in streams of several a second (ours, 8 variations, liked).
- 8 variations. Render the candidates, read their strongest note with `check.py files --table`, and keep those that share none.
- Round the ticks: attack −5 to −7, low-pass at 7 to 11 kHz, bell −3 dB at 3.2 kHz, shelf −4 dB from 5 kHz.
- 0.3 s for one piece. A coin in a tin: one strike cut out with `hit=`, and under it a small cork or knuckle at −7 dB, 0.09 s, 250 to 3500 Hz, which says "got it" (the cork is **unheard**).
- **In a row there is one rule, in two parts that never overlap: first the climb, then the softer set.** Pieces 1 to 6 climb, one semitone each and so five in all, 0.35 dB quieter per step because harshness climbs along
  (we saw 43 % of the energy above 5 kHz before and 17 % after rounding and lowering). From the seventh on a second set takes over, shorter, darker, 5 dB down, and stays on its pitch. A pause of 1 s ends the row.
  So the last coin of a group of three is the best one, and the thirtieth in a stream no longer hurts. If nothing is laid out in groups and everything comes as a stream, change over earlier: we did so at the third, with half semitones. The rule is reasoned, not yet heard.
- The big reward is different in kind, not only louder: a purse, a chest, an applause.

## Jingles and announcements

- Real instruments: single notes of a sampled orchestra, a gong, a bell, a drum recorded in a hall. Keep all of them in one key, so that two overlapping ones agree.
- Won: a rising fifth or fourth. Lost: the same interval falling, slower. Danger: a low, repeated note.
- 2 to 5 s, −17.5 LUFS, most news in the first 0.4 s. A room of 1 s is right here.
- If a voice speaks along, let the news be in the first hit and keep what follows thin.

## Crowds

- Cheer, gasp, murmur, boo as separate cues. Cheer 4 s with a fast rise (80 ms) and a slow fall (1.8 s); murmur as a loop of 40 s.
- Two or three crowds of different size over each other: the near one with single voices, the far one low-passed. Take the stadium's treble hiss off (lp 8 kHz).
- 1.5 st down makes a rougher audience, 2 to 3 up a children's party.
- Check for words in a language your player knows, for club songs, and for a speaker system in the background.
- Gasps: eleven single people beat one recording of a room.

## Vehicles and machines

**Unheard,** from the trial, the same principles and general practice. The weakest ground of this skill: make two different engines early and let somebody choose.

- An engine is a loop per load and speed, not one loop with the pitch dragged. Three or four recordings at constant revs (idle, low, middle, high), each pitched by not more than about ±4 st, cross-faded; one set with and one without load.
- Every layer of it is joined on the beat with `cycle()`, not with `bed()`: `loops-ambience-music.md`.
- Layers of a toy engine: strokes 0 (small boat or scooter engine, 5 st up, hp 140, lp 6000), whirr −9 (toy car, hair dryer, hp 500), clatter of the body −10 (sewing machine, hp 900, driven 4 dB). At speed the strokes run together: whirr up to −5, strokes 4 st higher.
- On-board recordings contain wind and gearbox; the exhaust gives the character. Mix both, balance by camera.
- Wheels off the ground: engine 3 dB down and 1 st up while there is no load, 1 dB up at the landing. Cheap, and it ties the engine to the picture.
- Separate cues: start, stop, gear, skid (a loop, volume by slip), bumps, collision small and big, boost start and loop and end.
- Hover craft and spaceships: electric motors, hair dryers, wind tunnels, a washing machine at full spin, a bowed cable; layered with a real engine so low that it only gives the breathing.
- Of eight engines at once the player's own is the loudest, the others 8 to 12 dB down and thinner, with a pass-by for overtaking. Then run `check.py heard` over the scene: an engine lies on everything between 150 Hz and 2 kHz.
- Check loops for the *beat* between two engines at nearly the same speed; detune every vehicle by 1 to 3 %, and start each at another place in the loop.

## Boost, thruster, dash

**Unheard.** Three cues: it begins, it lasts, it is over. The player steers by all three.

| Part of the start | Level | Treatment |
|---|---|---|
| bang of compressed air (air brakes of a lorry, a nail gun, a tyre valve) | 0 | hp 170, lp 4500, 0.4 s, long fade |
| pop (cork, lid of a jar) | −2 | 6 to 8 st up, attack +4, 0.16 s: the moment itself |
| something catching fire (gas torch, match) or a motor jumping up | −3 | 0.9 s, lp 4000 |
| something climbing (firework rocket, whistle, wound spring) | −12 | `gl=(0, 14)`, hp 500, 30 ms late |
| fizz, sparks, hiss | −13 | hp 900, bell −3 dB at 5 kHz |

- Start: 0.6 to 1.2 s, −18 LUFS, loudest moment within the first 20 ms, begins on the frame of the touch.
- Loop: burner, air duster, hair dryer; hp 200, lp 6000; with something that flutters 12 dB below. −24 integrated, 3 to 4 s. It starts together with the start, in over 0.15 s, out over 0.12 s. If the extra speed always lasts equally long, one file for start and loop is enough.
- End: the same climbing thing falls, `gl=(0, -8)`, and two last puffs. −23 LUFS. Without it players do not know why they get slower.
- A dash of a figure: only the start, half as long, with a whoosh leading instead of the bang.

## Bumps, landings, bounces

**Unheard.** The jump is the question, the landing the answer; in cheerful games these carry more joy than the engine.

- **Off the ground** (−20 LUFS, 0.45 s): an elastic band over a box or a toy guitar, 5 to 8 st up, with tape speed that swings and settles: `fn=lambda v: bend(v, lambda t: 6 * t + 3 * np.sin(2 * np.pi * 9 * t) * np.exp(-t / .24))`.
  Under it a tap on the body at −7 dB, 0.16 s. One joke is enough; without the swing it is a serious jump.
- **Landing** (−19, 0.45 s): lid, pan or crate 0 dB, 0.2 s; thud −4 (6 to 9 st up in a toy world, lp 900); rubber or cloth giving way −12 at +35 ms; something loose that settles −14 at +50 ms.
- After less than 0.25 s in the air play the landing 4 dB lower; after more than 1 s take one of its own (`hit_heavy`, 0.8 s).
- **Balls and springs** (`bounce`, −22): the strike alone, 0.2 to 0.4 s. Each further bounce 3 to 4 dB lower and a little shorter; let the game do that with one set of files, because a recording of a whole bouncing row never fits the picture.
- 4 variations, and a cooldown of 60 to 80 ms: wheels touch four times.

## The same method in other styles

| Style | What changes |
|---|---|
| Cheerful, cartoon | takes 2 to 5 st up (small things up to 12), tails cut to half, no bass under 100 Hz, more wood, rubber, cork and mouth sounds; one funny layer per sound, not three |
| Cosy, farming | close and quiet, treble soft, long natural tails, real birds and rain; steps and tools are the main thing; the range from quiet to loud half as big |
| Clean science fiction | hard short attacks, servo motors, relays, magnets, hydraulic valves; hardly any dirt; rooms are metal or none |
| Horror | fewer sounds, more silence; the loudest sound of the game once in ten minutes; quiet things too near |
| Realistic | the least pitch, the most takes; the place (reflections) says more than the layer |
| Pixel art | either real chip sounds (then not this skill) or very short, dry, band-limited recordings; mixing both is what sounds wrong |

Only the dark, painted fantasy version of this has been heard and accepted. The cheerful one was built once, for eleven cues, and measured.
