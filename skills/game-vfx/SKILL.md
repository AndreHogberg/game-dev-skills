---
name: game-vfx
description: Designs and builds visual effects for a game - hits, slashes, explosions, spells, projectiles, warnings on the ground, clouds, auras, deaths, pick-ups, fire, smoke, weather - and keeps the picture readable when twenty of them play at once. Use it when somebody says "the hits feel weak", "make the explosion look good", "I can't see anything in a big fight", "it looks like cheap particles", "the effects don't fit the drawn style", "players don't see the attack coming", or asks for particle, Niagara, VFX Graph or shader effects. Not for hit stop, camera and flinches (game-combat-feel), lighting levels (game-levels-lighting) or screen interface (game-ui).
---

# Visual effects

## What good looks like

Judge in the game, from the camera of the game, at full size, in motion. An effect is good when

1. a paused picture from the first tenth of a second tells who did what to whom, even without colours;
2. it shows the truth: its edge is the edge of what the rules test, its burst is on the frame of the hit;
3. it is over when it is over. A place that is safe again looks safe;
4. ten of them on one spot still let you see your own figure and the next danger;
5. it belongs to its game: same shapes, same edges, same handful of colours as the characters.

"More particles" is not on the list. Nearly every complaint we got ("weak", "cheap", "a mess") was cured by a clearer shape, a shorter time or fewer layers.

## Before you begin

| Find out | Why |
|---|---|
| Camera: distance, angle, vertical field of view, lines | pixels per metre = lines / (2 x distance x tan(fov / 2)). Decides the least width of a line and which side of an effect is seen |
| The rules: radius, arc, wind-up, moment of the hit, duration, who is hurt | the effect draws these numbers, it does not invent others |
| Style: art bible, one finished character | hard painted edges or soft photographs, how much black, how much glow |
| How many fighters at worst, on which machine | the budget is for the worst moment and not for one beautiful blast |
| What must be seen at all times | normally own figure, others, dangers still to come. This list drives everything below |
| Taste and age rating: blood, flashes | cheap to ask, expensive to redo. Flashing of large parts of the screen more than 3 times a second can cause seizures; leave it out |

At a camera of 15 m, 36 degrees, 1080 lines, one metre is 111 px: a spark thinner than 3 cm flickers, a ring line wants 8 cm or more, a
blast of 3 m radius fills more than half the height of the picture. For another camera scale these three with the formula.

## The way, step by step

### 1. List the events and give each a rank

Write down every moment that needs an effect before the first one is built. Rank them by attention:

1. danger that can still be avoided  2. own figure and what it just did  3. what happened to others  4. states and fields that last  5. mood (dust, embers, fog)

A higher rank may be brighter, larger, longer, more saturated than a lower one. When two compete, make the lower one quieter. Making the higher one louder works once; after three rounds of it nothing can be read.

### 2. Agree on a language

One page, before any picture: **one colour, one meaning** and **one shape, one meaning**.

- Hostile danger has a colour that nothing else uses (ours: red-orange, sharp teeth on the ring, a filled disc). Friendly areas are thin, calm, cool. Check the danger colour against the ground of *every* level.
- Every hero, team or weapon family has one accent colour. Its blows, projectiles and areas take it as a parameter, so one effect serves all.
- Never colour alone: about one man in twelve sees red and green badly. A warning also has its own outline and its own way of filling up.
- Element = shape and movement: fire licks upwards and tears, ice is straight and breaks, poison rolls low, lightning jumps in steps, spirits curl. Swap the colours in your mind; if one still knows the element, it works.

### 3. Time first

Block every effect with three grey shapes and correct times.

| Phase | Length | What it does |
|---|---|---|
| Anticipation | whatever the rules give, usually 0.25 to 1 s for things to dodge; 0 to 0.1 s for one's own quick blows | shows where and when, grows towards the moment |
| Burst | full strength on the first frame, largest within 30 to 100 ms | the only phase that may be white and large |
| Dissipation | 0.2 to 0.6 s for hits and blasts, darker and more broken with every step | clears the stage from the middle outwards |

