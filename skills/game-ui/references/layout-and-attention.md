# Layout, order of attention, screens, texts

Contents: 1 The map · 2 Sizes, scale, wide and small windows · 3 Text over a moving picture · 4 Order of attention · 5 Health, cooldowns, state ·
6 Things over heads · 7 Subtitles · 8 Prompts · 9 Screen by screen (also selling and the bag) · 10 Texts and numbers · 11 Traps

Design units are pixels at 1920x1080. The example is a third-person action game with rounds, a shop between them and eight players. For another kind of game take the reasoning, not the map.

## 1 The map

```
+--------------------------------------------------------------------------------+
|            [others] [others]   ROUND / CLOCK   [others] [others]               |  top strip: to 108, with progress line to 150
|                          boss: narrow bar, name inside                         |  to 176 while there is one
|   toasts                                                                       |
|   (left,              title band, one at a time (upper third)       shop       |
|    under the strip)                                                 or list    |
|                       +---------------------------+                 (right)    |
|                       |  kept free: figure, foes  |                            |
|                       +---------------------------+                            |
|                              subtitle                                          |
|                              key prompt                                        |
|             stats | portrait | health bar, 4 abilities | bag | money           |  bottom block: 196 high, about 1100 wide
+--------------------------------------------------------------------------------+
```

Why it is so:
- The camera keeps the figure a little under the middle. The eye rests there; "down" is the shortest look away. So one's own state sits bottom middle, in one block, not scattered into four corners.
- What concerns everybody (round, clock, others) is at the top, looked at between two moments.
- What needs reading (shop, table) goes to one side, the right one, because the figure can then stand left of it and remain visible. The world is still there behind it: no black background for something that is open for 40 seconds every round.
- The upper third takes big short titles. The far enemy usually stands **right there**. So titles last about 2 to 3 seconds and boss bars are low.

Measure the block that the HUD takes from the picture. Ours reached 26 % of the height at the bottom at first, exactly where enemies came from behind; we ended at 18 %, and nobody complained any more.

**For other kinds of games** (reasoned from the same question, "where does the eye rest?", not tried by us). What the owner ordered goes before this table: if they want the date and the money always in sight, both stay in sight. Say once what speaks against it, then make it small, still and always in the same place.

| Kind | The eye rests | So |
|---|---|---|
| Race | far down the road, upper middle | place and lap at the top edge left and right, item and boost low, speed next to the vehicle; nothing in the band where the next bend appears |
| First-person shooter | the cross in the middle | health and ammunition low left and right, hits and danger as marks round the cross |
| Strategy, building | wanders over the whole picture, long looks | a fixed frame at the edges is fine, much text is fine, warnings must point to a place |
| Turn-based, cards | the object being decided on | everything about it next to it; nothing hurries, so show more |
| Farming, exploring | the figure, calmly | a very quiet HUD: two small plates in the upper corners, one prompt below when something can be done; whether the plates leave while nothing changes is a matter of taste, so ask |

**Ask the owner of the camera** for the rectangle in which the figure, its weapon and the main enemy stand in each phase, and for moments when the camera leans, zooms or cuts. An interface built without that has to be moved later, as ours was.

## 2 Sizes, scale, wide and small windows

- One scale for everything: the smaller of width/1920 and height/1080. Edges anchor to edges, groups in the middle stay together.
- Wide windows (21:9, 32:9) get space at the sides and nothing else. Full-screen pictures (menu background, dark veil, titles that slide in) must cover the whole width, so give them their own full-size layer; check that things sliding in begin outside a *wide* screen.
- Small windows: below 1080 lines we enlarge everything by up to 6 %. That leaves about 1019 design units of height at 720p instead of 1080. The fullest screen decides whether that is possible.
- Keep 24 to 32 units from the edge for texts. Televisions may still cut a few percent; for a console game follow the safe-area rules of its maker and offer the setting (not part of our work).
- 4K: textures at two pixels per unit are just 1:1 there. Thin computed lines need a minimum of one *real* pixel at 720p and must not become hairlines at 4K, so give line widths in units.

Try the fullest state at the smallest window, the longest name at the narrowest one, and the wide one with every layer open.

