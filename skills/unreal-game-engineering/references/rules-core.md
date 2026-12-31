# The core: rules without pictures

Contents: where the line runs · state and events · steps and time · chance · order inside a step · things that last · layouts ·
contracts · animation and the rules · other kinds of games · in Unreal

The template (`scripts/rules_template`, made into a project by `new_rules_project.py`) shows every point in about 500 lines. The names below in
`code` are from there.

## Where the line runs

**Inside:** numbers, movement, hits, scores, money, phases, who may do what and when, the layout of what one can bump into, bots.
**Outside:** models, animation, particles, sound, camera, screens, texts as they are drawn, the network's packets, saved settings.

Test for a doubtful thing: *if two players saw it differently, would one of them have a reason to complain?* Then it belongs inside.
The arc of a thrown bomb: inside. The smoke behind it: outside. The moment a blow lands: inside; the animation is stretched to meet it.

The interface is small on purpose:

```
Seat  = AddPlayer(Name)          Command(Seat, C)   pressed once, has to arrive
RemovePlayer(Seat)               Input(Seat, I)     held down, may get lost
Tick()                           one fixed step
Flush(Seat, Out)                 what this player may know now
EndFlush()                       forget this step's events
```

What it brought us, apart from tests: solo play, host and guest are one path (solo is a match with one person and bots); a
question of design ("what if waves were longer?") is answered by a thousand matches in a few minutes; view, effects, sound, interface and network were written at the same time by different
agents against the same headers and fitted at the first joint start.

What it costs: you write movement and collision yourself. For discs against circles, boxes and a round wall, that is 60 lines.

## State and events

- **State** is what is: positions, health, burning or not, gold on the ground. It goes into every snapshot.
- **Events** are moments: a hit with its amount, a pick-up, an explosion. They live for one step.

If something lasts longer than a step, it needs state, or whoever joins late, looks at another place or loses a packet never sees it. If it
starts and ends with events all the same (a gas cloud, say), write the rule into the contract: *whoever enters or starts to watch gets a start event with the
time left for each one that is there.* We needed that sentence for clouds, projectiles in flight and boss warnings.

Give events everything the viewer needs to be right without asking back: place, direction, size, duration, who, whom, which kind, and
the amount. An event "explosion" without its radius leads to a copied number in the view, wrong after the next tuning.

Send how long something takes, before it happens: `wind-up 0.42 s`, `lands in 0.9 s`. Then animation, warning circle and sound can all
aim at the same moment.

## Steps and time

- One constant, `TickRate`. All rules think in seconds and subtract one step; nothing outside a test counts steps.
- The outside collects real time and runs steps while there is enough. Limit it (0.25 s): after a hitch, lose the time instead of running
  forty steps in one frame, which makes the next hitch.
- Draw between the last two steps. A distance that no legs could run (a blink, a new round) is not interpolated.
- Read the events of **each** step inside the loop. After it, all but the last step's events are lost on slow computers, and only there.
- Compare times with a margin: `Left <= 1e-6`. Thirty times 1/30 is not 1.
- Keep the numbers as double, or turn floats back into the decimal number they stand for. `0.4f` is 0.4000000059, which is a step more.
- Nothing "every other frame": only by accumulated time.

## Chance

- One small generator of your own (mulberry32 is ten lines), never the engine's or the library's global one; those change with version, platform and
  whoever else draws.
- One generator per purpose: world, bots, things that must be equal for all. Example: every player fights the same sequence of packs, because that generator
  begins at `seed + round + pack` and not wherever the fight has left it.
- Draw also what you then throw away, if later draws should stay in place.
- The number and order of draws is behaviour. That is why a new cosmetic die roll inside the rules changes all old seeds; cosmetics
  roll outside.
- Cards, offers, shops: roll at the moment of the offer, on the rules' side, and keep the offer as state, or a reconnect becomes a free reroll.

## Order inside a step

Write it as a comment at the top of the step function and keep it:
minds of bots → timers → movement → hits → pick-ups → new things → end of phase.

- Things created in this step are not moved until the next, or some of them get one step more than others.
- Whoever is hit may die, explode, set fire to others, who die. Do not call that in a chain. Set a very short fuse (0.05 to 0.12 s) and let the
  step find it. It cannot run for ever, the order is clear, and players **see** a chain instead of one flash.
