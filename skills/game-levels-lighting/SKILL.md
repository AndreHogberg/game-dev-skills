---
name: game-levels-lighting
description: Plans, dresses and lights the places of a game - arenas, towns, tracks, corridors, dungeons, menu and result scenes - so that figures, dangers and the way on stay easy to read and every place has one mood. Use it when somebody says "the level looks empty", "I can't see my character", "you don't see where the next bend goes", "everything is too dark / too busy / too blue", "it looks flat", "the floor repeats", "make this map look finished", "light the menu scene", or asks for ground, set dressing, fog, night, a bright day, torches, spectators or the edge of a map. Not for making the single props (game-blender-props), particles and spells (game-vfx) or the whole look of a game (game-director, game-concept-art).
---

# Levels, ground and light

## What good looks like

Take ten pictures from the camera of the game, with figures in them, at places a player really reaches. It is good when

1. the eye finds the own figure first, then enemies and danger, then the way on, and the scenery last - also in a small grey copy of the picture;
2. one sentence describes the light of the place ("cold moon, warm fires at the stalls") and nothing in the picture contradicts it;
3. the floor is calm where people fight or drive, and rich where nobody needs to look;
4. one can say of every object who put it there;
5. nothing repeats in a way that one can point at, and nowhere does the world visibly end;
6. what looks solid is solid, what looks open is open.

A beautiful empty picture proves nothing. The commonest result of a week of level art is a lovely place in which nobody can find the hero.

## Which camera do you have?

Most rules about light and edges are rules about a camera. Find your row first; later chapters say "your row" instead of repeating it.

| Camera | Key light | Fill | Haze and edge | Value plan (step 3) | What the scripts need |
|---|---|---|---|---|---|
| **From above, never turns** (about 50 degrees down, 15 m). *Tried: one finished game, dark figures, painted style* | from behind the figure and to one side, 50 to 60 degrees high, so that the shadow falls sideways or a little towards the camera | from the camera side, no shadow, 1/3 to 1/2 of the key | haze starts behind the play area; the edge darker and duller than it | figure against the **floor**: column A | `--at 50,50`, `--camera 53,15,36,1080`, `--body 1.8` |
| **Chase**, behind and above the figure, turns with the way. *Tried: one trial track in Blender, light ship, bright day, no players* | one compass direction for the whole map. No side of the picture is "behind left" for long: turn the sun and count how many of the signs and landmarks that matter are lit from the front, and take the best (5 of 8 rows for us). The rest get a little glow of their own (0.2 of their colour) | none that follows the camera; the sky does it | haze counted from the **eye**, from 3 seconds ahead on (130 m at 40 m/s). By day the distance is *lighter* and duller, not darker | figure against the way, **and the way against what lies beside it**: column B | the figure stands low: `--at 50,69`; `--camera` with the line from the eye to the figure, not the tilt (19.7 instead of 9 degrees); `way.py` with `--chase 9.5,4.6,-9` |
| **First person.** *Reasoned, not tried* | as chase out of doors; indoors the lamps are the key, one main one per room | weak and from everywhere, or opponents become black shapes | haze behind the distance at which one fights | opponents and doors against the **wall behind them**, not the floor | the opponent at fighting distance as the figure: `--camera 0,DISTANCE,FOV,LINES`; `way.py` with `--chase 0,1.7,0` |
| **From the side.** *Reasoned, not tried* | from above in front, one side, never turns | from the camera | per layer: each layer further back paler (day) or darker (night); in front of the play layer few dark shapes | figure and footholds against the **layer behind them** | `--camera 0,DISTANCE,FOV,LINES`; footholds with `outline.py`; no `way.py look` |

Another camera (isometric, split screen, VR, phone held upright)? Take the nearest row, say so, and trust the pictures more than the numbers. Also ask for the **other** cameras of the game (menu, shop, victory, replay): step 11.

## Before you begin

