# Many heavy programs on one computer

Contents: what goes wrong · the four queues · one memory rule · fairness · the owner's computer · when files or programs go wrong
without reason · small habits

Read this before Blender, an engine editor, a compiler, an image model and a game run side by side. We learned it by a
blue screen that cost five hours, although nothing was lost.

## What goes wrong

Each program is harmless alone. An editor that cooks takes 8 to 20 GB, a bake 3 to 8, a compiler 1 to 2 per core, an
image model fills the graphics card. Ten agents each start "only one". Windows then does not slow down politely: when
committed memory reaches the limit, programs die at random, and drivers can take the system down. Free memory on the
display says little, because a program that has just started has not taken yet what it will need.

## The four queues

Give every kind of heavy work its own small number of places and let everybody start it through one script:

| Place | Why limited | Our number (16 cores, 62 GB, one 24 GB card) |
|---|---|---|
| Build | Two builds of one project destroy each other's output | 1, shared: whoever asked before it began gets its result |
| Runs of game or editor | Memory, and builds need the files free | 3 |
| Measured or filmed pictures | Two pictures at once falsify each other's timing | 1 or 2 |
| Graphics card jobs | Memory of the card | 1 |
| Blender or similar | Memory | 1 always, 2 to 4 as long as there is room |

Take the numbers as a start; memory decides, not cores.

A lock belongs to a living process: write its id into the lock and free the lock when that process is gone. Never let people
delete locks by hand. Write a log line for every taking and giving back; it answers "why does nothing move" in a minute.

## One memory rule for all

- One function decides for all tools whether a job may start: is so much memory left **after subtracting what running jobs
  have announced but not taken yet**?
- A job announces its need; at its end the script says what it really took, so numbers become true with time.
- After long waiting accept a little less. If nothing else of yours runs, start in any case, otherwise a large program of the
  owner blocks you for ever.
- Count what was *committed*, not only what is in use.

## Fairness

First come, first served sounds simple and fails in one way: small jobs always fit and pass the large one for ever. The cure:
once the job that has waited longest has waited a few minutes, its memory is reserved, and others start only if both fit.
Have one lane "first" for a deadline, with an end time that expires by itself; without that, it becomes normal.

Pool work: ten people who want a build within five minutes want the same build.

## The owner's computer

- While the owner plays or works with something heavy, start nothing new and let it go on by itself some minutes later. Recognise
  *your own* test games by a mark, otherwise you stop yourself.
- Never open anything fullscreen, take the mouse, make noise or steal the focus. Test windows are small and silent.
- Do not change settings of the system, drivers, firewall, or firmware, and do not install without a yes. Explain what you
  would change and why; the owner decides.
- Before a restart: stop new jobs, let writing jobs end, then say that it is safe now.

## When files or programs go wrong without reason

If a program dies once, on an absurd number, and runs well the second time, do not hunt a bug for an hour. Write down time, program and
number. If the same wrong bit appears in different programs, the memory of the computer is the suspect. Then:

- Run the job again; compare the two results. A deviation counts only if it shows twice.
- Open every delivered file once more after writing and check it: checksums, absurd numbers, points far away, the picture made
  **from the file**, not from memory.
- Make two builds and compare them piece by piece. Equal twice is strong evidence that packing did no harm. It does not show
  what was already wrong when it was saved.
- Tell the owner plainly: memory run above its standard speed (XMP or EXPO profiles) is a frequent cause, the standard speed the first thing to try,
  a memory test the proof. If they do not want that now, protect the result with the checks above.

## Small habits

- Shared scripts are changed on a copy, tested, then swapped in one step. A half-written shared script stops everybody.
- After a failed build put back the last good modules, so that others can go on playing and testing.
- Long jobs write progress to a file, so nobody has to ask or kill them out of doubt.
- Read the last line, not the exit code of a pipeline: `build | tail` reports that `tail` went well.
- Clean up trial folders. Look at a folder before you delete it; it may be somebody's only copy.
