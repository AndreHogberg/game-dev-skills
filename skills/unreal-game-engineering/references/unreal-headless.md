# Unreal from scripts, without the editor's window

Contents: commands · how to know that it worked · run switches worth building · files and modules · traps: building · traps: running · traps:
Windows shells · several projects and people on one computer

Seen in Unreal 5.9 on Windows 11 with Visual Studio 2022. Names of switches do change between versions: if one has no effect, search the engine's source for it rather than guess.

## Commands

`scripts/ue_run.py` wraps all of these. What it calls:

```
Engine/Build/BatchFiles/Build.bat RaceEditor Win64 Development -Project=C:/work/Race/Race.uproject -WaitMutex -NoHotReloadFromIDE -MaxParallelActions=6
Engine/Binaries/Win64/UnrealEditor-Cmd.exe Race.uproject "-ExecCmds=Automation RunTests Race.Rules+Race.Net;Quit" -unattended -nullrhi -nosound -abslog=<file> -stdout -FullStdOutLogOutput
Engine/Binaries/Win64/UnrealEditor-Cmd.exe Race.uproject -run=pythonscript -script=C:/work/import.py -unattended -nullrhi -nosound
Engine/Binaries/Win64/UnrealEditor.exe Race.uproject -game -Windowed -ResX=1280 -ResY=720 -ForceRes -RenderOffscreen -nosound -unattended
```

- Editor Python that has to render (scene captures, thumbnails): `-AllowCommandletRendering -RenderOffScreen` instead of `-nullrhi`.
- Memory, very roughly: tests with `-nullrhi` 5 GB, game or rendering 8 GB, cooking up to 20 GB, each compiler 1 to 2 GB. Limit the compilers (`-MaxParallelActions`) when
  other things run.
- Environment `UE_SKIP_UBT_SDK_SETUP=1`: otherwise each start asks through the build tool which phone kits there are, and waits as long as anybody compiles. Ours stood for 7 to 12 minutes "doing nothing".

Times to expect: first build of the template 100 s, small change 10 to 30 s, start of the editor for tests 15 to 30 s, first start of the game some minutes (shaders), afterwards 30 s.

## How to know that it worked

- One last line, `BUILD OK` or `BUILD FAILED: <first error>`. `build | tail` returns the exit code of `tail`; we once tuned a table on the program from before a failed build and wondered why nothing changed.
- Tests: exit code 0 = all passed, 255 = failures. But a filter that fits no test is quickly read as "nothing failed"; count those that ran.
- The log holds more lines than you want to read: search `Test Completed`, `Fatal`, `Assertion failed`, `Ensure condition failed`, `Error:`. An *ensure* reports once and the program goes on; treat it as a failure.
- A picture from the game proves more than the log. Print the build's time into each test picture, sooner or later you look at an old one.

## Run switches worth building

A few switches read with `FParse::Value(FCommandLine::Get(), ...)` replace hours of playing to a certain point: seed, start round, start money, chosen character, a bot that plays the
hero, shorter phases, "what comes next", pictures at given seconds, end after so many seconds. Put them into one structure of match options with normal values, so the released game has them too but does nothing with them. Say in one table
what there is.

## Files and modules

- Rules module (`Core` only), game module, editor module for importers. Tests live inside the module they test.
- Contract headers in `Public`, all else `Private`. `XGAMERULES_API` on what others call, otherwise it compiles and does not link.
- The first include of a .cpp is its own header, or the build tool prints an error line (which does not stop it).
- Content is made by scripts that can run again (import, materials, levels). A thing clicked together by hand in the editor cannot be compared, merged or repeated.

## Traps: building

| What one sees | Cause | Cure |
|---|---|---|
| `LNK1104: cannot open file ...dll` | an editor or game still runs and holds the module | end it. Or rename the module (Windows allows that while it is open) and put a copy in its place |
| Such a copy is never linked again, new code has no effect | the build tool takes the *later* of the times "created" and "written", and a fresh copy was created now | set the time of creation as well (`ue_run.py` does) |
| A change is in the source and stays out of every later build, without a word | the file was saved **while a build ran**: the compiler had read the old text, and its result is younger than your change | after each build, look for sources saved since it began and **delete** their object files. Dating those back does nothing (line above); we did that first and believed it for an hour. Then look for the new text in the module itself |
| Random crashes after a failed build, in code nobody touched | some modules were linked, others not, and they disagree about a shared structure | put back all modules from before; build until it is green before anybody runs anything |
| An own `FEvent`, `FField`, `FName...` is "ambiguous" in a view file | engine types of the same name and `using namespace` | write the namespace, or name it differently |
| C4456, C4458, C4459 | a local variable hides another; error in engine settings | rename |
| A shared header saved half finished, everybody is red | | save headers only after a check: `check_compile.py`, 10 to 30 s for a whole module |
| Compiles for you, not for others | unity builds: your file borrows includes from its neighbour | include what you use; `check_compile.py` compiles file by file when the last build did |
| `check_compile.py` is happy, the build is not | it does not link: missing definition, missing `_API` | |
| Two builds at once: strange errors, "file in use" | | one build per project at a time |

## Traps: running

| What one sees | Cause | Cure |
|---|---|---|
| `FArchive::SerializeIntPacked` raises an ensure on bytes from outside | it trusts its input | own small reader with a limit for everything that comes from the net |
| `FMemoryReader` reads rubbish in a test | made on a temporary array that is gone | give the array a name |
| After `Reset()` of a match, a crash in the view | somebody kept a pointer or reference to a player | keep ids, ask again |
| A window of the firewall at the first start | Development builds open a port for messages between tools (TCP 1985) | expected; the shipping build does not. Do not switch the firewall off |
| No log at all in the shipping build | logging is compiled out | let the game write a small file of its own |
| Off-screen game shows black | camera not set, or map without light | the template's `ShotAt` picture tells you in a minute |
| `-Name=` with nothing behind it swallows the next switch | `FParse::Value` | check the value |
| A crash once, on an index such as 288230376151711744 | that is one single bit (2^58): suspect the computer's memory | run again; `integrity.md` |

## Traps: Windows shells

- Git Bash turns `/Game/Maps/Arena` into `C:/Program Files/Git/Game/Maps/Arena`. Prefix `MSYS_NO_PATHCONV=1`, or start it from Python.
- `python` may be a link to the shop that does nothing. Name the interpreter with its full path in scripts.
- `bash` called from PowerShell may be the Linux subsystem, with other paths.
- PowerShell 5: a list of one pair collapses into the pair; write `,@(...)`. And `>` writes a byte mark that some readers do not like.
- Killing a script does not end the editor it started; it then holds the modules. Tie them together (a job object; `ue_run.py` does).

## Several people or agents on one computer

- One build at a time, shared: whoever asks while another waits gets the same result.
- Do not start a build while a run is still loading modules (first 20 seconds).
- Long measurements at the lowest priority. A test on all cores at normal priority left the compiler half a second of processor time in three minutes.
- For temporary folders choose a name that nobody else would think of, and look before you delete. Two of us used `%TEMP%\skilltest` on the same evening, and both ran `rm -rf` on it.
- More about queues and memory: skill `game-director`, `references/shared-machine.md`.
