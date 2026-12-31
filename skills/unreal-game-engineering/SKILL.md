---
name: unreal-game-engineering
description: Build, port, test, balance and ship the code of a game, above all in Unreal Engine C++. Use it when somebody wants a game made or remade as a real program ("make this a real game in Unreal", "port my browser game", "add multiplayer", "it feels different from the old one", "the waves are too hard", "one character always wins", "what I buy early is wasted", "I want builds", "it crashes", "it lags"). Covers rules kept apart from pictures, contracts, bots that play whole matches, balance by thousands of matches, building without the editor's window, network, packaging, speed. Not for the feel of hits (game-combat-feel), screens (game-ui), art, sound, or leading the project (game-director).
---

# Engineering a game

The one decision that paid for all others: **the rules of the game are a small program of their own that knows nothing of pictures,
sound, actors or network.** It plays a match of 25 minutes in a few seconds, without a window, the same way every time. Everything
hard about games (is it fair, does it end, does it break when somebody leaves, is it like the old version, who may work on
what) becomes a question that a machine answers in a minute.

Unless a passage says otherwise, everything here was used on a real-time arena game for up to eight players, remade in Unreal 5.9 from a browser game,
with several agents working at once. What is specific to that engine is marked "In Unreal". The rest holds for any engine, and the genres differ
mostly in what one step is: 1/60 second in a race, one card in a card game (table in `references/rules-core.md`, "Other kinds of games").

## How one recognises that it is good

- A test run without a window plays hundreds of whole matches and is through in two minutes. Ours: 27 tests, 35 to 105 seconds.
- The same seed gives the same match to the last digit. So a report "seed 10, step 3010" is a fault that you can look at as often as you like.
- Solo, host and guest run the same code. Bots press the same buttons as people.
- No picture, sound or animation decides anything. If every model were a grey box, the winner would be the same.
- Every number a player reads comes from the table the rules use.
- At any hour there is a build that the owner can start: the last one that worked.
- For each part you can name one owner and the file that says what others may rely on.

## The way

### 0. Ask what there is
A new game, or an old one whose feel somebody loves? If there is an old one, it is the specification, faults
included. Read [references/porting.md](references/porting.md) first; it changes the order of everything below.

### 1. Draw the line (first hour)
Modules, and who may look at whom:

```
Rules  (numbers, simulation, match flow, bots; plain C++, only Core)
  ^ contract headers
Net / session  (carries inputs in and snapshots out; one client class for solo, host and guest)
  ^
View, effects, sound        Interface
```

Arrows go up only. The rules never call anybody; they produce **state** (what is) and **events** (what just happened).
Start with the template; it is a complete small game with all of it in place:

```
python scripts/new_rules_project.py Race --out C:/work/Race
python scripts/ue_run.py build C:/work/Race/Race.uproject
python scripts/ue_run.py test  C:/work/Race/Race.uproject Race.Rules      -> TESTS OK: 5 passed
```

Then replace its game (runners, coins, dashes) by yours, piece by piece, keeping the tests green. Why the lines run where they
do, and how steps, chance and time are handled: [references/rules-core.md](references/rules-core.md). Read it before you write the first rule.

*Check:* does the rules module compile with nothing but the engine's core library? That is the only wall that holds. A wish in a document does not.

### 2. Write the contract before the code
Headers with every enum, field, event and command, each with unit, sender, moment, and when it resets. Land them with a
**stub that links and does nothing**. From that minute on, everybody else can write and compile against it, and nobody
waits for you.

*Check:* could somebody write the view from the header alone? Give it to them and count the questions. Each one is a missing comment.

### 3. Rules, then flow, then bots
Numbers table → movement and hits → one round → the whole match → bots. Bots come early because they are your test players.
A match of eight bots has to end by itself before anything looks good.

*Check:* the match test over all numbers of players, 24 seeds, all endings. See [references/testing.md](references/testing.md).

