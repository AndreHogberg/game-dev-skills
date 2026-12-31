---
name: game-combat-feel
description: Makes blows, shots, deaths and dangers in a game readable and weighty - camera, flash, flinch, push, hit stop, shake, warnings before an attack, finding one's own figure, bodies on the ground - without touching the rules or fairness online. Use it when somebody says "the hits feel weak", "it has no punch", "I don't notice when I get hit", "I can't find myself", "I died and don't know why", "the camera makes me sick" or "add screen shake". Not for the effects themselves (game-vfx), clips and skeletons (game-rigging-animation), health bars (game-ui) or damage and balance.
---

# Combat feel

What is written here comes from one fast action game for eight players, seen from above (15.6 m, 53 degrees down, vertical field of view 36 degrees), built in Unreal 5.9, with up to 40 figures in a fight.
Where a number depends on that camera, it says how to work out yours. **Nobody has judged these hits by hand yet.** The owner played the game once and said it feels really good, but that was the whole game, before the last changes, and no two settings were compared.
Everything else was made and checked with single pictures, film strips and measurements. Take the numbers as a good first setting, not as the truth.

Words: "hero" is whatever the player steers, "monster" whatever they hit, "blow" the moment of contact. In a cheerful racing game that is a car, a rival and a bump; stars instead of blood, a spin instead of a death. The order of the steps, the pixels and the order of colours stay the same.

## What good looks like

1. In a paused picture 30 to 60 ms after the impact one sees **who** was hit, **from where**, and **how hard**, without numbers or bars.
2. An ordinary blow, a special one, a killing one and being hit oneself can be told apart. If all are loud, none is.
3. The player finds their own figure within a glance, in the worst crowd, also in the moment it is hit.
4. Everything that can kill was announced, at the right place, early enough to do something about it.
5. The picture is never taken away from the player: no stop, shake or camera move costs them a click or a step.
6. Two players see the same fight. What one sees earlier or longer is decoration and decides nothing.

## The way, step by step

### 1. Work out the pixels first
The most useful quarter of an hour of the whole work, and we did it last. `scripts/pixels.py` turns camera, distance and height of the picture into pixels per metre.
Our game already *had* a flash, a flinch, a push, a tilt and a stop. An ordinary hit pushed a monster 4 cm. That sounds real; from 15.6 m it is **3 pixels** at 720 lines, for a tenth of a second. A reviewer wrote that one does not see that anybody is hit, and was right. Nothing was missing, everything was too small.

| Way on the screen at 720 lines, for a figure about 80 to 130 pixels high | What we saw in our pictures |
|---|---|
| up to 3 pixels | nothing |
| 5 to 7 | only when laid beside the picture before |
| **10 to 15** | a clear knock; right for an ordinary hit on something light |
| over 20 | thrown; keep it for kills and special blows |

That is about a tenth of the height of the figure. For another camera take the share, not the pixels: how large the reaction has to be depends on the size of the figure *on the screen*. Realistic centimetres only work when the camera is close.

*Check:* a small table for your game (push, tilt, shake, line width in pixels at the smallest supported window) before anybody tunes by eye.

### 2. Build the bench
Tuning in a real match wastes days: no two blows are alike. Build a place in the game where one figure strikes a row of others, **through the same code as in the match**, with a fixed time step: ordinary, special, killing, being hit oneself, one blow on many, the boss.
Film each before you change anything. See `references/bench.md`; sheets with `scripts/hit_sheet.py`, numbers with `scripts/hit_meter.py`.

### 3. Set the reaction of the one who is hit
The victim sells the blow, more than the weapon and more than the effect. In this order:

1. **Push and tilt**, together, within 30 ms, away from the attacker: 10 to 15 pixels and about 17 degrees over the feet (four-legged: 10). Then back in about a quarter of a second, fast first. It is a movement of the *picture* of the figure, not of its place in the rules, and it always comes back to zero.
2. **Flinch clip** or bend of the spine on top, weaker while the figure itself is striking.
3. **Flash**, short and weak: two to three pictures at 30 per second, the figure's own colours brighter, with only a breath of white on top. Read "Why the first ones were wrong" in `references/hits.md` before you choose the strength.
4. **Stop** of the two concerned, 55 ms for a heavy blow.
5. **Sound and contact effect** on the same frame. They belong to `game-sound-design` and `game-vfx`; agree in writing who owns what. Ours was: body, stop and camera here, point of contact there.

Weight is told by *differences*: a light monster gets all of it, a hero about half, one's own hero a bit less, a giant a fifth, a boss no push at all but a flash and a short shudder.

### 4. Grade
Write the table before you tune, and give every row its own means instead of only more of the same:

