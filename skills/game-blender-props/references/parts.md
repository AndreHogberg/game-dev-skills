# The parts of the kit, one line each

Read this instead of the source before you write a description file. All calls stand in `scripts/solids.py`; numpy is there as `np` after `from solids import *`.

**Common to all**: metres, z up, front towards -Y. Every call gives a closed body with its own texture coordinates. A part is not changed by its methods, you get a new one.

| Call | Gives | Where it lies, what to know | Triangles |
|---|---|---|---|
| `box((x, y, z), chamfer=.005, wobble=0, cuts=0, cut=.02, seed=0)` | plank, panel, block, cut stone | middle in the origin. `wobble` = degrees out of true, `cuts` = corners knocked off | 44 |
| `round_box((x, y, z), edge=.02, steps=2)` | soft block: toy, cushion, phone, soap | middle in the origin | 108 with 1 step, 300, 588 |
| `plate(outline, thickness, chamfer=.002, holes=(), back=True)` | sign, sheet metal, frame with real openings | **stands**: outline is [(x, z)], front at y = 0 looking to -Y, body goes back to y = thickness. Only the front has a chamfer | by outline |
| `rounded(w, h, r, steps=4, x=0, z=0)` | outline of a rounded rectangle, no body | for `plate`, its holes, `section` of the next two | |
| `tube(path, radius, sides=8, caps=True, bevel=0, up=None, section=None, closed=False)` | bar, pipe, rope, handle, moulding, spike | path = [(x, y, z)], radius = number or one per point. `section` = own outline [(up, side)] of size 1, then multiplied by radius. `closed` = ring | 2 x sides x points |
| `pillow(section, path, edge=.03, steps=3, up=(0, 0, 1))` | barrier, bumper, beam, loaf: own section, both ends rounded | section [(up, side)] in metres round the path | |
| `lathe(profile, sides=16, crease=35, turn_by=0)` | everything turned: wheel, bottle, column, bowl | profile = [(radius, z)] **from bottom to top along the outside**; for a hollow go down again inside | 2 x sides x points |
| `drum(radius, height, edge=.02, sides=24, steps=3)` | round block with soft edges | stands on z = 0 | 384 |
| `ball(radius, sides=20, rows=10, cut=-1)` | ball, dome | middle in the origin; `cut=0` half, open below | 360 |
| `rivet(radius, height, sides=8)` | head of a rivet or screw | stands on z = 0, open below. On a front face: `.at(where, (90, 0, 0))` | 40 |
| `sheet(fn, nu, nv, thickness)` | cloth, flag, awning, bent plate | `fn(u, v)` gets arrays 0..1 and gives `np.c_[x, y, z]`, for example `lambda u, v: np.c_[u * .7, .05 * np.sin(6 * u), 1.9 - v * .4]` | 4 x nu x nv + rim |
| `polytope(normals, dists)` | crystal, split rock: all planes n.p = d | origin has to lie inside | few |
| `letters(file, height, middle=(0, 0))` | [(name, outline, holes)] for `plate` | the file comes from `scripts/letters.py "TEXT" file.json` | 60 to 250 each |

| Method | Does |
|---|---|
| `.at((x, y, z), (rx, ry, rz), scale=1)` | turns (degrees, round x, then y, then z), then moves |
| `.mirror("x")` | mirrored copy |
| `.warp(fn, again=False)` | bends; `fn` takes and gives (n, 3) points. Coordinates of the texture stay as they were: right for a bend, stretched where the part swells. `again=True` unfolds anew |
| `.without("-z", "+y")` | leaves out faces that look there |

`p.add(part, "recipe", name=, tone=, weight=, share=, seed=, picture=)`: `tone` lighter or darker than its neighbours (-.1 to .1), `weight` share of the texel density (.4 for insides
and backs), `share` a word for true copies: same shape **and same recipe**, they use one place in the texture. `p.socket("name", (x, y, z))` marks a place for the engine.

**Order of building**: large bodies first, then what sits on them, 2 to 10 mm deep in each other. What lies wholly inside another body is dropped by itself, except in shared copies.

**Something is missing?** Any closed triangle mesh becomes a part with `Part(points, triangles)`; faceted ones unfold well by themselves. A round one falls into some hundred charts:
give it coordinates of its own (`uv` = (m, 3, 2) in metres, `chart` = (m,)), rolled off by arc length.
