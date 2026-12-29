# Input, motion and sound of an interface

Contents: 1 Buttons · 2 Mouse · 3 Gamepad · 4 Windows over a running game · 5 Times · 6 Numbers and bars that move · 7 Sounds · 8 Traps

## 1 Buttons

Four looks (normal, hover, pressed, disabled) plus the focus mark of the gamepad. Press down: 2 units lower and darker within 0.03 s. The action comes on **release over the button**, so one can still slide off, except for things that must be fast (choosing with the number keys, casting): those act on the press.

- The area that reacts is the painted plate without its soft shadow, at least 44 units high for a mouse (28 for small extra things).
- **A disabled button answers.** It plays the "no" sound; a ware one cannot pay for also shakes sideways (6 units, a quarter of a second). One that does nothing looks like a broken game. The reason stands in the tooltip or next to it: "460 of 900".
- A pressed button that waits for an answer from a server changes at once ("Joining …") and cannot be pressed twice.
- The main action has one look on every screen and there is one per screen.

## 2 Mouse

- Hover in 0.045 s, out 0.09 s: quick in, a little slower out. Longer feels sticky, none at all feels cheap.
- Tooltips at once, faded in over 0.12 s, centred above the thing with a gap of 12 units; below it when there is no room above, pushed inwards at the edges of the screen. They must not take the mouse themselves. (A delay before tooltips suits desktop programs; in a shop that is open for forty seconds people read by sweeping over the wares.)
- Everything that is drawn above something clickable but is itself not clickable (titles, subtitles, effects, dark veils that are fading out) must let the mouse through. In most engines a fresh widget does not.
- Something that is closing does not take clicks any more.
- Restore pointer and focus after every load. Many engines take the focus back to the game view when a level is loaded, and the menu is dead until somebody clicks.

## 3 Gamepad

**Finding the next thing.** Collect everything that can be pressed and is visible right now, with its rectangle, from the living screen. No hand-made neighbour lists: they go stale with the first change. For a push in one direction, take the candidate with the lowest cost:

```
along  = distance between the middles in the direction of the push          (skip if < 4 units)
side   = gap between the two rectangles across the push, 0 if they overlap  (skip if > 2 x along)
off    = distance between the middles across the push
cost   = along + 3 x side + 0.25 x off
         + 4000 if the push is sideways and side > 0        -> sideways, the own row always comes first
```

The last line matters most: without it, "right" jumps from a list into a slider one row below, because that is nearer.

**Stick as a direction key.** Dead zone 0.35 (below it the stick counts as released), a push counts from 0.55. First repeat after 0.32 s, then each 0.11 s. The larger axis wins. After a window opens, the stick has to be released once before it counts, because the player was still walking.

**Focus.**
- A window that opens puts the focus on its first useful thing (not on "close").
- If the focused thing disappears (bought, sold, rebuilt), take the nearest one to where it was. Remember the position, not the object.
- No focus outside windows while the game runs; the stick belongs to the figure.
- When the pad is touched after the mouse: show the focus at once, and let the first push already move.
- When the mouse moves more than a few pixels, the focus mark leaves and the pointer comes back. When the pad is used, the resting pointer must not light anything up.
- **Mark:** four corners round the thing plus the picture of the confirm button, gliding to the next place in about 0.03 s with a small pop. A change of colour alone was overlooked on sliders and small slots. Bright corners are enough on a dark interface. On a light or a mixed ground they vanish: give the corners a dark edge and put a dark ring round the thing itself, so that light and dark lie side by side and one of them always shows.

**In a grid (bag, inventory), with the d-pad** (drawn and thought through in a trial, not played):
- One push, one place. At the edge the mark stops; jumping round to the other side makes one lose the place. If the grid has a neighbour (a list, a button), the push at the edge goes there.
- After selling, dropping or using something the mark stays on the same *place*, also when it is empty now. The rest does not close up at once; a bag that sorts itself under the finger sells the wrong thing.
- What the mark is on appears large beside the grid: name, number, what it is for. No tooltip over the neighbours.
- All places on one page if the screen allows it (24 did at 1280x720); otherwise pages with the shoulder buttons, not a scrolling grid.

**Buttons.** Bottom face button confirms, right one goes back, everywhere. Give frequent extra actions their own letter (reroll, sort, sell), shown on the button itself, and take such buttons out of the focus walk. Sliders: left and right change the value, small steps, larger ones when held.

