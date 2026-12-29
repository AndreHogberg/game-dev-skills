# Weapons and other things that are held

Read this for swords, staffs, guns, tools, shields, also for a paddle, a broom or a microphone.

## Axes and pivot, agreed once for all

Fix one convention with whoever rigs the hands, before the first piece, and write it into the first line of every order. Ours:

- origin = middle of the grip, exactly in the axis of the handle;
- +Z = along the shaft to the tip (or muzzle), +X = cutting edge or main side, front face = -Y, metres;
- shields and bucklers: origin at the hand grip, face to -Y; bows: origin at the grip, string to +X or -X, but the same for all.

Two-handed things carry a second socket for the other hand; guns also one for the muzzle, one for the shell; torches one for the
flame. Sockets go into the .json (`p.socket("muzzle", (0, 0, .62))`), so nobody has to guess them from the mesh.

A wrong direction of the edge cannot be seen in a picture of the weapon alone. Look at it in the hand, in the middle of a blow.

## Thickness of the grip

A hand closes round 3.5 to 6 cm. Stylised hands are bigger, but 8 cm is the end; for a giant take 13. Concept pictures
paint handles 11 to 17 cm thick because it looks strong: do not believe them there. `check_glb.py --grip` measures.
Keep about 10 cm on each side of the middle of each hand free of ornament, or fingers sink into it.
Slim the handle *after* the sculpting, by a smooth function of the height: ornament, relief and paint then follow by themselves.

## Size

Real sizes look like toothpicks from above. For a camera at 15 m a good start is (by eye, not measured): blades 1.3 to 1.6 times
as wide as real ones, heads of hammers and axes 1.5 to 2 times, total length nearly real, since long things poke into neighbours and walls. Look at the weapon in the hand
of its bearer at game size: can you say in one second which weapon it is?

## Shape

- Blades: a flat hexagon or diamond as cross-section, edge 1 to 2 mm wide instead of a knife line, thickest part 2 to
  4 cm. A blade without thickness vanishes when it is seen from the edge.
- Tell the weapons of a set apart by the *outline of the upper third*. That is the part above the hand.
- Relief from a single front picture: model the outline, a table of thickness (how thick at which place), then raised parts
  one by one. Rays for the bake go straight along the view of the picture (`bake.py --rays 0,-1,0`), so paint and
  relief stay on top of each other.
- Test points against outlines with an exact test (winding number), not by looking up a pixel in a mask. The pixel test lost 303 of
  4,458 points along the edges and made ragged outlines.
- Front and back may be mirrored, which halves the texture. Exceptions: shields, crossbows, lanterns, anything with writing.

## Wrappings and bands

- Leather wraps and ornament bands round a shaft: unroll by *arc length* and lay a strip of paint round it once. Mirrored quarters are quick, but
  the eye finds the symmetry at once: patterns turn into faces and diamonds.
- Lay each band flat beside the object in texture space and bend it round the shaft in the mesh. Then it can be painted straight.
- Metal rings that sit on a handle: 3 to 5 mm above the leather, sunk 2 mm into it with their back side. A plate that is thinner than
  4 mm flickers against its neighbour from a distance.

## Numbers

Up to 12,000 triangles for a hero's weapon that is also shown in menus, 2,000 to 4,000 for weapons of ordinary enemies.
One 2048 sheet gave a sword of 1 m about 2,900 texels per metre: 27 per pixel at 15 m, so only a menu that shows it large needs that much. For weapons that are
never shown close, 1024 or 512 will do.

## Checks that found something

1. `gameview.py weapon.glb --turn 0,60,0 --no-floor`, and the same with 0,0,90: seen from the edge.
2. Clay picture (row 2) before *every* delivery. A script of ours loaded only parts 0 to 98 of a weapon with 199 parts; the missing part of
   texels was .08 %, so no number showed it. In clay half the ornament was gone.
3. Outline over the concept picture: overlap. Above 98 % the number says nothing any more, then only the eye helps.
4. In the hand, in the idle pose and in the middle of the swing, from the game camera.
5. **How deep it goes into the body**, in some 40 moments of each clip. The usual test (nearest point of the skin, which side of its normal?) fails on clothes, because they are open shells: a thing 4 cm deep still
   counted as free. Decide "inside" by the winding number over all triangles, then measure the way out to the nearest skin. That number is how far the arm has to give way.
   Body, hand and thing must stand in the same axes with nothing mirrored: the determinant of the hand's matrix is +1, and a .glb is read as (x, -z, y). Try it first with something that has a clear left and right. One mirrored
   axis made all of our earlier numbers worthless, and they had looked perfectly reasonable.
