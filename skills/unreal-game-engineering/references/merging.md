# When several trial copies become one version

Read when more than one person or agent has changed a copy of the project and the copies have to come together.

Contents: before the copies are made · what collides · assets · the order · the way back · before it goes out · what we do not know

**State of this page:** the comparing, the safety copy and the order below were done for a game with four such copies. The merging itself was still ahead. So the finds are experience, the order is a plan with reasons.

## Before the copies are made

- **Keep the state you started from** beside every copy (sources, scripts, settings). Without it nobody can tell "I changed this" from "the others changed this since". One of our four copies had no such base; an archived source of a released version had to take its place.
- A copy may hold **links** to large folders of the real project. Write down which ones. Saving through a link changes the real project, and deleting the folder with a careless command can empty it.
- **A new look gets its own asset names from the first day** (`Game/NewLook/...`), also in the scripts that make them. Ours used the old scripts, and those save under the old names: 19 assets with the same name and another file, among them the parent material of every figure.

## What collides

1. For each file: base, copy, shared project. Changed on one side only: take it. On both: `git merge-file -p <so far> <base> <new>`; it works on single files without any repository and returns the number of collisions.
2. Do it for all copies in the planned order, one laid on the other, long before the real day. We had 13 files with more than one side, and only 7 real collisions in the sources. **Do it again before each step:** the copies were still being worked on, and within the same hour the 7 had become 11.
3. **"Merges by itself" is not "is right".** The two most dangerous places had no collision at all: two copies changed how the dead fall, one by giving them a speed, the other by breaking them at the joints; and one moved the camera on which the other had based all its sizes. Read what each side *wants*, not only which lines it touches.
4. Watch for **older** files in a copy: tools that were repaired in the shared project since. Copying a whole folder back would undo the repairs.
5. Files that a script writes (tables, lists, baked data) are never merged. Merge their source and run the script again.
6. Test fields and stand-ins: a copy often holds an invented version of something another one is really building. Search the shared headers first.

## Assets

They cannot be merged, only replaced.

- **Different file does not mean different content.** In Unreal, saving an asset again without a change gives it a new checksum (20 bytes near the start) and new ids (16 bytes each), at the same size. 5 of our 19 were of that kind. Compare size and the places that differ before you call anybody.
- For each really different one ask who uses it: search the other assets and maps for its path. One used by all levels needs a copy under a new name, not a replacement.
- Never carry over the shared skeleton. All old animations hang on it.

## The order

1. Rules first (they know nobody), then what shows them, then the feel. What is still being worked on comes **last**.
2. That last copy first **fetches** the shared state into itself, and its authors solve the collisions there. The way back is then mostly a copy, and nobody else stands still meanwhile.
3. Everything new sits behind a switch that is off. First test after each step: with the switch off, nothing has changed (same seed, same match; same camera, same picture). Then with it on.
4. One step at a time, one person holds the shared project.

## The way back

- Before the first step a full copy with checksums, read-only, and a command that puts single files back.
- If the owner's repository is not to be touched, a history can lie outside: `git --git-dir=<elsewhere>/x.git --work-tree=<project>`. It leaves no trace in the project. Set in it: `core.autocrlf false` (otherwise line ends change), its own name and address, an empty `core.hooksPath`, no remote. In `info/exclude` leave out everything (`/*`) and name what comes in; that is safer than a list of what stays out. Look through each step for keys before it is written.

## Before it goes out

- Start the finished package with a **double click**, without any switch. A look that is only on with a command line switch or a console value is off for every player.
- Films, written-down scenes and other tools of the trial must be shut out of the player's version.
- Folders that the packager does not know: maps outside the usual folder are not taken along.
- One protocol number for all steps together is enough, as long as no version goes out in between.

## What we do not know

How well this order holds on the day itself; how long the copies may live apart before starting again would be cheaper.
