# Keeping a fight readable

Contents: 1 Order of attention · 2 The limits · 3 The crowd rule · 4 The ruler · 5 Building the test in the game · 6 What to do first ·
7 Reading the numbers · 8 Traps

A dozen effects, each of them fine, make a wall together. Nobody sees this in the gallery, and everybody sees it in the first real match.

## 1 Order of attention

1 dangers that can still be avoided · 2 own figure · 3 other fighters · 4 hits and spells · 5 fields and states · 6 stains, mood.

Give every effect a class, at least three: *warning* (never thinned, on top), *event* (short, thinned when stacked), *ground and mood* (yields to all). Treat brightness, saturation and contrast as one common budget: if a class must be more visible, take from those below it first.

## 2 The limits

What we ended with, for a camera 15 m away and figures about 200 px high:

- Nobody who matters is less than a **third** visible for longer than **0.35 s**. Shorter covers are not felt as "I can't see" but as force.
- Nothing larger than 4 m stays closed over the middle for longer than that. It runs outwards.
- Own figure and pending warnings are kept clear from the first frame on.
- A state longer than 0.5 s shows at feet, weapon and outline.
- Full contact effects: one each 0.25 s and victim.

0.35 s is a judgement, near the time in which a surprised player reacts. A slow game can afford more, a fast duel less.

## 3 The crowd rule

Do it once, in the player of the effects, and not by hand in each effect:

```
each frame
  a grid over the play area, cells of half a metre, at chest height as the camera sees it
  for every sprite larger than 45 cm, every card and every column of light
  (not: warnings, projectiles, lights, decals on the ground):
      load of each cell it covers += its opacity now  (additive ones count about half, eroded ones less)
  covered[cell] rises with real time while load > 0.9, falls 2.5 times as fast otherwise, between 0 and 0.4 s
  must[cell] = 1 round the own figure (2.2 m) and in the whole area of a warning that has not struck

when drawing one of them
  on  = must ? 1 : smoothstep(0.10 s, 0.24 s, covered)
  cap = must ? 0.6 : 0.9
  its opacity *= load > cap ? lerp(1, cap / load, on) : 1        averaged over the cells it covers
```

- Only opacity changes. Size and reach stay, so the picture stays honest.
- The first 0.1 to 0.2 s are allowed. That is the burst, the reason why the effect exists.
- Everything in the stack is thinned a bit. Removing the newest or the oldest makes effects pop in and out.
- Beams touch too many cells; thin them only over the own figure.
- Build a switch to turn it off, for comparing.

It costs little: some thousand additions on the processor. If your particles live only on the graphics card, do the same with whole *effects* (position, radius, age, an estimate of the opacity) and hand one factor to each system.

This is for a camera from above, where a place on the ground is a place in the picture. For a camera at eye level use a coarse grid over the *screen* instead (reasoned, not tried).

## 4 The ruler

`scripts/hidden_ruler.py` compares two pictures of the same moment, with and without effects. For every figure it asks how much of its own drawing (light and dark within its outline) is still there. A tint, a lamp or a glow behind does not count as hiding; paint over it does. It lists all stretches below a third for longer than 0.35 s and returns 1 if there are any, so it can stand in an automatic test.

Give it somebody with *no* effect nearby as a control. Below 0.9 the two pictures of a pair do not fit. With cloth and hair that swing on while the game is held, ours fell to 0.7. The ruler is stricter then, for before and after alike, so the comparison still holds; the absolute numbers do not.

## 5 Building the test in the game

1. A match that always runs the same: fixed seed, bots, fixed time step. Look for the thickest seconds without a renderer first (count effects near the own figure).
2. In those seconds, every 0.1 s: hold the game (time almost zero), camera shake, motion blur and temporal anti-aliasing off; picture; hide the effects; wait some frames; picture; go on.
3. Write down for every moment the box of each fighter and of each warning that has *not yet struck*. One that has struck may be covered.
4. 10 to 15 s for each fight, and several kinds of fights: normal, largest wave, most spells, finale.
5. Switches for "as before" (old effect data, rule off). Measure both on the same day with the same models; better models change the numbers too.

Look at every picture the ruler reports. Many of our first reports were errors of the ruler: shake, film grain, warnings that had struck already.

## 6 What to do first

Our order when a fight cannot be read. We did not measure each step alone.

1. Shorter. Cut the *end* of every effect; it costs nothing.
2. Let large blasts run outwards.
3. Move states from the body to the feet.
4. Limit contact effects per victim.
5. Crowd rule.
6. Less white, less additive.
7. Effects of others quieter than one's own. Also a sensible setting for the options menu.

## 7 Reading the numbers

Four measured fights of 12 s each. Before: 15 hidden moments, 8.2 s together, the longest 0.9 s, five of them the own figure. After: 7 moments, 3.2 s, longest 0.6 s, twice the own figure. The *same* fight measured twice differed by one or two moments, so a single fight proves little. The worst fight did not become clean: several area spells on one spot stay a wall.

## 8 Traps

- Making warnings brighter instead of everything else darker. After the third round everything glows.
- Testing with one effect of each kind. Real fights have five of the same, because everybody picks the good spell.
- Judging stills only. A cover of 0.1 s looks terrible as a picture and good in motion; that is why seconds are measured.
- Forgetting meshes. Our first rule thinned sprites only; the big sigils and columns, which were meshes, went on hiding people.
- Making a large shape see-through by lowering its opacity everywhere. Thin paint takes the colour of the ground: our red swing turned skin-coloured, the blue one grey. Thin only the middle, and leave the edge and the outer third at full opacity.
- Thinning the ground decals along with the rest. They cover nobody, and they are what shows the reach. One exception: round the feet of the own figure (about 1 m, faded out at 1.7 m), because its ring lies on the same ground.
