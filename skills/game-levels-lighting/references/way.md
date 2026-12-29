# The way on

For everything in which somebody moves along something: race track, road, corridor, path in the wood, side scroller. The question is not "is it pretty there" but "do I know
one, two, three seconds before I am there where it goes". Contents: 1 count first, 2 outside high and inside low, 3 landmarks, 4 signs that do not lie, 5 the way first and alone,
6 speed and sizes, 7 blocks that repeat, 8 the same in other games, 9 checks, 10 where the numbers come from.

## 1. Count first

On flat ground the way shrinks in the picture much faster than one thinks. `way.py plan` prints it for your camera. For an eye 4.6 m above the road, 9.5 m behind the figure, 52 degrees, 40 m/s, 1080 lines:

| Ahead | Lines of road until one second later | 1 m upright is | Board | Stroke of its sign |
|---|---|---|---|---|
| 1 s = 40 m | 46 | 22 px | 1.3 m | 0.25 m |
| 2 s = 80 m | 18 | 12 px | 2.3 m | 0.45 m |
| 3 s = 120 m | 9 | 9 px | 3.3 m | 0.65 m |

A bend that begins in two seconds is a stripe of 18 lines. No paint, no better road texture and no light on the ground will show it. This one calculation decides what you build, so do it before anything else.
As a rule from one track: where a second of the way has fewer than about 40 lines, things that **stand up** have to show it.

Three cures change the game itself: a higher or steeper camera, small hills and banked bends, a slower pace. They often work better than any dressing. Propose them to the owner; do not build them unasked.

## 2. Outside high, inside low

When one looks along the way, the eye runs straight on and hits the **outer side of the next bend**. What stands there is seen first and longest, so that is where the bend is told: wall, bank, a row of boards or
trees that follows the curve, a lit house front. A row is better than a single thing, since its line *is* the shape of the bend.
What stands on the **inside** covers the way behind it. Keep it low (under about 1 m for an eye at 4 to 5 m), or thin, or far back from the edge.

- `way.py sight` tests the plan: which tree, hut or person cuts how many lines of sight. On our track, which had been cleared by such a test from the start, only spectators, posts and one bush were left.
- In an S the outer bank of one bend stands on the inside of the next one. End it some metres before (we took 14 m on a road 14 m wide).
- The way has to differ from what lies beside it **in lightness**, not only in colour. A grey road on green grass measured 46 steps of colour and 2 of lightness: fine on the screen, gone in a grey copy, and weak
  for everybody who glances. A darker road, 27 steps, cured it. A light line along the edge helps near the player and melts away in the distance.

## 3. Landmarks

- One at the end of each straight, on its extension: that is where the eye rests, and it says "this is the bend at the lighthouse".
- A different one for each bend or corridor. If all bends carry the same boards and walls, the landmark alone tells them apart. This remained the weakest point of our track.
- One in the middle that can be seen from everywhere (giant tree, tower, crane). It tells where on the map one is.
- Big, simple, with an outline of its own against the sky. It may be far away.

## 4. Signs must not lie

Go to each fixed place and ask: what pulls my eye, and does the way go *there*? A bright gap between trees, a second piece of road seen over the wall, a balloon over the wrong side, a footpath that joins the road
all say "this way". Two of our balloons hung on the wrong side for the next bend until we took them away.
Marks that mean "the way turns here" get a colour and a pattern of their own, and nothing else may wear it. Give them a light and a dark part: our red parts had the same lightness as the trees behind them, and in grey only the white ones showed.
More arrows for a sharper bend is understood without explanation, but it has to be true for every bend.

## 5. The way first, and alone

Build in this order, and take pictures after each step from the same places:

1. bare way and grey boxes; `way.py look` and a small grey sheet (`sheet.py --grey --width 240`): that is the state to beat;
2. **only** what shows the way: lightness of the way, edge, walls, boards, landmarks. New grey sheet. Is the next bend clear at two seconds? If not, do not go on;
3. places, houses, woods, people; again the grey sheet: did the dressing cover what step 2 had won?

We put everything in at once and could not say afterwards how much the boards alone had brought.