### 4. Something visible on the same day
Debug shapes are enough (the template does it in 100 lines). Fixed steps inside, drawn between the last two steps. Now the owner can try
whether it is any fun, which no test will ever tell you.

### 5. Fill in from all sides
Assets are found **by name**: missing ones show a stand-in and one line in the log, so art, sound and code arrive in any order.
New features: rule sheet, then contract and numbers, landed and built, then behaviour, tests, bots.

*Check after every landing:* build, all tests, the same seeds. Land small; a landing that cannot be described in one sentence hides
its fault.

### 6. Balance when the bots play like people
Not earlier: numbers tuned to stupid bots are wrong. Thousands of matches, always with an error beside the number, and read
[references/balance.md](references/balance.md) for what such numbers do not say.
Growing difficulty, income, shops: [references/waves-economy.md](references/waves-economy.md).
Abilities that react with each other: [references/ability-combos.md](references/ability-combos.md).
Items that build up, passives, drafts, elements, greed, odds for bets: [references/builds.md](references/builds.md).

### 7. Network, speed, package, whole files
- Before the first test with two computers, and before anything is sent that a player should not know: [references/network.md](references/network.md)
- When a crowded scene drops below the wanted frame rate, or before art is made in numbers: [references/performance.md](references/performance.md)
- Before the first build leaves your computer: [references/packaging.md](references/packaging.md)
- Before a release, and as soon as something crashes only once or on an absurd number: [references/integrity.md](references/integrity.md)
- Before somebody makes a trial copy of the project, and again before the copies come together: [references/merging.md](references/merging.md)

## Decisions and their reasons

| Decision | Why | When not |
|---|---|---|
| Own simulation instead of the engine's physics and ability system | Repeatable, testable without a window, small on the wire. 35 units cost 0.008 ms per step | Real rigid bodies are the game (stacking, vehicles with suspension, ragdoll fun). Then keep flow, score, economy and bots apart all the same |
| Fixed step, 30 per second | A press takes effect within one step (33 ms), bots and network stay cheap; drawing interpolates | Fast shooters and fighting games want 60; turn-based games want one step per action |
| Double precision, decimal tables | Timers end on the same step everywhere | Bitwise equal on different processors: neither float nor double promises that. Use integers |
| One seeded generator per purpose | A cleverer bot must not change where the coins fall | |
| State in snapshots, only moments as events | Who joins late or loses a packet still sees the truth | |
| Numbers inside the match's options, not global | Variants can run side by side on all cores | |
| Bots use the public commands | Every bot match tests the player's path, checks included | |
| The collision layout is data in the rules, art is built to fit it | The camera's beauty must not move a wall | |

Limits that fit eight players and about 35 units per place, with the step at 30 Hz: under 0.3 ms per place and 2 ms per match on
one core. We ended at 0.008 and 0.08. If you are near the limit with 35 units, look for a list inside a list, not for a faster container.

## Working with others on one code base

- One folder, one owner. Others send a request or a finished patch text; nobody "quickly mends" a foreign file while its
  owner has it open.
- Adding to a contract is free. Renaming, removing, reordering, or a new meaning for an old field is a question to all readers.
- The tree compiles at all times. Build before you save a header that others include; a red build stops everybody, not you.
- Ask for facts, not for numbers: if the view needs to know that a boss is rising, the rules send a flag and an event with its duration.
  A copied constant is right until the first tuning.
- Tell the reader's side what changed in their words: "field X now also does Y, you need nothing / you need Z".
- Large experiments run in a **private copy** of the project with only the rules module and its tests: it builds in seconds and disturbs
  nobody. Compare the files' checksums with the shared tree before you copy back; somebody may have changed them.

## Traps

