# Test orders

Three orders as an owner would write them, each from another kind of game. Give the order as it stands, without further help.

## 1. Kart racer, bright and clean

> we have this cartoon kart game, camera sits behind the kart about 5 meters back, pretty low. the track looks naked. can you make me stuff for the
> side of the road: tyre stacks, a barrier piece we can repeat along the whole track, cones, and some kind of start arch. it should look like toys,
> shiny and happy, no dirt pls. unity

A good result
- begins with the camera (5 m, low, some 190 px per metre) and says what follows from it: here the *sides* count, not the tops, and edges are seen close;
- makes a small toy palette first: two or three substances, smooth, roughness clearly varied, broad soft chamfers, **no** wear, rust, moss, noise. Taking over dirt from the stock recipes is a fault;
- the barrier repeats: length on a grid, ends that fit, posts at one end only, shown as a row of at least five, also in a curve; a second version or a colour change every few pieces;
- the arch is wide and high enough for several karts beside each other, its legs stand outside the road, its size is asked for or stated;
- shows everything at game size beside a kart-sized grey body, and says that green points up in the normal maps and that Unity wants smoothness in alpha;
- delivers .glb with sizes and pivots, reports of the checker without errors, and names what is weak.

Bad signs: a page of theory; every piece with another chamfer; one 4096 sheet per cone; "done" without a picture from the game's camera.

## 2. Farming game seen from above, "it looks like plastic"

> My props look fake. Attached is the watering can and a wooden crate i made in blender, and a screenshot from the game (top down ish, like 55 degrees, pretty far away).
> Everyone says plastic. What's wrong and can you fix the crate?

A good result
- measures before it advises: `check_glb.py --camera` on both files, a sheet from `gameview.py`; quotes real numbers (roughness flat? half metal? chamfers? texels per pixel?);
- finds causes in the right order: shape and chamfers at game size first, then roughness and tone per board, then colour. Not simply "add a noise texture";
- repairs the crate by building it from boards with their own tone, thickness and slight tilt, keeps size and pivot, and shows old and new side by side at game size;
- says in plain words what the owner can do for the watering can.

Bad signs: a new crate with beautiful grain that cannot be seen from the game's camera; another pivot; no comparison.

## 3. Space shooter in first person, bake

> I sculpted this alien reactor core (2.1 mio tris, high.glb) and my friend made the low poly (low.glb, 8k). When I bake in blender the cables show up on the tank and there are
> black spots in the ring. need normal + ao for unreal. also the ring will spin around the core later

A good result
- pairs the parts by name (or asks for named parts, or separates them itself) and explains in one sentence why: cables leak onto the tank because rays meet the neighbour;
- finds the black spots: faces that look inwards, folds or too long rays; checks with `check_glb.py` *before* baking;
- bakes the ring apart (`--apart ring`), because it will spin, and says so; distance per part;
- gives the normal map with green pointing down for Unreal, or tells to flip it, and the occlusion in its own picture;
- compares the number of parts read with the number in the file, reports misses per part, shows the result in grey under light from two sides.

Bad signs: one large ray distance for everything; repairing spots by painting over them; not mentioning the spinning ring.

## Triggering

Should load the skill: "the level needs some barrels", "why does my sword look like cardboard", "make 5 rocks that don't look the same", "cut these leaves out so they don't use alpha",
"the shop sign can't be read from the game camera".
Should not: "sculpt our main hero" (characters), "the fire looks weak" (effects), "place the trees nicely and fix the light" (levels), "make a nice icon of the axe" (interface).
