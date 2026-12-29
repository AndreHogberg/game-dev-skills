# Traps: symptom, cause, cure

All of these happened to us. Search here first when something looks odd.

## Shape

| Symptom | Cause | Cure |
|---|---|---|
| Looks rich in the preview, grey porridge in the game | judged close up, detail copied from a large concept picture | judge at game size, 1 : 1, beside a figure, before any texture |
| A face or skull is a pale egg from above | modelled for the view from the front | tip it back by the camera angle minus 10, brow out, eye holes larger and darker |
| Looks like plastic although the texture is good | too smooth and even, chamfers all alike, large faces without any break | one seam or break per large face, chamfers of different width, tone per part |
| Stones melt into spikes, wavy edges | the merged model was reduced as a whole | reduce every body on its own, then join |
| A splintered board or old shield keeps 10,000 triangles and more after reduction | joints and splinters fall into tiny pieces that cannot be reduced | build the light mesh anew: a plain body with the same broken outline (60 to 520 triangles), splinters come from the bake |
| A shovel, a crow, a sack hovers by some millimetres | seated by eye | lowest point measured and set into the ground; `check_glb.py` lists floating shells |
| A dark stripe in a blind window, a splinter below a beam | core bodies run on beyond their place | list every body that leaves its intended box; ask the mesh what is there before you rebuild on a guess |
| Hollow filled in after making the light mesh | convex hull of something that is not convex | cut the body in two, or reduce it normally |
| Rounded pieces have flat, dark ends | end caps share normals with the sides | hard edge and seam at the cap |
| A wall is calm from the front and flickers along its length | the small light edges of many niches lie one behind the other in perspective | judge walls and rows from the side too, see below |
| A sign over the road shows its underside or its top edge | tilted by the angle of the camera instead of the way from the camera to the sign | the formula in shape-and-camera.md |
| Cloth looks like bark | folds made of noise | few broad folds that run to the points where it is held |

## Texture

| Symptom | Cause | Cure |
|---|---|---|
| Streaks and zigzag smears on small faces | paint laid on from a direction that sees the face edge-on | unroll points together with their body; take the paint from a clean neighbour or a patch; go through the faces stretched over 2 : 1 and look, not all of them show it |
| Rims of discs (pommels, shield bosses, lids) smeared, checker says up to half of the chart is folded | the disc was laid flat as a whole, and its narrow rim stands across that plane: no area | roll the rim off as a strip of its own (`solids.lathe` does) |
| Paint runs askew towards the seam of a turned body | the strip was given the true width in every row, so it shears at chamfers | lay it like the paper round a cone, or give it one width (`solids.lathe` and `tube` do) |
| Light and dark patches on a ledge or roof, not stretched at all | a top carries the painting of a front | new stone for the tops, cut from the original painting; see "Repairing smears" in materials.md |
| Bright stripe along a rim or ledge | the face lies on the painted highlight line of the concept | move it to a calm place in the painting |
| Rivets or cracks twice | painted and modelled, some millimetres apart | model exactly over the painted ones, or paint them out |
| Dark leather grey, red turns pink in the engine | white reflection counted twice | subtract .022 (linear) from the base colour of non-metals |
| Pattern looks like faces and diamonds | mirrored round the shaft | unroll by arc length, one strip once round |
| Square blocks in rust, dirt or noise | noise on an upright grid | turn the grid (the kit does), or shift the noise by a second noise |
| Fine bright lines at the seams, only from afar | background seeps in on small mip levels | spread the paint over all of the empty area |
| Black spots after the bake | folded or inner faces look the wrong way | drop hidden faces, check normals against faces |
| Dents look like bumps under light from above | green channel the wrong way round | see the table in bake-uv-export.md |
| Metal looks like grey plastic | metal at .3 to .7 | 0 or 1; look at `check_glb.py`, "half metal" |
| Iron glows orange where no fire is | warm light painted into the colour | only the source glows, light belongs to the level |

## Tools and files

| Symptom | Cause | Cure |
|---|---|---|
| Half of the ornament is gone, all numbers fine | a loader stopped at part 98 | compare the number of parts with the number in the file; clay picture before every delivery |
| Two pictures laid over each other are 160 px apart | automatic alignment found a wrong optimum and reported success | limit the shift, look at the overlay |
| A repaired fault comes back | a new bake from the old source | repair the source; or write the repair as a step that always runs |
| Importer shows an old or half file | it read while you were writing | write the .json last, importer waits for it |
| A file is damaged, but opens | disk or memory fault | check sums of the PNG (`check_glb.py` does), open every delivered file again |
| Machine stands still or restarts | several heavy bakes at once | one at a time, watch the free memory |
| Someone else's test folder is gone | clearing a folder in a shared place because its name seemed one's own | a new folder with a unique name per task; look inside before clearing |
| A finished folder is half empty, the importer fails | the script cleared the old folder and stopped at a file that somebody was reading | rename whole folders: new one beside, old one away, new one in. The function `swap` in plants-cloth-and-kits.md does it |
| The piece looks into the wall | roll at pitch 90 turns round the vertical | see "In Unreal" |

## A wall that flickers along its length

Measure it: spread of the lightness (Lab L) between foot and coping, in the game picture. One of ours had 19, as lively as the figure in front of it (20), on a ground with 6. First render it in *one flat colour*: 13 of
the 19 came from the shape alone, so darker paint could never have cured it. Then darken the lit tops, lighten the shaded sides and soften the broad light edges, but keep lines finer than about 4 texels, or the stones look
out of focus. That brought it to about 11 (measured in Blender, not yet seen in the engine).

## Work

- **A number that is nearly perfect stops telling anything.** At 99 % overlap with the concept, use your eyes.
- **Rebuilding on a guess** costs more than asking the mesh: colour the bodies by number, render once, and you know which one it is.
- **A second improvement round on a piece that already works at game size** is mostly wasted. Take the next piece; the weakest one in the
  picture sets the level.
- **The old version is better in one respect more often than you think.** Always compare new and old side by side in the same light before you replace it.