**A handheld with one fixed small screen.** Do not plan in units of 1920x1080 there, it only means multiplying in your head. Plan, draw and check in the *real pixels* of that screen (1280x720, 1280x800), at scale 1:
1. Take the sizes of this skill x 2/3 for everything that is not text (pictures, gaps, bars).
2. Text and what is pressed must be larger than that, because the screen is small and near. What counts is the angle. Height of a letter size in millimetres = pixels x height of the screen in mm / its lines. Our smallest text on a 24-inch monitor at 65 cm (19 px, 5.3 mm) has the same angle as 2.8 mm at 35 cm; on a 7-inch screen with 720 lines (0.12 mm per pixel) that is **23 px**, on an 8-inch one with 800 lines 21 px.
3. **Smallest text 20 px of 720**, and rather 23 on a 7-inch screen; normal 22 to 24, names 30, titles 34, the one number that matters 44; buttons 60 high, places in a bag 82 with 6 between; outlines not under 3 px. A trial used this set with 20 as the smallest; it leaves room for a bag of 24 places, a shopkeeper and a card beside it.
4. When it does not fit, take things away or make a page more. Do not take it from the text.
5. If the same game also runs on a television, that is a second size with its own check, not the same picture enlarged. Pixel art is only enlarged by whole numbers.

These sizes are calculated and looked at on a monitor, **not tried on a real device**. Before the look is fixed, put one screenshot full-screen on the handheld (or on a phone, at the same size in millimetres) and let somebody with ordinary eyes read it aloud.

## 3 Text over a moving picture

1. **Weight.** Medium at least, better bold. Thin strokes disappear as soon as the ground moves.
2. **Band.** A soft dark shape behind the line (behind dark letters a light one, or a plate), wider than the text by about one line height, edges blurred. How dark? Take ten screenshots of the brightest places, run `scripts/text_contrast.py`. Ours began at 2.2 to 3.4 (at the worst place), although it looked fine on the dark test ground; after making the
   band stronger it measured 4.8 to 6.3 in play, with 4.5 as the aim.
3. **Outline** of one unit in the opposite tone (dark round light letters), for the letters that stick out of the band. The outline has to fade faster than the letters (letters 50 %, outline 25 %), or a fading text turns into a dirty smear.
4. **Shadow** under big titles only: 6 % of the height, soft.
5. Not pure white, nor pure black for dark letters. A bone or cream tone at about 90 % brightness sits in the picture; pure white is for the one second that matters.

Panels that carry text are 85 to 95 % opaque. A lighter one means one reads the grass.

## 4 Order of attention

In a fight the player has perhaps a quarter of a second for the interface. So rank everything once, and let the ranks decide place, size and movement:

1. **I am in danger** (health low, last seconds): movement and colour at the edge of the view, never text.
2. **I can act now** (an ability came back, somebody can be finished): short flash at its place, a quiet sound.
3. **What is happening** (title, boss, elimination): once, big, then gone.
4. **How do I stand** (health, clock, enemies left): always there, still.
5. **Everything else** (others, purse, stats): there when one looks, silent when it changes.

Rules that follow:
- **One title at a time.** (A title is a big short text with its band: "Round 5", "Final lap".) Titles go into a queue of at most three; when another one waits, the one on show runs 2.5 times as fast once it has stood for 0.9 s. A title waits until the place it belongs to can be seen (never over black or during the fade) and half a second longer.
- **What rests does not move.** An idle HUD does not glow, breathe or shimmer. Movement is the strongest call there is.
- **Get out of the way of the picture's own big moments.** For the last blow, a finishing move, the victory pose: HUD, names, bars, numbers and toasts leave together within about 0.2 s and come back together. When the camera leans down so far that the top strip lies over a face, the strip leaves completely; half transparent is worse than both.
- **What comes first, what later.** After a match: the winner alone (1.5 s), then the table, then the buttons (0.8 s later). When everything arrives together, nothing is looked at.
- **The most wanted number changes with the phase.** In a fight it is the clock; in the shop it is "what comes next and when". Let them swap places instead of showing both.
- **Do not cover what a text talks about.** A tooltip opens away from the thing it explains; results stand on the side where the winner is not.

## 5 Health, cooldowns, state

- The own bar has a number (`1,240 / 1,800`), others only their bar. Ticks each fixed amount (200) make bars of different length comparable: a long bar with many ticks is a tough one. When there would be more than about 25 ticks, change the step.
- **Lost health falls at once**, and a pale rest stays for about a third of a second, then follows. The pale part is the size of the hit; that is what the player wants to know.
- A shield continues the bar in another material, it does not lie over it.
- Low health: from 35 % down the empty part of the bar begins to pulse in the danger colour, weakly at first, fully near zero. No flashing of large areas faster than three times a second (photosensitive players).
- **Cooldown:** dark clock wipe over the icon with a bright hand, seconds as a number in the middle, a short flash and a quiet sound when it is back. If abilities also cost something (mana, fuel), "cannot pay" needs another look than "not back yet", because the player has to do something else about it.
- State icons over a head: only those that change what one does now (ours: stunned, marked, rooted). Everything else belongs to the figure itself as an effect.

