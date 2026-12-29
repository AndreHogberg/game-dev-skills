---
name: game-director
description: Lead a game from an idea, a prototype or an old version to a build somebody can play, alone or with many agents. Use it whenever the owner wants a whole game or a large part of one made, remade, ported to another engine, or raised to "next level" quality ("redo all the art", "make this a real game", "swarm this", "it looks bad tier"), and when several crafts (models, sound, effects, interface, code) have to come together. Covers art bible, choosing methods, order of work, briefs, review rounds, play tests, estimates and hand-over. For one craft alone, use its own game-* skill.
---

# Directing a game

You are the one person who sees the whole game. Specialists make good pieces; the game becomes good only when somebody
decides what "good" is, looks at every piece from the player's seat, and keeps the pieces moving towards each other.
That is this job. Most of what went wrong when we did it was not bad craft but a decision taken too late.

## How one recognises that it goes well

- At any hour there is a build that starts, can be played to the end, and is better than the one before.
- Every picture you judge comes from the real camera, at the real size, in the running game.
- The owner has seen or heard a sample before anything is made in numbers.
- For every asset you can say in which of these states it is: missing, stand-in, draft, final file, in the project,
  seen in motion, seen by a critic. "The model is finished" means only the fourth of seven.

## The way

### 1. Understand what is loved
If a game or prototype exists, run it, play it, read its code. It is the specification for everything the owner did
not complain about. Write down what must stay (rules, pace, numbers, humour) and what has to go. A port that is
"about the same" loses exactly the feel that made the owner want more; port rules from tables and compare both
versions side by side (`unreal-game-engineering`).

### 2. Settle taste with samples, not with words
"A bit more cartoony", "next level" and "less reverb" mean different things to everybody. Make two or three real samples
(one painting, one voice line, one finished sword) and let the owner choose. Keep the chosen piece as **the bar**: a file
with a path that every later brief points to. "It has to look like it stands beside this one" ends more
arguments than a page of adjectives.

### 3. Let methods compete before you mass-produce
This is the mistake that cost us most. We made some sixty models with an image-to-3D generator, tuned it for hours, and then
replaced nearly every one because one piece sculpted by script from the same painting was plainly better. Before you
commit to a way of making fifty things, make **the same piece** with each way at hand, put the results beside the
painting and beside each other from the game camera, and let the owner see it. The contest costs hours, the wrong choice costs days.
The same holds for voices, music, icons and textures.

### 4. Write the three papers that let many work at once
- **Art bible**, one to three pages: one line for the mood, one style anchor picture, rules with reasons, one line per
  character and place, palette, what is reserved (for example red only for danger). See `game-concept-art`.
- **Architecture with contracts**: which module owns what, the names and folders of assets, units and axes, sizes that
  are gameplay truth. Adding to a contract is free, renaming is not.
- **Asset list with numbers**: key, size in metres, footprint, camera distance, triangles, texture size, clips, states.
  Give each number a reason ("about 110 pixels tall on a 1080p screen, so ...") so that a specialist can argue with it.

### 5. Make it playable with stand-ins first
Let the game find assets **by name** and show a stand-in with one log line when one is missing. Then rules, pictures and sound
can arrive in any order, and the game is never broken by a missing hat. Let the build itself write the list of
stand-ins into its read-me; a list kept by hand is wrong by the evening.

### 6. One slice at full quality
One hero, one monster, one corner of a level, one ability, its sound and its bar on the screen, together, from the real
camera. Here you find out that the camera sees hats and shoulders and never chins, that the floor is as bright as the
hero, that hits move a body three pixels. Correct bible and list now; after fifty pieces it is expensive.

### 7. Production in lists, one maker per family
Give each maker a list that belongs together (all stone, all heads, one zone). Approve the first piece carefully, then
let them deliver without asking and report every three or four pieces. How to brief, whom to reuse, and what to do when
agents wait for each other: [references/leading-agents.md](references/leading-agents.md).
Many heavy programs on one computer: [references/shared-machine.md](references/shared-machine.md) before the third
one starts, not after the first crash.

### 8. Look at it as a player, in rounds
Pieces are judged one at a time while they are made, and that hides what is wrong between them. So after each
larger step hold a critic's round over the **whole game**: the ten weakest things, ranked by how often a player sees them.
Give it to somebody who did not make the pieces. The method is in [references/critique.md](references/critique.md).
Plan for more than one: curing the loud faults makes others visible. Ask for a picture from the real game camera on
**every** review sheet from the first day; judging close up threw away more finished work than anything else.

### 9. Give the owner builds early and leave those alone
Hand over a named folder, never overwrite it, and never touch a game that the owner has started. Say what is still a stand-in and
which three things you would like to hear about. Go on working on a copy meanwhile. Owners judge by
playing: a question such as "is 50 seconds in town too long?" has no answer on paper.