- Loop by index, and expect the list to grow under you. References into a growing array are the classic crash; ask for the thing again by its id.
- Two reach for one coin: the nearest gets it. Two die in one step: decide in the design what happens (both lose a life, the richer one wins, a draw)
  and test it, because with eight players it happens every evening.
- Marks for ends: a unit is dead from the moment of the blow, not from the end of the step. Every function that can hurt asks first.

## Things that last (burning, slowed, shielded)

Fixed slots per unit, one per kind: strength, time left, who did it. The same kind again replaces if it is stronger or longer; it does not
stack without limit. We first had maps with small functions inside; slots are quicker, can be compared line by line, and have one order.
Decide per kind: does it stop when the owner dies? Usually not, and the kill still counts for the owner.

## Layouts

Walls, pillars, gates, start places: data in the rules (circles and turned boxes). The art is built from the same data or checked against it.
Numbers that held for figures 0.9 to 1.8 m wide seen from above:

- Between two obstacles either a crowd fits through, 2.4 m or more, or nobody does. In between, monsters queue and bots get stuck. A gap that
  a player just fits through and a monster does not is an exploit within a day.
- Test it: from every free point one can reach every other, with the radius of the largest unit that has to.
- Places where something appears need a free circle, not only a free point; also when a boss calls helpers at the edge of the map (they stood outside the
  wall; found by a random seed weeks later).

## Contracts between parts

The header is the contract. Good ones say for each field: unit, range, who sets it, when it is sent, when it goes back to zero, what 0 or None
means. Bad ones say `float Time; // the time`.

- Add at the end of enums and structures. Append and old readers go on working.
- For a feature that touches many (shop, combos, a boss): first one sheet with principle, numbers, texts for the player, contract; then the
  headers and an empty implementation, built and announced; then everybody at once.
- One table read by both sides beats two tables that are "the same". The rule sheet names the file.
- Keep a switch that turns the newest rules off. It lets you compare with yesterday, and it finds out whose fault it is.

## Animation and the rules

The rules say when a blow lands: they send the wind-up in seconds (ours: 0.2 to 0.32 s for players, 0.35 to 0.95 s for monsters). Clips say, in a table beside
them, at which second of the clip the weapon meets (`hit`). The view enters the clip about 1.7 wind-ups before `hit`, eases through the anticipation so that both moments
fall together, holds a few frames on contact, and plays the follow-through at nearly normal speed. Missing clips fall back along a written chain
(attack 2 → attack 1 → idle), so that a figure without its last animation is still playable. More: `game-rigging-animation`.

## Other kinds of games

We have built only the real-time arena kind. This is how we would begin with others; take it as advice from the desk.

| Game | One step | Inside the rules | Take care |
|---|---|---|---|
| Race with simple handling | 1/60 s | track as centre line, width and gates; speed, grip, boost, items, laps, ranking | test the *line* between two steps against a gate, at 80 m/s one step is more than a metre; two over the finish in one step: compare the fraction of the step |
| Race with real suspension | the engine's physics | laps, items, ranking, bots' decisions, phases; the vehicle hands in its position | no equal matches from equal seeds: tests look at averages and invariants. Fix the physics step at least |
| Tower defence | 1/30 s | paths, waves, towers, money | thousands of units: no list inside a list; fast forward is simply more steps per frame and has to give the same result |
| Cards, tactics | one action | everything | no clock in the rules, only in the session around it; the record of actions *is* the save file and the replay |
| Story, open world | mixed | fights, inventory, quests as data with conditions | do not force the whole world into it; draw the line around what has to be fair or saved |

## In Unreal (5.9)

- The rules module depends on `Core` alone: `FString`, `TArray`, `FVector2D`, `FMath` are there, no `UObject`. In its Build.cs:
  `FPSemantics = FPSemanticsMode.Precise;`
- Hide the implementation behind `TUniquePtr<struct FMatchImpl>` or `TPimplPtr`. With an exported class and `TUniquePtr`, delete the copy constructor and declare the
  destructor in the header, otherwise the compiler tries to make both.
- Put everything into a namespace, and still avoid names such as `FEvent` and `FField`: the engine has them globally, and `using namespace` in a view file makes them ambiguous there.
- `FString::Printf` and the tables' names give you readable traces for nothing.
- An actor, a component or a subsystem owns the match and calls it. We chose one client object with state, delegates and requests, which the whole interface
  uses, whether solo, host or guest.
- A shadowed variable is an error in engine settings (C4456, C4458, C4459), so do not call a parameter like a member.
