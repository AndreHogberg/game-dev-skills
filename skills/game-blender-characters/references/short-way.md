# The short way: small figures without sculpt and bake

For figures that are never seen large: villagers, crowds, background, low-poly games on phones. Up to about 3,000 triangles, one tiny texture for all of them. No Blender, no paintings, no unwrapping.

![three villagers built this way, 2,000 triangles each](../scripts/example/villagers.jpg)

    python example/villager.py out                                                          three figures from one body
    python palette.py out/farmer.glb out/baker.glb out/porter.glb --out final/village       colour and shading, one 128 px texture
    python crowd.py crowd.png final/village_*.glb --camera 45,16,35,1080                    who is who, also in black
    python pose.py out/farmer.glb poses --pic poses.png                                     step, arms up, wave
    python pink.py out/farmer.glb                                                           nothing inside out, nothing through each other

Tried once, on exactly these three: from an empty file to pictures in poses and in the crowd in three rounds and **six minutes of an agent**; one figure the long way took the same agent two hours. 1,968 to 1,998 triangles, 12 to 13 parts, 29 joints.

## Is it the right way?

- Largest picture ever smaller than about 150 pixels: yes.
- A dialogue, a shop or a menu that shows the head: no, at least not for that head. See "Small in the field, large in the dialogue" in SKILL.md.
- Many figures, one afternoon: yes, and plan the *differences* before the body.

## Order

1. **Who is who?** One line per person: what is on the head, what is on the back or in the hand, one colour patch that is also there from behind. Hats, bundles, trays, bellies and height tell people apart from above; faces, buttons and patterns do not.
2. **One body** as a table of rings: height, half width, half depth. Joints as a second table; every limb is built from its joints, so moving a joint moves the limb. Exchange head, hat, colours, load; scale the table for child and giant.
3. `crowd.py` at once, still in plain colours. Then faces, straps, bows.
4. `pose.py`, `pink.py`, `visible.py --what dark` (the eyes are made of a material of that name).
5. `palette.py`, crowd picture again, on your floors.

## How the mesh is laid

- **Rings.** 12 points round trunk and head, 8 round limbs, 5 round a thumb. Three rings at elbow, knee and wrist, close together; one or two in between. `cage.py` makes ring, loft, cap and dome.
- **Every limb is a tube of its own whose end sits 2 to 3 cm inside the trunk.** Nothing is welded, so nothing tears: in the step the trunk stretches 1.06, with both arms straight up 1.2. At 100 pixels nobody sees the join. The elbow pays for it (up to 3.0 with the arms up), and one does not see that either.
- **Round the shoulder first**: the first ring of the arm narrow, the second one full. A tube that starts with its full width looks screwed on.
- **Eyes, brows, cheeks are flat drops of 8 triangles** whose rim sinks 4 mm into the skin. No back needed, no gap from the side. An eye of 3.4 × 5.2 cm is four pixels high: that is all the face the field needs. Mouth: a thin tube, thinner at its ends.
- Hair is a shell over the head whose lower edge is a list of heights, high in front, low behind.
- **Hats are pushed back.** The straw hat, level, hid both eyes from 45 degrees above. Turned back by 17 degrees and with a brim an eighth shorter: 80 % seen. The peak of the cap was cut by a third and turned up: 42 % became 87.
- Straps lie flat only when you say at each point which way their flat side looks (up on the shoulder, back behind).
- Beards need a moustache, or they read as a scarf before the mouth.
- Where the 2,000 go: head 320 to 370 with face, each leg 190, each arm 140, each hand 120, trunk 190, hair 110, hat 120 to 170. Hands are the first place to save.

## Colour from one small picture

`palette.py` gives every colour of all figures one column of a 128 px picture, dark below, light above, and lays every corner of the mesh on to its column at the height of its light: sky it sees, light from above, darkness near other bodies and the ground. That replaces the bake.

- One material for the whole village: the engine can draw all of them together. New colours for the evening or the winter: another picture, same models.
- Light lives in the corners. A large flat triangle has no shadow in its middle; where one is missed (under a belt, in an armpit), add a row of points.
- In the engine: linear filter, **no mipmaps, no compression**, or neighbouring colours run into each other. `uvcheck.py` says "clean" and means nothing: every triangle is a line on the sheet, and lines have no area.
- Vertex colours would do the same without a texture, if your engine's standard material shows them. Many do not without a change.

## What is still weak in the example

In black, baker and porter are hard to tell apart from the front: the bundle only shows from the side. A tray or a staff *in front* would have to do that. All three have the same height and belly; a real village needs that too. Nobody has walked them in an engine.
