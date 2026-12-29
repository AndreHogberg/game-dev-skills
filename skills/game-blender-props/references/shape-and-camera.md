# Shape for the camera that the game really has

Read this before you design a piece. Everything here follows from two numbers, the angle and the pixels per metre.

## The two numbers

    pixels per metre = picture height / (2 x distance x tan(vertical field of view / 2))

| Camera | px per metre | What 1 cm is | What that means |
|---|---|---|---|
| First person, piece at 2 m, 60 degrees, 1080 | about 470 | 5 px | edges need two or three bevel steps, screws may be modelled |
| Third person, 5 m, 60 degrees, 1080 | about 190 | 2 px | bevels of 5 to 10 mm, joints and rivets modelled, scratches painted |
| Seen from above, 15 m, 36 degrees, 1080 | about 110 | 1 px | nothing under 3 to 5 cm on its own, bevels 1 to 2 cm |
| Strategy, 40 m, 30 degrees, 1080 | about 50 | half a pixel | outline and top colour only |

The bevels are those of real things. Toys, inflatables and other cheerful objects want three to five times as much: 3 to 6 cm at 190 px per metre.

Double the numbers for 4K if the game supports it. Take the closest distance that happens in play for the texture, the
usual distance for the shape. Menus, shops and result screens are a second camera: ask whether the piece is shown there.

Looking down shortens upright things by cos(angle). At 50 degrees a 1.8 m figure is as high as 1.16 m seen level, and
flat tops keep 77 % of their depth. Pieces near the lower edge of the picture are seen steeper than the camera's own
angle (half the field of view more, 63 instead of 53 degrees in our case), those near the upper edge flatter. Look at the
piece at all three.

## Before the first real shape

1. Write both numbers into the description of the piece.
2. Put a grey dummy of the right size into `gameview.py` (three boxes are enough) beside the grey figure. This takes a
   minute and shows which third of your planned work nobody would ever see.
3. Read the concept picture for its *design*, not for its detail. A concept shows 1000 px of a thing that will have
   200. If you copy every rivet of the picture, you get noise; copy the big relation of forms.

The most expensive mistake of two of our prop artists was this one: judging shapes in close, flattering views. One
built a fire bowl with many small coals and fine teeth that melted into grey at game size; the version that worked has
fewer and larger ones (27 coals over 1.1 m, six block teeth and two fangs). The other judged a skull from the front at eye level. From
above it was a pale egg.

## What makes a silhouette read

- **Count the main shapes at game size.** If you cannot count them there, you have too many. Three to seven is good.
  Seven strong stakes read better than nine thin ones.
