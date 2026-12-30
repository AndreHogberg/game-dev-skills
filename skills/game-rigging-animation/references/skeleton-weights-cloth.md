# Skeleton, weights, stiff parts, cloth

Contents: skeleton / joints / parts by name / weights / hands / stiff parts / hanging cloth / big bellies and hems / deaths and ragdolls / checks / still open

How a figure is cut into parts, posed and given joints *before* rigging stands in the skill `game-blender-characters` (`cut-for-the-rig.md`, `hands.md`). Here is what the rigger does with it. Seen on some thirty figures made by hand and by generator, one human skeleton of 89 bones and one four-legged one.

## Skeleton

- **Take a skeleton for which clips exist**, with its names and its bone axes, and move its bones to your figure's joints. Clips then play without a retargeting step. A skeleton of your own means retargeting everything for ever.
- Keep the **rest pose's turns** the same for all figures and let only the lengths differ. The engine then uses bone turns from the clip and lengths from the figure; only root, pelvis (scaled) and helper bones take their place from the clip.
- Hanging parts get chains of their own below the shared bones.

## Joints

In order of trust: empties set by the modeller where he built the joint (`joint_hand_l`, `joint_index_01_l`), marks set by hand, joints found by a trained model, joints guessed from the shape.

- **Predicted joints** (we used the open model SkinTokens/TokenRig, MIT licence): two samples and the more plausible one; another round with other seeds when a limb is missing or left and right differ. Trained on data of mixed origin; decide whether that matters to you.
- Look at the finger joints from above and from the side, always. Prediction and guess are worst there.
- The joint sits in the middle of the limb at the bend, not at the seam of the clothes.

## Parts by name

The best single decision in our pipeline: **the object's name says how it moves.** The skin is weighted automatically, everything named gets exactly one rule and is set last, so that nothing smooths it away.

| Name | Movement |
|---|---|
| `body` ... | bends, automatic weights |
| `plate_<place>`, `rigid_<bone>` | stiff, one bone |
| `cape`, `skirt`, `coat`, `belt`, `hair`, `tail` ... | a chain that swings |
| `sleeve_l` | stiff on the forearm, but what reaches past the elbow stays on the upper arm |

What is not named is guessed, and guesses are wrong most often where the owner looks: collars, buckles, pauldrons.

## Weights

1. Predicted or automatic (bone heat) weights as a start.
2. Clean: a finger may not move the thigh it rests beside (limit by distance along the surface), islands out, smoothing that stops at creases, at most 4 to 6 bones per point.
3. **Relax by poses:** put the figure into some fifteen extreme poses, find edges stretched too far, and smooth the weights only there, about a dozen rounds.
4. Twist bones take their share of the turn of forearm and upper arm. The skin of a forearm stands about 110 degrees; beyond it wrings.
5. Named parts exactly, last.
6. A head that is its own surface takes the collar's weights along its lower edge, or a gap opens when it turns (we refuse more than 8 mm).

Loose studs and buckles ride stiffly on what is beside them. Layers in one part need 5 mm of air. Better: delete skin that is never seen.

## Hands

Smoothing the whole figure is poison for fingers. Measured: in the middle of a finger piece only 30 to 60 % of the skin belonged to its own bone. Fingers bend like rubber, the palm folds along, the fist loses a quarter of its thickness.

Set the hand again as the **last** step:
- every finger piece to its own bone; blend only round the joint, about half a finger's thickness;
- the palm to the hand bone; the ball of the thumb flows softly between both.

Numbers for a test: own share in the middle of a piece above .90; blended stretch .10 to .60 of the piece's length; thickness at the bent joint above .70 of the straight one; share of finger bones in the palm below .10.

Between the fingers the opposite fault waits: **webs**, skin that belongs half to one finger and half to its neighbour, or too few points there to divide it. Each side of the gap belongs to its own finger, and only the last centimetre of the crotch to both. It shows when the fingers spread, never in a fist. Measure and test clip: `seeing.md`.

## Stiff parts

- Shoulder plates: either on the arm (goes up with it; leave room to the neck) or on the collar (stays; shrinks a little when the arm goes far up). Decide per plate; a pauldron of several plates may use both.
- Elbow and knee plates follow the upper bone.
- A hip plate shares between hip and thigh, half and half.
- Large shifts of stiff plates against the skin below them are normal. The same number at a collar or belt is a fault.

## Hanging cloth

- Bones: one per about 12 % of the figure's height in hanging length (22 cm), four at most, five for a tail or wing. Shorter than about 6 % does not need to swing.
- Rows of points every 6 to 8 cm, **outside and lining at the same heights**, or the lining comes through in bands. A thick coat's lining takes the weights of its outside.
- The upper edge is sewn to trunk, hips or head, never to an arm or leg.
- A cape needs three chains or more, or it flies like a board.
- The clip alone moves the legs through a skirt. Something at run time has to keep them out (springs with a push, cloth simulation), and a limit has to keep a cape from standing up above the shoulders when its links add up their angles.
- An apron or wide loincloth that lies on both thighs: each point follows the leg straight behind it and goes over softly to the pelvis at the belt. On one heavy figure 79 % of it stayed visible, with automatic weights 54.

## Big bellies and hems

- A big trunk hangs on pelvis and spine only. Thighs end at the waistband, arms at the armpit. A belly over the thighs gives way to them instead of being dented: 35 cm of dent before, 8 after.
- Up to the belt the skin stays with the pelvis, or the belly walks out of the belt.
- The upper edge of a coat skirt stays under the belt on one bone, or it slides out with the leg.
- Sheets lying on the shoulders hang on the chest; only the ridge on top of the arm rides up, or they stand like petals when the arm goes up.

## Deaths and ragdolls

- A fall made for another body ends with the pelvis in the air and the feet in the floor. Lay the last pose down by gravity on the skin, joints giving way as little as possible, and blend to it during the fall. Ours came from 31 to 35 cm of pelvis height to 13. A much thicker body still sinks in or floats.
- Measure ragdoll bodies from the skin, not from bone lengths.

## Checks

- The figure in extreme poses and in **its own** clips, arm up and full run first, with the inside of surfaces painted red.
- For each part how far it moves away from what lies under it, with clip and frame: everything soft beyond 5 cm is worth a look.
- Colour per bone, to see islands.
- Fist, from both sides; fingers spread wide; wrist bent both ways, looking into the sleeve.

## Still open

Not written up yet, so do not take silence for "no problem": how many samples of a predictor are worth their time; the exact rules by which a loose skirt without a name is found; settings of the springs; four-legged figures (ours is fitted from the shape and refuses a mesh that does not stand on four separate paws); faces.