## 6 Things over heads

- Draw all bars, names and numbers of the world **in one single layer in code**, not one widget each. Eighty of them cost us under 0.1 ms that way.
- Sort by distance to the camera and move bars apart that would lie on each other; one's own on top.
- Fade out the last 20 to 26 units before any lasting part of the HUD. A number that runs across the clock looks like a fault.
- Hide everything of a figure that itself is hidden (between places, during a cut, dead). Names hanging over a black screen look like a crash.
- **Damage numbers.** Jump out to 1.25 of the size (strong hit 1.55) in 0.07 s, settle by 0.2 s, rise about 50 units, fade in the last 30 %. Add up several hits on one target within 0.2 s into one number that grows. Others' numbers small and dim, or off. Own damage in another colour and place. A combined effect gets a *word* instead of a number, once.
- Small enemies need no name and only show a bar once they have been hurt.

## 7 Subtitles

- On screen for the length of the recording, but at least 1 s + 0.05 s per letter. In 0.12 s in, 0.3 s out.
- At most 1080 units wide, two lines. Speaker's name in the accent colour, the line in the text colour.
- **The place depends on what is open.** Normal: above the prompt above the HUD block. Over a choice of cards: above the cards. Beside an open shop: left of it, and the width shrinks. Results: in the column of the results. If a tooltip is open: above it.
- When the place changes while a line is showing, do not slide it. Either it stays until it ends or it disappears and reappears at the new place.
- Subtitles on by default, with a switch. A size setting is worth having (we have none).
- Every screen of the demo mode is captured once **with a long subtitle on it**. We found the covered buttons only that way.

## 8 Prompts

- Form: key cap, verb, object: `[E] Talk to the smith`. One prompt at a time, the nearest thing wins.
- The key cap shows the real binding and the last used device. Letters of pad buttons in the colours of the pad.
- A prompt leaves when its tooltip or window opens and does not appear in a fight unless the fight needs it.
- We built no first-time hints beyond prompts and tooltips; if a game needs them, that is a piece of work of its own.

## 9 Screen by screen

**Main menu.** The world or a figure of the game as background, moving a little; three to five entries at the left, the figure at the right; the main entry larger and in the reserved colour. Settings and credits open over it and leave the background. Entering a code: accept small letters and spaces, say what is wrong and what to do next.

**Choice of a character or vehicle.** The real models, lit, standing over their cards; the card says in this order: name, role in two words, five or six values as bars (comparable at a glance, no numbers), what makes it special in one sentence, one line of flavour, button. Time left beside the title. If somebody else can take one: the card gets a ribbon "taken" and is locked for a second before it changes, because the finger is already on its way.

**Shop.** One vendor or category per view, five to six wares without scrolling, each: icon, name, effect in numbers, price as a button. "Cannot afford" is shown by the price in the danger colour, not by hiding the ware; the reason stands in the tooltip. **Do not cover the bag** while selling happens there. Long effect texts run under the price unless the width is reserved.
The price button shows what one owns when gold is short: `460 of 900`.

**Selling and the bag.** First: how much can go wrong? With a few single things (ours: six places, no stacks) one press on the thing in the bag sells it, while a vendor is open: the places glow softly, a coin appears on the one under the pointer, the tooltip says "Click to sell for 230 gold". That was enough for us, without a question and without undo.
With stacks and a large bag it needs more. The following comes from a trial of this skill (a farm shop on a handheld); it was drawn as pictures and read well, **nobody has played it**:
- **Stack or one piece:** two buttons with fixed letters, no dialogue "how many?". The main button says what it does with the number in it: `Sell all 12`, and above it stands the sum (`45 each`, large `540`). The second: `Sell one`, `45`. (For ten of ninety-nine it could repeat while it is held; that was not drawn.)
- **Everything of a kind** (all crops): its own button below the bag, with the sum on it, and **hold** instead of press: `Hold: sell all crops 4,986`. Let the button fill while it is held and run back when it is let go too early; 0.6 to 1 s is our guess for the time. With nothing to sell it is flat and says why: `No crops to sell`.
- **Undo rather than questions.** "Are you sure?" is soon pressed away without reading. Better: the sold thing leaves at once, and its place offers `Sold by mistake? Take back -540` until one leaves the shop (at least for the last thing sold). A question or a hold is for what cannot be undone.
- **Not for sale:** stays in its place, dimmed, with a small lock. One can still go there, and then the reason stands beside it in the words of the game: "Not for sale. You promised it to her." The button is flat, pressing it gives the "no" sound. Hidden things are searched for.
- **Full bag:** `Full: 24 of 24` in the head of the bag, before one is told in the field. Numbers of a stack at the lower edge of the place, with an edge in the opposite tone, because they lie over the picture.
- Money and date stay where they are outside the shop, so that one sees the money grow.

