---
name: game-rigging-animation
description: Rigs and animates game figures by script, above all so that hands truly hold what they hold and arms and weapons stay out of the body - reference, handle, grip, weights, borrowed clips, solving arms, checking with pictures and numbers, into the engine. Use it when somebody says "the arm goes through her back", "the spear looks weird", "he doesn't really hold the sword", "the hands float", "the elbow flips", "the shoulder looks dislocated", "the wrist looks broken", "the swings feel slow", "the flat of the blade hits", "make this model move" or "put this animation on my character". Not for building the figure or its hands (game-blender-characters), the weapon model (game-blender-props) or hit reactions and camera (game-combat-feel).
---

# Rigging and animation, hands first

You have no hands and cannot watch a film. Both can be replaced: hands by references and measuring, watching by many still pictures with numbers burnt in. This skill says how.

It comes from one action game seen from above (16 m away, 53 degrees down) with heroes of 1.75 to 1.95 m and monsters up to 3.3 m, built with Python, Blender 5.3 and Unreal 5.9. The owner's hardest words were about hands: an arm that goes through a back, a spear that looks weird. The way below cured a spear, a two-handed sword and a giant's polearm on three very different bodies, in our own sheets and, as far as they were in, in engine films. A second round put two new figures with one sword through the hands of the same owner; what they saw in seconds and our checks had missed is in `references/natural-and-fast.md`. **Read that page before you show a figure to anybody.**

Words: "weapon" is anything long that is held: a spear, a broom, a guitar, a steering wheel, an oar. "Shaft" is where the hand goes. "Contact" is the moment a movement was made for: the hit, the racket on the ball, the key in the lock.

## What good looks like

1. Cut the hand open across the handle: the shaft lies in the palm, finger pads on its far side, the thumb round the other way. No finger inside the wood, no fist round empty air.
2. In no frame is the weapon or a forearm deeper than a graze in the body, also not behind the back and not between two good-looking frames.
3. Two hands on one shaft stay on it from the first to the last frame.
4. Neither a joint nor the weapon flips from one frame to the next, no wrist does what yours could not, and a blade hits with its edge.
5. From the real camera one can read the pose: what is it, which way does it go, when does it come.
6. All that holds in the running game, with the aim turned, on a slope, during a hit, not only in the clip.

## The least that helps

Small game, small figures, no week for this? Four things give most of the result:

- Take clips in which **both hands hold one thing all the time** (`scripts/clip_limits.py --table` finds them). A one-handed clip with the second hand pulled over does not become right; we tried.
- Make the handle no thicker than a fifth of the hand's length.
- Look at every clip once with `scripts/clip_sheet.py`. Four cameras and the worst frame show what the side view hides.
- Repair the standing pose first. It is seen most, and every other clip starts and ends in it.

If a figure is 100 pixels high on the screen, a hand is about ten. There, weapon through body, a second hand beside the shaft and flipping joints count; single fingers count in menus, portraits and close cameras. Spend accordingly.

**Nothing in the hands, it only has to move?** Then steps 3, 5, 7.1 and 9 are your way: cut the model into named parts, put a skeleton into it for which clips already exist, weight, choose clips, lay their turns on your rest pose, look from four sides, feet to the ground. `references/skeleton-weights-cloth.md` first. A car, a door or a crane needs no skin at all: stiff parts on bones or nodes, one each.

## The way, step by step

### 1. References before work
For each kind of thing that is held, half a page: which hand leads, how far apart the hands are, how high they are at ready, wind-up and contact, where the elbows point, how the feet stand, how long the parts of the movement take. In centimetres, from pictures of people doing it, not from memory. `references/holding.md` has our table for fourteen kinds, where to find free pictures and clips, and what their licences allow.

*Why first:* our spear had its hand in the middle, because the model's zero point was there. In seven of seven old fencing plates the rear hand holds the very end, since anything that sticks out behind goes through the hip. No solver would have found that.

*Check:* you can say for each weapon in one line: "rear hand at 38 cm from the end, front at 92, thumbs both to the tip, rear elbow back and out".