- **Big, middle, small in about 60 / 30 / 10** (an old painters' rule, not our measurement). One dominant mass, two or three that answer it, and the small
  things in groups, not spread evenly. Evenly spread detail is the surest sign of machine work.
- **The top is the front** if the camera looks down by more than about 35 degrees. Then plan the top first: lid, rim, roof, shoulder. Concept
  pictures often leave it out, so decide it yourself: what lies on it, does its outline differ from its neighbour's? For a low camera it is the side, see below.
- **Show the side by which one knows the thing.** Every object has a view that names it: the ring of a tyre, the spokes of a wheel, the mouth of a bucket. If your camera never sees that
  view, turn or lean one of them so that it does.
- **Nothing thinner than about 4 px**, unless it is in a row (a fence) or stands before a calm ground. Thicken handles, chains, ropes
  and legs by 1.3 to 2 in comparison with reality. Check with the black outline in row 3 of the sheet.
- **Crooked by 2 to 8 degrees**, each part by its own amount, if the style is hand-made or old. New factory goods stay
  straight; they get life from use (a dent, one open flap, a sticker) instead.
- **Real construction.** Planks are nailed to something, stones lie in courses, a sign hangs on a bracket. People see
  wrong carpentry at once and cannot say why.
- **Openings are real openings.** A window that is 10 cm deep keeps its shadow when the light moves; a dark picture of
  a window does not. The bottom of the hollow can be nearly black.

## Thickness and edges that catch light

A hard edge without a chamfer shows as a line of nothing: no real thing has one. The chamfer is what the light catches.

- Width: at least 1 to 1.5 px on the screen at the usual distance. From 15 m that is 10 to 16 mm, up close 2 to 4 mm.
- One flat chamfer with *weighted normals* (large faces keep their own direction, the chamfer takes all of the bend) looks
  round and costs 44 triangles for a whole box. `solids.box` does this. From closer than about 150 px per metre, and on anything glossy, one sees the single facet: take two or three
  steps there (`round_box`, `drum`, `pillow`).
- Give cloth, plates and rims a visible thickness: 3 to 5 cm for cloth seen from 15 m, 2 to 4 cm for the rim of a bowl.
  A sheet without thickness reads as paper.
- Raised ornament: at least 3 px, better 6 to 9 px wide, or it is only paint.
- Leave large faces calm and put chips on edges and corners. But a big plane needs *something*: one break, one seam,
  two tones. When we smoothed for clarity the first time we went too far and got plastic.

## Faces, skulls and signs

Whatever has a front loses it from above.

- Tip faces, signs and screens towards the camera. What counts is not how far the camera looks down but the way from the camera to *this* face:

      angle = atan((height of the camera - height of the face) / distance)        plus = lean back, look up; minus = lean forward, look down

  Take about 10 degrees less than that, or the piece looks as if it had fallen over. With a camera 53 degrees down ours were tipped by 30 (very large, lies deep), 40 (on a gate) and
  47 degrees (on a post). On a wall, let the upper half lean out.
- Bring the brow further out, make the eye holes larger and deeper than in nature, teeth longer, hollows darker. The
  brow is what covers the eyes from above, so test it.
- Signs and screens under a high camera lean back by 15 to 30 degrees; letters at least 12 px high in the game picture. Text is better on a
  tilted board than on the front of the shop.
- Things that turn or are carried do not have one camera angle. Measure the direction to the camera in the
  piece's own axes over all its animations, and pick the side that is seen most.

## A low camera

Behind a kart, over a shoulder, on a side path: the camera stands 1 to 2 m over the floor and looks nearly level. Then

- the side is the front, and the top is seen only of things below the camera. A slope at the foot of a wall or barrier catches the light that a top would catch elsewhere;
- **high things are seen from below.** Camera at 1.5 m, sign at 5.4 m, 14 m away: the formula above gives -16 degrees. The sign has to lean *forward*. Seven degrees were enough to make a start sign friendly;
  leaning back, it would have shown itself to the sky. Give arches and beams a proper underside;
- things stand one behind the other and hide each other: outlines have to differ in height, and a row (barrier, fence) is seen along its length, where every joint shows;
- pass `--eye 1.5` instead of `--angle`: the scripts then work out the angle for each piece.

These lines come from one trial on a made-up kart track, judged in still pictures and never at speed.

## Lightness

How light and dark things may be belongs to the style. These numbers are from a dark, painted world; bright toys may go to 90 %. The *order* in the second point holds everywhere.

- Leave room for light. Tops not darker than about 12 % sRGB grey for black iron, edges of dark stone 25 to 35 %,
  pale things not above 75 %. A top painted black stays black under any lamp, and its form is gone.
- What is not dangerous must not look like what is. In our game bones on the ground had to be clearly darker than living skeletons:
  measured lightness (Lab L) ground 42, bones 50 to 54, enemy 69. Do this table for your own game: ground, set
  dressing, things one can pick up, enemies.
- Judge in grey as well as in colour. If the piece vanishes in grey, colour alone will not save it.

## How many triangles

Triangles are cheap, tiny triangles are not: detail smaller than a few pixels costs more than it shows and belongs in the
normal map. These are the counts with which our pieces looked right from 15 m. For first person plan three to five times as
many (a guess, we had no such game).

| Piece | Triangles |
|---|---|
| Small prop: bucket, crate, sign, rope | 1,000 to 4,000 |
| Rich single prop: stand, cart, statue | 5,000 to 15,000 (up to 60,000 for one big shop stand full of goods) |
| Rock, 3 m | 1,500 to 3,000 |
| Fence, 3 m with 130 forged pieces | 3,400 |
| House with every roof tile modelled | 60,000 to 100,000, only with virtual geometry (Nanite) |
| Weapon in the hand | up to 12,000 |
| Spectator in a crowd | 6,000 and fewer |

Without virtual geometry, plan levels of detail for everything over about 3,000.
