# When the player builds something: items, elements, passives, oaths, greed

Contents: what makes a build · one thing to build towards · layers and when they come · drafts · marks · greed that everybody shares · two kinds of bots · reading the table · odds from many duels · traps

Written after giving a match game for eight (waves, town, duels, some 14 rounds, 30 minutes) its builds: one and the same person for everybody at the start, 17 abilities, 20 passives, 7 oaths, some 45 items. The bots liked it; **what people think of it is not known yet.** The rules hold for roguelikes, autobattlers, deckbuilders and anything with a shop between fights.

## What makes a build

A build is a row of small choices in which **an earlier one makes a later one worth more**. Test it in one sentence: "because I have A, I take B, although C is stronger by itself". If you cannot say that sentence for your game, you have a shopping list.

Three signs that it works, measurable: planned picks win clearly more than random picks; no single thing wins on its own; the best build depends on what was offered first.

## One thing to build towards

The complaint that starts it is usually: "what I buy early is wasted". The cure is a tree, not a refund:

- **Everything cheap is a part of something dear.** Three steps, exactly two parts each, so that one look says what is missing. The price is always the whole way: whoever carries a part pays only the rest. So buying early is never wrong. The last step costs about what one round brings.
- **What a part could do, the finished thing still does.** No number falls by building on. Parts vanish into the new item, so building also makes room.
- **One goal, chosen by the player and always in sight:** "18 gold short of the next step", one key to buy it. That single line did more for the plan than the whole shop window.
- Parts have values of their own that hint at what they become.
- A few legends at the top that change a rule instead of a number, one per player.
- Show the tree in both directions: what is in it, what it goes into.

## Layers and when they come

Few choices, spread out, each with a reason to look forward to the next. What we ended with:

| After round | Choice |
|---|---|
| start, 2, 5, 8 | an active ability, 1 of 3. The first one gives the player their colour |
| 1, 4, 7 | a passive, 1 of 3, no button |
| 5 (first boss) | an oath: one large rule for the rest of the match, 1 of 3 |
| 10 | one passive twice as strong. Nothing new, only deeper |

No round with two choices of the same kind; nothing new in the last third, there the build is *played*. Passives are to be felt without reading: every fifth blow lights a fire, every eighth kill rises. "+6 % damage" belongs to items.

## Drafts

- **Same offer for everybody** from one shuffled pile: then the choice decides and not the luck, and one can talk about it. Passives and oaths may differ, or all end up alike.
- Something that suits what one has: one card of three from the colours one owns is enough. All three, and the build plays itself.
- **A way out of a bad offer**, for a small price, once per choice (ours: 40 gold, where a round brings some hundred), visible to that player only.
- **A way out of an old mistake**, dear and late: swapping one ability for 200 from the middle of the match on; the new one keeps the level, or nobody does it.
- When one deals anew: keep what was offered to the *others* fixed, or one player's click changes everybody's cards. In a network game the offer belongs to the player's own message, and it is copied, not pointed to.
- A guard where the slots are written: test switches and late rules can offer a fifth ability for four slots, and that is a write past the end of the array.

## Marks

Elements work when they are **counted and seen**: each ability, passive and item carries one or two marks. Each further mark of a colour makes its passives stronger (ours: 20 %), and the oath grows with every mark. The hand, the trail, the frame of the picture take the colour of the first choice. A player sees from across the arena what the other one is.

Every colour needs at least three abilities, or it is not a choice. Check that table before you write the oath for it.

## Greed that everybody shares

"More gold for harder enemies" is a good rule if the price is seen: gifts at one place in the town, everybody sees who gave how much, and the harder monsters can be told from the others at a glance (gold on their bodies, coins when they fall). Three small gifts with a growing price instead of one large one: then the question is every round "once more?" and not "yes or no". It is a bet on oneself: whoever falls loses what the gifts brought. Bots have to use it, or its numbers mean nothing.

## Two kinds of bots

You need both, and you must never compare across them:

| | Picks | Says |
|---|---|---|
| **Random** | any card, any item it can pay | whether a single thing is too strong by itself. Its table is the one to tune abilities and passives with |
| **Planning** | what suits its colours and its goal | how long matches really are, whether planning pays, which builds run away |

We once raised the monsters because matches had become a round longer. In truth we had laid a run with random bots beside an older one with planning bots. The random ones play a round longer, because nobody becomes strong enough to end it. **Write the kind of bot into the name of every table.**

What planning should be worth: an owner of 7 or 8 marks in the colour of the oath won 1.26 times the average, one with 3 or 4 only 0.38 times. Clearly more than chance, and not so much that the first card decides the match.

## Reading the table

Wins of the owners of a thing, as times the average (8 players: 12.5 %). Errors with 3,000 matches: about 0.4 points for an ability, 0.04 for an oath.

- **0.8 to 1.2 is balanced enough** for something one chooses. Smaller gaps are not felt, and tuning on makes everything alike.
- **Survival wins more than its number says.** A shield and a heal stood at 18 to 19 % after we had cut both by half. Bots do not break a shield on purpose or wait until it has gone, people do. We left them there and said so, instead of cutting them until nobody would take them.
- A thing that is only offered late, or only taken by whoever is rich, looks strong. Compare owners with those who *were offered* it, not with everybody.
- What counts by time or by distance (a cut that goes on through the crowd) is worth nothing in a duel and everything in a wave. Two columns.
- After each new layer measure **how long a duel lasts**. Builds make damage grow faster than health; ours fell to 4.8 s, and a duel under five seconds is decided by who presses first. Less damage between players, 9 % less again with every round, brought it back to six and a half without touching the waves.

## Odds from many duels

If players bet, or the screen says who is the favourite, do not guess the strength of a build: fit it. Write one line per duel of the bots (round, winner, strength from the stats, what each side owns), fit a logistic regression, `chance = 1 / (1 + exp(edge(B) - edge(A)))`, edge = sum of small weights, held near zero (ridge) so that rare things do not get wild ones. A script writes the weights into the table of numbers; a test plays fresh duels and compares said with done. Do it again after **every** change of balance and when things are added: a new ability without a weight counts as nothing.

## Traps

| What one sees | What it was | What helps |
|---|---|---|
| Matches got longer, "monsters too weak" | two tables from two kinds of bots | same kind, same seeds, only then a conclusion |
| New ability at 11 %, all old ones a little lower as well | the pool is larger, each one is offered more rarely | look at the distance to the average, not at last week's number |
| A reaction of two abilities wins less than either alone | bots do not aim for it | measure the pair on the bench; teach the bot; only then raise it |
| The test compares two offers and fails after a harmless change | it compared addresses, the offer is now a copy | compare contents |
| A choice of the last round crashes the test build | the switch that hands out a build for testing filled all slots, then the town offered one more | guard at the place that writes, not at the one that offers |
| Nobody understands why they got stronger | five layers of percent | show the marks and what they do *now*, in one place, for others too (key for the table) |