### 2. Build the weapon for the hand
- Thickness: up to 20 % of the hand's length (wrist to tip of the middle finger) for bare fingers, about 12 % for thick gloves or plate. A real 19 cm hand: 3.5 to 4 cm. A stylised 30 cm hand: 6 cm.
- Round beats flat. An oval whose long side lies across the palm is worse than a round one of the same area.
- Bare shaft for every hand: a palm's width plus 2 cm, and more where a hand slides. No collar, gem or leaf there; a thumb that lands on a collar stands off, and no pose cures it.
- The origin of the model is where the palm is, shaft and edge on fixed axes, the same for all weapons. Then it attaches with no offset, and there is one truth.

*Check:* cut the model at every place of a hand and write down width and depth. Paintings show handles two to three times too thick; ours stood in the fingers by 1 to 3 cm on almost every figure, and nobody saw it, because the wood hides it.

### 3. Skeleton and weights
Joints from the modeller beat guessed joints. Before any pose, look at the hand's joints from above and from the side: one knuckle of ours was 3.5 cm wrong, guessed from a bad mesh, and no pose could repair that.
Fingers bend like rubber when smoothing has spread their weights: each finger bone's skin belongs to that bone alone, blending only round the joint. Everything on this is in `references/skeleton-weights-cloth.md`.

*Check:* make a fist, look at the palm; spread the fingers, look for webs; bend the wrist, look into the sleeve. A share above .90 for the own bone in the middle of each finger piece; the blend at a joint no longer than about half of the finger's thickness.

### 4. The grip, solved for this hand and this handle
Palm first, then the fingers one by one until their pads touch, thumb last from the other side with many starting positions. `references/grips.md` has the order and the tolerances; `scripts/make_demo.py` holds a small working version.
Make two: firm for blows, and easy (index finger 4 mm off, `--easy` in the check) for standing and carrying.

*Check:* **the cut.** `scripts/grip_cut.py` slices the hand across the handle at each finger and paints red where both are in the same place. It also says how far round the pads come; about 150 of 180 degrees is a hold, less is a hand laid against a pole. An ordinary picture always looks closed.

*Then fix it.* Grip and hand places are not changed after this step. Every change later means solving every clip again.

### 5. Choose and measure the source clip
Whole-body movement from people who can do it: free clips, bought clips, motion capture. Arms you will solve yourself. No clip for it? Make the body from 8 to 12 keys (`clip` in `make_demo.py`) and go on with step 6. Before moving a bone, one table with a line per clip: length, how far the hands are apart, whether the second hand keeps its place, thumbs the same way or opposed, frame of the furthest wind-up, frame of contact, ground speed, strides in the loop. `clip_limits.py --table` gives most of it. Read peaks from numbers, not from pictures.

### 6. The standing pose
Make it, look at it large, have it judged, and only then derive the rest: runs carry the same upper body, blows start and end in it, reactions are laid on it.

### 7. The clips: weapon first, arms after
1. Body: pelvis, spine, neck, legs take the source's **turn against its rest pose**, not the pose itself. Pelvis height by the ratio of heights, feet back in place with IK.
2. Weapon: take its **direction** from the source and search its **place** new for this body. Measured from the middle of the shoulders and scaled by arm length, not by height. Its **roll** follows the way of the cut: the edge leads, the wrists adapt. A thing fixed to the world (oar, lever, wheel) has its place already; key its angle.
3. Hands go exactly where the grip says. Arms follow with two-bone IK; the free choices (height of the elbow, roll of the fist) are priced for every frame, and the cheapest smooth way through all frames wins.
4. When it does not fit, change the task and not the wrists: weapon a little away from the body, trunk leaning back, tip drifting outwards, a shorter follow-through.

Order of work, prices, the edge, things fixed to the world, runs, loops, sitting, broad figures: `references/arms-and-weapon.md`. Hands that hold nothing (claws, spells, waving): `references/free-hands.md`.

*Check:* `clip_sheet.py` for each clip, `clip_limits.py --against` for jumps, `edge.py` for every cut.

### 8. Look, in five ways
- **Contact sheet:** nine moments crowded round the contact, four cameras, numbers in the picture, red where the weapon is in the body, and the worst frame of the clip even if nobody chose it.
- **Large stills, old above new**, one per phase.
- **All frames round the contact**, or a film at normal and at quarter speed. A flipped forearm sat between two of our eight pictures.
- **Hands large**, from the game camera, from the back and into the sleeve (`hands.jpg`). Webs between fingers and empty cuffs hardly show in a figure seen whole.
- **Second eyes** that do not know what you changed: a colleague or another model, asked twice.

