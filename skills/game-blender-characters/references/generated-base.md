# A base mesh from a generator, the rest by hand

Contents: when · the drawings decide · settings that worked · choosing · what always has to be repaired · checks

This skill builds figures by script. There is a third way: a picture-to-3D service delivers the **base**, and cutting, painting, weights and hands stay your work. We made two ordinary hooded people that way after sixteen figures by script, with one service (its models of late 2026; ten models, so hints and not proofs). The owner liked the figures, and the first words were about a shoulder, which was our rig and not the base.

## When

| Take the generator for | Stay with the script for |
|---|---|
| people in clothes, soft folds, faces from a good drawing | everything hard and exact: armour plates, weapons, things that repeat |
| figures without a counterpart that has to match to the centimetre | families that share one skeleton cut, creatures with odd joints |
| an owner who has a subscription and wants it | a crowd of small villagers: the short way is quicker |

Ask first whether figures from a generator are allowed in this project, who owns them under the plan that is paid for, and whether models are public by default. Never put names or the title of the game into the upload.

## The drawings decide

- **Front, back and at least one side**, same scale, flat light, plain grey ground, A-pose, hands clear of the body, fingers spread a little. What no picture shows is invented.
- Know which way the "left" picture has to look. In ours the nose points to the left edge. Swapped, one gets a second face at the back of the head.
- **Hands are the weak point.** Four of ten models had six fingers or a stray loop. Our side view showed the *back* of the hand, as the front view did; the runs that used that picture had six digits, the ones without it five. If two views tell different things about a hand, leave one out.
- No highlights and no outline in the drawing for the model; both end up in the colour. Draw a second, flat version if the style has ink.

## Settings that worked

- The variant that makes a clean mesh of quads (some 25,000), **not** the one with the most beautiful fused shell of 350,000 triangles. The fused one is good as a source for baking and for the head, never for bending.
- High number of faces: at 5,000 triangles straps melt together and joints get ragged.
- Mesh first, without texture, several tries; texture only for the winner, as flat light as the service offers. The same settings give another model every time: of two tries of ours that differed only in the number of faces, one was thrown away and the other was the best of all.
- Turning the fused model into quads afterwards was clearly worse than asking for quads at once.
- Its automatic skeleton: no. Unknown number of bones, own rest pose, and your clips do not fit. Weight it on your skeleton.
- Upscaling the texture repaints eyes and lips.

## Choosing

Ten minutes for each try, in this order, stop at the first no: count the fingers, both hands. Eyes there? Number of separate pieces (clothes as pieces of their own are a gift, 30 to 60 are normal)? Hood, cape, mantle right from behind? Then beside the drawing, same size, from the camera of the game.

Plan three tries for one figure, and count what they cost before you begin; the service may not tell.

## What always has to be repaired

1. **Single sheets:** capes and hoods come without an inside. Give them thickness or a second layer, with a colour of its own.
2. Crumbs, and pieces inside the body that will show as soon as something bends.
3. Edges that belong to three faces: weld by distance, then look for what is left, *before* weighting.
4. **The paint.** Weak in eyes, inside of sleeves, soles, under the hood. We laid our own drawings on the mesh from four sides, painted the seams, and used the delivered colour only to fill gaps.
5. Stiff pieces that cross a joint (a gauntlet over the elbow): shorten them now.
6. Scale, axis, zero point: ours came 1 unit high and looked along +X.
7. Asymmetry that nobody wanted: compare left and right in the rest pose. The shoulders above all.

Then on with step 6 of the main page (the rig test with plain colours), as for any other figure.

## Checks

`uvcheck.py`, `headcheck.py`, `pink.py` and `pose.py` work on these meshes as well. After them the page `references/natural-and-fast.md` of the skill `game-rigging-animation`: a good base with a bad shoulder is a bad figure.
