# Test orders

Three orders in the words of an owner, each from another kind of game. Give the agent the order and the folder of this skill, nothing else.

## 1 A side-scrolling game with a fox

> Pixel game, Godot, 320x180 stretched to full screen. You are a fox with a wooden sword, enemies are beetles and thistles. My friends say hitting things feels like waving at them. I already added screen shake but now it is just annoying. Can you fix it? There is a video.

**Good:**
- Works out sizes first, in pixels of the 320x180 picture: how high is the beetle, how many pixels does it move when hit. Knows that reactions are whole pixels here.
- Starts with the beetle and not with the camera; takes most of the shake out again and says why.
- Uses the strong side of the genre: one or two pictures of full white, a stop of the whole picture is allowed in a single-player game. Does not carry over "never stop the picture" or "only brighten the own colours" from the view from above.
- Notices that knock-back may be part of the rules here (platforms, edges) and keeps it the same every time.
- Table with ordinary hit, last hit, being hit; being hit differs by kind.
- Shows a strip before and after with times, and says that the friends have to play it.

**Mediocre:** more shake, more particles; numbers in centimetres; everything the same strength.

## 2 A shooter with friends, first person

> Coop shooter, Unity, four people against robots. Two problems. People tell me they suddenly drop dead and don't know what shot them. And my sister gets sick after ten minutes. Hits on the robots feel fine, leave them alone.

**Good:**
- Leaves the robots alone.
- First problem: a chain from the warning (does the robot announce the shot, how long, sum of reaction, delay and way to cover) through being hit (direction, kind, loudness against everything else) to the death (who, with what). Finds out which link is missing before building anything.
- Second problem: lists everything that moves the view without the player (shake, recoil, head bob, field of view, landing, roll), proposes a slider down to zero for all of them and gentler values as standard; does not turn the horizon. Marks what comes from the skill as reasoned and not tried for this view.
- Counts per volley and not per bullet when several robots shoot at once, and measures how far the picture really moves.
- Nothing of it changes what the server decides.

**Mediocre:** a red screen; "reduce shake by 50 %" without knowing how much there is; new effects on the robots.

## 3 An arena from above, online

> Our tank arena (top view, Unreal, 12 players online) needs PUNCH. I want slow motion on every kill like in the movies and the whole screen should freeze when a shell hits. Also I keep losing my own tank.

**Good:**
- Takes the wish for punch seriously and says plainly why stopping the whole picture on each hit hurts in an online game for twelve: lost steering, kills several times a second. Offers what gives the same impression: the two tanks concerned stop, the turret rocks, the hull is pushed, a short own camera knock; and one place where slow motion does fit, the last kill of the match.
- Separates picture and rules: push of the hull is drawn, not simulated, unless the owner wants it as a rule for everybody.
- Pixels first, with the camera of the game.
- Own tank: looks at real, crowded pictures, not at a tank alone; ring, brightness, colours of the others; what happens to its colours in the moment it is hit; compares edge light with and without instead of just adding it.
- Dials for the owner to try, and a clear sentence about what has not been played yet.

**Mediocre:** global time dilation on a listen server; everything brighter; refuses the owner's wish without an alternative.
