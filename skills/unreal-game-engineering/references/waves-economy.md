# Waves, income and difficulty over a whole match

Contents: choose what ends a wave · numbers that held · spawning · income · leaders and those behind · bosses · breaks · checks

Written after a match game for eight: everybody fights waves in an arena of their own, earns, shops, then duels. The questions are the same in tower defence, roguelikes, co-op survival, and in the
heats of a racing series with a garage between them.

## Choose what ends a wave

| A wave ends when | Gives | Takes |
|---|---|---|
| everything is dead | relief, a clear goal | the quick wait for the slow; one hidden monster holds up everybody; good players have nothing left to earn |
| the time is up | all begin and end together; more skill, more income; the length of a match is known | no "cleared!"; needs a visible clock, and what is left has to go in a way that makes sense (crumbles to dust) |
| a goal is reached | variety | has to be explained each time |

For several players side by side, time was clearly better. For one player alone, "all dead" is fine.

## Numbers that held

For one hero against a crowd, seen from above, fights of 45 to 75 seconds, match of 25 minutes and about 11 rounds. Take the *shape*; the values belong to our damage and speeds.

| | Round R |
|---|---|
| Length | 45 s + 3 per round, at most 75 |
| Pack size | 3.5 + 0.45 R, carried on as a fraction, so that size 4.4 means 4, 4, 5, 4, 5 |
| Time between packs | 6 s − 0.1 R, at least 3.2 |
| Alive at once | 8 + 2 R, at most 34. For the eye and the frame rate as much as for the difficulty |
| Health, damage | × 1.13, × 1.08 per round |
| Deaths that came out | 0.2 % in round 1, 1, 3, 4, 21 (first boss), 12, 19, 29 ... 35 to 50 % after round 10 |

Our first guess, made on paper (pack 3 + 0.75 R, health × 1.16, damage × 1.14), looked modest. Half of all died in round 4 and the match was over after 7 rounds. Three things that each grow
*multiply*: number × health × damage. Work out the product for round 10 before you run anything: 1.16 × 1.14 = 1.32 per round is twelve times after nine rounds, before counting the larger packs.

One rule keeps it honest: **a player who never buys anything must find every round harder than the one before.** Test it (one wave each, naked, 300 runs per round). Where the kinds of monsters change, the curve gets dents that nobody sees in a table.

## Spawning

- The same sequence of packs for everybody: own generator from match seed, round and number of the pack. Then rankings are fair and luck is no excuse.
- Announce where: a sign at the gate 0.6 s before (a boss 0.9 s and more). Shorter is unfair, longer is a chance to stand there and wait.
- **The quick get more:** when less than half of the last pack stands, the next one comes at once, but not before 60 % of the pace has gone. In our first version, without such a limit and with far too many deaths, the best quarter earned up to four times the poorest.
- Limit heavy and shooting kinds as a share, counted across packs and not per pack (ours one per 7, 8 and 16 monsters). Two shooters together are a different game from one.
- Nothing new in the last 4 seconds.
- New kinds come one per round at first, alone, in small number, before they mix.

## Income

- Say in one sentence where money comes from. "Kills pay" is a sentence. We dropped the old bonus for clearing and moved its value into the kills.
- Pay at once, at the place where it happened, with a sound. A sum at the end is accounting.
- As the numbers grow, pay per kill has to fall, or income runs away: × 0.745 / (1 + 0.07 (R − 1)) gave the old income curve again, so the prices could stay. When you change where money comes from, keep how *much* comes per round, and you need not touch
  the shop.
- Small bonus for surviving (25 + 5 R against 200 to 600 from kills), so that the last seconds matter.
- Dying costs the rest of that wave's income, and a life. That is enough. Taking away what one has makes people leave.
- Selling back for 60 % lets people try things.

## Leaders and those behind

Measure the income of the best quarter against the poorest, **among survivors**. 1.25 to 1.4 was lively. Above 1.6 the match is decided in the middle. Lower it at the refill (above), not at the pay per kill, which hits all.
Other brakes that exist: bounties on the leader, first choice for the last, a cheap item that is only good early. We used only the first (bets and duels against odds); we have no data on the others.

## Bosses

- At 5 seconds with half packs beside them, not alone: alone, one runs in circles around them.
- Rising or arriving takes 1.2 s in which they can neither hurt nor be hurt. Otherwise good players kill them before anybody has seen them, and bad ones stand underneath. Everything has to know this state: aiming, bots, area damage, pushing.
- The reward has to be worth clearly more than what the crowd would have paid in the same time, or the clever ones ignore the boss.
- If time runs out the boss leaves, without reward and without punishment. Watch how many slay it. Our guess: below a tenth it is a wall and not a fight.

## Breaks

Between waves people buy, read, go to the toilet. 35 s were too short to read, 50 were chosen, and "all ready" ends it sooner. Whoever has fallen can shop or watch; do not make them wait before a black screen. Count breaks when you plan the length of a match: ours are 40 % of it.

## Checks

1. Naked player: every round harder.
2. 200 matches: deaths per round rise without dents apart from bosses; income within 10 % of the plan.
3. Best against poorest quarter.
4. Damage by kind of monster. If one kind does more than about a third of it (our guess at a limit), that monster *is* the difficulty.
5. Play rounds 1 to 3 yourself. Bots do not get bored; the first minutes are where you lose people.
