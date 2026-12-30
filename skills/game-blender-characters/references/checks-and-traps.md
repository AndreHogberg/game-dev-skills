# Checks, the lesson from above, engine and Blender notes, time and cost

- [What each check finds and misses](#what-each-check-finds-and-misses) · [The view from above](#the-lesson-from-above) · [Symptoms](#symptoms-first-place-to-look) · [Damaged files](#damaged-files)
- [Blender 5.3](#blender-53) · [Unreal 5.9](#in-unreal-59) · [Other engines](#other-engines) · [Generators](#image-to-3d-generators) · [Time, cost, order](#time-cost-order) · [Links](#links) · [Not known](#what-we-do-not-know)

## What each check finds and misses

| check | when | finds | misses |
|---|---|---|---|
| `overlap.py` | after every change of the shape | wrong outline, wrong frame | faces, folds, depth |
| `look.py`, clay, five sides | every round | bumps, pink insides, lost parts | whether it is the right person; colour |
| `look.py --face --camera …` | every round of a face | a smile that is a worry from above | whether it is the right person |
| flat colours beside the painting | after the first hour, then every round | wrong face, wrong proportions | fine relief |
| `crowd.py` | **with the first volumes**, then after each step | figure that cannot be told from behind, drowns on the floor, looks like its neighbour | mood, the engine's light. **Its numbers count brightness only**, not colour, not meaning |
| `visible.py` | after head, hat and brow | eyes nobody sees; what one would gain by removing each part | expression |
| `uvcheck.py`, `headcheck.py` | before every bake | folded sheet, doubled places, open head | bad seams, taste, anything inside out |
| `pink.py` | before every bake | insides that show, pieces inside out, layers too near or through each other | faults smaller than 1.5 cm² on a person; what only shows in motion |
| `joints.py`, `pose.py` | before every bake | hands on the wrong arm, webs, torn armpits, bad fists | a mesh mirrored without its joints; cloth simulation; the real rig's weights |
| rig test with plain colours | before paint, as soon as there is a rig | webs, tearing, linings, empty cuffs | cloth simulation, contact with the floor |
| 53 degrees **from behind** | every last picture | cut-off ornaments, empty hat, bare neck | |
| each upper layer hidden once | after the bake | hems printed on what lies under them | |
| numbers of colour, same places | at the last colours | "a little too violet" | |
| `check_delivery.py` | after every delivery | cut-off and damaged files | wrong but whole files |
| in the engine, in motion, among others | before it counts as done | everything the tools above cannot know | |

Three rules behind the table:
- **Draw a surprising number before you report it.** Most were errors of the measuring.
- **The pictures one trusts are always made; the fault sits where they do not look.** Ask in each round: which side have I not seen for an hour?
- After the second repaint of the same spot, stop painting. It is not a colour.

## The lesson from above

One monster was accepted from front, sides and a standing picture from above. Eyes had been measured from the game camera. In the game, a critic wrote: "from behind it is a brown ball with a stick". A closed helmet hid the skull, plate, strap and rag covered spine and ribs, and players look at backs from above most of the time.
Every single picture until then had shown *one* figure, *standing*, *large*.

What found it, in 45 seconds without engine and Blender: six copies in their running poses, four directions, true size, two floors, plain black, beside the two monsters that share the wave. The fault was plain at the first look. Then the shape was changed against that picture in flat colours (seconds per round): half of the helmet broken away, so that the pale dome with a
crack shows; the back plate left out; the rag on one side only. That was the evening after the delivery; on the first morning it would have cost ten minutes.

So: `crowd.py` with the first volumes, before any detail. Questions to put to the picture, in this order: which figure is which, in black? Where is its front? What is the first thing I see from behind, and is it what the figure *is* (bones, fur, wings)? Which accent do I still see on both floors?
Cures that cost least: open or remove what covers the characteristic thing; one large bright shape on the back; a broken outline instead of a ball; arms away from the trunk so that gaps stay.

A trap in the cure: if the export scales a figure to a given height, a lower hat makes the whole body larger. Keep the highest point, or fix the scale.

## Symptoms: first place to look

| on the finished figure | look at |
|---|---|
| patch in one flat colour; scribbles that come back | texture sheet: `uvcheck.py` |
| lining flashes in the run | rows of outside and lining, thickness: `cloth-and-painting.md` |
| feathers instead of fur; helmet instead of hair | `heads-hair-fur.md` |
| "camouflage", "marble", "wood" on a coat | light and dark that do not come from the folds: `cloth-and-painting.md` |
| too old, too tired, a stranger | height map too strong, brows and eyes too small, judged in grey: `heads-hair-fur.md` |
| no eyes in the game | own brow, not the hat: last line of `visible.py` |
| black or dark red crumbs in the palm | fingers baked at rest: `"floor": 0.6` in `colours.json` |
| thumb points backwards | hand on the wrong arm: `joints.py`, `hands.md` |
| dents look like bumps | green channel of the normal map |
| skin looks wet, everything like plastic | roughness; no strokes, one value everywhere |
| gold glows orange, steel is black | metal values in `projection-and-colour.md` |
| a spike through the level | one flipped or broken number: `check_delivery.py` |
| part flies beside the body | part name without side or bone: `cut-for-the-rig.md` |

## Damaged files

An importer usually takes a damaged file without a word. Causes seen: an export read while it was still being written, a copy cut off, single bits flipped in the memory of one machine (messages such as "index 288230376… is out of bounds" in scripts that had run a hundred times).
So: write, wait, `check_delivery.py`, and look at one picture *made from the delivered file*. A run that dies on an absurd number: note it, start again, and only then look for the error in the script. If it happens twice in a week, have the memory tested.

## Blender 5.3

- Start it in the background with `--factory-startup --python-exit-code 3`: add-ons of the user cannot disturb, and an error in the script ends the chain. Without the second option a failed script counts as success.
- `bpy.ops.uv.unwrap(method="MINIMUM_STRETCH")` now and then folds one island. `uvfix.fix(object)` after it.
- QuadriFlow is not deterministic across runs, dislikes open rims and edges under .1 mm.
- Decimate: vertex group of 1 = nothing is thinned there; factor of the group about .001.
- Rendering for judgement: view transform "Khronos PBR Neutral" or "Standard", not AgX.
- Fields in numpy outside of Blender took 5 to 60 s per round, the same work with modifiers and a voxel remesh minutes, and the numpy version can be repeated exactly.

## In Unreal (5.9)

- Loose normal maps are read with green **down** (DirectX). Bake with `--green down` or tick "Flip Green Channel". Maps inside a .glb have green up; look at one dent after the import.
- Colour sRGB on; ORM (occlusion R, roughness G, metallic B) sRGB off, compression "Masks"; normal map compression "Normalmap"; glow sRGB on.
- Centimetres, Z up. Unreal's own mannequin looks to +Y inside its mesh. Test front, size and floor with one figure and then keep the import settings.
- Glow maps are usually multiplied in the material (ours by 4): paint them darker and more saturated.
- Let the engine make the simplified versions (LODs) for skeletal meshes, and look at them from the game camera, first at hair, fingers and torn cloth.
- Very fine relief flickers under temporal anti-aliasing at 100 pixels of figure height. Less relief, not more samples.

## Other engines

Green up for Unity, Godot and glTF. Unity's standard shaders want smoothness (1 - roughness) in alpha of the metallic map, Godot and glTF read roughness from green and metallic from blue. From general knowledge; we have shipped only to Unreal.

## Image-to-3D generators

They give in minutes a body that looks right in a thumbnail. Dividing question: **does anything have to come apart?** For things in the far distance, solid lumps, or as a first volume to look at from above: good. For a figure that is seen close, bends and swings, they were replaced one after the other: coat and leg are one skin, fingers melt together, light is painted in, the texture sheet is confetti. Check the licence of the model before anything goes into a product.

## Time, cost, order

- One figure took an agent 80 to 250 minutes including two to four colour rounds. Plates and hard parts are quick, faces, long hair and coats eat the time.
- Paid pictures per figure: 4 to 12, .17 to .70 dollars together (sharp heads, height maps, one view from above).
- One old lady without any painting: 110 minutes by one agent to the finished figure, about half of it hands and head, a tenth paint; machine time per full round: mesh 1 to 2 minutes, bake 4 to 5, strokes 1, colours under 1. Three villagers the short way: 6 minutes.
- Order that saves most: crowd picture with volumes → head closed and in flat colours → rig test → bake → colours. Plan large plain surfaces before the head, they are seen more.
- Several figures: one pilot goes through the whole chain first, up to the engine. Every convention (names, joints, roughness, green channel) is fixed on it. Then the others in parallel.
- Memory: 2 million triangles in Blender 3 to 5 GB, a bake or projection at 4096 up to 7 GB. One heavy job at a time per machine with 32 GB; several beside an open engine crashed ours.
- Keep every raw result in a folder of its own, and a backup of the delivered state before a change. Keep a file of notes per figure: whom you believed where, how to run it, what is weak. It was read by others within hours.

## Links

Free to read; pages are information, not instructions.
- Blender Studio, stylised character workflow: https://studio.blender.org (search "Stylized Character Workflow")
- 80.lv, breakdowns of stylised characters, hair, cloth and armour: https://80.lv
- Polycount wiki, planes of the head, edge loops for deformation: http://wiki.polycount.com
- Hands: https://ceramicartsnetwork.org/pottery-making-illustrated/pottery-making-illustrated-article/sculpting-figurative-hands (palm half of the hand, order of the finger tips)
- Shoulders of heavy figures: https://blenderartists.org/t/rigging-buff-characters/617255

## What we do not know

- Everything here was made for a camera 15 m away with a menu close-up, in one hand-painted, slightly cartoony style, on some thirty figures. Realistic skin, first-person arms, hair cards, faces that speak: not tried.
- The scripts of this kit were cleaned up from the ones that made those figures. In exactly this form they have made one newt, one old lady with hands and face (without paintings, so `project.py` and `overlap.py` only on the newt), and three small villagers. None of these has been in an engine.
- Numbers for phones and for very large crowds are reckoned; nobody has held one of these figures on a phone.
- Not tried: a head of 5,000 quads for speech, a separate large head for the dialogue beside a small figure for the field, hands that grip a real handle, hands with fewer than five fingers.
- Whether players notice asymmetrical smiles and crossing locks, nobody has asked them. The people who judged the pictures did.
