# Recipes by kind of effect

Contents: 1 Reading the tables · 2 Hit · 3 Blow with a weapon · 4 Projectile · 5 Blast · 6 Beam and chain · 7 Warning · 8 Field and cloud ·
8b Whirl, wall, tie, trap · 9 State on a figure · 10 Death · 11 Reward · 12 Mood · 13 Other kinds of games

## 1 Reading the tables

Times in milliseconds from the event. Sizes are for a figure of 1.8 m seen from 15 m, steeply from above, at about 110 px per metre. With a closer camera keep the times, begin with half the size and give more detail.
Seen from far above, standing things look short and flat things look large, so shapes on the ground carry most of the message. From a low camera it is the other way round.

These are the values we ended with, not laws. Start there and change one thing at a time.

## 2 Hit

| Layer | Time | Size | Note |
|---|---|---|---|
| star or splinter flash | 0 to 50 | 0.6 to 0.9 m | hard edges, turned a little each time; the only white |
| shape of the material | 0 to 300 | 0.7 to 1.2 m | flesh: splash along the blow; metal: long sparks; stone: chips; ghost: a curl |
| 6 to 16 small flying pieces | 200 to 700 | 5 to 17 cm | thrown *with* the blow and falling, not in a ball |
| light | 80 to 150 | radius 2 to 3 m | weak |

- **Critical or heavy:** not twice as large, but another shape in a reserved colour (ours: gold, 1 m, solid for 80 ms, gone after 100). Play it *instead of* the ordinary flash; together, the longer one covers the other, and ours was gold for a single picture.
- **Fast weapons, damage over time:** limit full contact effects per victim (ours: one each 0.25 s; those between get a small shape). Count the player's own blows separately, so that their hits are always answered. Critical ones always show.
- Shake belongs to blasts and to heavy hits *on* the player. We took it out of the player's own critical hits; the freeze of the animation and the shape are enough.

## 3 Blow with a weapon

The naive way plays a ready arc. It never fits: the arm is elsewhere, the arc is there before the blade, and a dagger and a maul look alike. What worked:

1. **Sample the weapon.** Each frame take grip and tip of the weapon from the skeleton, in the time of the animation, so a hit stop holds the trail too.
2. **Trail** between the samples: brightest at the newest, a thin bright line at the side of the tip, broken into bristles towards the old end. Put curved in-between samples in, or the arc has corners at low frame rates.
3. **Reach.** If the rules hit further out than the blade is long, let the trail open into a wave that runs from the blade to the tested range in about 85 ms, with the outer line brightest. That is honest and still belongs to the blade.
4. **Three kinds.** *Cut:* through the whole arc. *Thrust:* the wave opens to both sides from the point where the tip stops, plus one long narrow stroke. *Slam:* the same from where the head hits the ground, plus ring, dust and chips there. One arc for all three was the main reason why our spears and hammers looked wrong.
5. **End.** As soon as the angle turns back, the trail stops, narrows to a point over the last 30 degrees and dies. A ribbon that follows the return folds into a hard corner.
6. **Two weapons:** the hand that is drawn back furthest leads the wave, the other gets a short thin trail.

**Whirl** (turning on the spot for seconds): two opposite sweeps with a thin bright outer edge, fading *inwards* to nothing, a few streaks along the movement. Do not fill the disc; whoever stands in it must stay visible. Hero's colour, little white: three seconds of white beat every warning on the field.

## 4 Projectile

- Head: the brightest and hardest shape; a real small model if it is a thing (arrow, bolt, bottle, disc). Make it larger than the same thing in the hand, or it vanishes at a distance.
- Trail 0.15 to 0.4 s: thin at the head, widest shortly after, pointed at the end. It tells direction and speed.
- No light inside the model, it burns the head out. A little behind it and towards the ground is right.
- Hostile projectiles carry the danger colour in outline or core, and count as warnings in every rule about visibility.
- Impact in the direction of flight. A small "fizzled" effect when the range ends, or players believe they hit something.

## 5 Blast

| Layer | Time | Share of the radius | Note |
|---|---|---|---|
| flash | 0 to 200 | 0.5 to 0.7 | one, soft |
| core fireball, flipbook | 0 to 340 | 1.5 wide | the one big shape |
| 8 to 11 smaller ones running outwards | 30 to 700 | 0.55 to 0.8 each, starting at 0.3 to 0.4 | staggered; they show the size without closing the middle |
| shock ring on the ground | 0 to 400 | to 1.0, the tested limit | fast at first: 70 % of the way after a third of the time |
| wall of flame at the rim, mesh | 0 to 550 | 0.85 to 1.0 | half transparent |
| dust, starting near the rim | 100 to 900 | 14 pieces, each 0.9 to 1.9 m | falls behind the rim and not on the figures |
| stones | to 1400 | 12 to 14 pieces | with weight: gravity a little above the real one, a bounce |
| embers | to 1600 | 20 to 40 pieces | the last word |
| cracks, scorch | 0 to 3000 | 1.0 | glow gone by 1400, then dark and half transparent |
| light | 0 to 550 | reaches three times as far | |

A **blast larger than 4 m** has to run outwards: one short flash in the middle, then everything travels to the rim, and the middle is free after 0.35 s. **Chain reactions** want a clear gap between the links, about 0.1 to 0.2 s; that is what makes them a pleasure to watch.

## 6 Beam and chain

- Present on the first frame over its whole length, then 100 to 250 ms of flicker between several painted strips. Smooth scrolling looks like water.
- Lightning changes its shape in steps: one thick branch, one or two thin ones. Between targets a short gap, so the eye can follow the jumps.
- Lasting beams: thin core, wider torn coat, and a clear effect at both ends; the ends tell the story. Thinner over the own figure.

