# Packaging

Read before the first build leaves your computer.

Contents: two kinds of build · one command · what works in the editor and is missing in the package · the first start on another computer · testing the package itself · a rehearsal the night before · licences of others · what lies beside the program · traps · what we do not know

Done with Unreal 5.9 on Windows, for a game that is handed over as a folder. Shops, installers, signing and consoles are not covered: we have not done them.

## Two kinds of build

| | Development | Shipping |
|---|---|---|
| For | yourself: console, test switches, statistics | **every other person**, also for the first try-out |
| Firewall question | at the first start of every new path (it opens TCP 1985 for tools) | only when somebody hosts |
| Log | by itself | **none, unless you write one** |
| Saved files | in the game's folder | `%LOCALAPPDATA%/<Game>/Saved` |

- **Write your own small log file in Shipping**: version, computer, graphics card, picture size, quality, joins, warnings, and one line per phase with average and worst frame. Without it you learn nothing from the people who play. Keep the last few runs.
- Numbers from the engine's statistics are **0 in Shipping, not missing**. Our log said "needs 0 MB of textures" in every line, and nobody could tell from it whether the limit was large enough. Write "not counted" there and measure it in a development build.
- **Test switches are compiled out**, not hidden: a define that is 0 in Shipping. Then a second Shipping build with the define set to 1 is your test copy (`-ProjectDefine:NAME=1` for UnrealBuildTool).
  Check it by searching the finished .exe for the names of the switches, as UTF-16 text: absent in the player's, present in the test copy. If the test copy does not have them either, the search is wrong.
- Keep the symbols (`.pdb`) of every version you hand out. Without them a crash report is a list of numbers.

## One command

A hand-over is a script from the first time on. Ours, in this order; each step stops the rest:

1. **Copy the project** (sources, settings, content), and build from the copy. Copying takes a minute, building half an hour, and nobody has to stop working for it.
2. Check the content (see `integrity.md`).
3. Compile, cook, package. Without the editor's window:
   ```
   RunUAT.bat BuildCookRun -project=<x.uproject> -platform=Win64 -clientconfig=Shipping -build -cook -stage -pak -iostore -compressed -prereqs -package -archive -archivedirectory=<out> -unattended -noP4 -utf8output
   ```
4. Look into the result: is every asset of ours in it, are the licences there, are the test switches gone?
5. **Start it and play it**, from its folder, with a user profile of its own; pictures and log go into the report.
6. Only now copy it to its final name, compare the copy with what was built, and write a list of checksums beside the folder.

Never overwrite a folder that somebody may be playing. New name for every version; the script refuses if it exists.
If a person plays on the same computer you build on, let the script see that and wait. A build beside a game makes the game stutter, and they will report it as a fault of the game.

## What works in the editor and is missing in the package

The editor finds everything, the packager only what something refers to.

| Forgotten | Why | Remedy |
|---|---|---|
| Assets that code finds by name | nothing refers to them | `+DirectoriesToAlwaysCook=(Path="/Game/...")` |
| Maps that are opened by name | that setting takes assets but **skips maps** | an asset manager rule for the type `Map`, or list each in `+MapsToCook` |
| Tables read from loose files | not an asset, not staged | bake them into assets, or stage them on purpose. "Works in the editor, empty in the package" is often this |
| Assets that somebody imports during the cook | half written | build from a copy; try once more before you search |
| Editor-only functions in game code | the module does not link, or does nothing | compile the game target every day, not only the editor's |

**Compare lists, do not look for gaps.** The script knows all assets of the project and all in the containers; the difference has to be empty or explained. A missing model shows in the game as a stand-in that everybody has long got used to.
Say in the log at every start which stand-ins are used, and build the read-me's list "not finished yet" from that line. Written by hand it is wrong after a day.

## The first start on another computer

- The driver translates every shader once. Do it behind the start screen, and say in the read-me that the first start takes longer. Details: `performance.md`.
- You see it only with an **empty profile**: set `USERPROFILE`, `LOCALAPPDATA`, `APPDATA`, `TEMP` and `TMP` to an empty folder for the started program. Your own caches stay untouched. This is the nearest thing to another computer that you have on your own.
- Windows warns about a program without a signature ("Windows protected your PC": More info, Run anyway). Say so in the read-me, in the words that stand on the button.
- The firewall's question can lie behind a full-screen game. Say that too: Alt+Tab.
- Include the prerequisites installer (`-prereqs`); a new Windows may lack the C++ runtime.
- Name, icon, window title: the title of a Development build carries technical words behind the name.

## Testing the package itself

- Run the match tests on the code that you ship, then let the **packaged** game play a whole match by itself with bots, started from its final folder.
- **Shipping has no switches, so play it like a person:** find its window and send it keys and clicks with `PostMessageW` (Windows). It works for a window that is not in front, does not move the real mouse, and disturbs nobody. In a small window, never full screen on somebody's monitor.
  Read what happens from the log, not from pictures alone.
