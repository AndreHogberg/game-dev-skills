# Orders that worked

Contents: 1 how an order is built · 2 front view · 3 other views · 4 correction · 5 hand-held things · 6 props, buildings, vehicles ·
7 head enlarged · 8 height map · 9 top view as a paint-over · 10 material plate · 11 icon and portrait · 12 scenes · 13 words that go wrong

`<...>` is to be filled in. "Used" means: we ordered it many times and accepted the results. "Adapted" means: rewritten for this file
from a used one, not ordered in exactly this form.

## 1. How an order is built

1. What the picture is for ("model sheet for a 3D game model"). 2. A job for each reference picture. 3. The subject, big idea first. 4. Pose and view.
5. Frame and background. 6. Light. 7. Forms (thick, closed). 8. A few short exclusions.

Parts 1, 5, 6, 7, 8 are the same for all and stand once in `"style"` of the order list. Only 2, 3 and 4 change per thing. So a correction to the
rules reaches every later order, and you read only the lines that matter.

**Which picture is image 1?** `imagegen.py` sends the job's own pictures first and the common ones (the anchor) after them. So with a job of its own
picture: image 1 = that picture, last image = anchor. A job without own pictures: image 1 = anchor. The look-only run prints the numbers; compare them with
the prompt before you buy, because a prompt that calls the anchor "the exact character" gets the anchor's figure back. For orders that must see one picture only
(sections 7, 8, 9) set `"alone": true`: no common style, no anchor.

120 to 200 words were enough. Twice as long did not give more obedience; the picture then forgets something in the middle.

## 2. Front view of a figure (used)

```
Model sheet for a stylized 3D game character. Image 1 is the STYLE only: match its painterly finish, chunky bevelled forms, clear planes, worn
edges and proportions. Do not copy its costume or insignia. Design one new character.

Exact straight FRONT, full body, seen at chest height, orthographic. <heads> heads tall, slightly oversized expressive head and hands.
<The figure: big idea first, then clothing from top to bottom, two or three details, the accent colour and where it sits, expression.>

A-pose: straight arms 45 degrees out from the body, relaxed empty hands, palms towards the thighs, five slightly separated fingers. Feet shoulder width,
toes forward. The plain background is visible between each arm and the body, and between the legs down from the <hem / thighs>. The <coat> is split at both sides.

One whole subject, centred, filling 87 % of the picture's height, margin on all sides. Perfectly flat solid #808080 background. Soft even studio light.
Glowing parts are saturated but without a halo. Solid thick closed shapes, hair and flames as sculpted masses.
No floor, no cast shadow, no rim light, no text, no frame.
```

Changes: for an image-to-3D generator exactly so. For a flat 2D game drop the pose and ask for the pose of the sprite instead. For a seated driver order standing first, then sitting.

## 3. The other views (used; one order each)

