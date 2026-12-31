# Balance by many matches

Contents: before you measure · the table · how many matches · changing numbers · what the numbers do not say · an example · worth of a single thing

## Before you measure

1. **All numbers in one table with names,** and a switch to try others without compiling: `-RulesTry="heavy.speed=5.5/dash.wait=2+dash.time=0.3"`. `+` joins, `/` separates variants. The
   first row is always the game as it is.
2. **Goals as numbers, agreed with the owner.** Not "hard but fair" but: a match lasts 25 minutes; 1 in 100 dies in round 1, a third in round 10; no character wins less than two thirds
   or more than one and a half times its fair share; the richest quarter earns at most 1.6 times the poorest.
3. **Bots that play the thing you measure.** If they cannot use an ability, its win rate says nothing. Look at one bot match with your own eyes first.

## The table

Per match: length, rounds. Per round: share that dies, seconds survived, kills, income, income of the best against the poorest quarter (once for everybody and once for the survivors only,
because the dead earn nothing more and spoil the figure), damage taken and **from whom**. Per character: wins, average place, fights won against what was expected of them. Per ability and item: win rate of its owners.

"Damage from whom" was the most useful column: it says which monster to touch, where "too hard" only says that something is wrong.

## How many matches

A number without its error is not a result. Print it beside each one (`compare_samples.py` does).

| Matches (8 seats, 16 characters) | Error of a character's win rate | Good for |
|---|---|---|
| 20 | ±10 points | only: does it run |
| 200 | ±3.3 | length, deaths per round, income |
| 1000 | ±1.5 | the character table, rough |
| 3000 to 4000 | ±0.8 | the last fine step |

Rule: error = square root of (p · (1 − p) / appearances). With 60 characters and 8 seats you need four times as many matches as with 16; think of that before you promise a table.

The spread of a table always contains chance. Take it off: real spread² = measured spread² − average error². Otherwise you tune noise for hours.

Final figures come from **fresh seeds** that no tuning has seen, twice with different first seeds. If both agree within the error, you are done.

On 32 threads, 1000 matches of 25 minutes took us one to two and a half minutes. Start them with lowest priority if anybody else uses the computer.

## Changing numbers

- One group at a time, from the outside in: length and difficulty → income → characters → abilities → items. Each later group moves the earlier ones a little, so end with a look at all.
- Prefer health and damage of a character, or strength of an ability, over its speed, reach and timing. The first change results, the second change feel.
- Our rule of thumb: 0.8 to 1 % strength for each point that a win rate is off, measure, again. Three to five rounds. Large steps make the table swing.
- Win rates are linked: one character down, all others up. Do not chase each row on its own.
- After the numbers, change the **texts** (or better, let them read the table), and run the tests that compare both.
- Write down what you tried and what came out, also what failed; the next one asks the same question.

## What the numbers do not say

- **They measure the bots.** A character can be weak because the bot does not know how to play it. We nearly strengthened the archers; in truth bots kept their aim where the target had been when they
  drew the bow.
- **They measure the map as it was.** Move a wall, or give a tree its true width, and they are void.
- **Average hides boredom.** 25 minutes may be ten dull ones and fifteen wild ones.
- **Even is not good.** If all win equally because nothing matters, the table is perfect.
- **They say nothing of people:** what is annoying to fight against, what is understood, what one wants to try again. A character that people find unfair at 45 % is a problem; one that nobody chooses at
  55 % as well.
- Our own table has not been confirmed by human players. Treat bot balance as a good starting point that removes the gross faults, and say so when you hand it over.

## An example: numbers or bots?

After the art was in, trees in the rules got their real width. Next measurement: ranged characters fell from 12.5 to 7 % wins, deaths in round 5 rose from 21 to 27 %, matches became a minute shorter. The obvious
thing is to strengthen the ranged ones. The damage column and one watched match showed something else: they walk backwards while shooting, and the way they had always taken was now closed; they stood against a tree and died. We taught bots to
feel with three short strides whether a way is open and to choose the next best direction. Without touching one number, everything came back to 11.3 rounds, 25 minutes, all characters between 9 and 15 %.

So the order of questions when a table jumps: what else changed? Is it the bots? Is it chance? Only then: is it the number?

## Worth of a single thing

Win rates are a weak test for one item or one combination: too much else happens. Build a bench instead: an endless crowd, a **realistic** build for round 3, 7 and 11 (what somebody can afford by then), 60 seconds,
damage or kills per minute with the thing and without it, 100 runs. That gives ±1 to 2 % within seconds.

Take care that the bench asks the right question:
- Compare with the same build *without the effect*, not without the item, or you measure its other values too.
- When everything dies in one blow, strength is worth nothing. An effect that looks weak then needs reach or a splash, not more damage.
- When the crowd arrives too slowly, all builds are equal. Measure how many are alive on average.