## 7 Warning (telegraph)

The most important kind in any game in which one can dodge.

- The outline of the area is there **at once and complete**. Inside, something fills up and is full on the very frame of the strike. So one sees where, and how much time is left.
- Hostile: danger colour, thick hard outline, teeth or arrows. Friendly: thin, own cool colour, about two thirds as bright, no teeth.
- Above all other ground effects; nothing may cover it before it has struck.
- Appears within 7 % of its time. Leave it out of every global "calmer" setting, or somebody dims it by accident.
- Its shape is what the rules test: circle, cone, line, ring. If the area follows the attacker, so does the picture; if it is fixed from a certain moment on, show that moment.
- Judge it on every floor of the game. On a floor of its own colour it needs a dark rim.

## 8 Field and cloud (seconds long)

- The **edge** carries the message: clear outline on the ground, and most of the puffs near the rim (at 0.8 to 0.95 of the radius). The middle thin: half as many, larger, more transparent.
- Not higher than the hip. Figures stand *in* it and not under it.
- Slow: 2 to 3 s for each puff, drifting.
- Ends visibly: thins out during its last second, or goes at once with an effect when something has used it up.
- Two fields on one another: one may fill the ground, the other keeps its edge.

## 8b Whirl, wall, tie, trap

Four shapes that lie between a field and a beam. Each has one thing that has to be told, and one mistake that is made first.

**Whirl that pulls** (2 to 3 s). *Told:* the direction, inwards. Two or three broken bands that turn at different speeds and *tighten*, streaks and debris that run from the rim to the middle and vanish there, a thin quiet line at the true reach. Turn the bands the way the figures are dragged. *First mistake:* a spinning disc; it says "blades" and hides whoever is in it. If it can take up gas, fire or ice, change the colour of all its bands at that moment and give it one accent of the new kind; form and speed stay.

**Wall** (a line across the way, some seconds). *Told:* where one can still pass. A line on the ground from end to end, and a body with a **front and a back**: we took the flames that normally run round a circle and squeezed the circle into a long narrow loop. *First mistake:* a row of single flames; it has gaps, players try to walk through them, and they are right.

**Tie between two figures** (rope, chain, drain). *Told:* who takes from whom. Drawn anew every frame between two *moving* points: hand and chest, not feet. Thick at the one who receives, thin at the other, drops that run along it. When it tears, the pieces fall; it does not just switch off. *First mistake:* too thin. From 15 m ours needed a dark body of 34 cm with a bright core of 13; a real rope is a hair at that distance. *Second:* the healing it gives plays the big healing effect several times a second; give it a small sign of its own in the colour of the tie, and no sound.

**Trap that lies in wait** (up to a quarter of a minute). *Told:* to its owner clearly, to the others fairly. Flat, a little brighter than the floor, a glint now and then; no movement otherwise, or a dozen of them take over the picture. The moment it breaks is a small blast by table 5, on the frame of the step. *First mistake:* it looks like the field that it leaves behind. Trap = whole and smooth with a clean edge, field = broken.

## 9 State on a figure (poisoned, enraged, shielded, slowed)

- At the feet (ring, small lamp), at the weapon, and as a coloured outline. Leave body and face alone. A haze over the figure looks good in the gallery and hides who it is in the fight.
- One small sign of the kind (drop, flame, star, chain link) every now and then is enough to tell which.
- When several states are on one figure, draw the one or two the player must know and leave the rest to the interface.
- Short clear effects at start and end, quiet between.

## 10 Death

- **Small enemies:** under half a second, always the same few shapes, made for thirty at once. Test exactly that.
- **Great ones, in three parts.** *0 s*, hard and short: flash, low ring of dust, cracks; nothing that covers the body. *0 to 1.5 s:* the body falls and is *seen*; a few embers, light on the ground that grows. *From about 1.5 s:* column of light and souls (or steam, sparks, confetti) while the body dissolves for 0.8 s, then the glow goes down. Rules and reward stay at 0 s; the sound can keep its long tail for the column. Our first version fired everything at 0 s, and one of the best animations of the game was invisible.
- Keep one number for "the body begins to dissolve" and let effects, body and sound read it. Three copies drift apart within a day.

## 11 Reward

Gold, experience, level up: upwards, round shapes, warm colours, a rhythm of small pops instead of one. Coins fly out, hang for a moment, then go to their owner and accelerate on the last third. It must not cover the next enemy, so the big shower comes only when the fight is won.

## 12 Mood

Embers, dust, fog, leaves. Count per *area*, not per emitter, or a large level is empty and a small one is full. Thin them out in the middle of the picture, where the play is, and before the lens. Fog below the knee of the figures. If you notice them while playing, halve them.

## 13 Other kinds of games

Reasoned from the same questions, not tried by us.

| Kind | What changes |
|---|---|
| First person | own muzzle flash very short and never on the aiming point; what comes from behind needs sound and interface; smoke is a rule of the game, so all machines must draw it equally dense |
| Racer | everything streams towards the camera: long shapes along the road, nothing in the middle where the next bend appears; boost at the edges of the picture |
| Puzzle, cards, phone | rhythm and reward are the content; short, so the next move is never delayed; large transparent areas are the first thing a phone cannot afford |
| Pixel art | draw on the pixel grid of the game, few pictures, no rotation in small steps, no soft fades: erode or dither |
| Realistic | same times, same order of attention; shapes from simulations or footage, little saturation, dust and light instead of rings; warnings need another honest carrier (posture, sound, a lamp) |
| Strategy | hundreds of small fights: one shape each, colour says who against whom, less when zoomed out |