| What one sees | What it was | What helps |
|---|---|---|
| The port feels "a bit off", nobody can say why | Rebuilt from memory and screenshots | Compare tables, texts and whole matches line by line (`porting.md`) |
| A timer ends one step early or late | `0.4f` is 0.4000000059; or thirty steps of 1/30 add up to 0.9999999 | Doubles from decimal numbers, compare with a tiny margin (1e-6) |
| Two runs of the same seed differ | Chance drawn while walking a hash map, uninitialised field, pointer order, time of day | Arrays, defaults on every field, a test that plays each seed twice |
| An old seed suddenly fails after a harmless change | One more number was drawn; the seed now shows an **old** fault | Do not take the change back; read the message, mend the fault |
| A test says "a unit left the map" and you need an hour to know more | Message without who, where, when | Every invariant names unit, place, state, seed, step |
| Balance shifted after a level change nobody thought about | Bots steer by hand-made rules; a gap was closed and they ran against it | Measure after each collision change; repair the bots before the numbers |
| Seat 1 wins more often | First in the list picks up, shoots or is asked first | Nearest wins, ties by lot; test the win rate per seat |
| Hosts lose their choice while they think | Bots chose first from the shared offer | People first, bots last, and never what is on offer to somebody |
| Match never ends, one in 80 | Two bots who cannot reach each other, or both wait | A hard end for every phase; a test of stalemates |
| Events lost on slow computers | Several steps in one frame, events read after the loop | Read events inside the loop |
| "I tuned it and nothing changed" | The build had failed, the old program ran | One last line OK or FAILED, and a warning at every run (`ue_run.py` does both) |
| Random crashes after a failed build | Half of the modules were new, half old | Put the old ones back after a failure (`ue_run.py` does) |

More traps with commands, all from Unreal 5.9 on Windows: [references/unreal-headless.md](references/unreal-headless.md). Read it before
the first build from a script.

## References

| Read | When |
|---|---|
| [references/rules-core.md](references/rules-core.md) | before the first rule: the line, state and events, steps, chance, order, contracts |
| [references/porting.md](references/porting.md) | there is an older game or prototype |
| [references/testing.md](references/testing.md) | with the first round that can be played; again for every new feature |
| [references/balance.md](references/balance.md) | "too hard", "too strong", "too long"; before you change any number |
| [references/waves-economy.md](references/waves-economy.md) | rounds, waves, income, shops, bosses, catching up |
| [references/ability-combos.md](references/ability-combos.md) | effects that should act on each other |
| [references/builds.md](references/builds.md) | the player should build something: item trees, drafts, passives, elements, greed; random and planning bots |
| [references/unreal-headless.md](references/unreal-headless.md) | building, testing and running from scripts; strange build faults |
| [references/network.md](references/network.md) | more than one computer |
| [references/performance.md](references/performance.md) | frame rate, memory, loading |
| [references/packaging.md](references/packaging.md) | a build for others |
| [references/integrity.md](references/integrity.md) | release checks, damaged files, crashes that come once |
| [references/merging.md](references/merging.md) | several people changed copies of the project; a new look beside the old one; a way back without the owner's repository |

## Scripts

All need Python 3.9 and nothing else. Every one says more with `--help`.

| Script | What for |
|---|---|
| `scripts/new_rules_project.py` | the template: a complete small project, or only its rules module into an existing one (`--into`) |
| `scripts/ue_run.py` | build, test, editor Python, game off-screen; one clear last line. Unreal 5.9 on Windows |
| `scripts/check_compile.py` | compiles one module in seconds without building or disturbing anybody. Unreal 5.9 on Windows |
| `scripts/compare_traces.py` | two text records of matches: where do they part first? Any engine |
| `scripts/compare_samples.py` | two heaps of measurements: which differences are more than chance? Any engine |
| `scripts/engine_notices.py` | the licence texts that have to travel with a packaged game, collected from what is really in the build. Unreal 5.9 on Windows |
| `scripts/one_bit.py` | an absurd number, or two files that should be equal: is it one flipped bit, and which? Any system |