| Question | Why |
|---|---|
| **Camera(s)**: angle, distance, field of view, lines, does it turn | the row above; decides what is floor, wall or sky at all |
| **How fast does one move**, usually and at most | seconds until a decision, distance of signs, size of everything that is to be read |
| **Who moves here, and how light or dark are they?** Measure in the engine, not in the texture | the floor is chosen against them |
| **Rules of play as data**: walkable area, way, blockers, spawns, goals, ranges | the ground plan comes from there |
| **Reserved colours** (own figure, danger, pickup, team, "the way turns here"), and who may wear them | the scenery has to keep off them - your own later pieces too |
| **What is made already, what is coming, who makes it** | stand-ins with the right size and name |
| **Weakest machine** | how many shadows and how much fog you may plan |

    pixels per metre = lines / (2 x distance x tan(vertical field of view / 2))        15 m, 36 degrees, 1080 lines: 111

What is below 3 to 4 pixels is not detail but noise. At 111 pixels per metre a pebble of 3 cm is noise, a paving stone of 40 cm is a shape; 90 m down the road everything under 30 cm is noise.

**The game belongs to the owner.** Width of the way, slopes, blockers, camera and speed change how it plays. If hills, a wider lane or a higher camera would cure the picture best, *propose* it with the reason
and go on with what you may change.

## The way, step by step

### 1. From the rules to the ground plan
Write per zone: what do players *do* here (fight in the middle, flee, wait, shop, watch, brake for a bend), for how long, how many bodies. Then draw only circles, boxes and lines:
blockers, spawns, goals, the ways between. Check it as data before anybody builds: `scripts/points.py area.json --lanes` gives the widest body that gets from A to B and the narrowest place,
`--along` finds what stands on the way itself, and both give test places. A crowd needs lanes of 4 to 5 body widths; in our arena six decorative circles had closed lanes that looked open on paper.

Three rings help in most genres: **play** (flat, calm, nothing that catches a foot), **border** (blockers, landmarks, light sources), **backdrop** (never reached; carries the mood).
For a track or a corridor the rings become strips to both sides of the way (our track: verge to 12 m, border to 45 m, then backdrop).

### 2. Grey boxes, real figures, fixed pictures
Block out with boxes of true size and put the real figures in. Now set up the automatic pictures (step 10): 8 to 12 fixed views per zone; along a way one every 2 seconds, or two and one seconds before each bend
and in it (`points.py --every`, `--bends`). Do it before the first texture. Every later decision is a comparison of two pictures from the same place.
Whatever stands between the eye and what one must see is kept low, further out, or turns see-through. With a camera that never turns that is the camera side of the play area; on a way it is the inside of each bend.

### 3. The value plan
Decide in numbers how light things are **in the final picture** (CIE Lab lightness L, 0 to 100), before colours and textures:

| | A: from above, dark figures, night and gloom | B: chase, light figure, bright day |
|---|---|---|
| own figure, mean | 20 to 28 | 72 |
| floor or way under it | 45 to 55, middle 80 % within about 30 | 43, middle 80 % from 36 to 52. Much darker looked like night, by eye |
| what lies beside the way | - | 20 or more away from the way; ours 27 |
| loose things on the floor | within 10 of the floor | same (reasoned) |
| marks that guide (arrows, edge lines, kerbs) | - | light parts 90 and more. Coloured parts at 54 sank into the trees (57) |
| an enemy that must not be mistaken for loose things | 15 or more away from *them* | same (reasoned) |
| above 80 | only light sources and pickups | cannot be reserved: sky 75 to 83, snow, clouds, white signs are all there. Keep a *colour* free for pickups instead |

A light figure at night or a dark one by day: not tried. Turn the plan round (floor 25 to 40 for a light figure at night) and measure.
Aim for 20 to 25 steps of lightness between figure and floor, wherever a player can stand. Figures of all shades in one game? Then a middle floor cannot serve everybody:
help the figure (a lighter cape or hood, a contact shadow, a ring at the feet, a game-drawn outline) instead of chasing the floor.
Hue is the second help and weaker: strongly blue floor plus dark red figure measured 24 in Lab and still looked "nearly gone". Greyer and lighter floors cured it.
`references/light.md` tells how to raise the floor without raising the figure, and what day and night do to these numbers.

