# Performance

Read when a crowded scene drops below the wanted frame rate, when the game stutters, or before art is made in large numbers.

Contents: three different complaints · measure so that it can be trusted · stutter · the start · frame rate, in which order · memory · the rules · what we do not know

Seen in Unreal 5.9 with Nanite and Lumen on a strong desktop. **We have measured and removed stalls; the big optimising pass was still ahead of us when this was written.** So the first half is experience, the order of work in "frame rate" is a plan with reasons.

## Three different complaints

"It lags" can mean: too few frames all the time (graphics or processor budget), single long frames (stalls: shaders, loading, rubbish collection), or late answers to the hand (network, input). Ask, or better, let the game's log say it: per phase the
average frame rate, the worst frame, and how many frames were over 50 ms. Those three numbers show how the owner's own evening went, not only how a test went, and cost nothing. Build them in early, also into the release build.

## Measure so that it can be trusted

- **A quiet computer or no number.** With other jobs on the graphics card a match fell to 18 frames per second for two seconds, with nothing special in the picture. That is not a fault of the game, and it looks exactly like one. Write into every report how much other programs used; throw it away above a few per cent.
- **Two equal runs first.** Their difference is your error. A change that is smaller has not been shown.
- Same seed, same scene, a bot that plays. Compare a build with the same kind of build: development builds are slower than the one that ships.
- **Check that you measured the scene you think.** Ours had "town" ending early because the bot pressed ready; four fifths of the frames were from the next scene, and the table looked fine.
- The worst scene is not the one you like to look at: most figures, most effects, most lamps, highest resolution the players use. 5120x2160 cost us three times 1080p.
- **Measure at the size the player really sees, and let the game log it.** Ours wrote down the size from its settings file; with Windows scaling at 150 % that number was a third too small in each direction, and two comparisons were made for a size nobody played. Log the size of the viewport itself.
- Off-screen rendering works for measurements and leaves the owner's screen alone. For clicking through a finished release build, start it on a second, hidden Windows desktop (`CreateDesktop`): it opens real windows there, takes window messages, and `PrintWindow` gives real pictures.

Take four times per frame: game thread, render thread, the thread that talks to the driver, graphics card. **The largest one is your problem, the other three are not.** If it is not the card, fewer pixels, triangles or lamps do not help.

## Stutter

The usual reason for the first stutter on a new computer: **the driver translates each shader when it is first needed**, up to a second each. The maker never sees it, because there the cache is full.

1. Test with an empty cache: start the packaged game with a fresh user profile folder (own `USERPROFILE`, `APPDATA`, `LOCALAPPDATA` for that process). The real caches stay as they are.
2. In Unreal: `r.PSOPrecache.Resources=1`, so that meshes ask for their shaders when they load. Load the art of the whole game behind the start screen if it fits into memory, and keep it.
3. What the engine does not foresee (full-screen passes, some effects, interface) comes from a **recorded list**: play all scenes once with a development package and `-logPSO`, expand it to a `.spc` file, let the next package take it in.
   The names of the shaders have to come from exactly the build that was recorded. Record again when materials, effects or render settings are new.
4. Draw the first scene once behind the start screen before the curtain opens.

Ours came down to one or two frames of 60 to 80 ms per match. A few long ones stayed, one of a whole second on a busy computer; their cause was still open when this was written. So log enough to find out: what was loaded, compiled or cleaned up in that frame.

**First ask where in the phase the long frame lies.** "Worst frame 1800 ms in wave 12" sounds like a freeze in a fight. Beside it stood "picture ready after 1.9 s and 4 frames": the frame fell into the change of scene, behind the black screen, and the player saw two seconds of black instead of a third of one.
That is worth curing, but it is another fault with another cure. Three of four long frames could be placed that way only because the change of scene wrote its own line with seconds **and number of frames**. Better: write the moment of the worst frame, and whether the screen was black, into the line itself. (Why loading took that long there was still open; the computer was busy.)

Other sources, seen once each: textures that arrive sharp only after a scene has faded in (wait for them **before** the fade, with an upper limit); writing test pictures; another program on the graphics card.

## The start

Measure from the double click, cold (empty shader cache, nothing in the file cache) and warm. Ours: 20 s and 8 s; about 6 s are the engine itself, 12 s the driver's shaders at the first start. A black window needs a sentence in the read-me, or people close it.
Let the start screen give up waiting after some 25 s without progress: a player before a slightly rough picture is better than none.

## Frame rate, in which order

1. The measurement above, for each scene and quality level, with the ten most expensive passes, textures and models. Start with the scene that is furthest from the goal.
2. What nobody will miss: shadows of small things, lights whose ranges overlap, shadows from things outside the picture, effects that are drawn beyond their fade, the resolution of volumes and reflections.
3. What is drawn too often: transparent layers over each other (smoke), the same material as fifty instances with fifty settings.
4. Triangles only if the card's geometry passes are really the largest entry. With Nanite, the source models may be dense; what it does **not** take (grass and leaves in some settings, skinned figures without it, everything transparent) is what costs.
5. Quality levels: let the resolution inside the picture carry the largest part. In our game low (58 % of the size, no bounced light) cost less than a third of high.
6. Then measure again, all scenes: what helps the pit can hurt the town.

**Do it when the art is in.** Budgets are set at the start (triangles, texture sizes, number of lamps), the polishing comes last: earlier results are wrong within a week. What you need early is only the certainty that the worst scene is not ten times too slow.

## Memory

- Look at both: what the graphics card holds, and what the program has **claimed** in main memory. Windows ends programs, or itself, over the second.
- Play three matches in one program and compare the lowest value of each. If it rises, something is not given back.
- In Unreal: with "load everything and keep it", the texture pool must be large enough, or everything gets blurred for want of space, silently. Log how much is wanted and how much there is.
  The engine's own counter for what is wanted was 0 in our release build, so take that number in a development build.
- **Before you raise a limit, show that it is one.** The pool looked small for a large screen, so we compared in one running game, seconds apart: small, large, small again; the list of loaded textures with their sizes, and pictures at full size. Not one of 629 textures changed, 570 to 670 MB of 800 were wanted, and the limit stayed.
  The third step matters: without going back you cannot tell the setting from the time that has passed.

## The rules

Measure the fullest scene, average **and** worst step, as a test with a limit (template: `Race.Rules.Speed`). Ours: 35 units in one place 0.008 ms per step, eight places 0.08 ms.

- At such sizes "everybody against everybody" (35 x 35) is fine and simple. Think of grids and trees from some hundred units on.
- Keep out of the step what costs without need: looking things up by text, composing log lines that nobody reads, new lists each time. (Good habit; we did not measure each of them.)
- The rules are almost never the reason why a game is slow. Prove it with the number above and go on to the pictures.

## What we do not know

How the game runs on a middle-class card or a laptop; how much the measures under "frame rate" bring; consoles.
