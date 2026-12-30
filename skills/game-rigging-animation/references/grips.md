# Grips: closing a hand round a handle

Contents: why solve at all / before you begin / the order / tolerances / the cut / low and strange hands / traps

## Why solve at all

A survey of our figures showed one set of finger angles (first joint of the index finger 82 degrees, then 86, then 62) for every weapon. It fits a shaft of 3 cm. The shafts were 4 to 7 cm thick, one 12.5. In almost every figure the fingers stood 1 to 3 cm inside the wood. No review had named it, only "the hand looks odd".

A grip is a small problem: twenty angles, one shaft, a few rules. Solve it once per figure and weapon, store it with the weapon, and use it in all clips.

## Before you begin

- **Knuckles in the right place.** Draw the finger joints into the mesh from above and from the side. A joint 3 cm off cannot be posed away.
- **Skin belongs to its own bone** (see `skeleton-weights-cloth.md`), or everything you solve bends like rubber afterwards.
- **Measure on the skinned surface**, never on bones or spheres round them. Bones say nothing about how thick a finger is.
- **The handle as it is**: its real mesh, or its radius over place and angle round the axis. A handle drawn as a cylinder hides ovals, rings and leather wraps.
- **A hand frame**: *f* from the wrist to the middle knuckle, *a* across to the thumb side, *p* out of the palm. Left and right are mirror images: solve one, mirror it, and check with a cut that you mirrored the right thing.

## The order

1. **Palm.** The shaft does not lie square in a hand but askew, about 22 degrees, thumb side towards the finger tips. Push it into the palm until the flesh gives 2.5 mm. How far between wrist and knuckles? Try five places, solve the whole hand for each and keep the best.
2. **Middle finger**, then **index** and **ring** beside it, then the **little finger** beside the ring. Each finger takes the skin of its solved neighbour as a wall.
3. In each finger the joints close from the base to the tip until the *pad* of that piece touches. Closing only once stops at the first touch near the knuckle and leaves the tip pointing away: try several smaller angles of the first joint and keep the hand whose pads lie on best, with the tip counting most. Add a small price for hands that nobody has: the end joint bends about half as far as the middle one, neighbouring knuckles stay within 10 degrees of each other.
4. **Thumb last**, round the other way, its pad on the far side beside or over the index finger. Search from many directions (we used a simplex search from several starts); from one start it stops behind the handle. Price the air under its first two pieces as well, or it stands off like a hoop with a perfect pad. And bind the thumb half open (about 40 degrees out and across), or the skin at its root tears when it goes round.
5. **Two versions.** Firm: everything closed, for blows. Easy: index finger 4 mm off, little finger closed, for standing and carrying (check it with `grip_cut.py --easy`, or its index finger comes out red). Blend between them in the clip.
6. If ring and little finger do not reach, change in this order: place along the shaft (1 to 3 cm), place in the palm, thickness of the handle.

The smallest working form of 1, 3 and 4 is in `scripts/make_demo.py` (`close_finger`, `solve_thumb`), with round capsules instead of skin.

## Tolerances

For a real hand of 19 cm; let them grow with the hand. This was our bar for "good":

| | |
|---|---|
| Finger pads | pressed in by 1 mm |
| Any part of a finger | no deeper than 2 to 2.5 mm |
| Thumb pad | within 3 mm of the shaft, facing it |
| Palm under ring and little finger | not more than 5 mm off |
| Fingers in each other | 3 to 5 mm at most, where nobody sees it |

**How far do the pads come round?** 0 degrees is the palm, 90 over the edge, 180 the far side. `grip_cut.py` prints it for each finger. The made-up capsule hand of `make_demo.py`, solved anew for four handles, shows what thickness does:

| Handle, share of the hand | index | middle | ring | little finger | thumb |
|---|---|---|---|---|---|
| 14 % | 180 | 199 | 162 | 166 | 192 |
| 19 % | 165 | 180 | 183 | 154 | 189 |
| 25 % | 153 | 173 | 180 | 122, pad 4 mm off | 180 |
| 32 % | 114 | 132 | 156 | 119 | 143 |

At 32 % every pad still *touches*, and the hand no longer holds. So "touches" alone is not enough; ask for about 150 degrees. The script calls 140 to 149 "nearly": look at the picture, one degree decides nothing.

## The cut

`python scripts/grip_cut.py figure.glb --weapon thing.glb --socket <bone> --hand r --out cut`

It answers in one look which of three things is at fault:

| In the cut | Fault |
|---|---|
| Shaft beside the fist, fingers closed round air | place and direction of the weapon in the hand (origin, socket), not the fingers |
| Red all along one finger | same angles for every weapon; solve this one |
| Outline ends on the side of the shaft, "only to the side" in the print | handle too thick, or finger too short |
| Thumb on the same side as the palm | search began in one place only |
| "holds, but its root stands 16 mm off" | pad of the thumb right, thumb a hoop (the hand of the demo has it too); price its first pieces |
| Finger outline thinner at the bend than between the bends | weights, not pose |
| One finger strange, others fine | joint of that finger in the wrong place |

What the script does not see: fingers inside each other, whether the pose looks relaxed, whether knuckles line up, sleeves and rings. Look at the hand large, from the thumb and from the finger side, beside a photograph.

## Low and strange hands

- **No finger bones, mitten hands:** the only question is whether the shaft goes through the middle of the fist in the right direction. A closed fist as a second hand mesh, modelled round the shaft, is the usual way. We have not built one ourselves.
- **Three or four fingers, claws:** the order holds, only the neighbours change.
- **Gloves and plate:** fingers in stiff tubes close less. Take 12 % instead of 20 for the handle, and check the ends of the tubes in the fist.

## Traps

| Symptom | Cause | Cure |
|---|---|---|
| Two fingers stand up although all numbers are fine | the inside test gave a false alarm at the open rim of the neighbouring finger | believe the picture, then look for the fault in the test, and check with a second, independent method (count crossings of a ray against winding number) |
| Fingertips run into each other in the fist | the bend axes from the skeleton meet | turn each finger a few degrees round its own length, once, at the knuckle |
| Fist loses a quarter of its thickness | skin at the joint follows two bones over a long stretch | blend of half a finger's thickness, weight 1 between |
| Grip fine alone, wrong in every clip | clips were made for the old direction of the shaft in the hand; sockets were 23 to 41 degrees off the solved grip on four figures | grip first, then solve the clips again for it, and deliver both together |
| Hand fine at rest, twisted in the clip | hand direction taken from the clip, weapon from the hand | the shaft leads: hand = shaft times grip, never the other way round |