The burst needs a hard start. An effect that fades in over 0.1 s feels late although it starts on the right frame.
Offset the layers: flash at 0, body at 0.03, dust at 0.1, embers last. When all begin and end together it looks like one sticker.
Tables for each kind of effect: `references/recipes.md`.

### 4. Shape in black and white

One main shape, one supporting shape, small accents, clearly different in size (about 70 / 20 / 10 of the area). Break symmetry on purpose: one long
spike, a torn side, a direction away from the blow. A perfect circle belongs to things that *are* a circle, such as a warned area.
Look at it as white on grey at its real size. If the shape is not recognisable there, no texture will rescue it.

### 5. Choose the means

| Means | For | Weak at |
|---|---|---|
| Ground decal | areas, rings, cracks, scorches, stains: everything that tells a *place* | falls on characters unless you forbid it; steep ground |
| Mesh with a shader | slash arcs, shock walls, columns, domes, spikes: everything with a known form | loose, changing things |
| Flipbook | one big changing shape (fireball, splash) seen for under half a second | longer life or close cameras: one sees the pictures change |
| Sprites that erode | smoke, dust, flames, souls: few, large, eaten from the edge | solid objects |
| Real small models | stones, bones, coins, shards, arrows | numbers in the thousands |
| Ribbon | trails of moving things | sharp turns |
| Light | tells the surroundings that something happened, 0.1 to 0.5 s | cannot replace the shape |

A blast that convinces has most of them once: decal, flash, body, solid pieces, dust, light. That is 8 to 13 layers for a big spell; the median over our whole game was 5, the largest effect had 20. If a layer can be switched off without anybody noticing, delete it.

Making the pictures and pieces: `references/textures-and-meshes.md`.

### 6. Show the true reach

Draw rings, arcs and beams at run time from the numbers of the rules, upgrades included. The brightest line is the limit; what flies further (smoke, sparks) is dimmer. Test with a target one step inside and one step outside. Find out what exactly the rules test: if a body is hit as soon as its *edge* is inside, the line stands for edges and not for centres. Otherwise the quarrel "I was outside" begins, and the player is right.

### 7. Build effects as data

Describe an effect as a list of layers with numbers and curves in a text file, and let a small player or a script turn it into the engine's form. What it paid back: all effects can be changed at once ("white cores 15 % less"); a change is seen without compiling; an automatic check can run through all of them; old and new data can be compared in the same fight.

- Sizes and speeds as shares of the radius that the rules pass in, so one description fits every upgrade.
- Colours relative to the owner's accent ("accent, a third lighter").
- **Combinations as data too:** a table "field A + trigger B -> reaction R", where R is an ordinary effect that gets the size of A. Let the field announce it (its edge lights up while somebody aims the trigger at it), and make reactions few and clearly bigger than their parts. Which pairs exist is decided by the rules of the game, not by the effects.

### 8. Look at it properly

Build a gallery early: each effect, triggered through the real calls of the game, game camera, fixed time step, pictures at about 0, 33, 67, 100, 133, 200, 300, 500 ms, on the **real floor in the real light**. `scripts/pair_sheet.py` puts before and after above each other. An empty dark stage flatters everything; many of our corrections became visible only on the pale floor of a real level.

### 9. Then in the thick of a fight

Every effect passes alone. Together they are a wall. Follow `references/readability.md`: a rule that thins out what is stacked, and a ruler (`scripts/hidden_ruler.py`) that *measures* how long a figure or a warning is hidden. Our limits: nobody who matters less than a third visible for longer than 0.35 s, and nothing larger than 4 m closed over a figure for longer than that.

### 10. Cost

Expensive is usually not the number of particles but the **area painted several times over**: big soft sprites close to the camera. So: few large ones, fade what is near the lens, no sprite larger than half the picture for more than a few frames. Fill pools while loading and draw every material once unseen; the hitch at the first explosion is usually a shader being built. Measure the worst moment with effects drawn and hidden in turns, and compare medians, not single frames.

## Traps we paid for

