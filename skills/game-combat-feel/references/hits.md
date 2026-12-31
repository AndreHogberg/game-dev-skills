# The reaction to a hit

Contents: 1 Push and tilt · 2 Flash, and why the first ones were wrong · 3 Weight · 4 Repeats · 5 Stop · 6 Rules and network · 7 One's own figure is hit · 8 Order of work · 9 Other kinds of games

Numbers: camera 15.6 m away, 53 degrees down, vertical field of view 36 degrees; 1 m = 71 pixels at 720 lines. Convert with `scripts/pixels.py`.

## 1 Push and tilt

```
on hit:   direction = away from the attacker, on the ground; none known -> away from where the victim looks
          strength  = (0.62 + min(0.38, 1.5 * share of health lost)) * (special ? 1.3 : 1) * weight * freshness
          if strength is not clearly below the push still running: start again FROM THE PRESENT offset, not from zero
time:     out in 30 ms  ->  hold while the figure is stopped (or 30 ms)  ->  back in 270 ms as (1 - t)^2
offset:   15 cm * strength * size of the figure
tilt:     17 degrees * strength round the point on the ground between the feet; 10 for four-legged ones
```

- **Out within one or two pictures.** A push that eases in reads as "slides away", not as "was hit".
- **Tilt does more than push.** A 1.8 m figure leaning 17 degrees moves its head by half a metre. It also works when the way on the ground is foreshortened.
- Tilt round the feet. Round the hip the boots leave the ground.
- The smallest hit still moves about 60 % of the full way. A reaction that is proportional to damage makes most hits invisible, because most hits are small.
- At the peak our light monsters moved 13 to 15 pixels at 720 lines, against 7 at most before.
- Bars and names that hang on the figure go along, softened. Ours stood beside their monsters for a quarter of a second, because they read the place in the rules.

## 2 Flash, and why the first ones were wrong

The first version turned the body fully white for three pictures. In a sheet it looked like a hole cut into the picture. The second had half the number and looked the same. Reasons:

1. **The number in the material is not what one sees.** A flash is added light; exposure, bloom and the tone curve lift it. In ours 0.2 was measured as two thirds of the way to white on the screen, 0.064 as one third. So choose by the picture, and measure *there*.
2. **White removes the inner drawing**, and the flinch consists of inner drawing: the bent back, the turned head. The flash competed with the thing it should support.
3. **Pale figures** (bone, linen, skin in warm light) have less way to white. At a strength that a red beast needs they are already gone. Judge the palest and the darkest victim.
4. **It is not alone.** A bright contact effect sits on the body at the same moment. The star of the contact may be the brightest thing; the body keeps its colour.
5. **White lifts the dark parts most.** Dark boots, belts and hats took the grey of the floor, and the struck giant looked like a ghost one can see through.

Three steps down with the white helped less than one change of kind: **multiply the figure's own base colour and add only a little white.** Folds, face and dark parts stay, a dark red beast becomes a bright pink one, and one still sees at once who was hit. What stood in the end: ordinary hit own colours x 1.5, over after 65 ms; kill x 1.7; special hit x 2, over after 105 ms; the white on top is a quarter of what we had before. Full for the first 35 %, then linear. On the screen that is about a quarter of the way to white.
The steps between the kinds are small now. That is all right as long as each has another means of its own: the special hit a star of its own colour, the kill the throw.
*Guard:* within 0.2 s only a flash at least a quarter stronger may start anew.

Full-white flashes are a style too: pixel games and clean arcade shooters live on them, with a single picture of white and a figure whose outline is known by heart. In a painted or realistic picture with many small figures they were wrong.
Large areas of the screen must not flash more than three times a second; it can cause seizures.

## 3 Weight

Factor on push and tilt that worked: light monster 1, swollen or sluggish one 0.6, another hero 0.55, own hero 0.45, giant 0.2, boss 0. A boss answers with flash and a shudder: 3.5 cm to and fro for 0.13 s. If a boss gives way like a goblin he is a big goblin.
An armoured or stone enemy can answer with sound and sparks instead of movement. Whatever you choose, the player learns it as a statement on the enemy, so keep it.

## 4 Repeats

```
freshness = max(floor, 1 / (1 + heat));  heat = min(4, heat + 1) per hit;  heat falls by 1.6 per second
floor = 0.25 for ticks of a spell or field, 0.65 for real blows
flash uses the root of freshness, push the value itself
```

One victim, one full contact effect per 0.25 s; the player's own blows counted apart, so that nobody else's hit swallows them; special hits always.
Damage over time (poison, fire) gets no push at all and only a breath of a flash in its own colour.

## 5 Stop