| Moment | Flash | Push | Stop of the two | Camera, at 720 lines |
|---|---|---|---|---|
| Ordinary hit | own colours about half as bright again, 1 to 2 pictures | full | 30 ms, only for one's own | 0 to 3 pixels |
| Special (critical, charged) | own colours about twice as bright, 2 to 3 pictures; what tells it apart is a contact star of its own shape and colour | x 1.3 | 55 ms | about 7 along the blow |
| Kill | between the two | thrown along the blow, about 75 cm for something light | 55 ms | about 3 |
| Many ticks (whirl, fire, machine gun) | falls with every repeat, down to a quarter | likewise | none | none |
| Another player is hit | half of a monster's, at most four times a second | half | 55 ms if heavy | none |
| **One's own figure is hit** | **none on the body**, a short line at its edge | half | 55 ms if heavy | grows with the share of health lost, to 10 |
| Boss is hit | weak | none, a shudder of 0.13 s | none for the boss | none |
| Everybody's biggest moment | in its own colour | everybody around thrown | whole picture 60 ms | yes |

An ordinary hit happens all the time and on four at once; if it flashes like the critical one, the signal is worn out after a minute. In our first good version all three flashed alike. A reviewer saw it at once in the sheet, we had not.

### 5. Many at once
Test one swing that hits four, and one that hits twelve. Everything that is triggered *per victim* now happens twelve times:

- flash and push: weaken repeats on the same figure (`references/hits.md` has the formula), otherwise a pack flickers like a lamp;
- the camera: count the *swing*, not the victims. Ours added up a small shake per victim: 8 pixels for an ordinary blow on four, 25 for four kills, **40 for four criticals**, at 720 lines. Nobody had seen it, because every sheet we looked at was cropped round the figures. The meter found it.
  Counting only the strongest victim was too tame (2 pixels for a critical). What works: strongest victim, a little more for each further one (half of its knock again, two and a half times at most), one fixed limit, and **one direction, that of the blow**. Taken from each victim, the directions cancel each other out;
- the sound: one good impact and two quiet ones, not twelve.

### 6. Decide who may be stopped
Hit stop gives weight because the eye gets time to see the contact. In a game with other people it also takes time away. Our rule, after we had it wrong:

- **The two concerned** may stand still for 30 to 55 ms, *in the picture* of whoever deals or takes the blow. Everything else runs on, also warnings and projectiles.
- **The whole picture** almost never. Two exceptions: the one biggest combination of the game (60 ms) and one's own death (120 ms; nobody is playing on in it). Never for criticals or kills: in a good moment they come three a second, and the player's own steps stutter.
- Never let stops add up: after one, a pause of six times its length.
- **Quick streams of light blows: no stop at all.** Our owner felt them as slowness and had them removed; the other signs of the hit carried it alone (`references/hits.md`, section 5).

Single player, slow, few enemies: whole-picture stops are fine and strong. Details and other genres: `references/hits.md`.

### 7. Leave the rules alone
Reach, damage, moment of the hit, position and speed belong to the simulation. Everything here is a layer on top: it reads events, never writes back. Three consequences: the hit test uses the unpushed place; the push ends at zero; a stop holds the *drawing* of a figure and lets it catch up afterwards.
In an online game this is what keeps two screens and the server in agreement. The rest (own figure at once, others a little late, who waits for the server) is in `references/hits.md`, section 6.

### 8. Warnings
A warning shows the place that the rules will test, for exactly as long as they wait. How long is long enough can be calculated; section 1 of `references/figures-and-warnings.md` has the sum. Whoever strikes must stand, in the picture, where the blow lands.

### 9. Order of colours
Decide it once for the whole game and hang it on the wall: **1 danger to avoid, 2 own figure, 3 opponents, 4 blows and states, 5 scenery, 6 what lies about.** A lower rank may never be brighter *and* more colourful than a higher one.
We broke it in every row once: monsters that turned cream-coloured in the light of the arena and were the brightest thing on the screen, red beasts beside a hero whose red cape was meant to be the landmark, a hero who turned red among them when he was hit, dead bodies brighter than living ones.
How we measured and repaired it: `references/figures-and-warnings.md` and `references/death.md`.

### 10. Camera
Set it before all of this and then leave it. Follow the figure, lead a little in the direction of aim, limit every shake and knock, give the player a slider down to zero for them. Special moments (a boss enters, the last blow, the winner) may move it, if the player gets it back in time. `references/camera.md`.

### 11. Death, and what stays
Fall in the direction of the blow, lie flat, get dull at once, disappear. `references/death.md`.

### 12. A real fight, then the dials
The bench is not enough. Take the same dozen seconds of a real, crowded fight before and after each round; ours threw out two things that had looked right on the bench.
How it *feels* can only be said by somebody who plays. Give them five numbers that work while the game runs: all flashes, the ordinary flash, push, stop, camera, each 1 = as built, 0 = off. Then a wish like "a bit less" takes a minute instead of a build, and two settings can be played one after the other. Write beside each where the final value goes.

## Decisions and their reasons

