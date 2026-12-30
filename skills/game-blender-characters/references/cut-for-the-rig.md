# How a figure is cut so that it can move

The rig itself (skeleton, weights, clips, import) belongs to the skill `game-rigging-animation`. Here stands what the modeller decides, and what cannot be repaired later without a new bake.
Ask before you plan the mesh: which skeleton, which part names does the rig script know, how does hanging cloth move (bone chains, simulation, not at all)?

## One question per piece

*What does it follow?* Every piece of the figure gets exactly one answer, and the name of the part says it.

| answer | pieces | how |
|---|---|---|
| bends like skin | body, shirt, trousers, gloves, boots, cloth lying on the chest | one closed mesh with loops at the joints |
| stiff on one bone | helmet, plates, horns, eyes, teeth, buckles, belts, the seat of the trousers, sleeves of thick cloth or armour | own part, weight 1 on that bone |
| follows the limb under it | short skirts and flaps to mid thigh, fur cuffs over a joint | own part, weights from the limb |
| hangs and swings | cape, coat tails, long skirts, long hair, tail | own part, sewn at its upper edge, bones or cloth |

- **Names are the interface**: `body`, `rigid_<bone>`, `plate_<place>`, `body_skirt_l`, `cape`, `hair_l`. Agree on them once per game, let a script refuse unknown ones. A part that belongs to one side carries the side in *every* half of its name: with `plate_arm__lowerarm_l` and `plate_arm__lowerarm_r` both
  became one part and a bracer flew beside the head.
- The examples of this kit call their parts by what they are (`belt`, `hat`). Then write beside the delivery what each part follows; `pose.py` prints that table.
- **Joints as empties** in the middle of the limb, where you built the pivot (`joint_upperarm_l` …), left side only, the right one is mirrored. Names in five dialects (Unreal, Unity, Godot, Mixamo, Rigify) stand in `hands.md`; `joints.py low.glb` lists what it finds. They cost a minute and save the rig script all guessing. `write_glb(path, parts, points)` writes them, `lowmesh.py` and `pack.py` keep them.

## Pose and air

- A-pose, arms 40 to 50 degrees below the horizontal, palms to the thighs, legs hip-wide, toes forward, head level, elbows and knees bent by about 5 degrees. A T-pose costs shoulders: they are lifted, and every coat is modelled wrong.
- **Air is the most important thing.** 3 cm between arm and trunk up to the armpit, 2 cm between the thighs, 5 cm between hands and skirt, 5 mm between fingers, coat hems clear of the boots. What touches in the A-pose is pulled into webs. What has to touch is a part of its own.
- **Round figures are pears.** The widest place lies below the elbow, the shoulder is narrow, the arm stands 3 to 4 cm further out. A chest that is widest at the armpit swallows the sleeve, and then the armpit folds whatever one does to the mesh; the cure is the body, not the mesh.
- Hands empty, half open; weapons are separate models. Soles flat on z = 0.
- Four legs: exactly four separate paws on the ground, air between the legs, tail near the middle.

## Mesh

- Three loops across elbow, wrist, knee, ankle, neck and fingers (these by hand: `hands.md`), five across shoulder and hip. Rows of chest and back run *round* the upper arm, not along it.
- Rings of a sleeve lie straight across the arm, also at the armpit. Slanted, as one does by hand, they became a wing when the arm went up (stretch 2.5 → 4.3).
- **What is hidden must exist** where motion opens it (legs, hips and a dark seat under a long skirt) and **should not exist** where it only comes through: trousers under a robe end below the knee, closed. A cape under another cape lies 2 to 3 cm deeper than it looks right.
- Layers need 5 mm distance on the body **plus what the corners cut off**, 1 cm where they swing. A ring of n corners with radius r runs up to r × (1 - cos(180° / n)) inside its circle: 3 mm for a belt with 20 corners. Belt and apron on the same circle with different corners gave a torn edge across the front, and the smooth sculpt showed nothing. `pink.py` measures it.
- Gloves: the cuff follows the forearm, not the hand.
- Thick sleeves: stiff on upper arm and forearm with a ball at the elbow. As part of a bending body, automatic weights gave them a share of the collar bone and they flew off in a run.
- Loose pieces inside a bending part (a sleeve tube, a strap) need enough points, ours 250, or a rig script treats them as a button and gives them one weight.
- The seat of the trousers under belt and skirt is stiff on the pelvis. Bending with the thighs, it shows as a dark patch between belt and apron.
- Neck: closed under the head. A separate head hides its rim inside the collar.

Cloth in detail (thickness, rows at the same heights, slits, bones): `cloth-and-painting.md`.

## Test it in round two, not at the end

**Without a rig: `pose.py low.glb poses --pic poses.png --camera …`**, seconds. It reads the joints, bends the mesh into rest, step, arms up, wave and fist, and prints how much each part is stretched. Hands on the wrong arm end it with exit 1.
One round figure with short arms that moved well had 99 % / worst: step 1.4 / 1.5, wave 1.6 / 3.0 at the armpit, fist 2.6 / 5.1 in thick gloves; arms straight up 2.6 / 4.2, and there one could see it.

A rig test of the bare game mesh costs minutes; a wrong cut found after the painting costs a new sheet, a new bake and new colours. Before anything is painted, put the mesh on the skeleton with plain colours and look at: idle, run with each leg in front, run backwards, both arms up, strongest twist, sitting or dying if the game has it.
From the front, from behind, from the game camera.

- Numbers that helped: length of every edge in the pose divided by its length at rest. The 99th percentile of accepted figures was 1.0 to 2.1; single edges over 2.5 are places to look at, not faults by themselves.
- Pink (inside of faces) and lining in front of the outside are faults of the mesh. A boot through a coat in a still picture is not: no simulation has run yet.
- A skin that belongs to two bones equally breaks first at shoulder and hip. When it does, first look for missing air, then for missing loops, last at the weights.

## Traps

| symptom | cause | cure |
|---|---|---|
| bare trousers in front of the fur skirt with each step | short skirt hung from the pelvis like a long one | two halves that follow the thighs |
| one looks into the empty cuff behind the bent knee | cuff stiff on the shin | cuff bends with the joint |
| sleeve stays while the hand goes | loose tube with too few points, or the wrong bone in its name | more rings, right name |
| mantle rises like petals when the arm goes up | shoulder cape weighted to the arm | hangs on the chest; only the ridge on top of the arm rides up a little |
| wings under the arms when they go up | rings of the sleeve slanted at the armpit; or the chest widest there | rings straight across the arm; a pear |
| thumb points backwards | hand on the wrong arm | `joints.py`, `hands.md` |
| finger web between two fingers | they touched at rest | 5 mm of air |
| feet through the ground at push-off | clips made for other legs and soles | the rig's work (foot placement); keep the sole flat and the toe cap at the ball of the foot |
| collar roll torn at the neck | one bending piece from neck to shoulder | stiff roll at the neck, soft mantle begins under it |
