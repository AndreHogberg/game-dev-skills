# Foliage, cloth, crowds, effect meshes

Four kinds of thin or many things. What they have in common: the usual answer is a square card with transparency, and it is
usually the wrong one.

## Why geometry instead of transparency

A transparent texel costs nearly as much as a visible one, and cards lie over each other: ten layers of grass are ten times the
work for the same pixel. Hard-cut transparency flickers with temporal smoothing, soft transparency sorts wrongly and takes no proper
shadow. Triangles that follow the outline have none of these faults. Cards remain right for far trees and for real glass, smoke and gauze.

Take the picture with its outline apart with `scripts/cutout.py`. In our set a leaf needed 9 to 16 triangles, the empty share fell from
50 to 23 %, and at most .6 % of the paint was cut off. Let the colour run on beyond the outline, otherwise small mip levels show a pale rim.

## Grass and leaves

- **A tuft is made of blades, not of cards.** Long blades 7 triangles, middle ones 5, short ones 3; 275 to 600 triangles per tuft.
  Blades start 1 cm below the ground, lean outwards, no two of the same length, tips bend over by their own weight.
- Three to five tufts of clearly different size and outline (one tall, one wide, one thin, one broken), not five variations of the same.
- Normals: point them mostly upwards (mix a third to two thirds of straight up into the face normal). Otherwise every blade has its own light and
  the meadow glitters.
- **Wind** needs one number per vertex: how far it may move, 0 at the root and 1 at the tip, in the vertex colour's alpha. A second one (red:
  random per blade) puts them out of step.
- Leaves on the ground: small drifts of 4 to 15 with a heap, single ones between, a third turned over, each resting on its lowest corner. Fold
  along the midrib by 10 to 40 %, curl at the tip. Flat leaves look like confetti.
- Ivy climbs on real stems: grow the stem first (random walk with a pull upwards, two or three orders of branches), then leaves alternately left
  and right, smaller towards the tip, laid like shingles from top to bottom. 1,200 triangles for 1.3 m. Cut off stems that run on beyond the last leaf.
- Darker and duller than you think. Ground plants are the stage and not the play.

## Cloth: banners, awnings, tents, sails

- Build it as **one function of two numbers** (along, across) that gives a point in space (`solids.sheet`). Everything on top, hems, patches,
  emblems, seams, is laid on the *same* function with a small distance. Then nothing floats when you change the folds.
- Folds are few, broad, and run towards the points where the cloth is held. Folds made of noise look like bark. Give the cloth 10 to 20 %
  more length than the distance between its ropes, so that it can hang.
- A simulation is good for how it hangs, if you hold it exactly where the ropes are; freeze one moment and build the game mesh on it.
- Tears and frayed ends are geometry. 900 to 1,500 triangles are enough for a large torn banner.
- Thickness: back and rim of their own (3 to 5 cm for heavy cloth from 15 m). This also ends all trouble with two-sided light.
- Movement in the engine: vertex shader with the looseness in the vertex colour's alpha, 0 at every rope and pole.
- Many colours of one banner: a second small colour sheet or a dye mask, not a second mesh. Banners one step dirtier than new ones looked right with us.

## Crowds

For people who stand and watch, 15 m and further from the camera:

- 6 to 8 different figures, each some 50 times, up to 6,000 triangles.
- No bones. Two or three poses as morph targets or as positions in a texture, mixed by the vertex shader with a random phase per copy: idle, arms on
  the way up, arms up. Put one pose *on the arc* between down and up, or the arms shrink on their way.
- Outline from above decides: hats, hoods, shoulders, a child on somebody's arm. Faces do not exist at this size.
- Dyeing: paint clothes neutral grey at 60 to 70 % lightness, masks for up to three cloths in the vertex colours, colours per copy from a list
  that the art bible allows. Free random colours give a children's party.
- Keep the crowd duller, darker and less contrasty than the play. Roughness .75 to .95, no shine.
- Pay attention to hands: at the same height in 40 copies they form a visible line. Vary the sizes a little.

## Meshes for effects

Shards, blades of air, rings, shells round a hit, falling stones. The effect artist needs them small, clean and with numbers inside.

- Ask first: axes and unit (engine units, +X = direction of flight), where the pivot is (centre, or foot), how long it is seen, from which side.
  An effect is seen for a quarter of a second, so 50 to 2,400 triangles are enough. Our first versions had up to 7,700, and nobody could see the difference.
- Vertex colours carry the drawing, no texture needed: R = painted light, G = bright edges, B = how much it glows. The effect artist colours it per case.
- Broken plates round a glowing core read better than one smooth shell. A single curved flap looked like an onion skin.
- It must look right from *every* side, because the game turns it. Make a sheet with eight directions.
- UV of a trail or ring runs once along the length (0 to 1), so that a noise can travel along it.
- Closed bodies with clean normals, no open rims, for effects are often drawn additively and show every double face.