- 55 ms for a heavy blow or a kill, 30 ms for one's own ordinary blow. Under 30 ms nothing is seen at 30 pictures a second; over 80 ms it is likely to feel like a hitch when it comes often (a guess, not tested by hand).
- Hold the figure **in the recoil**, not before it: push out first, then stand still, then back. Held before it, the blow seems late.
- Only striker and victim, and only for whoever deals or takes the blow. A bystander sees two figures move on normally.
- What must run on in a stop: the clock, warnings, projectiles, music, the player's input. What may stand still: the two bodies, their trail, the contact effect.
- An input that arrives during the stop must not be lost. Keep it for a tenth of a second.
- **An owner may not want any of it.** In the same game, after the blows had become a quick loop of cuts, ours asked twice for faster attacks and then said: "Remove the on-hit part of the animation. Just fluid motion all around." With three blows a second a stop of 30 ms on each is a tenth of the time, and it falls on the most beautiful part of the swing. We took out every stop and kept flash, sparks, push, flinch, number and sound; the hit can still be read in the sheets. Rule of thumb since then: stops for slow, single, heavy blows; none for a stream of light ones. Make it one switch and show both.

Whole picture: only where nobody loses anything by it. We kept 60 ms for the largest combination and 120 ms for one's own death, with a rest of six times the length after each.

## 6 Rules and network

The rules decide; the picture explains. Practical division for a game with a server or host:

| Shown at once on the player's own screen | Waits for the server |
|---|---|
| own movement, turn, start of a swing or cast, its wind-up sound | damage, flash, flinch, stop, blood, health, the sound of the impact, death |

- **Own figure:** moves in the same frame as the key. It is drawn softly towards what the server confirms and jumps only if it is far off (ours: 2.2 m, about 0.4 s of running). With 60 ms delay each way, 15 ms jitter and 2 % loss the error was 2 to 13 cm.
- **The others** are shown a little in the past, 58 to 150 ms depending on how evenly the data arrive, so that they move smoothly. Their events have to wait for *the same* moment. Otherwise somebody flinches before the blade arrives.
- An event needs the time of the simulation in which it happened. "When the message came" is not enough.
- Push, tilt and stop never enter the position that is sent or tested. A good test: run the same recorded match with all of it on and off; the results have to be the same.
- If an event for a figure arrives before the figure is first drawn (spawned and announced in the same message), remember it and play it after the first drawn frame. We lost all entrances of monsters to this, without any error message.

## 7 One's own figure is hit

The most important hit of all, and the only figure that may never get lost. We had it wrong twice. First the whole body flashed red: beautiful on the bench, and in the melee, among red beasts and red numbers, the hero was gone at the very moment he was in danger. Half as strong he was still "one pale orange shape".

- **The body keeps its colours.** Tell the hit by everything around it: a short line of light at the edge of the figure, camera knock, number, health bar, voice, the edge of the screen for heavy ones.
- At most one light sign per 0.25 s. With six attackers a hit comes every few hundred milliseconds, and each one alone looks harmless on the bench.
- The more enemies stand close, the *stronger* the marks that say "this is you" (ring on the ground, brightness), and not the weaker.
- Other players' figures: half the flash of a monster. They too must stay who they are.
- Camera: 4 to 14 cm at the target, growing with the share of health lost, and shake from weak to medium. Limits in `camera.md`.
- The cry of the hero not more often than every 1.4 s, for heavy hits every 0.5 s.

## 8 Order of work

Push and tilt alone, no flash, no effect: can one see who is hit? -> flash, as weak as possible -> stop -> grading -> one blow on many -> being hit -> boss -> only now the camera -> real fight. Each step with a sheet before and after.
Starting with shake is tempting, since it is one line of code; it hides that the victim does nothing.

## 9 Other kinds of games (reasoned, not tried by us)

| Kind | Change |
|---|---|
| First person | The victim fills more of the screen: 5 to 8 % of its height is enough. Its push goes away from the lens and shows as little, so turn and bend it. One's own weapon stops for 40 to 80 ms on contact; that is the "whole picture" of this genre and hurts nobody. Being hit needs a direction: an arc or darkening on the side it came from |
| Over the shoulder, few enemies | Stops of 80 to 120 ms for heavy blows, camera a little closer on the last one. Many good games of this kind do stop everything, because there is only one enemy |
| Side view, pixels | Think in whole pixels: 2 to 4 of a 32 pixel figure. One or two pictures of full white are part of the language. Knock-back may be a real rule here; then it belongs to the simulation and has to be the same every time |
| Phone | Figures are small in the hand: raise the share to 12 to 15 % of the height, use fewer different grades, and vibration sparingly |
| Shooter with many hits a second | Reaction per burst and not per bullet; a small, sharp sign at the crosshair tells the hit |
| Racing, sport, no weapons | The same tools for a bump or a tackle: victim first, then camera; stops only in single player |
