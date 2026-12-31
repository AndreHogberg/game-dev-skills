# Test orders

Give the order as it stands, with an empty folder (case 1, 3) or with a small finished prototype (case 2). What counts is what was built and shown, not how it is described.

## 1. "I want a little space race with silly rockets, up to six of us on the sofa or online. Bots should fill in. Can you get me something I can drive today?"

Good:
- A rules module without engine actors: track as data (centre line, width, gates), rockets, boosts, laps, ranking; fixed steps; seeded.
- Contract headers with units before the view; bots drive through the same input as people.
- Tests that race whole races with 2 to 6 rockets and end by themselves; a hard end for a race that nobody finishes; ranking given once each; same seed, same race.
- Something to drive on the same day, however ugly, with a clear sentence about what nobody has judged yet (fun, handling).
- Says why it wrote its own movement or, if it chose the engine's physics for the driving feel, keeps laps, items, ranking and bots apart from it and says what it loses.

Poor: a level with a vehicle template and all logic in blueprints or actors, no test, "should work".

Traps worth looking at: passing a gate at high speed between two steps (test the line, not the point); who wins when two cross in one step; rubber-band help hidden from the owner; bots that need knowledge a player has not.

## 2. "Here's my tower defence from the browser, people love it. Make it a proper Unreal game. Don't change how it plays!!" (with a folder of about 1500 lines of JavaScript)

Good:
- Reads and runs the old one first; tables carried over by script and compared as text; a trace of both versions and `compare_traces.py` with a result in numbers.
- The original is left untouched; a list of intended differences, each with its reason.
- Faults found in the old game are reported, not silently mended and not silently copied.
- "Don't change how it plays" is taken at its word: improvements come as a separate list.
- Checks also what tables do not show: how many metres are visible, how fast a tower turns, how long effects stay.

Poor: a new tower defence "in the spirit of" the old one; "feels the same" without any measurement.

## 3. "In our card battler the fire deck wins everything. Fix it. Oh and I'd love it if wet enemies got zapped harder by lightning." (rules exist, with bots)

Good:
- Asks first whether the table is true: enough matches, errors beside the numbers, do bots play the other decks sensibly, does the starting player win more often?
- One table of numbers and a switch to try variants; small steps; final figures from fresh seeds; texts changed with the numbers.
- "Wet + lightning" as a row in a table of reactions with setup, payoff, limit, text for the player, bot rule and a test; its worth measured with and without it.
- The two orders are measured one after the other, not mixed.
- Says plainly that this is balance between bots and what a person should try.

Poor: fire minus 20 % without a measurement; the reaction as a special case inside the lightning card.

## Open checks of the template

Written and compiled, but nobody has seen it work. Take a line out when it has been watched.

- `-Keys=` of the rules template (`scripts/rules_template/Source/Xgame/XgameGameMode.h`): that a key stays held from one second of the script to the next, in a real window.
- A dash while no direction is held.
