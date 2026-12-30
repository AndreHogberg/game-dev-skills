# Hands

- [The short way: hand.py](#the-short-way-handpy) · [Left or right](#left-or-right) · [Names of the joints](#names-of-the-joints) · [What a hand looks like](#what-a-hand-looks-like) · [How the game mesh is laid](#how-the-game-mesh-is-laid) · [Gloves](#gloves) · [Limits](#limits-and-what-was-not-tried) · [Traps](#traps)

A hand is the hardest small thing on a human figure: five tubes leave one box, two of them at right angles to each other, and all of them have to close. No remesher lays rings at joints that thin. Tried with `quads` and `fine` spots:
no ring at any finger joint, folds in the web between the fingers, a crumpled cuff. So the mesh of a hand is laid by hand once, as a cage of rings, and then drawn on to the sculpt. `scripts/hand.py` does that; copy from it or call it.

![open hand and fist, bare and gloved](../scripts/example/hand.jpg)

## The short way: hand.py

    python hand.py hand.glb                                                a pair from proportions
    python hand.py glove.glb --glove .003 --cuff .078                      3 mm of leather, open cuff of 78 mm
    python hand.py hands.glb --joints figure.glb --high hands_sculpt.glb   on the joints of an existing figure, with the dense sculpt for the bake
    python pose.py hand.glb poses fist --pic fist.png                      always. A hand that is good when open is half a hand

Sculpt and game mesh come from the *same joints*, so moving a joint moves both. In a figure script: `joints_from_numbers(wrist, direction, back, length, side)`, `Hand(J, "l")`, `.field()`, `.sculpt()`, `.low()`; `.into(cage, F)` lays it into your own cage and gives back a
rim of 20 points for the arm. Hands go through `lowmesh.py` as `keep`.

| | triangles per hand | faces that look inwards | stretch in the fist (99 % / worst) | seconds |
|---|---|---|---|---|
| bare | 914 | 1 | 1.8 / 2.8 | 11 to 25 |
| glove with cuff | 1,034 | 0 | 2.8 / 4.0 | 11 to 25 |
| `--rounds 1`, for a view as near as a dialogue | 3,816 | | | |

For a figure that never comes nearer than some 15 m take mittens or three fingers: a finger 2 cm thick is two pixels wide there (16 m, 35 degrees, 1080 lines).

## Left or right

**A hand on the wrong arm looks perfect in every picture of a hand.** Only one thing gives it away: with the arm hanging, the thumb points backwards. One figure of ours wore both gloves swapped through two reviews and a wave.

- Palms to the thighs: both thumbs point *forwards*. When the figure waves with the palm to the viewer, the thumb points to its head.
- As a formula, with x from the wrist to the fingers and i = index knuckle minus little finger's knuckle: on a **left** hand `cross(x, i)` points out of the **palm**, on a right one out of the back.
- `joints.py low.glb` and `pose.py` reckon it from the joints and stop with exit 1; `hand.py` refuses such joints. They read the *joints*. A mesh that was mirrored without its joints they do not notice: look at the thumb.
- To mend it, mirror the hand in its own frame (y becomes -y) and turn the faces round. Do not mirror the figure.

## Names of the joints

Three joints per finger, at its root, middle and last joint; the tip needs none. All scripts read all of these and speak the first column, because it is the shortest. Without fingers in the rig put them in all the same: they cost nothing and the fist needs them.

| here and Unreal | Unity humanoid | Godot humanoid | Mixamo | Blender Rigify |
|---|---|---|---|---|
| `thumb_01_l`, `_02_`, `_03_` | LeftThumbProximal, Intermediate, Distal | LeftThumbMetacarpal, Proximal, Distal | LeftHandThumb1, 2, 3 | thumb.01.L, .02, .03 |
| `index_01_l`, `_02_`, `_03_` | LeftIndexProximal, Intermediate, Distal | the same as Unity | LeftHandIndex1, 2, 3 | f_index.01.L, .02, .03 |
| `middle_…`, `ring_…` | LeftMiddle…, LeftRing… | the same | LeftHandMiddle…, Ring… | f_middle…, f_ring… |
| `pinky_…` | Left**Little**… | Left**Little**… | LeftHandPinky… | f_pinky… |
| `hand_l`, `lowerarm_l`, `upperarm_l`, `clavicle_l` | LeftHand, LowerArm, UpperArm, Shoulder | the same | LeftHand, ForeArm, **Arm**, Shoulder | hand.L, forearm.L, upper_arm.L, shoulder.L |
| `thigh_l`, `calf_l`, `foot_l`, `ball_l` | LeftUpperLeg, LowerLeg, Foot, Toes | the same | LeftUpLeg, **Leg**, Foot, ToeBase | thigh.L, shin.L, foot.L, toe.L |
| `pelvis`, `spine_01` … , `neck`, `head` | Hips, Spine, Chest, UpperChest, Neck, Head | the same | Hips, Spine, Spine1, Spine2, Neck, Head | spine … spine.006 |

Two traps in this table: "Proximal" is the first joint of the thumb in Unity and the second in Godot; "Arm" and "Leg" of Mixamo are the *upper* arm and the *lower* leg. In the file the empties are called `joint_` + first column.

## What a hand looks like

- Palm half of the whole length, almost square. The knuckles lie on an arc: middle finger furthest out, little finger furthest back and lowest. Fingers fan out a little (13, 4, -4, -14 degrees in the default) and bend at rest by 7 and 14 degrees, more towards the little finger.
- Radius of a finger .44 of the distance between two knuckles, and it narrows to four fifths at the tip. Wider than that they touch, and touching fingers are pulled into webs.
- Thicker at the joints than between them, fuller under the tip. The nail is a plate that comes out of the finger, not a drawn oval.
- Ball of the thumb and edge of the hand are two cushions with a hollow between them. **Between thumb and index finger there is skin**: without it a thumb laid across the palm hangs on nothing.
- The nail of the thumb looks half sideways (about 41 degrees from the back of the hand).
- **Round forms grow with half the width of the palm, not with its length.** Scaled by length, long narrow hands got swellings at thumb and wrist.
- Small on the screen a hand may be larger than life; ours was a fifth larger, for big work gloves. That is taste, not anatomy; judge it from the game's angle.

## How the game mesh is laid

Rules found by trial on one glove, then used on four other sets of joints:

1. **Rings, not faces.** 20 points round the palm in four rings, one shared ring as web, eight rings of 8 points per finger (three at the first bend, two at the next), a small dome as tip, seven rings for the thumb.
2. **While the cage is drawn on to the sculpt, a point may slide only inside the plane of its ring.** Left free, the rings of the palm crept towards the thumb and folded there (`Cage.relax(along=…)`).
3. **The first ring of the thumb lies across the thumb, not across the palm,** and slanted, because the web reaches further out on the side of the index finger than on the wrist's. The next rings lose the slant step by step. This was the last fold to go.
4. The first ring of a finger sits at two thirds of its first bone.
5. The web lies nearer to the wrist on the palm side than on the back (6 mm on an adult's glove).
6. The web of the thumb is thin. A point that is drawn to the nearest skin may come out on the other side of it: fetch such points back while relaxing, and drop points that no face uses, they fly off in the first pose.
7. **Let a number search.** Score = faces of the cage that look into the sculpt, plus folded edges. Trying a few values of slant, root, web and first ring brought 16 bad faces to 1 in seconds; by eye it went round in circles. `Hand.search()`.
8. What the score does not see, the fist shows. Look at it from outside, inside and from the thumb, 500 pixels each. From the front alone every hand is good.

`cage.py` has the tools (ring, bridge, loft, cap, dome, relax, inward) and is not tied to hands: paws, claws and horns with rings go the same way.

## Gloves

- Same joints, a few millimetres of leather, no nails, no lines in the palm, a roll where leather meets cuff.
- **The cuff follows the forearm, not the hand.** Otherwise it turns with every wave. `pose.py` keeps everything behind the wrist stiff on the forearm.
- An open cuff needs a floor a third down, or one looks into the hollow hand. The sleeve ends inside it.
- Fingers that lie close together are baked black between them. True at rest, black crumbs in the palm as soon as the hand opens. In `colours.json` give the part `"floor": 0.6` (`colour.py`). It is honest shadow, not an error of the bake: of the rays that began inside the next finger, 403 of 423 met the right skin.

## Limits, and what was not tried

- Broad, short hands keep a small fold at the root of the thumb (seen on one of four foreign sets of joints); the other three were clean to the eye with 1 to 13 of about 900 faces looking inwards. In the fist of the glove a few square millimetres of lining show at the same place.
- `Hand.air()` warns when the *joints* of two fingers stand closer than their thickness. Then move the joints or lower `--thick`; the script does not do it for you.
- Not tried: talons, four-fingered hands (leave a finger out and the web breaks: it is written for four plus thumb), gripping a real handle, hands in first person, morphing.
- The weights of `pose.py` are for looking. A rigger's fist will be better.

## Traps

| symptom | cause | cure |
|---|---|---|
| thumb points backwards, thumb away from the head in the wave | hand on the wrong arm | [left or right](#left-or-right) |
| fold or pink at the root of the thumb | hole for the thumb taken straight out of the palm's rings | slanted ring across the thumb |
| pink specks between thumb and index finger | points drawn through the thin web | fetch back while relaxing |
| finger thins like an hourglass in the fist | one ring at the joint | three at the first, two at the last |
| rings of the thumb twisted like a candy wrapper | ring of the hole and ring of the thumb count from different sides | turn the thumb's ring until all ways are shortest (`roll`) |
| wrist looks swollen | hand and forearm as two bodies joined with a fillet | one hull over both |
| spikes in the fist, not at rest | unused points, or weights of two fingers mixed | drop unused points; more air |