| Symptom | Cause | Cure |
|---|---|---|
| The slash is a ring round the figure and does not fit the blow | a ready arc is played, whatever the arm does | sample the real weapon each frame and draw the trail from it (`recipes.md`, 3) |
| Trail ends in a hard corner | at the end of the blow the blade turns back and the ribbon folds | end the trail where the angle turns, taper it to a point, begin a new one |
| Hits look weak although bright | the shape grows in slowly, or it is as bright as ten others | full size on the first frame; own hits stronger, others quieter |
| The special hit looks like the ordinary one | both effects are played, and the ordinary one lasts longer and covers the special one | play the special one *instead*, never on top; film it at 30 ms steps to see it |
| Everything is white | several additive layers on one place | a coloured body painted over (normal blending), only the core added. One white thing at a time |
| Black or burnt out in another level | brightness was tuned to one exposure | multiply with the inverse of the exposure, or fix the exposure |
| The ground looks dangerous after the blast | cracks glow on for seconds | down to dark red within 0.4 s, out by 1.4 s; only fields and warnings may keep glowing |
| Stains look stamped | one round splat, turned at random | several shapes that have a direction, laid along the blow (`scripts/spill_shapes.py`), never the same twice in a row |
| Stains become a carpet | each lives for itself | a new big one lets those under it fade within about a second; at most three small ones per spot |
| A fighter is covered by their own state (rage, burning) | glow or haze is placed on the body because that is easy | everything lasting over half a second goes to the feet, the weapon and the outline |
| A figure or arrow burns out from the inside | the lamp of the effect sits inside the model | at the feet, behind, or in front; never inside |
| Erosion does nothing at first, then all is gone | the noise is not evenly spread | equalise it (`scripts/pack_fx_texture.py` does) |
| Huge white balls in menus and close shots | dust motes right before the lens | fade by distance; ours begin at 3 m and are full at 8 m, for a camera 15 m away |
| A long effect ignores a fast change at its start | its curves are stored with few samples over the whole life | sample finer at the start, or split the layer |
| The death of a great enemy is not seen | the burst covers the falling body | short hard blow, then nothing over the body for 1.5 s, then the great farewell while it dissolves |

What belongs to one engine: `references/unreal.md`.

## How to check, and what each check misses

| Check | Shows | Does not show |
|---|---|---|
| Gallery sheet at 100 %, before beside after | shape, colour, time in steps | movement between the pictures, the crowd |
| Film in the real game, one picture each 33 ms | whether effect and animation belong together | whether a player notices it |
| Ruler in a real fight, with and without effects | hidden figures and warnings, in seconds | *distraction* by something bright elsewhere |
| Automatic run over all effects without a renderer | layers that never draw, broken data | whether it is beautiful |
| Somebody who does not know the game: "what just hit you?" | whether the language works | causes. We had too little of this |

## What did not work, and what we do not know

- Generated flipbooks with more than 16 pictures: the shape jumps from one picture to the next. 16 played in a third of a second, blended, is about the limit.
- A critical hit as a big star (1.6 m, 220 ms): it covered the enemy's flinch, which is the better proof of the hit. At 1 m and a tenth of a second it is stronger.
- The rule for crowds halved our hidden moments (15 to 7 in four measured fights) but did not end them. What is left are large area spells of several players on one spot. That may need a rule of the game and not of the effects.
- All of this was made with a camera far above the figures, in a painted style. For first person, side view and photographic looks we give reasoning, not experience. About virtual reality we know nothing.

## Files

| Read or run | When |
|---|---|
| `references/recipes.md` | building one kind: hit, blow, projectile, blast, beam, warning, field, state, death, reward, mood; other kinds of games |
| `references/readability.md` | more than a handful of figures, or "I can't see anything" |
| `references/textures-and-meshes.md` | making sheets, splashes, strokes, solid pieces |
| `references/drawn-look.md` | the game is painted, inked or cel-shaded: flat tones, hard edges, no glow, no fog |
| `references/unreal.md` | anything in Unreal (seen in 5.9), Niagara by script |
| `scripts/pack_fx_texture.py` | painted black-and-white picture -> texture that can be coloured, eroded and lit |
| `scripts/spill_shapes.py` | splashes and stains with a direction |
| `scripts/pair_sheet.py` | before and after, picture by picture |
| `scripts/hidden_ruler.py` | how long is somebody hidden? |

The scripts need Python 3.9 or later with numpy, scipy and pillow; each explains itself with `-h`.
