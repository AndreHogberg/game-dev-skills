# From a borrowed clip to arms that hold

Contents: where the work happens / measure the source / no clip exists / body / weapon / things fixed to the world / the edge / when the edge will not come right / timing / way A: arms priced frame by frame / way B: moving the weapon in finished clips / when it does not fit / runs / loops / sitting / big, broad and armoured figures / the second hand in the game / if we started again

All numbers at 30 frames a second. Lengths for a figure near 1.80 m.

## Where the work happens

Outside the engine, on numbers: export every clip as positions and turns of all bones **in the world, per frame**, solve in numpy, turn the result back into turns against the parent bone and write it as a clip (.glb or .fbx through Blender, or the engine's own Python). Test this round trip with an untouched clip first: it has to come back the same. In Blender set the scene's frame rate *before* the import, or the clip is squeezed into 24 a second, and mind that imported clips begin at frame 1.
A clip is solved in seconds to minutes, so the slow part is looking.

## Measure the source

One table for all clips before any is moved. `scripts/clip_limits.py --table` prints most of it.

| Column | Why |
|---|---|
| both hands on the thing from start to end? | the best saving of all. A source where one hand leaves cannot be repaired by pulling it back |
| thumbs: both to the tip, or opposed | your weapon sits fixed in one hand. If the source turns one hand round for a blow, that blow cannot be made |
| frame of the furthest wind-up, frame of contact | from the place of the tip or hand per frame, not from a picture. We were wrong by one frame and paid four rounds |
| distance of the hands, smallest and largest | does it slide? |
| ground speed, strides in the loop | one of our loops looked like one stride and held two |
| length | do not press it much: a run squeezed from 1.1 to 0.6 seconds made the hips jump 6 cm a frame |

Look at the source on its own figure with its own weapon first. Otherwise you blame your retargeting for what the clip already does.

## No clip exists

Then the body comes from 8 to 12 keys: time, one or two angles of the held thing, lean and turn of the trunk, hips, head, shoulders. A smooth curve through them, feet by IK, then weapon and arms as below. `clip` in `make_demo.py` is the smallest form. It was enough for a rowing stroke and a cheer; we would not make a run that way.

## Body

- Take each bone's **turn against the rest pose of the source** and lay it on the rest pose of yours. Copying the pose itself puts the source's shoulders on your figure.
- Pelvis height times the ratio of pelvis heights. Feet to their old places by IK, knees by the hinge (see Runs).
- Only trunk, legs and head come from the clip. Arms are made new.
- A camera from above sees hair when the chest leans. Lift the head by about 14 degrees plus a third of the lean.

## Weapon

1. Take both palms of the source as seen from the middle of its shoulders. Multiply by the ratio of **arm lengths**, not of heights: a tall figure with short arms is common.
2. The line through both palms gives direction and place. For a slim figure like the source that is nearly the answer.
3. For any other body keep the **direction** and search the **place** anew in every frame.
4. The distance of the hands is squeezed into the bare stretch of your shaft, evenly, not cut off at its end.
5. From the shaft and the solved grip follow both hands, exactly. They are never moved for the sake of an arm.

## Things fixed to the world

An oar in its lock, a lever, a door, a pump, a steering wheel. Here no place is searched: the pivot gives place and direction. Describe the thing by its one or two angles, key those, put both hands on it, and let only trunk, shoulders and elbows give way. When an arm does not reach, change the angle or the trunk, never the grip.

## The edge

The owner of a game asked about a finished sword clip: "is he really slicing, or does the weapon flip?" Every score was green, and the flat of the blade hit. Depth, palms, wrists and jumps know nothing of it.

- The **roll of the weapon round its own length** is a channel of its own, beside direction and place. The way of the cut decides it: the edge looks where the blade goes, and the wrists follow. If they cannot, change the plane of the cut or the place of the hands, not the roll.
- **Choose the plane of the blow first** and key the weapon inside it, by one angle; then the edge is right by itself (`cut` in `make_demo.py`). The wind-up already lies in that plane. If the edge has to turn, it turns there, slowly.
- **Tools that move a clip to another body** (ours too: the prices of way A, the search of way B) choose the roll for the comfort of the fists, since a round shaft can be held at any roll, and lose the edge without a word. Give them the roll near the contact as a target.
- Hammer, axe, pick, racket: the same with the striking face. Thrusts are exempt. An oar in the water wants the flat.
- **Measure** with `scripts/edge.py`, each hand for itself: under 20 degrees at the hit is good, over 30 a fault; more than 25 degrees of roll in one frame is a flip one can see. The same error through the whole blow is one wrong turn in the socket or grip, and the script says how far. An error that changes needs the clip solved again.
- **Look** along the way of the cut: from there a blade that cuts is a thin line, one that slaps is a board. Try it on `cut_flat` in `demo/cuts.glb`: `clip_sheet.py` and `clip_limits.py` find nothing wrong with it.

## When the edge will not come right

A blade that slaps is seldom a roll fault. The path of the blade does not fit the hands, so any roll that would save the edge breaks a wrist. Ask three questions with a small search each, before you key anything. Each one sets the weapon on a grid of candidates, solves both arms for it and prints a price per cell (elbows, wrists, weapon in the body):

1. **In which plane can this body cut?** A blade needs no roll of its own while it moves in one flat circle with the edge lying in that circle. Take the finished body of the clip, lay many such circles through the wanted direction of contact and price every frame. One heavy two-handed blow cost 0 to 5 with one slope and 60 to 90 with the mirrored one. If every plane is dear, the body is wrong: another source clip is quicker than any repair.
2. **Where may the cut stop?** A blow that ends in the ground or in a held pose needs an end the arms can hold. Price end directions and places of the fists at the frame of the hit. For our big sword that was not the middle in front of the body but about 15 degrees towards the side of the leading hand, fists 60 to 70 cm ahead. Fix the tip there for a few frames and let the body follow.
3. **Where may the blade go before and after?** Many clips cut cleanly and flip in the wind-up or on the way back. Carry the edge from one end of the cut, on the short way, to a grid of other directions. The prices are a map; lay the keys of wind-up and way back through its low places. When the hands come up again, let the blade rise steeply first, so that the pommel points down and not into the belly.

The order that worked: body (feet, hips, how far the chest turns), plane, end, wind-up and way back, one smooth curve for the roll with four or five keys, arms last. On three blows of one swordsman the edge went from 25 to 63 degrees off on average to between 1 and 9. The maps know neither speed nor jumps, so the finished clip still goes through every check.

## Timing

Write keys as pairs: *second in our clip, frame of the source*. Slow and held wind-up, three to four frames of strike, contact on the second your rules expect, a follow-through that settles into the standing pose.
A blow reads when the strongest wind-up stands 0.15 to 0.2 s before contact and does not move much there.
Smoothing eats blows: 1.2 frames (sigma) for blows, 2.2 for idles.

## Way A: arms priced frame by frame

For a new clip. When the hands are fixed, an arm has one free choice, the height of the elbow on a circle round the line from shoulder to wrist; the roll of the fist round the shaft and a little place of the weapon come on top.

```
for every frame:
    states = all combinations of elbow height x fist roll x weapon place (some hundred)
    own price of a state = wrist bend + twist + elbow fold + depth in the body, each rising steeply near its limit
way = cheapest path through all frames (dynamic programming), where a change from frame to frame costs too
```

- **Prices rise before the limit.** Wrist from 48, limit 60. Bending towards the little finger is good for 24 degrees only, towards the thumb for 12, back and forth for 32: price these apart if your hand frame allows it. Twist from 90 to 95, limit 110. Elbow fold from about 10 below its limit.
- **Distance to the skin** exact and with the right sign, for points on forearm, elbow and shaft. A quick estimate of ours had the wrong sign at 9 % of the points and hid real contact. The cheap sure way is the winding number for inside and outside, exact distance to triangles for how deep (`depth` in `scripts/rigio.py`).
- **The elbow hangs.** Without a small price for lifted elbows figures row through the air. 7 to 9 cm from the ribs looks natural.
- **Roll of the upper arm** from the hinge of the elbow, as with the knees below. The shortest turn from the bind pose spins when the arm goes over the head.
- **Twist runs on through time.** Taken anew in every frame it jumps from +180 to -180, and the skin of the forearm flips with it.
- **Shoulder blades** may help with a few cm; the trunk by up to 15 degrees.

## Way B: moving the weapon in finished clips

For a set of clips that is good but goes through this body. The unknown is a shift and a turn of the *weapon* per frame, plus slide of the second hand, elbows, a little trunk. Hands follow the shaft, arms follow the hands.

1. **Measure every clip before touching one**: depth of weapon, hands and forearms in trunk, hips, head, legs; stretch of the arms; wrists; palm on the shaft. One number per clip, worst first.
2. **The standing pose first**; its correction is the first guess for all others, which start and end in it.
3. **Search, then refine.** A shaft through the chest can leave to the front or to the back, and a local solver stays where it began. Try many places per frame, also widely rolled ones, take the cheapest smooth path, and only then refine all frames of the clip *together* (least squares).
4. **Price the change of the correction** from frame to frame, not the movement. Then the blow keeps its speed.
5. **Protect the contact.** Changes near it cost several times more, before it they are cheap; the tip has a target until 0.3 s after the hit. Print "crosses the front at ..., hit at ..." and fail beyond 0.05 s, and print reach and height, old and new.
6. **Leave the impossible.** Where the source cannot be done by this body, often the way back after a blow, lay a new path from the last good frame to the next good one, but never across the hit.

What it did for us: a giant with a 2.6 m weapon, 16 clips, weapon and forearms up to 32 cm deep in chest and helmet, one night, no new animation.

## When it does not fit

First sign: a fault wanders. You press the wrist down, the elbow folds too far; you open the elbow, the shoulder leaves its range. Then the hands are asked to be where this body cannot have them. Let go in this order:

1. **Place of the weapon**, square to the shaft. (Along the shaft ran away in our solver.)
2. **The body takes the pull-back**: hips and chest go back 11 cm instead of the arms.
3. **The tip drifts outwards**, by about 14 degrees during the wind-up. That alone took a front wrist from 62 to 50.
4. **The weapon does something easier**: tip 12 degrees higher at contact, follow-through three quarters as far.
5. Another source clip.

Repairing hands is not on the list. With the pommel in the belly at contact and wrists at 80 degrees, point 4 cured both without touching a hand.

## Runs

1. Legs and hips from a runner. Everything above from your own standing pose: its mean chest, head and shoulder blades, leaned into the run (ours: 9 degrees forwards, 6 sideways, 4 backwards), plus half of the runner's swing of the chest.
2. The rear hand hangs on the middle of the shoulders. The **direction of the weapon is the same** in all directions of running and in the idle; only its place bounces, and the tip goes up and down two frames after the body. Then nothing jumps when the player turns.
3. Hips and chest may differ by about 32 degrees. If the runner's hips face straight ahead and your stance is sideways, turn the hips by what is left and solve the legs again; the feet stay.
4. **Knees by the hinge.** The place of the knee says nothing when the leg is nearly straight: one thigh rolled by 95 degrees in one frame, in four runs, and no still showed it. Take the hinge axis of thigh and shin of the source, turned with the bones, or mix a little "forward of the thigh" into the direction. Afterwards at most 35 degrees a frame.
5. Keep the length of the source and let the game set the rate from the measured ground speed.
6. Soles: a clip fits the legs it was made for. Ours went 4 to 21 cm through the floor at push-off on other boots. Bend the toes up, then lift the ankle, then IK, for each figure.

## Loops

- Lay the keys three times in a row, smooth, and take the middle: no seam in the curves.
- Give the path search the same state at both ends, and copy the first frame to the last.
- Then measure: how much the step of hands and tip changes across the seam, against the largest change elsewhere in the clip. It has to be the smaller one.
- A loop passes *through* the standing pose. It does not stop in it.

## Sitting

- The hip joint stands 8 to 9 cm above the seat (figure of 1.70 m). Measure the skin against the seat, not the bone.
- The trunk turns about the hip joint, not about the pelvis bone. Feet fixed, legs by IK.
- Before any clip, two heights: top of the knees, lowest ribs. What the hands move has to pass between them. In our rower the pivot of the oar had to come down by 6 cm for it.

## Big, broad and armoured figures

- The source's hands land **inside** the chest: shoulders and chest are wider than the arms are longer. A shaft across the body never fits. Hold it steep beside the body or well in front.
- Plate stops the elbow earlier (122 to 125 degrees), so hands close to the chest do not exist for them. Get the room from the shoulder and a little trunk.
- Count open rib cages and hollow armour as closed, or the weapon finds a way through.
- Long arms can bring the tip exactly where the clip had it. Short arms on a broad body cannot; give the target of the tip less weight there, or the wrists pay.
- Weight shows in the wind-up and in the trunk: a high pose, held until it is recognised from the game's camera, then the whole body goes down with the blade. The hands may be slow, the blow not.
- Hands further inwards by half of what the shoulders are wider than the source's was our first cheap help. It is no substitute for solving.

## The second hand in the game

Even a perfect clip needs a last step in the engine, because clips are blended and spines are bent on top.

- Store the place of the second hand **relative to the first**, and pull it there with two-bone IK by a weight that lives in the clip (1 = on the shaft, 0 = free) and blends like everything else.
- Split that place into a part **along** the shaft and a part **across**. Across grows with the size of the hand, along does not, because it belongs to the weapon.
- Whatever measures the hand's size there has to be copied into your tools line by line. We used 1.29 where the game had 1.18, and the palm floated 3 cm off, only in the game.
- Mark solved clips, so that the game's older helpers leave them alone. Ours pushed the arms of broad figures into the chest: score 90 with that step, 51 without.
- On a marked clip close small gaps fully (up to 4 cm) and larger ones softly less (up to 14), so that nothing snaps.

## If we started again

1. Measure the source first, all clips in one table.
2. Fix grip and hand places with somebody who knows where the shaft is bare. Never change them afterwards.
3. Make the standing pose, have it judged, derive everything from it.
4. Write the check before the first clip, with the same last step as the game.