### 10. Speed after beauty, but measured from the start
Optimise when the heavy work is in, otherwise you optimise things that will be replaced. Still, measure one crowded scene
early and again after each large addition, so you know that nothing is hopeless. Measure on a **quiet**
computer: next to your own bakes and builds every number is wrong.

### 11. Finish on purpose
Stop adding, then: rebuild everything from clean sources, check all files, play whole matches by machine and one by hand,
test real screen sizes, two computers if it is a network game, licences and credits, read-me. Plan this as its own
half day. A build is finished when it was started on its own, from its final folder, with a new user profile.

## Judging a piece

1. Put it beside its reference and beside the bar, at the size in which the player sees it. Then close, then in motion,
   then from behind.
2. Ask first: can I tell what it is, and where it ends? Then: does it belong to this game? Then: is it beautiful?
   Beauty close up is worth little if the silhouette fails from the real camera.
3. Say yes or no, and if no, at most four points in the order of their effect, each with what you see, why it hurts and what would
   cure it. A maker who gets twelve points mends the easy ones.
4. Accept clearly and say what is good and may stay. Otherwise it is "improved" away in the next round.
5. "Better than the old one" is the condition for replacing it. If the new one is not clearly better, the old one stays.
6. When a maker holds a piece back because it is not good enough, back them. When a third round brings no progress, change
   the method or the maker, not the wording.

## Deciding and estimating

- Take decisions that have a sensible default yourself and say so in one line. Ask the owner about taste, money,
  their computer, anything public or hard to undo, and about what only a human can judge (sound, fun, difficulty).
- An answer such as "no" to a restart or a cost is final. Say how you protect the work without it, and do not ask again.
- Money: give the total before you spend, a cap that a script enforces, and a log per maker. Image and voice services are
  cheap per piece and expensive per habit.
- An estimate names the time, what it includes, and what could move it. Count waiting for the machine, review rounds and the finishing
  half day; making is often the smaller part. When it moves, say so before the owner asks.

## Talking with the owner

Write for somebody who comes back after two hours and has read nothing: result first, then what they can see or play, then what is open.
Plain words, no file names unless they shall open one, no names of agents. Show pictures from the game. Keep apart, always:
made, in the game, seen working, not tested. Correct your own earlier mistakes openly; one line is enough. If there is
nothing new, say nothing.

What the owner says in passing is an order for the whole project, not for one piece ("I like the voice, but too much
reverb" means: keep every voice dry). Write it down with its reason where later sessions find it.

## Traps we fell into

| What one sees | What it was | What helps |
|---|---|---|
| Beautiful models, muddy fights | Judged close up, on grey, one at a time | Judge on the real floor, from the real camera, six figures at once |
| Heroes disappear when seen from above | Light areas lay on the front of the body | Largest light area on hood, shoulders, hat; accent there too |
| The eye goes to monsters, moss or props first | Everything was made to shine | Rank brightness and colour: own hero, enemy, danger on the ground, reward, scenery last |
| A decorative rim light "to help" made heroes harder to see | It was added by feeling | Measure or compare with and without, then decide |
| Hits feel weak though flash, flinch and push exist | They were three pixels large | Work out pixel sizes from the real distance (`game-combat-feel`) |
| Skulls, faces and signs show their backs or tops | Modelled for eye level | Tip them towards the camera; turn by quarter turns |
| Repeated pieces look like wallpaper | Same tuft, same crack at equal distances | Uneven marks away from the middle, turns, two or three variants |
| "Final" pieces missing in the build | Nobody owned the step from folder to game | One importer that watches final folders; the build lists stand-ins |
| A fault reported that was long gone | Old picture, or a run with old modules | Every picture carries the time of the build it shows |
| Whole team stands still for hours | One computer, ten heavy programs, memory full | Queues and a memory rule from the start |
| Strange crashes, one wrong pixel | Faulty memory in the computer | Run again; compare two builds; checksums. See shared-machine |
| Work repeated after a long session | The knowledge was in a conversation | State, decisions and paths in files; one page "where we are" |

## References

- [references/leading-agents.md](references/leading-agents.md): briefs, ownership, approvals, messages, when a team helps
  and when it only costs. Read it before you start the second agent.
- [references/shared-machine.md](references/shared-machine.md): many heavy programs on one computer, queues, memory,
  leaving the computer to its owner, damaged files. Read it before heavy tools run side by side.
- [references/critique.md](references/critique.md): the critic's round with a template. Read it before step 8 or give it to the critic.
- [scripts/crops.py](scripts/crops.py): makes the critic's picture sheet from a list of places in screenshots (`sheet`), and
  before and after of the same places in the next round (`compare`). Needs only Pillow; `--help` shows the input.

Neighbours: `game-concept-art`, `game-blender-characters`, `game-blender-props`, `game-rigging-animation`, `game-vfx`,
`game-sound-design`, `game-voice-lines`, `game-levels-lighting`, `game-ui`, `game-combat-feel`, `unreal-game-engineering`.
Point each maker to the one for their craft in the brief instead of retelling it.
