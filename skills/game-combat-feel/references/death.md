# Death, and what stays behind

Contents: 1 The kill · 2 Clip and ragdoll · 3 How a body lies · 4 Cloth and hair · 5 Clearing up · 6 One's own death

## 1 The kill

A kill is told by *way*, not by brightness: thrown along the blow. Beyond the push of an ordinary hit: light monster about 75 cm, a hero 35, a giant 20, a third more if the blow was special, most of it in the first 0.2 s (a curve like 1 - e^(-9t), beginning when the stop is over). Light ones may leave the ground.
Direction is what counts. A body that falls towards the blow makes the best strike look wrong.

A great enemy needs the opposite: he does not fly. Short hard blow, then nothing over the body for a second and a half so that one sees him sink, then the farewell while he dissolves. Ours began to burn after 0.3 s and was gone before anybody had seen him fall.
Body, effects and sound of a death must share **one** number for "now the body goes", asked from one place. Three copies of it drift apart within a day.

## 2 Clip and ragdoll

The clip gives the *acting* of the first moment, the ragdoll the contact with the ground. Change over after 0.12 to 0.3 s for monsters, 0.55 s for heroes, and hand the velocity over.

- At most 8 ragdolls at a time; the rest finish the clip. Nobody counts them.
- Which death is played must not depend on what a *different* figure happens to own. Our two bosses had one death clip each; the game looks for "falls backwards" when the blow comes from the front, did not find it, and borrowed it from a figure with a similar weapon. For days nobody saw the death made for them, and one of us had even approved the borrowed one. Rule: a clip of the figure's own beats a better fitting borrowed one, and the test gallery prints what was borrowed.
- Look at the last frame of every death clip on *your* figures. Of four ready-made clips three ended with the body in the air: hip at 31 to 34 cm above the floor, where a lying adult has it at 11 to 14; made for figures with other proportions.
- Two that fall at the same place lie through each other. A thrown body mostly solves it. We have not built more.

## 3 How a body lies

Check in the gallery from the play camera, four directions: flat; no knee, hand or foot under the floor; weapon beside it, not upright; no part of the clothing standing up. The contact spot under the body fades to half when it lies.

## 4 Cloth and hair

If capes, beards and hair are moved by springs, the dead need other numbers than the living. A living beard is held in its shape; on a lying head the same force lets it stand up like a brush.

| Symptom | Cause | Cure |
|---|---|---|
| Skirt stands like a fan over the legs | the cloth still hangs from the pose of the clip, not from the lying body | feed the real position of the bones of the ragdoll into the cloth |
| Beard or braid stands up | pull to the rest pose far stronger than weight | on the dead no pull to the rest pose at all, only weight |
| Beard falls over the face | falls freely | aim it at the chest, and keep chest and neck as an obstacle |
| Strands beside the head stick out | a chain of a *single* bone: the direction of the cloth was taken from the way to the parent bone, which leads sideways or up (67 to 128 degrees wrong, measured) | a lone bone hangs straight down in the rest pose; this improved the living as well |
| After a fast turn the end of a cape lies in front and the knee comes through it (the living) | the limit was an angle to the rest direction only, which allows every side | add a second limit: measured from its root, the cape may not get further than about a fifth of its length to the front of the *chest*; soft, not a wall. Obstacles for the legs alone do not help, the cloth passes beside them |
| Nothing helps | the code never runs | once physics owns the body, the animation update may be skipped; look for a sign of life in the log first |

## 5 Clearing up

- **The dead have to look dead.** Ours stayed in full colour for 4 s. Lying flat they catch more light than those who stand, so a fallen skeleton was *brighter* than a living one (lightness 62 against 42) and a reviewer could not tell them apart in a melee.
  Now they turn dull and dark as soon as they lie: from 0.5 s after death, done at 0.85 s, brightness to about a third for bone, half for skin and cloth, four fifths for a beast that is dark anyway, saturation to 0.4, glowing eyes out. The same factor for all made black holes of the dark ones. If the pack varies in lightness, let that variation end here. Not during the fall, or the blow loses its end: a giant that kneels for a second and a half gets a time of his own. Heroes less (0.62, saturation 0.6): one wants to see who it was.
- Then they burn or crumble away after 4 s. At more than 16 bodies hurry the oldest, 28 are the end. Small ones that float: gone within a second.
- What is left on the ground is never as bright as something that walks.
- End of a wave: everything that is left falls to dust within 0.7 s, from the hero outwards. That reads as a reward.
- Blood and scorches: direction, few, fading. See `game-vfx`.

## 6 One's own death

Here the whole picture may stop, 120 ms. Then the camera stays with the body for a moment, and **the reason** is shown: who, with what. If the player cannot say why they died, repair the warning or the being-hit reaction, not the death screen.
Coming back: cut, not fly; a moment of protection that can be seen.
