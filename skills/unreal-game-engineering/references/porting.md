# Porting a game without losing its feel

Contents: what gets lost · order of work · side by side · differences that are nobody's fault · faults in the old game · after the port ·
what this does not cover

Order: "make our browser game a real one", "same game, new engine". The owner loves the old one, or there would be no port. Feel is made of a
few hundred small numbers and of their order. Nobody can name them, everybody notices when they are gone. So do not rebuild it from looking at it;
carry it over, prove that it is the same, and change it afterwards, on purpose.

## Order of work

1. **Run it, play it, read all of it.** Write down phases, formulas and everything decided by order ("bets close when both are ready").
2. **Numbers and texts first,** as tables, by a small script and not by typing. Compare them as text: dump both, one line per entry. It takes an hour and
   finds the wrong comma that would cost a week.
3. **Contract and stub,** so that view, sound and interface can begin.
4. **Simulation** in the same order of statements as the original, also where it is ugly. Beauty comes when both agree. Then flow, then bots.
5. **Side by side** (below) until whole matches are equal.
6. **Then** the list of faults and wishes: with the owner, one at a time, behind a switch.

Give the new code a switch "old rules" from the first day, and let each later change ask it. Then the comparison stays alive after the design has
moved on. Ours still ran green after new waves, combined abilities and a changed map, and that was the proof that the old parts had not been touched.

## Side by side

- Both games write a **trace**: phase changes, every event, and every second the state of each unit, one line each, with step number.
  `scripts/compare_traces.py` finds the first difference of each match. Only the first one matters; the rest are its children.
- Bots play in both. Same seed, same generator (write the old one's again in the new language: ten lines).
- **Do not change the original.** The script copies it to a temporary folder and patches it there. Every patch is one *intended* difference with
  a comment, and the script stops if a patch no longer fits. That list is the honest answer to "is it the same?".
- Tolerance: 1e-4 plus 2e-6 of the size; angles modulo a full turn.
- Start small: tables → derived values of 400 random builds → 12,000 random movement steps against the walls → one duel → one match → sixty.
  A difference in movement found in a whole match costs a day, in the movement test five minutes.
- When a long match drifts although every formula is right, round the state of both sides to a grid of 1e-5 after each step, in this test only. Otherwise the last digit of a sine
  becomes another match within a minute.

Our result: 60 of 60 matches equal over 4.4 million lines. Then the untouched original against the port with other seeds, 400 matches each, 74 figures compared
(`scripts/compare_samples.py`): mean squared sigma 0.89, none beyond 3. The second test is needed too: it runs *without* the patches and the grid.

If you cannot run the old game without a window, do the tables and the movement all the same, and film both for the rest: same input, same moment, picture beside picture, counting frames.

## Differences that are nobody's fault

| Symptom | Cause | Cure |
|---|---|---|
| Last digits differ in distances | JavaScript's `Math.hypot` is not `sqrt(x*x+y*y)` | patch it in the copy |
| Timers a step apart | old one counts in double, new one in float | doubles, decimal values |
| Values in snapshots differ, the simulation does not | the old one rounded what it sent (`toFixed(2)`) | compare the simulation, not the packet |
| Damage in another order | the old one walked a map in the order of insertion | fixed slots, and the patch does the same |
| Same formula, other rounding at .5 | halves go up in one language, to even or away from zero in the other | one `RoundHalfUp` for both |
| Chance differs after a while | arguments of one call that both draw; C++ does not promise their order | one draw per statement |
| Coordinates differ in the 7th digit | layout stored as float in the new engine | round the original's in the copy |

## Faults in the old game

You will find some; reading every line has that effect. We found three, one of which let a match in eighty hang for ever. Do not carry them over in silence and
do not mend them in silence: note it, tell the owner in one line what changes for the player, mend it on both sides of the comparison (one patch). Ideas for improvement go on another list. Mixing
the two is how "the same game" turns into another.

## After the port

- Keep the comparison in the regular test run, with twenty seeds.
- When a change is intended, it asks the switch. When the comparison goes red without intention, the last change is the culprit; this is the cheapest test you
  have.
- Things that the old technology limited (eight colours, no shadows, tiny crowds) are not part of the feel. Rules, pace, distances, wind-ups, humour are.

## What this does not cover

Equal rules are half of the feel. The rest is camera distance and angle, how quickly the figure turns, how long an effect stays, sound, input delay. Measure those from the
old game too (metres visible across the screen, milliseconds from press to picture) and see `game-combat-feel`. And: equal to the old one is not the same as good. That is a question for people.
