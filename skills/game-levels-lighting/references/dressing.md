# Set dressing, repetition, edges, spectators

## Stories instead of scattering

Write a list per zone before placing anything: *who* works, lives or died here, *what* they left. Each entry becomes a group of three to six pieces: one large, one middle, some small, touching or leaning on each other, turned as somebody would have put them down.
Then stand at the place and ask: who put it there, why is it still here? Rope lies by the cart, not in the middle of the road. Candles stand at a door, a grave, a statue; next to barrels in front of a shop they are a fire risk and look like litter.

Density: 60 to 70 % of all pieces at the rim (outer fifth), 25 to 30 % at landmarks, under 10 % on the play ground, and there only flat ones.
Leave gaps. The empty wall between two groups makes both.
Along a way: verge almost empty and mown, border with groups and places, and most of the work on the *outside of bends* and at the end of straights, because that is where the eye rests.

What hangs together goes together: stand and spectators, post and lamp, fence and gate. If a rule or a test throws one out (it hides the way, it stands in the lake), the others have to go with it. We removed a stand and left its people sitting in the air.
Put such things into the script as one group with one test.

**One wind for the whole map**: flags, smoke, sails, grass, windmills. Keep its direction in one number that every script reads. Ours blew three ways at once until somebody looked.

**Test the ground under each piece** when it is placed: not on the way or its verge, not in water unless it swims, not on land if it does; standing on the lowest corner of its foot. Then one picture from straight above: huts in the lake and a jetty 23 m from the shore were seen only there.

**Reserved colours against the material table.** After every round compare each material of the scenery with the list of reserved colours (step "Before you begin"): nearer than about 15 degrees of hue *and* more than half as saturated needs a reason or another colour.
We reserved violet for the player's ship and then dyed flags, tents and a garage door violet ourselves; nobody noticed until the last round, because each of them looked good.

## What the camera sees

- From 50 degrees above one sees tops, seats, lids and roofs. A shelf with its front to the south is good, a rack behind a stall is invisible: ours stood there for a day before we noticed that only two spikes of it were ever seen. Put things on the camera side of what they belong to, or beside it.
- The angle changes over the picture: 53 degrees in the middle meant 63 (up to 75) at the near edge. Signs, skulls and faces near that edge show their tops. Tip them, or turn the piece towards the camera by a rule in the placing script.
- Height near the lower edge of the play area: up to about knee height, or see-through. (All of this section: camera from above. From behind a figure one sees fronts and sides, and height matters on the inside of bends, see `way.md`.)

## Solid and open

Draw blockers and visible shapes over each other. Two faults to look for: a visible thing without blocker (figure walks through the horn of the skeleton) and a blocker without thing (invisible wall beside the tree). Round trunks need a circle of the trunk, not of the crown.
Doors, gates and spawn places: 2 to 4 m in front of them stay free; test with a moving crowd, not with one figure.

## Repetition

1. Two to three variants of whatever is seen more than five times; six or more for people.
2. Quarter turns for square things, free turns for natural ones, scale 0.9 to 1.12, tone per copy by a few per cent.
3. Uneven distances; groups of 2 and 3, then a gap.
4. Kits on a line: let the special mark (crack, tuft, banner) sit off the middle and appear on every third or fourth copy only.
5. **The one that everybody remembers** (bald man with an orange apron, the broken blue barrel) appears at most three times in a zone and never twice in one picture. `scripts/spread.py --rare` deals that.
6. Look at rows in a small picture. In a row the eye finds the rhythm that is hidden close up.

## Edges

Go round the border in steps of a few metres with the real camera (a loop in the picture script). Faults: end of the ground mesh, floating houses on rising ground (set each on its *lowest* corner), a row of equal houses, bare ground between houses that shines in moonlight, a wall seen from behind.
The backdrop is built from few large shapes with little detail, dark by night, pale by day. Some lanes, lit by one lantern, lead the eye out; they make a town out of a ring of houses.
A round arena is easy to read as a circle of equal parts: break it with one gate, one tower, one collapsed place.

## Spectators and crowds

- They are a texture that lives. Lower light, saturation and contrast than the players' figures. Look for the lightest patch in the whole crowd and dye it: ours was an apron.
- Six to eight figures, two or three colour sets by material. Deal them with `spread.py` (twins at least 1.5 m apart; the first row matters most).
- Feet on the measured height of the steps, not on the drawing's.
- Movement out of step: each its own phase, a few sitting out, a common jump for big moments triggered by the game.
- Moving them in the vertex shader instead of skeletons is what makes hundreds possible. Check shadows and motion blur (see `unreal.md`).

## See-through things

Everything tall between camera and figure needs a rule. Dithering away only the part near the line from the lens to the figure works well: a base of some 50 cm stays, so the player still sees what blocks.

- Do it for the opponents too (the nearest few), otherwise they ambush from behind a wall that only you cannot see through.
- Only for the steep play camera, not in menus.
- With the wall must go: its glow, its decals, its flag. What remains hanging in the air looks like a fault.
- Closed models have an inside. Look at it once with the figure behind.
- The shadow stays. A house without a shadow is more disturbing than one with holes.
- A fine regular dither pattern plus temporal smoothing is calm; without smoothing use a coarser cut-out circle.

## Close cameras

Same place, second look, own list: what fills the lower third (floor, too light under a flat view), where is the horizon, which backs of props are seen, is a face or a sign turned to the lens, what floats within 5 m of it (motes, smoke, a banner), where does the menu text lie. Film the whole move of the camera and look at its ends.
For victory scenes: keep a free circle of 3 to 4 m, the landmark behind the shoulder and not behind the head, the lightest place of the backdrop beside the face.
