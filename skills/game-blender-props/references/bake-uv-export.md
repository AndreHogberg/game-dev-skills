# Texture coordinates, baking, export, and into the engine

- [Which way: with or without a dense model](#which-way)
- [Texture coordinates](#texture-coordinates)
- [Baking](#baking)
- [Export](#export)
- [One sheet for several pieces, levels of detail](#not-in-the-kit)
- [In Unreal](#in-unreal), [In Unity and Godot](#in-unity-and-godot)
- [What each check misses](#what-each-check-misses)

## Which way

**Direct** (`propkit.py`): hard parts with real chamfers, relief and wear by recipe straight into the maps. Minutes per piece, no dense model, everything
can be changed at any time. Good for made things: furniture, machines, crates, houses, tracks, most weapons; for a clean, low-poly or stylised look it
is all you need.

**Over a dense model** (`bake.py maps`): sculpt or carve at 1 to 3 mm, make a light mesh, bring the difference over. Needed for things that
have grown or been carved: rocks, skulls, statues, roots, torn metal. Hours rather than minutes, several GB of memory.

Mix them: a gate with a carved skull is a direct piece with one part from a dense model. Most of *our* pieces went over a dense model, because the style asked
for hand-carved stone and wood; the direct way in this skill is the same way of building with the sculpting left out.

## Texture coordinates

- Unfold as you build: every shape knows how it lies flat. Automatic unwrapping of a finished mesh gave us curled strips, charts of one triangle
  and seams across the front.
- One chart per flat face with its chamfer. Seams where a hard edge is anyway, and *every hard edge needs a seam*, or the normal map
  bleeds round the corner as a dark line.
- **Small end faces are where it goes wrong.** Compare for each face its size on the texture with its size in the world, in both directions, and look at
  everything stretched more than 2 : 1 (`check_glb.py` names the parts). Those are candidates, not faults: on a plain colour nobody sees it, on grain and paint everybody does.
- **Ends: flat or a point?** If the tip stands higher over its ring than .7 of the ring's radius, unroll it together with the body; if it is lower, lay it flat as a disc. A long point laid down as a disc is squeezed into
  a small ring, and the paint streaks at 3 : 1.
- **Turned bodies lie like the paper round a cone**, as a piece of a ring. A strip that takes the true width in every row shears towards both of its ends wherever the radius changes quickly, at every chamfer: a quarter of a
  small pot and 40 % of a bowl were stretched beyond 2.5 : 1 that way in this kit, now it is nothing. Narrow rims are rolled off as strips, only real discs are laid flat, long strips are cut so that they pack.
- **Look at how full the sheet is.** Under 60 % something is wrong for boxes and boards; round things end between 45 and 70 % and nothing is wrong. With one of our boards it was 18 %: a long chamfer had been unrolled round the corner and
  stuck out at an angle, half a metre wide. Laid along the longest common edge first, the same board got twice the texels.
- Straighten strips (rims, hoops, bands) so that they run along the pixels: fine lines stay clean and packing gets better.
- Folds must be judged on triangles. A bent four-sided face can have the right area as a whole and still be folded in one half.
- Distance between charts: 8 texels for 2048, 16 for 4096. Then spread the paint outwards over all of the empty area; otherwise the background seeps in on
  small mip levels, as thin bright lines that are seen only from a distance.
- Copies and mirrored halves may share a place. Move them by exactly one tile (u + 1) while baking, then back.

## Baking

`bake.py maps` works part by part. The rules in it come from faults we had:

1. **Pairs by name.** The light "door" takes only from the dense "door" and "door__something". Without that, the neighbour's surface gets into the map wherever
   parts touch.
2. **First hit from outside that looks the same way.** Rays from inside meet the back of thin plates.
3. **Distance per part.** 1 to 2 cm for hard things of a metre, less than half the smallest gap. Too large: ghosts of the opposite side; too small: holes at bulges.
4. **Occlusion with everything present**, but with groups that do not see each other, for parts that will move (`--apart`).
5. **Rays along averaged normals** leave no gaps at hard edges but bend relief on wide flat faces; add an edge loop near the border, or `--rays face`.
6. **Look at the misses, and at the number of parts.** .08 % missed texels hid that half of the parts had never been loaded. The script prints both, and names the parts
   that no ray has met.
7. The dense model may contain finer noise than a texel: soften it before the bake or use `--over 2`, otherwise the map glitters.

One heavy bake at a time. Several big jobs beside an open engine filled the memory of our machine, and it crashed.
On our machine the graphics card was slower than the processor for these bakes (many small jobs); try both once.

## Export

- One mesh, one material, one set of coordinates for a single prop; named meshes for sets that are placed apart.
- Apply all transforms. Scale 1, metres, pivot where the convention wants it.
- **Write to a temporary name, or write the small .json last**, and let the importer wait for the .json. Otherwise it takes half a file.
- **Open what you have written**: `check_glb.py` reads the file from the disk, not from memory. We had a file with a wrong byte that every program opened without a word.
- Never overwrite the version that is in the game before the new one has been seen beside it. Keep the last good one in a folder of its own.
- Keep the pivot, front and footprint of a piece that is replaced, or every place in the level is wrong.

| | Normal map, green | Occlusion, roughness, metal |
|---|---|---|
| glTF, Blender, Godot, Unity | up (OpenGL) | one picture: R occlusion, G roughness, B metal (Unity's HDRP and URP want another order) |
| Unreal, DirectX tools | down | the same order, as a mask, sRGB off |

Wrong green looks *almost* right: lit from the left all is well, from above every dent becomes a bump. Test it with a rivet under a lamp from above.

## Not in the kit

There is no tool here for either of these. The ways below are how we would do it; only what is marked was done.

- **Several small pieces on one sheet** saves memory and draw calls, most of all in Unity and on phones. Build them in *one* description, a metre apart, so that they are packed and painted together. Then take the
  .glb into Blender, select each piece, separate it, put its origin where the pivot belongs and export them one by one with the common pictures (not tried).
- **Levels of detail** share the texture of the full piece, so reduce the *finished* mesh, which keeps its coordinates: Blender's Decimate modifier (collapse) to a half and a fifth. Look at each in grey at the
  distance where it takes over. Drop small parts by name first (rivets, keys, letters), that is the cheapest reduction and the cleanest (not tried with this kit). Unreal and Godot make levels themselves at import, and Unity takes
  the meshes in a LOD Group (from their documentation). With virtual geometry (Nanite) you need none, that is how our pieces run.

## In Unreal

Seen with version 5.9. Check it when yours is another one.

- We imported the mesh and the pictures separately and set the pictures by script: normal map `TC_NORMALMAP`, sRGB off, `flip_green_channel` on when green points
  up; ORM `TC_MASKS`, sRGB off (read as colour, the roughness is wrong and everything shines); colour and glow sRGB on. What the stock glTF import does with the green
  channel we have not tested: check with the rivet under a lamp.
- Axes: import one test piece with a clear front (an arrow) before the first real one, see where it looks, and decide once whether the *importer* or the *placing* turns it.
- Rotators: at a pitch of 90 degrees roll and yaw turn round the same axis. Our ivy looked into the wall because of that. Turn wall pieces by pitch 90 minus
  the tilt, or give the piece the right axes in the first place.
- Nanite for static pieces with many triangles; not for transparent things, and check foliage with moving vertices separately.
- Simple collision by hand (boxes, capsules). Collision made from the full mesh lets players hang on ornaments.
- Tint per copy: *Per Instance Random* or custom data of an instanced mesh. If you use vertex colours, check after the import that they are still there.
- Glow: multiply the map in the material. For embers in a dark level a factor of 4 was a good start; it depends on your exposure.

## In Unity and Godot

We have not tried these ourselves. Known from their documentation: both want green up and read glTF (Unity through the package glTFast).

- Unity's own Lit shaders want another picture than glTF: metal in R, occlusion in G, *smoothness* in A. `scripts/unity_masks.py` makes it from `_ORM.png`; one picture serves URP (Metallic Map and Occlusion Map) and HDRP (Mask Map).
  sRGB off for it and for the normal map.
- Import one piece with a clear front and a clear long side first, and see where both look. Do this before you place a row.
- Shiny things need something to mirror: a reflection probe or a bright sky.
- Collision by hand (box, capsule, cylinder), not from the mesh.

## What each check misses

| Check | Finds | Does not find |
|---|---|---|
| `check_glb.py` | holes, turned faces, folds, stretch, floating parts, damaged files, wrong size | wrong shape, paint in the wrong place, ugly |
| Clay picture (row 2) | lost parts, bad bevels, noise in the normals | colour, stretch |
| Game size (row 3) | too much detail, bad outline, repetition | faults that show in the menu's close-up |
| Outline over the concept | wrong proportions | everything inside the outline |
| Picture beside the concept | wrong colours and mood | the sides the concept does not show |
| In the engine, in motion | flicker, wrong green, wrong scale, too bright | nothing replaces it |
