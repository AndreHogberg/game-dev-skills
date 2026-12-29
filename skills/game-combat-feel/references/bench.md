# The bench, the sheets, the meter

Contents: 1 What the bench does · 2 One picture per blow · 3 Before and after · 4 Reading a sheet · 5 Measuring · 6 The real fight · 7 What cannot be seen in pictures

## 1 What the bench does

A start option of the game puts figures into the real level, in the real light, before the real camera, and lets the first one strike the others. Requirements:

- **The same code as in the match.** The bench makes a "hit" event and hands it to the function that the match uses. A copy of the reactions for the test is worth nothing after a week.
- Kinds of blow by name: ordinary, special, kill, being hit, one blow on many, ticks every quarter of a second on twelve, boss.
- Victims next to each other that differ most: palest, darkest, lightest, heaviest, four-legged.
- Fixed time step (60 steps a second, whatever the machine can do), fixed seeds, messages on the screen switched off.
- It writes a line for every blow with its time and one for every picture. The sheets are made from that.
- Every strength can be set at the start, so that three versions need no new build.

## 2 One picture per blow

Saving a picture takes longer than a frame, so 10 pictures in 300 ms do not work and also disturb the blow. Because every blow on the bench is the same, take one picture per blow, each 1/30 s later in its blow:

```
time of picture i = start + wind-up + i * (period + 1/30)
```

`python scripts/hit_sheet.py --plan 8 1.2 0.32 10` prints the times. The period has to be long enough for everything to come to rest (1.2 s for hits, 2.4 s for kills with new victims).
Name the pictures `<run>_<ms after impact>.png`.

It is not quite the same blow each time: idle movement, wind in the cloth and particles go on. For size and strength it is good enough, for judging one single pose take two rounds.

## 3 Before and after

Film "before" **first**, all kinds of blow, and keep the pictures. Afterwards nobody can say how it was, and the memory flatters the new.
`python scripts/hit_sheet.py sheet.png before/ after/ --runs hit critical kill --ms 0 33 67 100 133 200 --box 0.3,0.2,0.7,0.8`
The true time stands on every picture. Red means more than 12 ms away from the wanted moment; do not compare those.

To test a dial, set it to something absurd (stop times twelve, flash 0) and look for the difference. If there is none, you are looking at the wrong moment, or the dial is not connected.

## 4 Reading a sheet

At 100 %, in this order:

1. Cover the effects with a finger. Does the body alone tell the blow and its direction?
2. The column at 30 to 60 ms: is the inner drawing of the figure still there?
3. Across the rows: could you name ordinary, special and kill without the labels?
4. The column at 200 ms: is it over?
5. Then the same with `--squint`.

Let somebody else read it. We looked at our own sheet several times and missed that three rows flashed alike.

## 5 Measuring

`python scripts/hit_meter.py before/ after/ --run critical --figure 0.50,0.33,0.63,0.67 --still 0.05,0.05,0.30,0.40 --lines 720`

- **camera** is exact to about a pixel if the still box shows ground with some pattern. Do this for *every* kind of blow, with several victims. It is the one thing that sheets cannot show.
  **The picture to compare with has to be from before the blow, with the camera at rest.** Ours was taken one frame after it. We measured "0 to 1 pixel" for a kill, looked for a mistake in the code and found it in the measurement: it was 3, and the critical 7 instead of 6.
- **white / colour** is good enough to compare versions. Orientation, on a saturated figure: a third of the way to white is a sign, two thirds are loud, 100 % with no colour left is a paper doll.
- **body** is rough: idle movement and the change of pose are in it (about 10 pixels at 720 lines for us), and `?` appears where the figure is covered. The exact way comes from the game: project hip and head to the screen and write them into the log.

Numbers of the material, of the curve, of the settings are *not* measurements. We believed twice that a flash was weak because its number was small.

## 6 The real fight

Then a match with a fixed start: six or more round the hero, a dozen moments, cropped large, and **the same seconds before and after every change**. Questions: does the ordinary hit get lost? Is any figure white? What does the eye find first? Can one find the own figure at once in every single picture?
Is something in the picture that does not belong there? In one of our sheets a stand-in without a texture was walking about in the background, and had been for hours.

The bench approved things that the fight rejected: the flash on the own hero, twice. On the bench he stands alone on clear ground. So accept nothing on the bench alone.

## 7 What cannot be seen in pictures

Rhythm, weight, whether the stop is pleasant or sticky, sound against picture, tiredness after an hour, sickness from the camera, whether a player *notices* the thing they could notice. An automatic reviewer has the same limits as the maker. So write into every report: "judged by pictures, not yet played", until somebody has played it.
Then ask that person for one word per kind of hit (weak, right, too much), change one dial, let them play again at once.