### 4. The way on
Wherever players move along something (track, corridor, path, row of ledges) this comes before all decoration, and it is what owners mean by "you don't see where it goes".

1. **Count**: `scripts/way.py plan` with speed and camera. How many lines high is the way one, two, three seconds ahead? For our chase camera 46, 18 and 9 of 1080. Under about 40 no paint on the ground can show it.
2. **What stands up goes to the outside of the bend, the inside stays low.** Looking along the way the eye hits the outer side; a row of things there draws the bend. Things on the inside hide it.
3. **The way differs in lightness from what lies beside it.** Grey road on green grass: 46 steps of colour, 2 of lightness, gone in a grey picture. A darker road made it 27.
4. **A landmark on the extension of every straight**, a different one each time.
5. **Nothing lies.** At each place: what pulls the eye, and does the way go there? Bright gaps, other pieces of road and pretty things on the wrong side say "this way".
6. **Speed gives size**: distance = speed x seconds; there a board needs about 28 pixels and its strokes 5. Two-coloured blocks have to be longer than `2 x speed / frames per second`, or they flicker.
7. **Alone first.** Build only this, take the small grey pictures, and go on when the next bend is clear at two seconds. `way.py look` measures it: "in grey the way vanishes" or "clear".

Reasons, corridors, woods and side scrollers, line of sight from the plan: `references/way.md`.

### 5. One light idea per zone
One sentence, one main direction, one temperature contrast. Then give each light a job from this list, and take out every light without one:
**key** (direction, shadows), **fill** (how dark is dark), **sky** (colour of shadows), **motive** (fires, windows, signs: where to go, where danger is), **figure help**. Directions: your row.
Order that works: exposure fixed -> key alone -> sky and fill until dark figures keep their arms -> motives -> fog -> grading last and little.
Check: switch off everything except the key. One should still recognise the place. Then the test pictures.

### 6. The ground
It fills more than half the picture in games seen from above and gets the least attention. Build it from layers, each with a reason: base, second soil, paving with
joints, wear where feet go, dirt where they do not, water in the low places, growth on the shady side, marks of what happened here. Never one tiling texture.
Two kinds of marks: **loose things** (stones, leaves, stains) stay calm, near the lightness of the floor; **guide marks** (arrows, edges, zones) are loud on purpose. What is neither goes out.
How, with depths and widths: `references/ground.md`. Read it before the first floor.

### 7. Edge and backdrop
Walk along the border with the real camera and look what comes into the picture. It has to be *more place*, not a wall of fog: continue the same ground (mirrored maps have no seam),
let it rise a little, put big simple shapes there, duller than the play area; darker or lighter: your row. Leave one or two views into the distance.
The border itself needs a reason (fence, water, cliff, spectators), and has to look as closed as it is.

### 8. Set dressing with a reason
Not "barrels in the corner" but "the smith's coal, his broken cart, the rope that he uses". Per zone 5 to 8 tiny stories of three to six pieces, dense
at the border, almost none on the play ground. For each piece: who put it there, why has nobody taken it away? Pieces that fail the question go out; that is why candles beside
the barrels looked wrong although they were pretty. `references/dressing.md` has distances, repetition, spectators, see-through things, and what a view from above finds.

### 9. Small lights, effects, sound places
Set lamps, fires, smoke, drips and motes by named anchors that carry colour, size and strength, so that effects and sound can arrive later and find their place.
Keep light sources clear of surfaces (a lamp 0.5 m from its post burnt the wood to gold). Give the visible glow, the light on the floor and the effect one common position and colour.

### 10. Pictures, numbers, round again