- Play **several matches in a row** in one start. "Play again" is where leftovers show.
- **Give the owner a short way to the late parts** (a practice entry: this boss, that boss, the last fight). In a first evening people play three to five rounds; what comes after that is seen by nobody. Test switches cannot do it, they are not in the player's build.
- Bots that end early test only the early rounds. Let one match be played to the end by a player who hardly dies (a switch in the test copy, same content), so that the late rounds, the last fight and the victory screen are really seen.
- Test switches may stay in a package of your own if they do nothing without being called; they are how you test it.

## A rehearsal the night before

Make the whole hand-over once under another name, a day before it counts, with the content as it is. Copy, build, checks, start, clicking through, reading the pictures; then delete the folder. Ours took 26 minutes and passed, but only because three things came to light just before it, each of which would have held up the real evening:

- **Lists baked from other files were older than the files** (here: which animation belongs to which figure). Everything built, the game ran, and new work was simply not in it. For each baked list let the script compare the times and stop, naming what is newer.
- **The script clicked where a button used to be.** The interface had been rearranged that day. Let the game write down where its buttons are, and let the test read that file.
- **The script waited politely for the wrong people**: tests that only read counted as somebody writing content.

And what clicking showed that no check of files could: the read-me did not know the newest entry of the menu.

Points for the click-through: every entry of the menu, credits read as a picture, one setting changed and still there after a restart, leave a match and start another, close with the window's cross in the menu and in the middle of a match, first start with an empty profile.
**Expect the first list of failures to be about your script.** Of our seven, seven were: a setting switched the window to full screen, so the clicks landed elsewhere; a choice on the screen swallowed the key Esc. Look at the pictures before you report anything to anybody.
A frame rate taken while others use the graphics card is not a number. Measure how busy the card is with other programs (Windows: the counters under `GPU Engine`) and write it beside the result.

## Licences of others: few think of them, and nearly every game needs them

A packaged game contains the engine, and the engine contains the work of many others: compression, fonts, encryption, physics, sound. Many of these licences are free and ask for one thing: **that their text travels with the program**. The packager does not do it
for you: beside our packaged game lay one short notice about a single library. The list we then collected had 165 names.

`scripts/engine_notices.py` makes the file from what is really in the build: the libraries and modules in the linker's file, the DLLs, the engine's files in the package, looked up in the records that Epic keeps beside each piece (`.tps`), and the notices at the head of borrowed source code.

```
python scripts/engine_notices.py C:/work/Race/Race.uproject --package C:/work/Race/Dist/Windows --out C:/work/Race/Dist/Windows/Licences
```

It ends with `COMPLETE` or `NOT FOUND` and a report for you. What it could not find you look up by the address in the report and give back with `--texts`; do not guess a licence. Run it for every hand-over, because a new plugin brings new names.
Read the report also as a shopping list the other way round: ours showed 34 MB of a machine learning library that came with a plugin nobody had asked for.

What no script finds, and you keep by hand from the first day, one line each with source, author, licence, address and date:

- **Fonts.** The OFL wants its text with the font. Copy it when you download the font, not a year later.
- **Sounds, music, pictures, scans.** CC0 asks nothing, CC BY wants the name in a credits screen. Let the game's credits be generated from this table, so that nothing is forgotten.
- **Models and textures from generators**: which tool, which version, whose terms on that day. If you replace them later, prove that nothing is left: search the materials for the old textures, not only the models. We found one that way.
- Plugins and assets from shops, each with its own terms.

Two more things before money is involved: the engine's own licence (fees, the notice it wants in the credits), and whether a licence allows selling at all ("non-commercial" does not). This is a list of what to look at and not legal advice; before a sale somebody who knows the law should read it.

## What lies beside the program

A text file `READ ME FIRST`, one screen long, in the player's language and without technical words: how to start, that the first start is slow, the two questions of Windows, how to play with friends, keys, how to quit, what is not finished, where the licences are.
Not in the folder: symbols, manifests, logs and saved games of your tests.

## Traps

| What one sees | What it was | What helps |
|---|---|---|
| The player has no sound of X, or a grey figure | the asset was never in the package | compare the lists, step 4 |
| The player's version behaves like the old one | the build failed and the old folder was handed on | the script stops at the first failure and writes to a new folder |
| Everybody waits while a package is made | built in the project folder | build from a copy |
| A question of the firewall for every test copy | Development builds, each in a new path | one fixed folder for them |
| The test spoils the owner's settings | tests and owner share a profile | a profile folder of its own for every test |
| The first match stalls where something new appears | the shader list is older than the content | record it anew before the package (`performance.md`) |
| A strange report weeks later | perhaps a damaged copy | checksums beside the folder answer it in a minute |

## What we do not know

Updates and patches (every version was a whole folder), signing, shops and their builds, other systems than Windows, and how the first start feels on a slow computer that is not ours.