Image 1 = accepted front (the job's own `refs`), image 2 = anchor (the common `refs`).

```
Image 1 is the exact character. Image 2 is only the style. Paint the SAME character from <exactly behind / exactly its own LEFT side>, for a turnaround: same body,
same proportions, same costume, same colours, same A-pose, same height in the picture, head and feet at the same level as in image 1.
```

- **Back**, add: `We see only its back: <the back of the hood, a closed back plate with three rivets, the pack with two bottles, the coat's centre seam>. The face, the chest and
  <the emblem> are not visible.`
- **Left**, add: `Pure profile. The nose and toes point to the LEFT edge of the picture. The near arm hangs <slightly forward>, so that the body's outline in front and behind stays visible.`
- **Right**, add: `Pure profile. The nose and toes point to the RIGHT edge of the picture. The <pouch> is on this side / is hidden on the other side.`

The sentence about the near arm: in a strict profile the arm covers the waist, and the builder then lacks exactly the line between chest and hip.

If a figure is symmetrical, order only one side and mirror it. It saves a picture and a contradiction.

## 4. Correction of a nearly good picture (used)

```
Image 1 is the exact picture to correct. Keep the face, proportions, costume, colours, style and background exactly.
Change only this: <the arms are raised to 45 degrees; the plain background is visible between each arm and the body, a hand's width at the elbow>.
<If needed: the picture is a little wider so that the hands have room.>
```

Name the wanted state, not the mistake. "The sleeves are slim and end at the wrist" works, "sleeves not so big" hardly.

## 5. Things held in the hand (used)

```
Model sheet for a 3D game prop. Image 1 is the style only. One single <long-handled baker's peel>, alone, exactly vertical, top end up, perfectly straight,
broad side to the viewer, orthographic. Chunky: 1.5 times as thick as a real one, handle long enough for two large hands. <Details.>
<Frame, background, light, exclusions as above.>
```
Second order: `Image 1 is the exact object. Paint it edge-on, turned 90 degrees around its long axis, same height, same positions of all parts.`

Rigid things only: a chain, a cord or a swinging part becomes a stiff piece, or a separate one with a joint, and the painting must show which.

## 6. Props, buildings, vehicles (used for props and buildings, vehicles adapted)

- Front: straight on, orthographic, eye level at half the height.
- Three-quarter: `turned 35 degrees to the right, seen from 20 degrees above, very long lens, hardly any perspective`. This view decides depth and top.
- Buildings: say what is behind the door and window (dark board, lit pane), otherwise a room is painted that nobody builds. Roof picture if the camera looks down.
- Vehicles: rear, its left side, three-quarter from behind, top; the driver separately. Wheels: `all wheels straight, tyres separate from the body, the wheel arch open`.
- Sets (three gravestones, five market stalls): one order per piece with the first accepted piece as reference, so that they are relatives and not copies.

## 7. Head enlarged and sharpened (used, 6 cents)

Cut the head out of the accepted front (about a square of 1.3 head heights), enlarge it to 1536, send it as the **only** picture (`"alone": true, "ref_px": 1536`):

```
Repaint this small enlarged crop as a crisp, sharp high-resolution version of exactly the same painting. Keep every shape, outline, feature, colour and
brush plane at EXACTLY the same position and size, same framing: it must overlay the original perfectly. Only add the sharpness that the enlargement lost:
clean edges of eyelids, iris, nostrils, lips, hair masses. No new details, no text, no border.
```
Lay it over the original half transparent. If the eyes have wandered by more than two or three pixels of the original, it is a new face: order again or push it back into place.

## 8. Height map from a view (used, about 120 times)

Also `"alone": true, "ref_px": 1536`.

```
Turn this painting into a precise grey-scale HEIGHT MAP (displacement map) of the same figure for 3D sculpting. Keep every outline, fold, strap and
feature at EXACTLY the same position, size and scale as in the painting. White = closest to the viewer, black = deepest. Background pure black.
Smooth gradients inside each form. Painted colours, light and shadows are to be ignored, only the form counts.
No colour, no lighting, no cast shadows, no highlights, no texture noise, no brush strokes, no text.
```
For faces add the order from the front: `nose tip nearest, then <beard, lips, chin>, brow, cheeks, eye sockets deeper, ears and neck deepest`.

What one gets: folds, straps, ornaments, wrinkles. What one does not get: the large form (a head comes out as a flat relief). Take forms up to about 3 % of the figure's height
from the map and build everything larger yourself. The eight-bit steps show on flat slopes, blur by about 2 pixels.

## 9. The top, as a paint-over of a render (used)

Render the rough model from above, flat colour, plain background. Send **only** this render (`"alone": true`):

```
This is a flat render of a game model seen from above. Paint over it in a painterly stylized game-art finish. Keep every outline and every part at EXACTLY the same position.
Materials: <the hat is dark green felt, the brim's edge is worn lighter; the shoulders are brass; the pack is brown waxed cloth>.
Soft even light, no shadows on the background, no new objects, no text.
```
We tried it with the concept painting attached "for the style": the model painted a new creature that fitted nowhere. So the materials go into words.

## 10. Material plate (adapted)

```
A flat, seamless-looking plate of <felt, dark green, coarse>, painted in exactly the style of image 1. Seen straight from above, filling the whole picture to all four edges.
The piece is <0.5 metres> wide in reality. Even distribution, no single spot that catches the eye, no large light or dark area.
Even light from everywhere, no shadows, no objects, no border, no text.
```
It will not be seamless even if you ask for it. That is what `tile.py` is for.

## 11. Icons and portraits (used)

See [plates-and-icons.md](plates-and-icons.md). The sentence for all icons stands there.
Portrait: `Head and shoulders of the exact character in image 1, in exactly the painting style, crop, light and background of image 2. Eyes at 40 % from the top. Expression: <...>.`

## 12. Scenes and places (adapted)

For mood: free, with light and composition, labelled "mood". For building rather this: the view from the game's camera over a **grey rough of the level** (render or screenshot), as the only picture:

```
Paint over this grey screenshot of a game level. Keep the camera, every block, wall and path at EXACTLY the same position. The large blocks on the left are <bakeries with striped awnings>, ...
Light: <late afternoon, warm, from the upper left>. No people, no text.
```
Then everybody sees how the place can look **at this camera**, and nobody plans a view that does not exist in the game. Details for builders come afterwards as single orders.

## 13. Words that go wrong

| Word in the order | What came | Better |
|---|---|---|
| "clear grey triangles under the arms" | grey triangles, painted | "the plain background is visible between arm and body" |
| "no horns, no cape, no ..." (long lists) | some of it | say what is there: "bare round head" |
| "left arm" | either | "the figure's own left arm, on the right side of the picture" |
| "same as before", "consistent" | little | attach the picture and name what stays |
| "isometric" | tilted, ornamented miniature with a base | degrees: turned 35, from 20 above |
| "epic", "masterpiece", "highly detailed" | more ornament, light effects | the material and the calm places |
| "T-pose" for a figure with wide sleeves | wings of cloth | A-pose 45 degrees, slim sleeves |
| "3D render" as a style | shiny plastic, hard shadows | "painted", with the anchor attached |
| "concept art sheet" | title, arrows, notes, small extra drawings | "one single view, nothing else in the picture" |
| "standing" | floor and shadow | "no floor, no cast shadow", feet described |
| "glowing" | halo over the outline | "saturated, bright in itself, without a halo" |

The lines about triangles, long lists and halo are from our own rejects. The others are experience with image models in general; try them on one picture.
