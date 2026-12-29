---
name: game-ui
description: Designs, paints, builds and checks the interface of a game - main menu, character choice, HUD, health bars, shop, inventory and bag, results, settings, icons, frames, fonts, subtitles, key and d-pad prompts - also as a mock-up. Use it when an owner says "it looks like a web page", "show me how it should look", "I can't read that", "the bar is in the way", "it breaks on my wide screen", "it must work with a controller", or the game goes to a handheld or another small screen. Not for concept paintings and image services (game-concept-art), camera and hits (game-combat-feel) or voices (game-voice-lines).
---

# Game interface

The method comes from a complete interface of a fast 3D action game (about 70 screen states, mouse and gamepad, painted look, built in
Unreal 5.9 with Slate). The order of work, the checks and the traps hold for any style and engine; where a step is only right for a painted
look, for a dark one or for one engine, it says so. Numbers are in **design units = pixels at 1920x1080**; for a handheld with one small screen work in its
real pixels instead (`references/layout-and-attention.md`, section 2).

## What good looks like

- Somebody who sees a screenshot without a caption names the genre and the mood. Panels, bars and buttons are made of the materials of the
  world, not of flat rectangles with rounded corners. (A clean science-fiction or a cartoon game has other materials, but it has some.)
- In a fight the player knows health, what is ready and how much time is left without looking away from the figure.
- The middle of the screen belongs to the game. Everything that goes there leaves again by itself.
- Every text can be read at the smallest window over the brightest ground, every icon can be told apart at its real size, also without colour.
- One thing asks for attention at a time. Two titles never compete, and a title never appears over a black screen.
- Each press answers in the same frame, by picture and by sound, also when the answer is "not possible".
- It is complete: with 0 gold and with 98,765, with a 16-letter name, with a full bag, dead, watching, disconnected, in the last second.

## The way, step by step

### 1. Find the look before you build a screen
Read the art bible. If it has no paragraph on the interface, write one and have it approved. It needs seven answers: which two or three
**materials**, which **colour is reserved** for the main action and for nothing else, how **icons** are drawn, from where the **light** falls,
how **thick** the shapes are, which **two typefaces**, and the **tone of the texts**. Then make one single picture: the busiest HUD moment with
one button, one panel, one icon of each family, one line of text, over a real screenshot of the game. Do not build before this picture is right.
How, with prompts that worked, and what turns round when the look is light instead of dark: `references/look-and-art.md`.

*Check:* put it beside a character picture. Same light, same brush or same edges, same darkness?

**If only a mock-up is wanted** ("show me how it should look"), do steps 1 to 4, then draw the screens with a script or as an HTML page at the real size, over a real or drawn scene,
with the hard states from step 2 and not only the pleasant one. Let the script print the rectangle of every text and button. Then the checks of step 9 work on pictures just as well: overlaps,
contrast, icons, one sheet of all screens. In a trial that gave a shop, a bag and a HUD in six states in one round. Say clearly that nobody has pressed anything yet.

### 2. List the screens and their states
Write a table: screen, who sees it, what the player has to decide there, what must stay visible behind it. Then add the states that break
layouts: empty, full, longest text, no money, locked, taken by somebody else, dead, watching, first time, last seconds, connection lost.
Many of our late corrections were states nobody had listed, not ugly pictures.

### 3. Decide what goes where
Draw the frame once for the whole game (`references/layout-and-attention.md` has a map with measures and an order of attention):
what the owner ordered goes first. Then: own state near the place where the eye rests (for a figure in the middle of the picture: bottom middle),
match state at the top, short-lived messages in the upper third, prompts just above the own state, shops and lists at a side. Mark a rectangle in the middle that no lasting part may enter. Ask whoever owns the camera where the player's figure and the
main enemy really stand; the far enemy usually stands exactly where a boss bar would go.

*Check:* paint the rectangles over ten real screenshots, five of them from fights.

### 4. Make the parts
Few parts, used everywhere: main button and secondary button in four states (normal, hover, pressed, disabled), big panel, small panel, tooltip, title
banner, bar frame, slot, row in three tones, chip, key cap, medallion, divider, cursors, icons. Paint or draw them as **sheets**, cut them with
`scripts/cut_sheet.py`, find the stretch margins with `scripts/nineslice.py`, look at the icons with `scripts/icon_check.py`.
Small plain things (rows, chips, pips, shadows, bar fills) are better computed than painted: they come out sharp and even.

*Check:* the `--test` picture of `nineslice.py` at the smallest and the largest size you need, and the icon sheet at real size.

### 5. Put all style in one place
One file with every colour, font, size, piece and its measures, and a handful of drawing helpers (piece, text, panel, bar, key cap, icon).
Screens only call these. When a review says "all captions one step bigger", it is one line. Real proportions and margins of every painted piece
stand in the same table, because they are needed by the drawing code and by whoever repaints it.

### 6. Build a demo mode before the second screen
A switch in the game that fills the interface with **made-up data** and opens one named screen after the other, saves a picture of each and quits.
It pays for itself from the first correction on: no match to play until the shop opens, the same picture before and after a change,
every hard state on demand, and it runs without a person. Details, and what to put into the made-up data: `references/checking.md`.

