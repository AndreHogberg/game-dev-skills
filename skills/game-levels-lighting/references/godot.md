# In Godot 4 - not tried here

**Nobody has built a level with this skill in Godot.** The names in `code` were looked up in the engine's class reference (4.x); how it all behaves together was not tested. Take it as a list of where to look, and
measure on your own machine. What does not depend on the engine: order of work, value plan, layers of the ground, the way on, all scripts.

| For | Look at | Mind |
|---|---|---|
| **one line for road, walls, posts, boards** | `Path3D` with its `Curve3D`; `sample_baked_with_rotation()` gives place and direction at a distance, `PathFollow3D` moves something along it | write the same line into `area.json` for the scripts. Godot has y up and -z forward: x stays x, the scripts' y is **-z**, or left and right are swapped |
| **trees, grass, people, posts** | `MultiMeshInstance3D` | one MultiMesh is drawn or left out as a whole. Cut it into pieces of the map, or everything is always drawn |
| **far things simpler or gone** | `visibility_range_begin` / `visibility_range_end` on every visible node, automatic levels of detail of imported meshes | for a MultiMesh this counts for the whole piece again |
| **fixed exposure** | `CameraAttributes`: `auto_exposure_enabled` stays off (its default) | |
| **film curve** | `Environment.tonemap_mode`, `tonemap_exposure`, `tonemap_white` | choose it once at the beginning; every light number depends on it. With the linear one, bright days clip |
| **haze** | `Environment`: `fog_mode` = depth, `fog_depth_begin`, `fog_depth_end`, `fog_aerial_perspective` (takes the colour from the sky), `fog_sky_affect` | volumetric fog only in the Forward+ renderer |
| **sun** | `DirectionalLight3D`: `directional_shadow_max_distance` (100 m by default: short for a track), `light_angular_distance` for soft shadows | longer reach = coarser shadows; soft ones cost, and only Forward+ has them for the sun |
| **a light for the ground only** | `light_cull_mask` says whom a light reaches, `shadow_caster_mask` (newer versions) who throws shadows in it: two separate settings, which is what one wants here | `light_cull_mask` is ignored by SDFGI, baked light and volumetric fog |
| **no decals on tall things** | `Decal.cull_mask` and the `layers` of the things | |
| **the flat pictures** for `outline.py` and `way.py` | `material_override` on the nodes, an unshaded `StandardMaterial3D` with `disable_fog` | the film curve bends flat colours too: use the linear one for these pictures, or raise `--tolerance` |
| **picture machine** | a scene that reads places.json, puts figure and camera there, waits some frames, then `get_viewport().get_texture().get_image().save_png()` with an absolute path | needs a window or a virtual screen: started with `--headless` nothing is drawn. `--write-movie` records at a fixed rate |

The camera's `fov` is vertical as long as `keep_aspect` is `KEEP_HEIGHT` (default), which is what the scripts expect.
