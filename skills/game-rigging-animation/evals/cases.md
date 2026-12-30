# Test orders

Three orders in the words of owners, from other kinds of games. For each: how a good result is recognised, and a mediocre one.

## 1 Rowing game, cheerful, low poly

> Hi! My game is a silly rowing race, four animals in a boat, camera behind the boat a bit above. I put a rowing animation from a free pack on them and it looks SO weird, the oars go through the bear and the frog's hands are somewhere next to it. Files are in /chars and /oar.glb. Godot 4. Can you make it look like they really row?

**Good:**
- Looks at pictures or films of rowing first and writes down hands, elbows, order of the body, where the pull ends.
- Solves the oar first, about its fixed point at the boat, and every animal for itself (`references/holding.md`, oars).
- Measures oar and paws: how thick is the handle against the hand? Proposes a thinner handle or a paw closed round it.
- Shows a sheet from four sides with the worst frame, then the game's camera, old and new.
- Does not carry over limits for realistic people as law to animals with short arms; says so.

**Mediocre:** offsets per animal until one frame looks right; IK on both hands without a look at the body; "fixed" after one picture from behind; new free animation with the same fault.

## 2 First-person repair game

> We make a game about fixing old radios, first person, Unity, realistic. You see your own hands all the time. The screwdriver kind of floats in the hand and when you turn it the thumb goes into the handle. The artist who made the hands is gone. Also turning looks robotic. We ship the demo in three weeks.

**Good:**
- Understands that here fingers are the main thing, unlike with small figures from above, and that the camera is 40 cm away.
- Checks joints and weights of the hand before the pose (fist, knuckles from above, share of the own bone), because a pose cannot cure them.
- Finds out from references which grips a screwdriver has (`references/holding.md`). Asks which movements are needed.
- Solves the grip for each tool and shows the cut in mm; tolerances fit the short distance and are stricter than for figures from above.
- Turning looks like a hand that takes hold again and again, never quite still.
- Plan that fits three weeks: the tools seen longest first.

**Mediocre:** moves the screwdriver by a few mm; one finger pose for all tools; talks about sword guards; smooths the curves and calls it natural.

## 3 Football manager with short match scenes

> Need idle, run, throw-in and keeper catching for 22 players, three body types (thin, normal, huge). I bought motion capture. On the huge guy the arms go into his stomach and in the throw-in the ball is inside his head. The thin one is ok. Unreal 5.9.

**Good:**
- Measures all clips on all three bodies before repairing: depth of arms and ball per frame, a list with the worst first, and shows that the thin one is clean.
- Reads the licence of the bought capture before anything goes into a repository; does not upload it anywhere.
- Throw-in: the ball is solved first, then hands, then arms; the release keeps its frame.
- Idle of the huge one first, then run and the rest from it.
- Common clips stay for the thin and the normal one; the huge one gets solved ones of his own, with a way to notice when the source changes.
- Checks in the engine with the layers of the game (look-at, foot IK), from the match camera.
- Says plainly what was only checked by numbers.

**Mediocre:** scales the arms or the stomach; a fixed offset of the arms outwards for all clips, so that he runs like a gorilla; a report full of percentages without a picture.