**Tests without a controller:** send key and stick events by script (engine level) through a fixed walk over every screen and take a picture after each step. Give a push and its release at least two frames: in the same frame the engine sees nothing, and one hunts a fault that is only in the test. It does not replace a person with a controller.

## 4 Windows over a running game

- Give every layer the same small machine: closed, opening, open, closing, with one value from 0 to 1. Two questions belong to it: *does it take input* (not while it closes), *what does it hide* (HUD parts, prompts, names).
- **0.45 s of deafness** for confirm buttons after a window opened by itself. The player was hitting something.
- What changes under the finger (another player took the card, the shop sold out): keep the old thing in its place for 1 s, locked, with the reason on it.
- The way back always works and closes exactly one layer. Pause opens only when there is nothing left to close.
- A choice that the game waits for says what happens when time runs out, and does it.

## 5 Times

| What | In | Out | Curve |
|---|---|---|---|
| Hover | 0.045 s | 0.09 s | exponential: 63 % of the way in that time |
| Press | 0.03 s | 0.09 s | exponential |
| Tooltip | 0.12 s | at once | cubic out |
| Panel, shop | 0.22 s, slides 30 to 90 units | 0.13 s | cubic out |
| Scoreboard on a held key | 0.12 s | 0.08 s | cubic out |
| Menu, title screens | 0.4 to 0.5 s | 0.13 s | cubic out |
| Band behind a title opens | 0.38 s | 0.32 s, words and band together | out with a slight overshoot |
| Big title stands still | 1.3 s for one that comes every round, 2 to 2.4 s for rare ones | | |
| Toast | 0.24 s, 4.8 s in all, at most five | 0.35 s | cubic out |
| Focus mark | 0.03 s | | exponential |
| Subtitle | 0.12 s | 0.3 s | linear |

Closing is always quicker than opening: the decision has been made, now the thing is in the way. Things used every few seconds stay under 0.15 s, things seen once per round may take 0.4 s.

Use exponential easing (`value += (target - value) * (1 - exp(-dt / tau))`) for everything that can change its mind midway; it never jumps and does not depend on the frame rate. Use a fixed curve for entrances. Interface time runs on real time, so a slow-motion moment or a pause of the game does not freeze it.

## 6 Numbers and bars that move

- Money counts to its new value in about 0.14 s (time constant), not digit by digit for two seconds.
- Life: the bar falls within 0.05 s, the pale rest waits 0.32 s and follows in 0.16 s. Healing rises softly with no rest.
- A boss bar fills once in its entrance (frame closes 0.28 s, name, then fill 0.4 s), after the entrance of the boss, not before.
- A last countdown: each digit starts at about 1.5 of its size and settles at once; the last one is a third bigger and in the danger colour. Over the picture only for the last few seconds; before that the clock in the strip glows.
- Rankings: all move to their new places at the same time, the climbers above the others; what is written under them appears when they stand.

## 7 Sounds

A small set, used strictly: hover, press, confirm (big decisions), no, back, tab, tick, buy, sell, window opens, window closes, title, ability ready, three kinds of toast. Making them belongs to `game-sound-design`; this is where they go:

- Hover is the quietest of all. A slider ticks at most once in 45 ms, or fast dragging becomes a buzz.
- "No" is short and dull, not a buzzer; it is heard often.
- "Ability ready" at half volume; in a fight it comes every few seconds.
- Only the last seconds of a clock tick.
- **One owner for each sound.** Buttons play their own. Purchase, title and countdown belong to one agreed module. Otherwise it plays twice, a few milliseconds apart, and is described as "somehow metallic".
- Interface sounds are not positioned in the world and do not go through its reverb.

## 8 Traps

Those with * are known ones that we avoided by design; the others we fell into.

| Seen | Cause | Cure |
|---|---|---|
| * Rows light up when the window opens under a resting pointer | hover is asked by position, not by movement | hover only counts after the mouse has moved since the window opened, or accept it but without the sound |
| * Hover flickers at the lower edge | the button moves 2 units on hover and loses the pointer | move the picture, never the area that reacts |
| First push of the stick after using the mouse does nothing | that push only switched the device | switch and move with the same push |
| Focus is lost after buying | the row was rebuilt as a new object | go to the nearest place |
| Held button of the fight confirms a card | same button | deafness of 0.45 s |
| * Pressing back closes the menu and opens the pause menu at once | both listened to the same press | first listener takes it; ignore repeats |
| Title and its band leave at different times | two timers | one value |
| Dissolving a whole card costs a lot | it is rendered into its own texture every frame | only while it burns, otherwise draw it directly |
