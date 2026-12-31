# Abilities that act on each other

Contents: principles · as data · rules that prevent chaos · bots · strength · telling the player · checks

"You make a gas cloud, then you shoot fire, and it explodes." In a kart game: an oil slick and a flame boost. In a card game: wet and lightning. Such pairs give a handful of abilities the depth of three times as many, and it takes a table and
one check in the step.

## Principles

1. **One can guess it before one reads it.** Fire burns gas, cold things shatter, current runs through water. If you have to explain why, choose another pair.
2. **First a setup that everybody sees, then something that uses it up.** The setup lies on the ground, or on an enemy, or circles around you; it has a time; it is gone afterwards. That makes it a decision and not a permanent bonus.
3. **Anybody can set it off,** opponents too, where it makes sense. That is where the stories come from.
4. **Not everything with everything.** Of 13 abilities, 11 took part in six reactions. Each new one costs an effect, a sound, a text, a bot rule and a balance row.

## As data

```
Field     { id, kind, position, radius, time left, owner, level, damage }      what lies on the ground
Reaction  { id, name, text, colour, setups[], payoffs[], items[], characters[] }  one row per reaction
Numbers   factor, radius, stun ... per reaction; and one mask that switches single reactions off
```

- Reactions in one table: rules, bots, interface ("goes with ...") and effects all read the same rows. There is one function that says "does A react with B".
- Events: *field appears* (with radius and time left), *field ends* (with the reason: time, or which reaction), *reaction* (which, where, how large, who set it off, damage of the main hit). Whoever arrives later gets a
  "field appears" for each one there.
- The mask makes measuring possible: the same build with and without the reaction.
- Effects and sounds are named after the reaction, so they can be made at the same time by others.

## Rules that prevent chaos

- At most a dozen fields in one place; the oldest goes.
- A reaction does not set itself off again. Fields that touch may go off one after the other with a fuse of about 0.12 s: reads as a chain, cannot loop within a step.
- Nobody is hurt by what they set off themselves. Realistic would be otherwise; nobody enjoyed it.
- Kills belong to whoever set it off, with score and money.
- Cap against single players: one explosion takes at most 45 % of full health. Test it with **all** characters, all sets of items, highest level. Without a cap, somebody finds the build that kills from full health in one blow.
- Opposites cancel (fire melts ice): the older one goes, with a small puff. Nice, cheap, and it answers what happens when both lie on one spot.
- What burns for other reasons (an item, a passive trait) counts as fire too. List every source, or players report it as a fault, rightly.

## Bots

They have to plan it, or your measurement says that combos are worthless: *setup ready and payoff ready within 2 s → hold the payoff, lay the setup, use it when at least 3 are inside.* We let them do so in 60 % of the cases, so they are neither blind nor perfect. Bots
should also leave a cloud that an opponent can light.

## Strength

Compare the kill speed of a build with the reaction and the same build with the reaction switched off (bench in `balance.md`). Goal: 15 to 25 % faster in the middle and late game, near zero early, so that finding a pair is exciting and not required. Ours ended between 10 and 30 %; one
of the pairs (a push outward after a freeze) stayed near 5 % because few enemies stand close enough. Where a reaction hits one target only, more damage did not help at all against crowds, a small splash did.

Afterwards watch the win rate of those who own both halves. We have no tested limit; if they win half as often again as others, it is no longer a choice.

## Telling the player

- Its name pops up once at the place in the reaction's colour, large.
- The text of each half names the other: "Fire makes it explode." In the shop, a card that fits something you own gets a mark.
- While you aim the second half, the edge of a fitting field glows.
- A page that lists all pairs. Hiding them completely sounds romantic, but most people would never learn they exist.
- Texts take their numbers from the table; a test compares them.

## Checks

One test per reaction (setup, payoff, exact damage, both gone) · in a duel, lit by the opponent · owner dead before it goes off · two reactions in one step · twenty fields · junk test with everybody owning everything · the cap · with the mask off nothing happens · somebody who joins late sees
the field. And look at it: three clouds going off with twelve enemies inside is also the worst case for effects and frame rate (`game-vfx`, `performance.md`).