**Ring the alarm once:** push the arms into the body on purpose (`clip_sheet.py --alarm 10`). Only then does a zero mean something.

**The score finds the frame, the eye decides, and neither may be left out.** `references/seeing.md` says what each check misses, with examples of all four cases. Every picture carries name, date and fingerprint of the files it was made from; an old picture once brought us a complaint about a fault that was already repaired.

### 9. Into the engine, as a whole
Weapon, grip, sockets and all clips of a figure go in together. One old clip among new ones is held with the old grip and looks broken.
Then look again there, in a run, with the aim turned to both sides, during a hit: the game bends the spine, pulls the second hand and moves the feet after your clip. Your test bench has to run the same last steps as the game, or it praises clips that the game spoils. `references/unreal.md` for one engine; the list of layers in it applies to all.

## Decisions and their reasons

- **Solve for the weapon, not for the arms.** Moving the arms out of the body first tears the hands off the shaft, and then everybody repairs hands.
- **If three joints fail in turn, the task is wrong, not the solver.** A hand asked to be behind its shoulder moves the fault from wrist to elbow and on; the body 11 cm back cured all three.
- **Limits come from good clips, not from the stomach.** Run your measure over a set of clips by animators and take the value that nine of ten keep (`clip_limits.py`). Take them per kind and in your style: a snappy free set moves a hand 90 to 130 cm in a frame, realistic blows 40 to 48.
- **Lengths grow with the figure, angles do not.** Scale the limits.
- **Price the change of a correction, not the speed of the movement,** and price it highest near the contact. Then a fast blow stays fast and nothing trembles.
- **Direction constant, place free.** In runs the weapon keeps one direction and only bounces, with the tip two frames behind the body. So nothing jumps when the direction of the run changes.
- **Borrowed bodies, own hands.** Free clips are strong in hips, legs and timing; many have no wrists or fingers.

## Limits that held

At 30 frames a second, for a figure of 1.80 m. Where they come from matters: "set" is a decision you may change, "measured" belongs to the set it came from.

| | Limit | Origin |
|---|---|---|
| Wrist bend, forearm to knuckles | 60 degrees; cost from 48; standing 55 at most | set; hands can do 70 to 80, skin breaks before |
| Twist of the hand about the forearm, counted from the standing pose (`clip_limits.py` counts from the bind pose; subtract what your idle shows there) | 110 degrees; cost from 90 | set by the one who weights the skin: beyond it a sleeve wrings like a towel |
| Elbow fold | 135 to 140 bare or cloth, 122 to 125 in plate | set: beyond it one looks into the end of the bracer |
| Arm stretched | 96.5 % of its length | set |
| Trunk bent by the solver | 15 degrees | set |
| Hand, cm from frame to frame | 41 to 48 in the fastest blows | measured on realistic blows by animators |
| Tip of a two-metre weapon | about 120 cm a frame | measured, same set |
| Hips | 4.3 cm a frame, not counting travel | nine of ten of those clips |
| Any limb bone | 60 degrees a frame, unless the source turned faster; legs in a jog 35 | set / measured in our finished jogs |
| Way of a blade against its edge, at the hit | under 20 degrees, over 30 a fault; roll 25 degrees a frame | set |
| Air between shaft and skin while solving | 2 to 2.5 cm | set; what is left then is a touch, not a fault |

## Traps