1. **Fixed views**, automatically, from the running game: `references/checks.md` has the recipe and the faults that make such pictures lie; `scripts/blender_pictures.py` is a whole machine for a level in Blender.
2. **The way**: `way.py look`, if there is one.
3. **Outline test** over the whole walkable area: `scripts/outline.py` with the places from `points.py`. This finds the bad corners; beautiful views never do.
4. **Squint test**: `scripts/squint.py` - is the figure the first thing, how loud is the floor. It says little about a large figure, and nothing about the way; an empty place passes it easily.
5. **Old beside new**: `scripts/sheet.py`, in colour and small in grey, with the time the level was built.
6. **Look**, at full size, for ten minutes, and write down the three weakest things. Numbers do not see that a skull shows its back to the camera, or a rock on the road.
7. Someone else looks. Maker's eyes go blind within hours.

Then change *one kind of thing*, take the same pictures, put old beside new.

### 11. Close cameras
Menu, choice of character, victory: the same place from eye level is another place. The floor shrinks, sky, upper storeys and faces come in. Budget it as its own scene
with its own light numbers (we lower the light on the floor to a third there, else it looks like snow), check what stands within 5 m of the lens, and move the camera
through its whole path: at one end ours was inside a tent.

## Order of work

1. rules as data, lanes, test places; 2. grey boxes with real figures; 3. automatic views; 4. the way on, alone; 5. key, fill, exposure on grey; 6. **one piece finished completely**, with ground, props,
light and effect: this is the bar and shows what every kind of piece costs. Where one stands and fights that is a corner of 10 x 10 m, where one moves on **a stretch of three seconds with one bend in it**;
7. ground of all zones; 8. big pieces and backdrop; 9. light with real materials; 10. dressing; 11. effects and moving things; 12. close cameras; 13. critic's round and corrections; 14. speed.
Ground before props, because every prop is judged on it. We did light too early, on unfinished materials, and had to set it again and again; and we once built a whole track at once and then had every fault of the kit eight times.

## Decisions and their reasons

- **Fixed exposure.** Automatic exposure makes every comparison worthless and takes the darkness out of the dark places. (A first-person game that goes from a cellar into the sun may need it; then fix it for the test pictures.)
- **Levels as scripts and tables** when there are several zones, many rebuilds or many hands: positions, lights and materials in files, the level is a product. Rebuilding took us minutes and cost no
  hand-made work. With one small level and a person who likes the editor, place by hand; keep the lights in a table all the same.
- **Dice with a fixed seed, and always thrown.** To remove a scattered piece, skip it *after* its random numbers were drawn. Otherwise every later piece moves and the approved picture is gone.
- **Calm by grouping, not by emptiness.** Ten stones in two groups are calmer than four evenly spaced.
- **Direction signs by light**: at night the lightest calm area draws the player. Use it for the way on, never for a dead end. By day everything is light; there contrast, rows and landmarks draw.
- **Fog is a colour of distance**, not a veil. It never lies over what one has to read.
- **No decorative rim light on figures by feeling.** Seen from above it made every one of six measured heroes harder to see (see `references/light.md`). Measure yours; at eye level against a dark wall it can help.

## The mistakes that cost us most

