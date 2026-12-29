# Checks: pictures and numbers

## The picture machine

One command, no hands, the same places every time. What it needs:

1. A **file of views** per zone: name, where the player stands (the game camera is computed from it by the game's own code, not copied by hand), or free eye and target for menu and victory; which figures stand there, turned how.
2. The **running game**, not the editor viewport: other shadows, other streaming, other post effects.
3. **Waiting until settled**: textures and geometry loaded, dynamic global light converged. We wait 60 to 70 frames per view after the jump. Too short a wait shows as blurred textures and light that differs from run to run.
4. Fixed time, seed and phase for all moving things as far as possible, or the comparison shows the wind.
5. A **stamp** on each picture sheet: tag, zone, view, *when the level was built*, number of errors in the log.
6. **Tries in one start**: a list like `a:;b:fill=1.5,sky=1.2;c:key=0` that sets numbers of the light between two pictures. One start of a big game costs a minute, one more try four seconds. This changes how much one dares to compare.
7. **A view from straight above**, after every build. It is the only one that shows what drowned, floats or lies on the way. And one that runs along the border.
8. **Absolute paths, and counted files.** Turn the output folder into an absolute path at the start, delete the pictures that are about to be made, count them afterwards by name, size and time, and only then print DONE.
   Ours once said "done, 0 errors" while 84 pictures lay at the root of the drive.
9. **Films carry the stamp in the picture.** A sheet has a line on top, a film gets passed on alone.

`scripts/blender_pictures.py` does all of this for a level in Blender and is short enough to be the model for another engine; write `stamp.json` like it does, then `scripts/sheet.py` warns about old levels by itself.
Along a way take places every 2 seconds, or two and one seconds before each bend and in the middle of it: `points.py area.json --bends 2,1 --speed 40`. Spread places (`--n 20`) belong to areas in which one can stand anywhere.

## How such pictures lie

- **They show the old level.** The build step failed, the picture step ran all the same. Stop the chain on failure and print the build time. This cost us one round with the art director, who was right that "hardly anything has changed".
- **They show stand-in materials.** Shaders still compiling, or a broken parent. Search the log for material errors and write the number on the sheet.
- **Only beautiful places.** Nice views are chosen where the light is nice. Hence the spread places from `points.py`.
- **The wrong figure.** A grey dummy is always readable. Use the real figure with its real materials, the darkest and the lightest one.
- **Too large.** Judged full screen at 4K one sees everything. Judge at the smallest usual size of the game, 1:1.
- **Still.** Flicker, crawling shadows, pops of detail and sparkling pebbles exist only in motion: film 10 s of walking for each zone.
- **Without the game.** Some faults appear only in a running match, with the other systems on. Film a match by a bot now and then.

## Numbers

| Script | Answers | Does not see |
|---|---|---|
| `points.py --lanes` | can bodies get through, where is it narrowest, is a corner cut off | whether visible things agree with the blockers; a thing in the middle that one can walk round |
| `points.py --along` | does anything stand on the way, how wide is it free | what hangs over it |
| `way.py` | does one see where the way goes: is it hidden, does it differ in lightness, how high is it in the picture | movement; whether signs are understood, or lie |
| `outline.py` | where does the figure melt into the floor, which light setting is better | movement, effects, taste; a figure half hidden by a wall counts with its visible part |
| `squint.py` | does the figure win against the scenery, is the floor loud | colour contrast, movement; anything but the figure |
| `sheet.py` | what has changed, and which build is it | |
| `repeat.py` | marks that come again after a fixed step | one striking mark that appears twice; repeated lamps count as well |
| `spread.py` | distance between twins | whether two "different" ones look alike |

Values from zones seen from above, with dark figures, for orientation: rank 1 to 3 everywhere (only fires may beat the figure); clutter under 4.5 where people fight, 5 to 6 in a town without fights; outline 45 % and more on open ground.
Take your first accepted zone as the bar and compare the next ones with it.

**When these numbers say nothing**

- *Rank 1* if the figure is large. A ship 300 of 1080 lines high was first at 24 of 25 places on an empty track and at 25 of 25 on the finished one. Under a fifth of the height of the picture it means something.
- *Clutter* if things you want lie in the ring round the figure: its own shadow, edge lines, kerbs. The empty track had 4.8 and the finished one 6.7, and both were calm to the eye. It also depends on `--body`
  (3.0 to 5.9 for the same pictures with 3.4 and 1.8 m). Use it for old against new with the same settings, not as a limit from another game.
- *Outline 45 % and more* for a large plain figure on a plain floor: ours had 72 % before anything was done.
- *All of them together* about whether a place is finished, or whether one finds the way. The empty track passed every one of these tests.

### The outline test in practice

    python points.py arena.json --n 20 --out points.json
    (your game: for each point one picture  shots/now/p00.png  and one with the figure in flat magenta  shots/now/p00_m.png)
    python outline.py shots/now shots/more_sky --out review

For the flat picture replace the figure's materials by an unlit one of a colour the zone does not have, freeze the game between the two pictures, and keep everything else, also what hides the figure. Turn film grain and sharpening off if they are strong.
For `way.py` one more flat picture of the same moment: the way in flat green, the own figure red, signs blue (`p00_w.png`).
Do it with the figure as seen by its owner *and* as an opponent, if the game treats them differently. Turn it towards and away from the camera: capes and backs are often darker.

### A whole level at once

A script that opens every level and lists: meshes missing, stand-ins left, materials with errors, lights with shadows and their reach, things that float or are buried by more than a few centimetres, pieces that throw shadows from outside into the play area.
Run it after each import and after every crash: a file cut off by a crash may stay unnoticed until the final build.

## A round of looking

Take the picture sheet of a zone. Three questions, in this order, two minutes each, written down before talking: *What do I see first? What disturbs? What is missing?*
Then the ten weakest things of the whole game ranked by how long players see them. Repair the first three, take the same pictures, put old and new side by side.
Do not repair during looking.
