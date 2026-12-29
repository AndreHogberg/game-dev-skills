# Checking an interface

Contents: 1 Demo mode · 2 Made-up data · 3 Taking the pictures · 4 The rounds of checks · 5 What each check misses · 6 Reviews · 7 Traps

An interface has far more states than anybody clicks through. In our case about 70 named states at three window sizes, that is 210 pictures after every larger change. This is only possible when the game takes them itself.

## 1 Demo mode

A command line switch, only in development builds: `MyGame -UiDemo=shop,results -Res=1280x720 -Tag=after`.

Parts:
1. **A list of screens**: name, seconds until the picture, a function that sets the state, and a function called each frame for things that happen on the way (at 0.7 s the pointer goes there, at 2.0 s a message arrives).
2. **A false source of data.** The interface reads its state from the same place as in a real match, and the demo mode writes there. It must not call the widgets directly, or one checks a different program.
3. **A false world.** A few figures at chosen places in the real scene with the real camera, so that bars, names and numbers have something to hang on and text stands over a real ground.
4. **A pointer that can be placed**, for hover states. Outside these moments it rests in a corner, or it lights up things by chance.
5. **A long subtitle on every screen** as a second switch.
6. The picture: wait, save as `<tag>_<screen>.png`, next. After the last one quit with exit code 0; an unknown name prints the list and fails.

Names in families (`shop_empty`, `shop_poor`, `shop_full`), and `-UiDemo=shop` takes all that begin so.

Add the state to the list **before** fixing a reported fault. Then the picture proves the fault, afterwards the cure, and it stays checked.

## 2 Made-up data

Do not use pleasant data. This set found most of our faults:

- names: the longest allowed with wide letters, one of two letters, one with a capital, a number and a blank;
- money 0, 7, 1,240 and 98,765; damage 3 and 12,480; a boss with 9,400 health and a tick for each 200 (too many);
- bag empty, full, and full while a sixth thing is offered;
- one ability, all four, and one of them on the highest level;
- first round and tenth round, everybody alive, one left, oneself dead, oneself out for good and watching;
- 9 seconds left, 0 seconds left, a time that never ends;
- the longest description that the real data contains (search for it, do not guess);
- something changed by another player in the moment of the picture;
- 80 enemies with bars and 40 numbers at once, to measure the cost.

And the products of them: "fullest bag" x "smallest window", "already owns one" x "choice of three". Our late faults were all products of two states that had been checked one by one.

## 3 Taking the pictures

- **Wait for the engine.** Pictures and shaders may still be prepared in the background; the first captures then show grey boxes, hard shadows and blurred icons. Ask for the number of remaining jobs, wait for zero, then let 2 to 5 more frames pass.
- Run time slowly and evenly: limit a frame's step to 0.05 s, or a loading pause jumps over the state you wanted.
- Interfaces often draw nothing without a renderer, and what was not drawn has no position. Checks of positions therefore need a real, if hidden, window.
- Take the picture from the engine, not from the desktop: another window may lie in front, and Windows scales.
- Set opacity to full before saving a PNG. Otherwise half of the viewers show holes.
- At most a handful of heavy screens per run, if memory is short: each place that was opened may stay loaded.
- Write **date, time and window size on every sheet**, and compare with the time of the last build before you judge.

Sizes: 1920x1080; 1280x720 (smallest); a wide one, 1720x720 is a cheap 21:9; the largest you have (3440x1440, 3840x2160), because thin lines, pointer and texture sharpness only show there. Run at least one round in each language you ship.

## 4 The rounds of checks

| Check | Tool | Finds |
|---|---|---|
| All screens, all sizes, on one sheet | `scripts/shots_sheet.py` | missing, black, wrong size, two screens with the same picture |
| Overlaps, off the screen, too small | game prints rectangles of the leaves, `scripts/check_rects.py` (`--high` for texts, `--min` with `--press` for what is pressed) | covered buttons, texts beyond the edge |
| Contrast in play | `scripts/text_contrast.py` on pictures of a real match | bands that are too weak on the brightest ground (for dark letters: on the darkest) |
| Icons | `scripts/icon_check.py` | sinking, floating, twins |
| Buttons react exactly where they are painted | `scripts/edge_click.py`; or inside the engine: ask what lies under each corner pixel | dead rims, invisible things on top |
| Gamepad walk | scripted presses, a picture after each | lost focus, jumps into other rows |
| Real match filmed, a picture every 0.3 to 2 s | any capture | order in time, things of different owners on one spot |
| Before and after | the same screen names from two builds side by side | what changed without intention |
| Time per frame for the interface | the engine's own counters, with the 80-enemy screen | a widget per enemy |

Order: machine first (minutes), own eyes on every full-size picture second, somebody else third.

**Looking at a picture yourself** goes in this order: 1. What do I see first, and should it be that? 2. Read every text aloud. 3. Follow the edges: does anything touch, almost touch, or run under something? 4. Shrink it to a quarter: is the order still clear? 5. Turn it grey: is anything only told by colour? 6. Compare with the look picture of step 1.

## 5 What each check misses

- The sheet does not see ugliness, wrong words or a wrong number.
- Rectangles do not know what a thing looks like: a shadow may overlap, a text may be cut within its box. And they know nothing of the world behind (a figure hidden by a panel).
- The contrast number knows nothing of movement, of size, or of a line that is on screen too briefly.
- Demo screens do not show **timing between modules**: voice over title, camera lean, loading. Only filmed matches do.
- Window messages do not prove a real mouse with its speed and its hand; scripted sticks do not prove a controller.
- All of it is judged by people who know where everything is. A newcomer with the question "what would you do now?" finds what none of these find. We did not have one.

## 6 Reviews

Give the reviewer pictures at full size, screen by screen, with one question each ("what do you want to press?"), not a film and "opinions?". Write findings as: screen, what is seen, what it does to the player. Leave the cure to the one who builds. Two or three findings per screen and round are normal; when there are none, the reviewer has become used to it, so change the reviewer.

Findings that came from others and that we had not seen ourselves, as a list of questions to ask:
- Does the bar cover the enemy it describes?
- Does anything lie over the winner's face?
- Can I see what I own while I decide how much to spend?
- Is there a moment with a name but no figure?
- Does the same news come twice, by title, toast and voice?
- What do I look at in the first second after dying?

## 7 Traps

| Seen | Cause | Cure |
|---|---|---|
| "It is still broken" | the pictures are from the build before | time of build and picture on the sheet |
| A panel seems to have a wrong material | another part of the game was broken while the picture was taken | look at the world in the picture too; take it again before changing anything |
| Every one-digit number is reported as too small | the check took the shorter side | limit texts by height, only pressed things by both sides |
| Test says "0 buttons found" | the run had no renderer, so nothing was laid out | hidden window with rendering |
| Click test on a scaled desktop hits beside (avoided, not suffered) | program does not tell Windows that it knows about scaling | declare it as aware of the scaling, `edge_click.py` does |
| Stick test: "the first push is ignored" | push and release came in one frame | hold for two frames or more |
| Everything passes, and the match is still messy | only still pictures were judged | film a match |