### 7. Build the screens in the order of time spent
HUD first, then what interrupts it (shop, choice, results), then menu and settings. Give a layer above the HUD its opening, its closing and its
"what may still be pressed" from the start. Then motion, then sound; the times that felt right are in `references/input-and-motion.md`.
Take all numbers and descriptions from the rules of the game through a function, not as a copy, because the first balance pass makes every copy wrong.

### 8. Mouse and gamepad together
Every screen has a first focus, a way back, and a place the focus goes when the selected thing disappears. If the pad comes last, layouts that
have no clear "right of this" must be rebuilt. Prompts change with the device that was used last.

### 9. Check by machine, then by eye, then by somebody else
1. All screens at **1920x1080, 1280x720 and one wide window (21:9)**, and the largest size you can get; one sheet with `scripts/shots_sheet.py`.
2. `scripts/check_rects.py` on the printed rectangles, `scripts/text_contrast.py` on real play screenshots, `scripts/edge_click.py` on the buttons.
3. Look at every picture yourself at full size. The sheet shows what is missing, not what is ugly.
4. A real match filmed at two pictures per second. Overlaps between things of **different owners** (subtitle over a button, damage number over the clock)
   only appear there.
5. Somebody who has not built it looks at the pictures and says what each screen wants from them.

## Decisions and their reasons

- **Fit the smaller side, never the width.** Scale = min(width/1920, height/1080). A wide screen then simply has more room at the sides, and
  whatever is anchored to an edge stays there. Centre groups stay together. On very wide screens corner parts are far out of sight;
  a limit for how far out they may sit is worth a switch in the settings (we had almost nothing in the corners, so we did not need it).
- **Text and icons may grow a little on small windows, the layout may not.** We allowed 6 % extra below 1080p. That already takes 6 % of the height
  away, so test the fullest screen there.
- **Own state at the bottom middle, not in a corner**, when the camera follows a figure in the middle: the way down is short. Where the eye rests somewhere else (the road ahead, a map, a board), the place changes with it; `references/layout-and-attention.md` has a table for other kinds of games.
- **One red, one gold.** A colour that means "main action" or "yours" loses that meaning the first time it decorates something.
- **Difference by shape first, colour second, text third.** That order serves colour-blind players and tired ones alike.
- **Bands behind text instead of outlines alone.** An outline separates letters from an even ground. On a busy one it does not; a soft band does (dark under light letters, light under dark ones).
- **Text keeps its full strength until it leaves.** Slowly fading text is unreadable for most of its fade and still catches the eye.
- **A thing that vanishes must not be clickable, a thing that is not yet there must not either.** Otherwise the player presses what they cannot see.
- **Layers draw their own movement from one time value** (0 to 1), not from animation files. Interrupting, reversing and testing are then free.
- **Interface sounds belong to the button, world sounds to the world.** Two places that both "helpfully" play the purchase sound give a double click nobody can find.
- **Slate instead of UMG in Unreal** was our choice because everything was written by script and nobody can lock a text file. We did not compare the two;
  a team with a designer in the editor may well be better off with UMG. The painted parts, materials and checks serve both. See `references/unreal-slate.md`.

## Numbers that turned out right

For a camera some metres above the player, on a monitor at arm's length. On a television or a small handheld text must be larger, about 1.3 to 1.5 times (calculated from distance and size, not tested on a device).

| What | Size | Depends on |
|---|---|---|
| Smallest text that has to be read | 19 (foot notes 17) | at 1280x720 this is 13 real pixels, the limit for a sans with sturdy strokes |
| Subtitle | 24 bold, line up to 1080 wide, soft band behind it | longer lines are read as two |
| Button caption | 20 to 26 in a button 56 to 64 high | small capitals suit carved or engraved looks, lower case is quicker to read |
| Screen title / event title | 50 / 82, shrunk to fit, never under 60 % | decorative typefaces only from about 40 up |
| Clock of a round | 49, last seconds 140 in the middle | use digits of equal width, or the clock trembles |
| Name over a head | 20 | fades out before it reaches the HUD |
| Damage number | 24, strong hit 40 | strong ones differ in size and by a sign, not only by colour |
| Health bar over a head | 112 x 11, small enemies 62 x 6, boss 170 | the own one a little longer and thicker, so one finds oneself in a crowd |
| Tick in a health bar | every 200 points, over 5000 every 1000 | keep it under about 25 ticks |
| Ability slot / item slot / state icon | 106 / 56 / 34 | icons must be told apart at 32 real pixels |
| Free height for the game | bottom 196, top 108 to 150, of 1080 | more than a quarter of the height feels like a tank slit |
| Contrast of text to its ground | 4.5 at the worst place, 3 for big titles | measure in play, not in the style sheet |

## Traps

Most of these cost us a round of correction, the rest turned up in our checks. More of them, sorted by theme, stand in the references.