| What one sees | Cause | Cure |
|---|---|---|
| Hero vanishes on the floor; more fill light does not help | fill lifts both together | light or paint the floor alone, take blue out of it, keep moss and stains near the floor's own lightness |
| All numbers are good and the owner still does not see the way | the scripts for the figure were asked, nobody measured the way | `way.py`; a grey picture without the figure in mind |
| "Nothing has changed" after an hour of light work | the build step had failed, the pictures (or the film) showed the old level | print the build time of the level on every sheet and into every film; stop the chain when a step fails |
| The log says done, the pictures are not there | relative path, resolved against another folder | absolute paths; count the files, then say done |
| White popcorn all over the steps | many small pale candles, flame and wax equally light | fewer, thicker, darker wax, one flame as a warm point of 6 pixels or more |
| Bones taken for enemies, leaves for pickups | same lightness or colour as something that matters | loose things within 10 L of the floor; reserved colours stay reserved |
| Puddles look like torn paper, or like blue film, or like a shadow | sharp clouds mirrored; too even a colour; no rim | mirror a blurred sky, half as bright, soft wet rim around |
| Floor swallows feet, figures float | relief above the zero line; no contact | relief goes *down* from the walking height; contact spot plus one clear shadow |
| Hut in the lake, rock on the road, people in the air | placed by numbers, judged from the play camera only | one picture from straight above after every build, `points.py --along` |
| Coloured patch inside a see-through pillar | the ring at the figure's feet takes the width of its line from `fwidth`; where a dithered thing jumps in depth from pixel to pixel, that width grows as large as the ring | limit the width in the material of the ring |
| Backs of heads, tops of signs | modelled for eye level, seen from above | tip them; at the near edge of the picture the camera looks down much steeper than in the middle |

All of them, with details and the engine ones: `references/traps.md`. Look there first when something is odd.

## References

| Read | When |
|---|---|
| [references/way.md](references/way.md) | somebody moves along something: signs, bends, landmarks, speed |
| [references/ground.md](references/ground.md) | before the first floor; puddles, paving, tiling, tracks, sand |
| [references/light.md](references/light.md) | before setting lights; figure against floor, colour, edge light, shadows, night, day, cost |
| [references/dressing.md](references/dressing.md) | props into place; repetition, edges, spectators, reserved colours, see-through things, close cameras |
| [references/checks.md](references/checks.md) | setting up automatic pictures and checks; what each one misses |
| [references/traps.md](references/traps.md) | something looks wrong and you do not know why |
| [references/unreal.md](references/unreal.md) | the project uses **Unreal** (seen in 5.9) |
| [references/godot.md](references/godot.md) | the project uses **Godot 4** (names looked up, nothing tried) |

**Unity** (from reading, not tried): rendering layers in HDRP and newer URP separate light from shadow casting, look there for a light on the ground alone; decals are limited by layers too.
**Any other engine**: only the picture machine and the flat pictures have to be built new (`references/checks.md`).

## Scripts

Python 3.10+ with numpy, scipy, Pillow. They read pictures and small JSON files, know no engine, and run from any folder; `--help` prints the manual.

| Script | Does |
|---|---|
| `scripts/points.py` | walkable area, unreachable corners, width of lanes and their narrowest place, things on the way, test places over the area or along the way |
| `scripts/way.py` | does one see where the way goes: from the camera alone, from the plan, in the pictures |
| `scripts/outline.py` | share of a figure's outline that can be told from the ground, per place and setting of light, worst first |
| `scripts/squint.py` | is the figure the first thing one sees, what is the strongest rival, how loud is the floor |
| `scripts/sheet.py` | old beside new, in colour or small and grey, with the time the level was built |
| `scripts/repeat.py` | marks in a floor that come again after a fixed step |
| `scripts/spread.py` | deals variants (spectators, trees, crates) so that twins stand far apart |
| `scripts/blender_pictures.py` | picture machine for a level in Blender: game, flat colours, key alone, from above, tries of light, film |

`scripts/README.md` has the made-up examples with which they were tried.

## What we do not know

- "Readable" means our measures and our eyes. No test with players has judged it.
- Tried: one camera from above in a finished game, one chase camera on one trial track that was never a game. First person, side view and phones are reasoned from it.
- The limit of 28 in the outline test was set by eye on one zone; the limits of `way.py` stand between two states of one track.
- The cost of our light was not measured when this was written; the advice on speed is general practice, marked as such.

Neighbours: `game-concept-art` (the look), `game-blender-props` (the pieces), `game-vfx` (fire, smoke, spells), `game-combat-feel` (telegraphs, camera), `game-ui` (menu on top of the scene), `unreal-game-engineering` (streaming, builds, speed).
