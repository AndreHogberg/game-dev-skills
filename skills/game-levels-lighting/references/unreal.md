# In Unreal (seen in 5.9)

Versions change; check what you use. Names in `code` are the engine's own.

## Setting

- **Exposure**: `Manual`, compensation fixed, physical camera exposure off. Then an emissive value of 1 is 1 before the film curve, and light values can be written into tables.
- **Movable lights** and Lumen: no baking, so levels can be rebuilt by script. Give the sky light a prepared cubemap per zone instead of capturing the scene: repeatable, and free of the captured hero.
- **Streaming levels** per zone, one persistent level. A zone actor holds the zone's numbers (light pool, fades, wetness map, quality steps) and finds its lights by tag. Actors of streamed levels get `BeginPlay` again when the level is shown again: build components once, restart only what must restart.
- **Post process**: one unbound volume per zone level. Large changes of colour in a material after tone mapping cost clean blending; keep to one small one.

## Light

- **A light for the ground only.** Lighting channels look like the tool for it, but such a light also ignores all shadow casters that are not in its channel, so figures throw no shadow. What worked: a normal directional light with a *light function* that reads a height map of the ground and is full up to 3 cm above it and zero from 9 cm on. Everything still throws shadows.
  Two directional lights with virtual shadow maps cost twice; measure. Lower it when the camera gets flat, for menus.
- **Local lights**: `intensity_units` in candela, inverse square, `attenuation_radius` as short as possible. For broad weak light on the floor switch inverse square off and use an exponent near 2.
- **Virtual shadow maps and Nanite.** The ground mesh was the one thing that left a false dark wedge in the running game, never in the editor or in still pictures (probably a page from the coarse mesh that was kept; not proven). `cast_shadow = False` on the ground cured it, without any visible loss.
- **Without Lumen** (low settings) sky and fires have to be brighter to keep the same floor. Store a second set of numbers per zone and switch it with the quality level.

## Shaders for places

- **`SampleGrad` instead of `Sample`** in custom code whenever texture coordinates jump (a turned piece of texture per stone) and for everything on Nanite: neighbouring pixels may lie on different triangles, the automatic detail level goes to the smallest mip, and dots appear on every edge. Take the derivatives of the undistorted coordinate and turn them along with it.
- **See-through by dither**: masked material, the share computed from the distance to the line camera to figure, positions fed by a `Material Parameter Collection`. Only on materials that need it: masked costs more than opaque. Multiply emissive by the same share.
- **Replacing a parameter collection** breaks every material that reads it until all are compiled again. Do both in one job and never stop in between; people working beside you see grey defaults meanwhile.
- **Vertex movement** (cloth, grass, crowd): fine on Nanite only for small amounts; large movements with instances gave wrong motion vectors and torn far versions. Crowd: ordinary instanced meshes with own levels of detail, `World Position Offset` with a phase per instance.
- **Master materials** few (ground, prop, cloth, foliage, glow, crowd, sky), everything else instances with numbers from one table.

## Decals

`receives_decals = False` on all static meshes taller than half a metre. Rings, blood and telegraphs otherwise run up walls.
In the material of a decal never use `fwidth` or `ddx` without an upper limit: over a masked, dithered mesh they explode and paint a coloured patch as large as the decal.

## Building by script

- Editor Python through the command line with `-nullrhi` builds meshes, textures, instances and levels without a window or graphics card. Shader compilation of master materials needs a real renderer in our experience.
- A level that is open in another process cannot be saved: the save returns false and one easily overlooks it. Check the result, wait and repeat; report `NOT SAVED` loudly.
- `spawn_actor_from_class`, then `set_editor_property`; wrap the latter so that a renamed property gives an error line and does not stop the build.
- Store effects as hard references in the anchors, or they arrive some frames late when the zone opens.
- Dress with instances: one actor per group with `HISM`/`ISM` components per mesh. Ten thousand small pieces in 40 components are no problem for the editor or for loading.
- After a crash open every asset once by script and list what is empty.

## Picture machine

A small `UWorldSubsystem` or actor in the game that starts with a command-line switch, reads the views file, places figures, waits (60 frames after each jump, longer for the first), calls the high-resolution or viewport screenshot, applies tries, quits. Limit the frame rate (`t.MaxFPS 30`) when other jobs share the card.
Useful switches in the tries: `ShowFlag.Decals 0`, `ShowFlag.Translucency 0`, `ShowFlag.LumenGlobalIllumination 0`, `ShowFlag.DynamicShadows 0`, `r.Nanite.Visualize`, `r.Shadow.Virtual.Visualize`.

The scripts want metres on a map with y up: write x / 100 and **-y** / 100, or left and right are swapped. The camera's `FieldOfView` is horizontal; they want the vertical one.