| Symptom | Cause | Cure |
|---|---|---|
| Fingers inside thick handles, open round thin ones | One set of finger angles for all weapons | Solve every hand on its own handle |
| Hand looks closed, still looks wrong | Shaft lies beside the fist | The cut; then grip and origin, not fingers |
| Thumb stands off or stops behind the handle | One starting position; or a collar under it | Many starts; slide the hand 1 to 3 cm along the shaft |
| Wrists at 80 degrees at contact | The weapon asks for it | Change what the weapon does: tip 12 degrees higher, follow-through three quarters as far |
| Good wrists look broken in the numbers | Measured against the bind pose, whose hands are bent by 7 to 41 degrees already | Measure from the forearm to the line wrist to knuckles |
| Thigh or upper arm spins within a frame | A straight limb does not say where its joint points | Take the hinge of knee or elbow |
| Every number green, the sword slaps | Its roll was chosen for the comfort of the fists | `edge.py`; roll from the way of the cut |
| Excellent score, forearm skin flips in one frame | Turning the hand about the forearm cost nothing, so the solver wrung it past 180 | Price from 90, limit 110; let the angle run on through time |
| Blow without force | Strike smoothed; or contact too late in the clip | Smooth blows by 1.2 frames, idles by 2.2; three to four frames of strike |
| Skin like a duck's foot between spread fingers | Weights shared by neighbouring fingers, or too little mesh there | Each side to its own finger; more mesh. Limit: an edge pulled by 3 % of the hand's length |
| One looks into an empty cuff | Wrist bends, sleeve stays | Forearm further into the cuff, a floor inside the tube |
| "The shoulder looks dislocated" | Collarbone stays behind, elbow too high while standing, or the bend spread over 25 cm | `references/natural-and-fast.md` |
| "The wrist is broken" | The handle stands at 90 degrees in the fist | Handle diagonally over the palm; roll the forearm, bend the wrist last |
| "The swings feel slow", though there are many | Places in which the blade hardly moves | Two cuts as one closed loop at an even pace; plot the speed of the tip |
| Every pose is clean, in the game the blade goes through the back | It hops through between two poses | Test five places between every two |
| Seen from above only hair | Head follows a leaning chest | Head up by 14 degrees plus a third of the lean |

## References and scripts

| Read | When |
|---|---|
| `references/holding.md` | step 1 and 2: how things are held, handle sizes, free sources and licences |
| `references/grips.md` | step 4: solving fingers and thumb, reading the cut, finger weights |
| `references/arms-and-weapon.md` | step 5 to 7: source table, retargeting, solver, runs, broad figures |
| `references/natural-and-fast.md` | before anybody sees the figure: shoulder, wrist, blows that feel fast, places between poses, capes |
| `references/free-hands.md` | claws, spells, gestures, reactions, borrowed arms |
| `references/seeing.md` | step 8: sheets, scores, what each check misses, second eyes |
| `references/skeleton-weights-cloth.md` | step 3: joints, weights, stiff parts, cloth chains; has open gaps |
| `references/unreal.md` | step 9 in Unreal 5.9: layers, sockets, second hand, import, trial copy |

| Script | What it does |
|---|---|
| `scripts/clip_sheet.py` | contact sheet and film of a clip from four cameras, depth of weapon and arms in the body in cm; a second sheet with both hands large, pulled skin and empty sleeves |
| `scripts/grip_cut.py` | cuts hand and handle open; air or depth per finger in mm, how far round it comes |
| `scripts/clip_limits.py` | limits from a set of clips; your clip against them, or against the table above; table for choosing a source |
| `scripts/edge.py` | does the edge of a blade lead or its flat, and does the weapon turn over |
| `scripts/make_demo.py` | a made-up figure, stick and blade, good and bad clips, webbed fingers, to try the others on |
| `scripts/rigio.py` | what they share: reads .glb, plays, skins, measures, draws |

They read .glb, which Blender and most tools export (FBX: one line in the head of `rigio.py`), need numpy and Pillow and no engine. A sheet takes one to two minutes, the demo one, the others seconds. Start with:

```
python scripts/make_demo.py demo
python scripts/clip_sheet.py demo/figure.glb --clip thrust_bad --weapon demo/stick.glb --socket weapon_r --second-hand l --hit 0.47 --out sheet
python scripts/clip_sheet.py demo/webbed.glb --out webs
python scripts/grip_cut.py demo/figure.glb --clip thrust_bad --weapon demo/stick.glb --socket weapon_r --out cut
python scripts/clip_limits.py demo/yardstick.glb --table --out limits.json
python scripts/clip_limits.py --limits limits.json --against demo/figure.glb --clip thrust_bad
python scripts/edge.py demo/cuts.glb --clip cut_flat --weapon demo/blade.glb --socket weapon_r --hit 0.47
```

They show and measure. The solvers themselves are described, not included: ours are tied to one skeleton.

## What we never found out

- Whether players notice any of this from far above. The owner did, at once; nobody has asked others.
- A runtime cure for a weapon in the body when the trunk turns to the aim. Ours takes off 0 to 4 cm, not all.
- Good sources for paired axes, a running figure with a long weapon, or a wand. We found no free clip and few pictures.
- How well all this carries to figures without fingers, with four arms, or with toy proportions. The scripts run on them, the limits are not from them.
