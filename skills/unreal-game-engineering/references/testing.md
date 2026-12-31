# Tests that play the game

Contents: what we test · invariants · junk · endings · bots · texts · reading a failure · what tests miss · in Unreal

Unit tests of single formulas found few faults for us. Whole matches with bots, checked after every step, found nearly all.

## What we test

| Test | How | Finds |
|---|---|---|
| **Whole matches** | every number of players, with and without bots, 24 seeds or more, invariants after each step | broken flow, endless matches, impossible states |
| **Same seed twice** | full record of both, compared as text | hidden chance |
| **Junk** | people who send nonsense, at any moment, and leave | what a hostile or a broken client can do |
| **Endings** | ties, both dead in one step, nobody wants to fight, all leave | rare ones that happen every evening |
| **Rules by example** | set up one situation, run one second, look | the meaning of a rule; the only place for exact values |
| **Layouts** | way from everywhere to everywhere, free start places, width of lanes | traps for crowds |
| **Texts** | each text's number equals what the game does | "deals 40 %" when it is 35 |
| **Packets** | everything written and read again; 60,000 pieces of rubbish; size of the largest | crashes from outside, growth |
| **Speed** | the fullest scene, average and worst step | lists inside lists |
| **Balance** | thousands of matches, own reference | not a pass or fail test; keep it out of the quick run |
| **Old version beside new** | see porting.md | unintended change |

Quick run under two minutes, or people stop running it. Measurements get a switch for the number of matches: 20 in the daily run as a
smoke test, 1000 when you want to know something.

## Invariants

Checked after each step of each test match:
all numbers finite · everybody inside the map · 0 < health ≤ maximum, unless dead · money and belongings within limits · whoever is in a place is in that place's
list and the other way round · no more units than allowed · the phase ends when it says.
At the end: every place in the ranking given once, a winner, everything of the last round cleaned up.

They are cheap and they speak when the fault happens, not when it shows.

## Junk

Per step, some seats send: random commands in every phase, indices that are negative, huge or just past the end, numbers that are infinite or not a number, sequence numbers that
jump or go back, long and empty names, commands for seats that do not exist, joining in the middle, leaving in the middle. Steer half of it towards plausible values, or it is all
refused at the first check and the deeper code is never reached.

## Endings that need a test of their own

- Two bots or people who never meet: does the phase end? Give every phase a last hard limit, and test with bots that do nothing.
- Everybody dies in the same step.
- The last person leaves in each phase. The one everybody waits for leaves.
- Nobody chooses anything until the time is up.
- "Again" after the results, three times in a row: nothing of the last match may remain.
- A choice from a shared offer: 200 random phases with 1 to 8 people of which some wait until the last second. No card may vanish from under a finger, no two people get
  the same, the pool may run dry. (A bot took what a person was looking at; one of us saw it by playing, no test had asked.)

## Bots

Bots are test players. They have to use the same commands, see only what a player sees, think a few times per second (0.2 to 0.4 s, with some chance in it) and aim with an error. Test
them as well: a bot that walks on one spot for more than a second, a share of shots into walls above 4 %, or never using one of its abilities is
a fault of the bot, and it bends every measurement. For feeling the way ahead, use several short strides (0.25 m); one long look of 0.7 m sees through a gap that is too narrow to walk through.

## Reading a failure

- The message has to carry: what, who, where, state, seed, round, time, how many others near. Ours first said "a unit left the map" and cost a second build only
  to say who.
- Run that seed alone, print the last thirty steps.
- A seed that begins to fail after an unrelated change nearly always shows an *old* fault: the change only shuffled the cards. Mend the old
  fault, keep the seed in the test.
- Do not raise a threshold to get green before you know what happened. If you raise it, write down why ("0.7 s in a true corner is fine, 4 s is stuck").
- Write tests so that they set up what they need. "Wait until it happens by chance" fails with the next seed; ours waited for a boss's blow and the hero killed him first.

## What tests miss

Whether it is fun. Whether one understands what happens. Whether the first minute is dull and the third too much. Whether a button is where the thumb is. Whether the art's wall
is where the rules' wall is. Machines play for correctness, people for the rest: play every build once by hand, to the end, before somebody else does.

## In Unreal (5.9)

- `IMPLEMENT_SIMPLE_AUTOMATION_TEST` in the rules module itself, inside `#if WITH_AUTOMATION_TESTS`, so tests can include private headers.
- `ue_run.py test Project.uproject Race.Rules` runs all whose names begin so. Loading the editor takes 10 to 30 s; the tests themselves are quick.
- `ParallelFor(..., EParallelForFlags::Unbalanced)` over matches uses all cores. Each match owns its options, numbers and generators. Do not call `TestTrue` or `AddError` inside;
  collect results and judge afterwards.
- Do not compose a message for every check of every step; check with `if` and write the text only on failure.
- Read switches from the command line (`FParse::Value`), so one build serves all measurements. Caution: `-Name=` with nothing behind it takes the next switch as its value.
