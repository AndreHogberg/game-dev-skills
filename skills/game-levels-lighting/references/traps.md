# Traps: symptom, cause, cure

"Not proven" means: the cure helped, the cause is a guess.

## Reading the picture

| Symptom | Cause | Cure |
|---|---|---|
| Dark hero invisible, more light does not help | fill lifts both | floor lighter and greyer; a light for the floor only; `light.md` 1 |
| Outline got worse after "helping" with an edge light | bright edge on a light floor | edge off, or only against dark backgrounds; measure |
| Hero fine in all chosen views, lost in corners | views chosen by beauty | 20 spread places, worst first |
| Figure floats | no contact, shadow straight behind it or washed out by the pool of light | contact spot; key from the side; pool from the same direction as the key and shadowed |
| Feet cut off | sand or stones above the walking plane | lower the ground, never raise the figures |
| Everything equally interesting | every piece was finished with the same love | duller, larger shapes at the rim (by night also darker); loose things near the floor's lightness |
| Moss, leaves or bones look like loot or enemies | reserved colour or lightness used | within 10 L of the floor, half the saturation |
| Popcorn on steps, stars in the grass | many small light spots under 6 px | fewer, thicker, darker; one clear light point |
| Red gate light, red cape, no hero | motive light in the hero's colour | other colour, or smaller pool, or a light floor there |
| Road or path clear in colour, gone in a grey picture | way and ground are equally light | make the way 20 steps darker or lighter; `way.md` |
| Nobody sees the next bend, whatever is painted on the road | the camera is low: two seconds ahead the road is a stripe of a few lines | things that stand up on the outer side; `way.py plan` |
| Players look or steer to the wrong side | a bright gap, another piece of the way or a landmark on the wrong side | take it away or move it; go through all places with this one question |
| Red and white signs, in grey only the white is there | the red is as light as the trees behind it | every sign has a light and a dark part; a row, not a single one |
| Friendly day, but a dark wall stands round it | rule for night and for cameras from above used by day | distance lighter and duller |
| Numbers perfect, place empty | squint and outline test ask about the figure only; an empty floor is the best background | ask `way.py`, and look |
| Picture is blue porridge | coloured key plus blue fog plus blue grading | nearly neutral key; night by sky and contrast |

## Ground

| Symptom | Cause | Cure |
|---|---|---|
| Saw teeth or wrong stones along inlays | numbers per stone were interpolated | read unfiltered or mix results |
| White triangles or hair on slopes | texture from above on steep faces | side projection beyond 50 degrees, away from paving |
| Dark or glowing dots on edges of all things | wrong texture detail level chosen across triangle borders in the shader | give exact derivatives (`unreal.md`) |
| Puddle like paper, film, shadow | see `ground.md` | blurred sky, half brightness, hollow, wet rim |
| Straight dark wedge beside a relief mark, only in the running game | shadow page drawn from the coarse mesh while the fine one was loading, then cached (not proven) | ground casts no shadow |
| Soil ends like cut paper at stones | transition too narrow | 3 to 4 cm of height for the change |
| Half as many bones look like more death | even scattering | groups at places with a reason |

## Things

| Symptom | Cause | Cure |
|---|---|---|
| Ring or blood climbs up a pillar | projected decals hit everything in their box | no decals on things taller than knee height |
| Coloured patch inside a see-through (dithered) thing beside a figure | a decal that takes its line width from screen derivatives (`fwidth`, `ddx`): depth jumps from pixel to pixel there and the line becomes as wide as the decal | clamp the width, for us `clamp(fwidth(r) * 1.25, 0.03, 0.08)` of the radius; switching decals off for tall things did *not* cure it |
| Glow hangs in the air where a lamp faded out | emission is not part of the fade | multiply glow by the same share |
| Rack, shelf, sign never seen | stands behind something as the camera sees it | camera side, or beside |
| Tops of skulls, backs of heads at the lower edge | steeper angle there | turn or tip by position |
| Zebra steps, stripes on treads | highlight for a vertical face painted onto a horizontal one | in the texture; look at the raw colour on the upward faces before touching the light |
| Two equal faces side by side in the crowd | random deal | `spread.py` |
| Torn far figures, smeared movement in the crowd | virtual geometry with movement in the vertex shader | ordinary instances for them |
| Black patch in the middle without cause | tall rock outside the picture | no shadow for it |
| Wood behind a lamp is gold | light 0.5 m from the surface | 0.8 to 1 m, larger source |
| Wall lamp burns, no light on the floor (or the other way round) | glow, light and effect placed by three hands | one anchor for all three |
| Banner hangs in front of nothing | bar or rope forgotten | every hanging thing shows by what |
| Everything a scatter tool made has moved | random numbers skipped | draw them, then skip the piece |
| People float in the air, lamp without post | a test threw one part of a group out | groups are placed and removed as one |
| Hut in the lake, jetty on dry land, rock on the road | placed by formula, never seen from the play camera | look from straight above after every build; `points.py --along`; test the ground under each piece |
| Flags blow three ways | every script has its own wind | one number for all |
| Kerbs or fences flicker, or run backwards | one or two blocks pass per frame | longer blocks; `way.md` 7 |
| Boards overlap at the start of a bend | equal steps along the way are not equal steps in the picture | wider steps where one looks along the row |

## Working

| Symptom | Cause | Cure |
|---|---|---|
| "Nothing changed" | pictures of an old build, or a film: a film has no sheet with a date | time stamp on the sheet and in every frame of a film; stop on failure |
| "Done, 0 errors", folder empty | relative path, resolved against another folder than the one you think of (Blender took the root of the drive) | absolute paths; delete the old files first, count the new ones, then say done |
| "The road is free", and a rock lies on it | the lane test asks what gets *through*, and goes round the rock | `points.py --along` |
| All lanes far too wide on a ring road | the outer edge alone was given, the middle counts as road | `holes` or `way` in the area file |
| Grey stand-in materials everywhere at once | a shared parameter set was replaced, its users not rebuilt | rebuild both in one step, never half |
| Accepted picture cannot be repeated | hand changes in the level that scripts overwrite | one source; copy of tables before each round |
| Three rounds on one wall | judged at 1:1 beauty instead of from the play camera | ask first how many seconds a player sees it |
| Light set again after each new prop | light tuned on unfinished materials | tune on grey and on one finished corner |
| New prop looks foreign | tuned alone | beside two accepted ones, in the zone's light |
| Old fault blamed on light | fault in the sheet of the model | look at the unlit colour first; then at the light |

A quick way to find the guilty one: photograph the same view with one part switched off each time (sun, sky, local lights, reflections, global light, decals, transparent things, the thing itself). We guessed for an hour about a pink patch; six pictures named the decal. Why it did that stood in its material: a switch names the part, not yet the cause, and our first cure was wrong.