| What one sees | Cause | Cure |
|---|---|---|
| Corners of frames squashed or of different size on every panel | engine takes nine-slice margins in texture pixels, the layout thinks in units | draw the piece in texture pixels and scale the whole piece; smaller than its corners: shrink, do not squash |
| Brush strokes on long edges look smeared | a painted edge was stretched | cut a compact piece whose edge repeats, whole repeats only (`nineslice.py --compact`) |
| Pink or green rim round icons | background was masked out instead of un-mixed | `cut_sheet.py`; also bleed the edge colour under the transparent pixels, scale with premultiplied alpha |
| A part is half transparent or has another tone after cutting | the key colour is part of the object's own colour (a purple gem on magenta) | choose a key colour that does not occur in the object: green for red and gold things, magenta for green ones |
| Whole menu has a faint vertical line that drifts | noise picture does not tile | build noise with wrap-round; look at it twice side by side with the contrast raised |
| Thin edges shimmer, big icons look gritty | picture has no small versions, or is five times too large | about 2 texture pixels per design unit, sides a power of two, small versions on |
| Fading title turns into a grey smudge | its outline stays while the letters fade | outline strength = letter strength squared; or do not fade, close |
| The band behind a title stays there empty, or the words float without it | text and band have separate timers | one timer for both |
| Boss stands behind his own bar | the bar sits where the camera shows the far enemy | low narrow bar, name inside it, transparent while something important is behind it |
| Numbers pile up in one unreadable spot | every hit writes its own number | add up hits on one target within 0.2 s, fan the rest out, fade them before the HUD |
| The player buys or takes the wrong thing | a card changed under the pointer in the moment of the click | lock a changed card for 1 s and say why ("taken") |
| A window that just opened is confirmed at once | the press was meant for the fight | new windows ignore the confirm buttons for about 0.45 s |
| Gamepad jumps from a list into another row | nearest neighbour by distance | going sideways, look in the own row first and punish other rows heavily |
| Bottom row cut off only at 1280x720 and only late in a match | state and size were tested, but not together | demo screens for the fullest state, at the smallest size |
| Subtitle covers a button on one screen of twelve | it has one fixed place | a place per open screen; when the place changes, vanish and reappear instead of sliding through the picture |
| Click works on the picture of a button but not on its rim | painted shadow or margin counted in one place and not the other | measure with `edge_click.py`, at 720p too |
| Pointer clicks beside its tip | hot spot guessed as 0,0 | `cursor_tip.py`, for each size |
| First screenshots show missing or blurred frames | pictures or shaders were still being prepared | wait until loading is finished, then two more frames, then shoot |
| "Fixed", but the reviewer still sees the fault | their pictures came from an older build | write build time and window size into every sheet |

## What we do not know

- A real controller in the hand was never tried, only simulated stick and button events. Sizes for television and handheld are calculated, not seen on a device.
- A light look, a large bag, selling with stacks and a d-pad grid come from one trial with still pictures; nobody has played them.
- Up to now we have seen the interface at 1920x1080, 1280x720 and 21:9 at 720 lines, not at 3440x1440 or 4K.
- Nobody outside the team has judged how quickly the HUD can be read. Every number above is "right for us in play and in review".
- Screen readers, right-to-left languages, translation (allow 30 to 40 % more length for German) and touch were not part of the work.

## Where to read on

| When you | read |
|---|---|
| choose materials, colours, fonts; paint and cut frames, icons, portraits, cursors | `references/look-and-art.md` |
| lay out HUD, shop, bag and selling, choice, results, subtitles, prompts; plan for a handheld; write the texts | `references/layout-and-attention.md` |
| build focus, gamepad, d-pad in a grid, button states, opening and closing, numbers that move, sounds | `references/input-and-motion.md` |
| write the demo mode, made-up data, captures, machine checks | `references/checking.md` |
| work in Unreal (Slate, interface materials, import, capture) | `references/unreal-slate.md` |

| Script | does |
|---|---|
| `scripts/cut_sheet.py` | cuts a painted sheet off its flat colour, without fringe |
| `scripts/nineslice.py` | finds stretch margins, says which edges to stretch or repeat, shows a piece at many sizes, builds a compact repeating frame |
| `scripts/icon_check.py` | icons at real size, without colour, and which ones sink, float or look alike |
| `scripts/text_contrast.py` | contrast of a text in real screenshots, and how strong a band has to be |
| `scripts/shots_sheet.py` | all screens at all sizes on one sheet; missing, wrong, flat and equal pictures |
| `scripts/check_rects.py` | overlaps, things off the screen, texts and targets too small |
| `scripts/cursor_tip.py` | hot spot of a painted pointer |
| `scripts/edge_click.py` | Windows: presses the outermost pixels of every button of a running game |
| `scripts/unreal_import_ui.py` | inside Unreal: a folder of pictures, fonts and shader snippets into interface assets |
| `scripts/unreal_ui_kit.h` | Unreal C++: painter with right corners, material brush, opening and closing layer, screenshot |

The Python scripts need numpy and pillow, `cut_sheet.py` also scipy; each says so in its head and has an example call there.