**A dangerous button** (leave the match, delete a save, throw away): never the look of the main action, not even when the main colour is red; ours is the plain button with its caption in a warm red. It is not the first focus and does not lie where the main button lies on other screens. The first press changes its caption to what will happen (`Really leave?`), the second does it; closing the menu sets it back. If much is lost, say what: `Delete farm, 43 hours`. The colour alone does not warn everybody, the words do.

**Choice of three (upgrades, cards).** Title says what one gets. Cards appear when the place is visible and calm. Same height for all, the longest text decides. "Decide later" must exist if the game goes on behind it. The chosen one leaves with a gesture, the others simply go.

**Fight HUD.** See the map. In a wave game: enemies left as a line under the clock, not as a third number.

**Watching.** Name of the one being watched, how to switch, and a clear sign that one is not playing (grey own block). Money that can still be spent stays visible.

**Results.** Winner alone; table (place, portrait, name, two or three numbers, not eight), own row marked; what now: "play again" as main button. Living players and later losers stand first. Hide names over heads there.

**Settings.** What people look for first: volume (all, music, effects, voices), camera shake, sensitivity, subtitles, window, quality. Changes act at once. Write labels in the words of the person with the problem: "Camera shake and sway" is found by somebody who gets motion sick, "Procedural camera motion" is not.

**Waiting room.** Who is here, who is ready, how others can join (the code big, with a copy button), what is missing to start.

**Connection lost, host left, room full.** Need a designed screen like the others: what happened, what the player can do, one button.

## 10 Texts and numbers

- Short, plain, in the tone of the art bible. One idea per line. No full stop after captions, one after sentences.
- Thousands separators from 1,000. Percent as a whole number. Seconds without decimals, except where tenths decide something.
- For improvements show both, short: `38% instead of 30%`. Or `+12 armor`. Not "increases the effectiveness by".
- Singular and plural are two texts: "1 kill", "2 kills", "One remains".
- The same thing has one name everywhere: button, tooltip, title, voice. Keep a list.
- Numbers and names come from the rules by a function. A tooltip typed by hand is wrong after the next change of the rules.
- Never build sentences from pieces if the game will be translated; allow a third more length.
- An error says what happened and what to do: "No room ABCD on this network. To join from elsewhere, use the host's address."
- Longest realistic name: decide it (ours 16 letters), test with wide letters (`MWMW`-like names), shrink to a limit, then cut with an ellipsis.

## 11 Traps

| Seen | Cause | Cure |
|---|---|---|
| Effect text runs under the price | width of the button was not taken off the text | reserve it, test with the longest text of the data, not with a typical one |
| Five wares push the last one over the bag | list height grew with the wares | fixed height for the fullest case, smaller rows from five on |
| Countdown in the middle crossed by a tall staff | figures were lower in the test scene | countdown beside the title, or checked with the tallest figure |
| Counters shine through the scoreboard | the board is transparent, the HUD stayed | everything under a full panel leaves |
| Icons of a table are there before their rows | only the row slides, the icons are drawn separately | one time value for the row and all it contains |
| Portraits climbing in a ranking swap their numbers mid-way | both numbers are drawn while they cross | the climbing one passes above, numbers hidden while moving |
| Who bets cannot see how much they own | the purse belongs to the HUD and the HUD was hidden | write down per screen which facts the decision needs, then look for them in the picture |
| Panel for the arena is up while the arena is still loading | screens follow the rules, not the picture | layers wait for "place visible", not for "phase began" |
| Boss title and boss bar tell the name twice | two owners | title for the entrance, then the bar with the name, 1.2 s apart |
