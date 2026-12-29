# Material plates, icon families, portraits, frames

## 1. Material plates: one cloth, one gold, one wood for the whole game

**When it pays**: as soon as the same material appears on three or more things. Otherwise each thing has its own gold, and side by side they look like different games.
Order plates right after the anchor and the first finished figure, not at the end.

Ways to one:

1. **Cut from the paintings.** Look for a calm piece of 250 to 400 pixels of the material in accepted pictures (coat, breast plate, belt). The style is right by itself.
   That is what we did for cloth, enamel, gold and steel. Limit: small pieces, soft when enlarged.
2. **Have it painted**, with that same piece as the style reference (prompt in [prompts.md](prompts.md)). 1024 to 2048 pixels. Say how large the piece is in reality.
3. **Photographed or scanned libraries with a free licence** as the base, painted over. Good for ground and stone in a more realistic style. Keep the licence text.

Then:

```
python scripts/tile.py coat.png plates/wool.png --crop 300,820,400,400 --size 1024 --light 0.7 --preview wool_3x3.png
```

- **Light out first.** Painted light in a plate repeats as a wave over the whole floor. `--light 0.6` to `0.8` for cloth and stone; less where the variation is the material (moss).
- **Look at the preview from as far as the game does.** A seam is seen near, a repeat is seen from far: one bright spot comes back forty times. Remove the
  spot (a paint-over: "same plate, without the bright stone in the upper left"), or break the repeat in the engine (second plate, large slow variation, decals).
- **Things with a grid** (bricks, planks, tiles, ornaments) do not survive a wide blend. Crop on whole steps and use `--overlap 0.03`.
- **Write the scale beside it**: "wool.png = 0.6 m". Without it one builder's threads are as thick as the other one's ropes.
- **A plate is only colour.** Roughness, metal and relief are set by the builder per material. Do not order "a normal map" from an image model:
  the colours look right and the directions are not. A grey height painting that is converted works for coarse forms.

Fold it all into one folder `plates/` with a contact sheet and a list: name, metres, base colour, roughness (a number or "like the anchor's belt").

## 2. Icons

What made a family out of hundreds of single orders:

- **One sentence for all**, unchanged in each order, and only the subject changes. Ours began: "Paint ONE square icon, full bleed to all four edges, no
  frame, no border, no text, in exactly the same painting style as the attached icons of the same set: bold readable silhouette, thick strokes, one
  dominant colour, near black background. It must be readable at 48 pixels. Subject: ..."
- **Two finished icons of the set as references**, chosen near the subject in form (another potion for a potion), not always the same two, else they all get the same composition.
- **One dominant colour with a value** ("dominant colour #A8C83C"), given out from a list, so that not nine of twelve skills come out blue.
- **One big object from one direction.** Three objects are mud at 40 pixels. Actions need a direction (up right, falling, bursting outwards).
- **Kinds differ by construction, not only by colour**: skills full bleed, objects transparent on a tile, states as a simple sign. Then one knows without reading what kind it is.
- **Order at 1024, deliver at 512 or smaller, judge at the real size** (32, 40, 48 pixels), on the real button, dark and light, and once without colour. `game-ui` has a script for the check, for cutting out and for nine-slice frames.
- **Variants** (stronger, weaker, off) are edits of the finished icon or made in the interface (tint, frame, corner sign), never new rolls.
- For a set in clear flat shapes a vector file is better. Some models return SVG. We only used paintings.

Families at least once laid out completely **before** half of them is made: names, colour, form, direction in one table. Two icons that say the same are found in the table, not in the game.

## 3. Portraits

- All from one order text and one finished portrait as the sample: same crop (head and shoulders), same direction of light, same background, eyes at the same height.
- Made from the accepted front view, and once more after the model is finished if the model looks different. Players see portrait and figure side by side.
- Here directional light is **wanted**: the portrait is final picture, not building material. That is why views cannot simply be cropped for it.
- We delivered 768 x 768. Check at the smallest place (often 64 pixels in a list): the face needs two thirds of the height.

## 4. Frames and buttons

Order them empty, without lettering ("no text": texts have to be real text, for translations and sharpness), frontal, with a calm middle and ornaments only in corners
and at the centres of edges, since the edges between get stretched or repeated. All states of a button as edits of the normal state. How to cut them: `game-ui`.