| We decided | Because |
|---|---|
| Push is a share of the figure's height on the screen, not centimetres | it must be seen; realism is judged by the eye and not by the ruler |
| No decorative edge light on figures | measured, it made heroes *harder* to see from above (`references/figures-and-warnings.md`, section 4) |
| A lasting state (poison, rage, frost) tints a hero's body by 15 % at most | the hero must stay who they are; the state shows in a ring at the feet, the weapon and a coloured outline |
| Own figure: a little brighter, ring on the ground, darker ground around it, more of both in a crowd | works without changing the painting of the figure |
| Repeats get weaker, the first hit is always full | the first says "it works", the tenth says nothing new |
| Damage waits for the server, the swing does not | a swing that comes late feels broken; a hit that is taken back feels like cheating |
| Shake is smooth noise that fades, not random jumps | random jumps read as a disturbance of the picture and not as force |

## Traps

| Symptom | Cause | Cure |
|---|---|---|
| "Hits feel weak", but flash, flinch, push and stop exist | the size was chosen in the editor, from close | step 1: pixels from the real camera |
| Figures turn into white paper dolls for a moment | flash strength chosen as a number in the material; light, exposure and tone curve lift it far above that number | choose it by the picture: folds and own colour stay visible |
| A struck figure turns into grey mist, its dark boots melt into the floor | white light laid over everything lifts the dark parts to the grey of the ground | multiply the figure's own colours instead, add only a little white |
| The better the flash, the worse the flinch | the white hides exactly the movement that tells the blow | first push alone, then add flash until it helps and not further |
| The hero is gone in the moment he is hit | the whole body changes colour, among enemies of that colour | body keeps its colours; edge, camera, voice, number tell it |
| A pack hit by a whirl flickers | full reaction for every tick | weaken repeats, no restart of a flash within 0.2 s unless the new one is a quarter stronger |
| "The attacks feel slow", though there are three a second | stops, held wind-ups and rests between the blows | no stop for light blows; blows as one loop (`game-rigging-animation`, `references/natural-and-fast.md`) |
| Game stutters when one plays well | whole-picture stop on every critical and kill | stop only the two concerned |
| The picture jumps when one blow hits many | shake and knock per victim | one per swing, one direction, others add a little, fixed limit |
| Clicks miss after a hit | camera knock above about 10 pixels at 720 lines | limit it; ours: 14 cm at the target |
| Figure stands in the air or slides after a hit | push written into the real position, or never led back | offset of the drawing only, back to zero |
| Health bar stands beside its monster | the bar follows the place in the rules, the body is pushed | give the interface the *shown* place above the head, softened |
| The special effect looks like the ordinary one | both are played, the ordinary one lies on top | play one *instead* of the other |
| "I was not even in there" | warning drawn at a round number, rules test the edge of the body | draw what the rules test |
| Boss hits where he does not stand | he appeared with a flourish and his picture is still catching up | let the picture run after the simulation, faster when he strikes |
| The dead look like the living | full colour until they dissolve; lying flat they even catch more light | dull and dark as soon as they lie |
| The dead lie half in the air | end pose of the clip, made for a figure with other proportions | look at hip and chest in the last frame: a lying adult has them at 11 to 14 cm |
| Everything perfect in the gallery, a mess in the match | judged one at a time on a clear floor | a sheet from a real fight with six or more round the hero is part of every round |

## How to check, and what each check misses

| Check | Shows | Does not show |
|---|---|---|
| Sheet before/after at 0, 33, 67, 100, 133, 200 ms | size, direction, grading, white cut-outs | rhythm; what lies outside the crop, above all the camera |
| `hit_meter.py` | camera way, flash; body way roughly | whether it is pleasant |
| The same dozen seconds of a real fight | whether a blow or the own hero is lost in the crowd | how long the eye needs |
| Squint: small, grey, blurred (`hit_sheet.py --squint`) | what is seen first. The own figure must be among the first three | colour |
| Somebody who does not know the game: "who hit you just now?" | whether the language works | the reason |
| **A person with the controls in their hands, ten minutes** | how it feels | nothing else can replace it. If it has not happened, say so |

## What we never found out

- Whether our strengths are the best ones in motion, and whether they tire after an hour.
- How the camera limit and the pause between stops feel to somebody who aims with a pointer.
- How well the own figure is found when its colours are those of the monsters round it. Ring, brightness and keeping its colours help; it is still the hardest case.
- Vibration of the gamepad, and every camera but ours. What the references say about first person, side view and phones is reasoned, and marked so.

## Files

| Read or run | When |
|---|---|
| `references/hits.md` | flash, push, tilt, stop, repeats, own hits, network; other genres |
| `references/figures-and-warnings.md` | warnings, finding one's own figure, brightness, packs, states, edge light |
| `references/camera.md` | follow, shake, knock, things in front, boss entrance, last blow, watching others |
| `references/death.md` | falling, throwing, ragdolls, cloth, dull bodies, clearing up |
| `references/bench.md` | building the test bench, reading the sheets, measuring |
| `references/unreal.md` | anything in Unreal (seen in 5.9) |
| `scripts/pixels.py` | camera and distance -> pixels, and back. Standard library only |
| `scripts/hit_sheet.py` | before-and-after sheets by milliseconds after the impact; `--plan` for the times, `--demo` for pictures to try. Pillow |
| `scripts/hit_meter.py` | way of camera and body, strength of the flash, from the pictures. numpy, Pillow |
