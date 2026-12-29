# Buildings, modular pieces, and sets that repeat

Read this for houses, walls, fences, bridges, tracks, rocks, everything that stands in the level more than once.

## Fences, barriers, rails, tracks: pieces that meet

- **The pivot sits in the joint**, in the middle of the first post, and the piece runs along +x to the middle of the next one. Each piece is then turned round its own post, and the joint stays closed.
- **Posts belong to one end only**, or two stand inside each other. The row needs a last post as a piece of its own.
- **Everything between the posts is thinner than the post, at every height.** Then no bend opens a gap. Rods and bumpers end well short of the post, or they stab into the next one in a bend.
- The pattern may not end with half a gap, and lengths are exact: one grid, one step.
- **Judge a row, straight and round a bend, before you paint**: `CHAIN = dict(step=2, bend=(0, 0, 20, 20, 0, -25), end="fence_end")` in the description, or `gameview.py fence.glb --chain 2 --bend 0,0,20,20 --end end.glb`. The example is
  `scripts/examples/track_barrier.py`. Alone on its sheet, such a piece looks like a loose sofa and tells nothing.
- To follow a curve in the level, the next post stands where the curve is exactly one step away in a straight line (not one step along the curve):

  ```python
  from math import atan2, degrees, dist
  def follow(curve, step, t, end):                       # curve(t) -> (x, y); gives (x, y, turn in degrees) for every piece
      dt = (end - t) / 5000
      while t < end:
          p, u = curve(t), t
          while dist(curve(u), p) < step and u < end + dt: u += dt
          a, b = u - dt, u
          for _ in range(30): a, b = ((a + b) / 2, b) if dist(curve((a + b) / 2), p) < step else (a, (a + b) / 2)
          q = curve(b); yield *p, degrees(atan2(q[1] - p[1], q[0] - p[0])); t = b
  ```

Walls round a circle, moss that runs over the joint, and rows seen from afar: `plants-cloth-and-kits.md`, "Pieces that meet at an angle".

## Building from single pieces

Build a wall as a mason does: one body per stone, plank, tile and beam. For the *game mesh* too. Each stone is a small convex body
with real chamfers and costs 14 to 30 triangles after its hidden faces are dropped; a board 26 at a distance, up to 96 for a splintered one up close. A wall of
250 stones came to 6,900 triangles and stayed crisp.

This was the most expensive lesson of our town artist: **do not reduce the finished, merged model.** The reducer does not know that there are
stones. Stones melt into spikes, edges get wavy, texture strips curl, and we found no setting that cures it. Reduce *each body on its own* (convex hull of
its points, or its construction planes), then join, then drop what lies hidden, then bake the joints between them.
A hull closes hollows: niches, arches and scooped stones need an ordinary reduction (about 170 triangles each) or real modelling.

Order: posts and beams or courses first, then planks and stones, then roof, then iron, then dirt and moss. Behind the visible stones
stands a plain dark *core block*, at least 5 cm behind the face: it closes the joints without filling them with stones that nobody sees.
Look for core blocks that come out at the ends, at the top and inside blind windows (dark stripes): list all bodies that
leave the space they were meant for.

Masonry that looks laid: heights of courses differ by up to 30 %; joints of neighbouring courses never meet; lengths 1 to 2.5 times the height;
corner stones alternate long and short; joints 1 to 2 cm wide and at least as deep. Joints narrower than 1 px at game size
shimmer: from 15 m take 1.5 cm and more, or drop them.
Roofs: every tile lies on the one below with its own lift (0 to 15 mm) and turn (2 to 4 degrees), rows shifted by half a tile, a slight sag of the ridge
(1 to 2 % of the length) for old houses. The roof is most of what a high camera sees, so half the work belongs there.

## Sizes

- One grid for all walls and floors (1, 2 or 4 m) and one height for storeys. Doors 1.1 x 2.2 m and more even if the
  figure is smaller, because the camera squeezes the height.
- Pivots: walls at the lower corner or lower middle of the *outer* face, single props at the middle of the foot, things that hang at the hook, doors at the hinge.
  The same in the whole set; write it into the .json.
- Footprint below 2 m is what the player bumps into. Give it to the level artist as a simple circle or box, and check
  that nothing below 2 m sticks out of it (`check_glb.py --footprint 2x1.5 --below 2.0`). Roofs may overhang.
- The size in the order beats the size in the painting. If they disagree, ask before you build; a piece that is 20 cm wider closes a path.
- Feet go into the ground: 1 to 5 cm for small things, 10 to 15 cm for rocks, up to 50 cm for cliffs. Level ground is never level.
- Earth mounds, rubble and rocks have no visible rim: thin out in lobes, dive 5 cm below the ground, and take the colour of the
  ground at the edge. The rim is what makes heaps look like cushions somebody has put down.

## Repeating without the eye noticing

The eye finds: the same outline twice in one picture, the same bright spot at the same place, equal distances. So:

1. **Break the landmark first.** One bright stone, one odd board, one plant is what gives copies away. Take it out of the shared
   piece and place it by hand in the level.
2. **A second version, mixed one to three.** One more fence with a bent bar among three straight ones is often enough.
3. **Turn and mirror.** A square foot lets a stump stand in four ways. Rocks look different from every side if you plan three "fronts".
4. **Tint per copy** (5 to 8 % lightness, 2 % hue) by a random number per instance in the material. Tint per row of tiles or stones in the
   vertex colour of the mesh.
5. **Overlap neighbours** by 30 to 60 cm for cliffs, hedges, rubble; no gaps in equal distances.
6. **Shared place in the texture, own shade.** Copies *inside* a piece (24 tiles from 6 painted ones) share texels, while the occlusion of
   their place goes into the vertex colour. In the kit `share="tile"` does the first; it takes the occlusion of the first copy for all, so do
   not share between a sunny and a hidden place.

Row 3 of `gameview.py` shows a row of copies, each turned; use `--copies 9`. Then look at the real place in the level, since only there you see how it is used. Look at
ends and corners especially: with us it was the end tile of a roof that came back every fourth piece.

## Broken, old, ruined

- A break is a new surface: lighter, rougher, without wear, each split plane with its own tone. Cut *through* the stones, not along joints only.
- Second and third ruins come from the same pillar with another cut: same foot, same collision, another outline.
- Something fell down: lay the missing stones beside it. Two or three are enough.
- Weathering follows water and hands: under sills, at the foot, at the handle.