## 6. Speed and sizes

    distance = speed x seconds                     pixels per metre there = lines / (2 x distance from the eye x tan(vertical field of view / 2))

- Two seconds is a good distance to show a turn, three for a sharp one after a long straight (reasoned, not tested with players). Marks that count down (3, 2, 1) only make sense after a straight that is longer than that.
- Boards of 28 pixels with strokes of 5 to 6 pixels were easy to read; under 3 to 4 pixels everything is noise.
- At double the speed every sign moves out to double the distance and has to be twice as big. So ask for the top speed, not for the usual one.
- Paint on the way is seen at a flat angle: draw arrows several times as long as wide (ours were 13 m long).
- Speed itself is felt by things that pass close by at an even distance: posts, slabs, lamps, trees. We had posts every 16 m and seams every 24 m at 40 m/s and liked it; no test.

## 7. Blocks that repeat

Kerbs, walls and fences in two colours can flicker. What counts is how many blocks pass in one frame:

    blocks per frame = speed / frames per second / length of a block

Under a half: calm. Near one: in every picture the colours have changed places, and it flickers. Near two: they seem to stand still, in between to run backwards. This is arithmetic; we have seen only the calm case
(4 m blocks at 40 m/s and 30 or 60 frames). Take blocks at least `2 x speed / frames` long, and count with the slowest frame rate you allow. Things that are all equal, like posts, count from one to the next as two blocks.

## 8. The same in other games

Only the track was tried; the rest follows from the same reasoning.

| Game | The way | Outside of the bend | What lies |
|---|---|---|---|
| Corridor, first person | floor and the line where it meets the wall | the wall opposite, seen through the opening: light it, give it one thing to look at | a door that does not open but is the brightest place |
| Path in a wood | trodden ground, lighter and calmer than the rest | a leaning trunk, a rock, a gap with sky behind it | gaps between trees that lead nowhere |
| Side scroller | the upper edges of what one can stand on, against the layer behind | the edge of the screen: the next foothold has to look in before one jumps | platforms in the back layer with the same edge as real ones |
| Town, seen from above | lanes between the blocks | the corner house where two lanes meet | courtyards as light as the lane |

In a side scroller there is no line of sight and `way.py look` does not fit; use `outline.py` with the platform in the flat colour instead of the figure. There "ahead" is the distance from the figure to the edge of the screen: divide it by the speed and you have the seconds.
In walking games the seconds are the same and the metres small: at 4 m/s three seconds are 12 m, so the size of signs is hardly ever a problem there, and light and gaps decide.

## 9. Checks

| Check | Finds | Misses |
|---|---|---|
| `way.py plan` | whether paint can work at all, sizes | hills, bends |
| `way.py sight` | things that stand in the way of the eye, before they are built | leaves and gaps; things without `top` |
| `way.py look` | hidden pieces, lightness way against surroundings, over all places. It gives no verdict when the numbers of the camera clearly do not fit the pictures; a small error can slip through, so look at the dots on the sheet once | whether signs are *understood*; whether they lie |
| `points.py --along` | things that stand on the way | things that hang over it |
| small grey sheet | what is left at a glance | time |
| film at true speed | flicker, late signs, wrong pull | - |
| people who do not know the way | the truth | - |

A test that looked good and proved nothing: we showed small grey stills, shuffled and mirrored, and asked whether the road 80 m ahead goes left or right. 20 of 22 right with the bare road, 21 of 22 with the finished one. A still picture
gives all the time in the world, and the judge had built the track. If you do it, show each picture for a third of a second, to somebody else.

## 10. Where the numbers come from

One trial: a flat closed road of 807 m with 8 bends, 14 m wide, 40 m/s, light ship, bright day, camera behind the ship, 25 fixed places, pictures from Blender. Measured from 1 to 2.75 seconds ahead, mean of all places:

| | bare | finished |
|---|---|---|
| hidden | 0 % | 2 % |
| colour, way against beside it | 46 | 49 |
| the same in lightness | **2** | **27** |
| strongest thing on the edge against the way | 2 | 36 |
| height of that piece of way | 46 lines | 46 lines |

No player has driven it. The verdicts of `way.py` (under 10 vanished, under 20 weak) stand between these two states and nothing more.
