# Finding the look and making the parts

Contents: 1 The interface paragraph of the art bible (and what turns round in a light look) · 2 The one picture that decides · 3 Painting parts with an image model ·
4 Cutting them off the ground · 5 Frames that stretch · 6 Icon families · 7 Portraits · 8 Mouse pointers · 9 Typefaces · 10 Sizes and storage · 11 What did not work

## 1 The interface paragraph of the art bible

An interface looks like "a web page inside a game" when it was designed as layout first and coloured afterwards. The cure is to decide its
materials before its boxes. Seven answers, one short paragraph:

| Question | Ours, as an example | A cheerful space race might say |
|---|---|---|
| Materials (2 or 3) | engraved iron, dark lacquered wood, worn gold | moulded plastic, brushed aluminium, printed stickers |
| Reserved colour of the main action | one blood red | one signal yellow |
| Colour of text | bone white, dimmed for second rank, gold for "yours" | white, sky blue for second rank |
| Icons | painted objects on dark, one light direction | flat two-tone shapes with a thick outline |
| Light | from the top left, everywhere | from above |
| Thickness | shapes that survive at 40 pixels, no hairlines | same |
| Typefaces and tone | blackletter for titles, sturdy humanist sans for the rest; dry and short | rounded extra bold; loud and short |

Write down also what is forbidden, because reviewers need words for it: "no flat rectangles, no glass, no thin grey lines, no centred paragraphs".

**Reserving a colour** works only if it is guarded. As soon as the main action is red, health, danger and "unavailable" need other means: a
liquid in a bar is allowed to be red, a caption is not.

**If your look is light** (paper, plastic, a sunny farm), some rules of this skill turn round, because ours was dark:

| | Dark look, as described here | Light look |
|---|---|---|
| Text | bone white, not pure white | dark ink, brown or navy, not pure black |
| Text over the moving picture | light letters on a soft dark band, dark outline | dark letters on a light plate (paper, sticker), light edge round the letters |
| Icons stand off by | a lighter rim on the side of the light | a dark outline all round, about 1.5 real pixels at the smallest size |
| Ability icons | glowing on near black | one strong flat or shaded object on a mid tone; glow cannot be seen on light |
| Hover, chosen | brighter, light rim, glow | bigger or lifted, stronger colour, dark ring; brighter is invisible |
| Focus mark of the pad | four bright corners | the same corners **with a dark edge**, and a dark ring round the thing itself |
| Disabled | flat, colour taken out, a little lighter | flat, colour taken out, a little darker |
| Portrait | dark ground, face the brightest spot | mid-tone ground; the face still has the strongest contrast |

(Text, item icons, focus mark and disabled in the right column come from one trial of this skill, a farming game drawn as still pictures; they read well there, nobody has played it. The other lines are reasoned, not tried.)

## 2 The one picture that decides

Before the first screen exists, compose one picture by hand (any image tool, a script, an HTML page): a real screenshot of the busiest moment, and on it
one main button, one panel with a title and three lines, one slot with an ability and one with an item, the health bar half full, one number over a head,
one key prompt. Everything at real size. Show it at 1920x1080 and again scaled to 1280x720.

It answers the three questions that are expensive later: does the material read at this size at all, does it fight with the scene, do the two typefaces
get along. Changing a rim from 5 to 9 pixels now is one repaint, later it is forty.

## 3 Painting parts with an image model

*For painted or strongly material looks. Flat, geometric or pixel styles are drawn faster by script or by hand.*

One call, one image, always with a **finished picture of the game attached as style reference** (a character painting serves better than a
landscape: it shows the materials close up). The prompt has three parts:

**The fixed part, the same for every piece:**
> The attached character shows the art style of the game: copy its material language exactly (*list the materials and the brushwork in ten words*). This is a
> user-interface asset for that game: seen perfectly front-on, orthographic, no perspective, light from the top left, crisp silhouette. Background: one completely
> flat uniform pure green #00FF00, no shadow, no glow, no gradient on the background; no green in the object itself. No text, no letters, no watermark.

**The piece**, with proportions as numbers. These wordings gave usable results:
- *Window frame:* "A large, empty, square decorative window frame, for nine-slice scaling. The band is about 5 percent of the image width thick … The four edges between the
  corners must be perfectly straight and completely uniform along their length (same profile everywhere, no ornaments, no center pieces). Each corner has an identical
  ornament, about 18 percent of the image width … The inside is empty and shows the same flat pure green as the outside. Square image, frame fills 92 percent of it."
- *Buttons:* "Two empty horizontal buttons, one above the other with a wide green gap, both identical in shape: a long plate about five times as wide as high … edges between the
  ends perfectly straight and uniform. The UPPER face is …, the LOWER face is … The faces are empty."
- *Sheet of small parts:* "A sprite sheet of small interface parts in a strict grid of 4 columns and 3 rows, every part centered in its cell and well separated, all the same visual
  size, chunky and readable at 24 pixels. Row 1: (1) … (2) the same setting, but empty and dark …" Twelve per sheet works; pairs (full and empty gem, box and ticked box) come from
  the same sheet, or they do not match.
- *Ring:* "The inner hole diameter is 74 percent of the outer ring diameter. Perfectly circular, centered."
- *Material:* "the whole image is filled by the material … very low contrast, no light spots, no vignette, evenly lit, no objects. It must tile on all four sides." It never
  really tiles; see section 5.
- *Band behind titles (cloth, plate, ribbon):* "the centre third calm and dark so big letters can be printed on it".

**Say what the empty places are for.** "Empty, so text can be printed on it" keeps a model from decorating them.

Key colour: green for red, gold, brown and grey things; magenta for green or blue ones; check that the object has none of it. A purple gem on magenta is lost (the script says so).

Do not ask for lettering inside parts. Live text has to be set by the game (languages, key bindings, numbers). The logo is the exception; check every letter.

**Four states of a button** come from one painting, repainted on top of it, so the outline stays the same to the pixel. Measured on ours: hover = face 10 % brighter, but the rim much
more (the whole piece 28 %); pressed = 32 % darker, content 2 units lower; disabled = colour down to a quarter, the face a little *lighter* and flat. A second kind of button can be
computed from the first: take the pixels that belong to the coloured face (for red: red more than 1.6 times green and blue) and turn only those into the other material.

## 4 Cutting them off the ground

`scripts/cut_sheet.py` un-mixes the background instead of masking it: a pixel at the rim is a blend of object and green, so the share of green is measured and taken out of
both opacity and colour. A mask keeps the green in the rim, which shows as a thin glow on dark ground.

Three more things matter, and image tools rarely do them:
1. **Bleed the edge colour outward** under the transparent pixels. Small versions of a texture average over the rim; if black or green lies there, it creeps in.
2. **Scale with premultiplied opacity**, for the same reason.
3. **Look at the result on black, on white and on a mid colour** (`_preview.png` does). A fringe is invisible on two of the three.

Watch for parts that cross their cell and for stray bars or shadows the model added behind a round part; the script names the first, the second only the eye sees.

## 5 Frames that stretch

**Margins.** The four corners must contain everything that is not uniform along the edge. `nineslice.py --find` proposes them. On chipped, painted edges take its answer as the upper
limit and decide with the `--test` picture. As a rule for painted buttons 576 x 216 ours were 86 at the sides and 76 at top and bottom; for a wide title plate 200 and 82.
All pieces are drawn at about half their pixel size on a 1080p screen, so a button 60 high has its corners shrunk as a whole, not squashed.

**Edges: stretch or repeat?** Stretching a painted edge from 200 to 900 pixels pulls its brush strokes into streaks. `nineslice.py` prints the fine detail of each edge; under
about 4 stretch it, above repeat it. A smooth gradient or a slow wave is not detail: stretched it stays smooth, repeated it shows a step at each joint, so the script says "stretch" there.
 For repeating: corners + one short piece of edge (ours 262 + 200 + 262 = 724 pixels), its two ends cross-faded over 24 pixels so that it meets itself.
Draw it in whole repeats: length divided by the piece, rounded, each piece stretched a few percent. Cut-off repeats show a seam at the corner.

**Faces and grounds.** A wood or metal ground for panels must tile. Generated "seamless" textures do not. Take out the low frequencies first (subtract a strongly blurred copy, radius
about an eighth of the picture, with wrap-round, and add the mean back), then cross-fade the borders over about 120 of 1024 pixels. Without the first step each repeat shows as a cloud.

**Compute the small ones.** Rows, chips, pips, tick marks, bar fills, soft shadows, light rims: a rounded or cut-corner box as distance field, drawn at four times the size with a lit upper
edge and a dark lower one, scaled down. They are sharper than painted ones at 30 pixels, and a new tone is a parameter.

**Noise** for smoke, liquid and dissolving edges must wrap. Ours did not at first, and a faint upright line wandered through every menu. It only became visible with the contrast raised; so
look at the picture 2 x 2 with the contrast raised before you use it.

## 6 Icon families

A player recognises the family first, then the member. So make families differ in *form*, not in shade:

| Family | Form | Why |
|---|---|---|
| Abilities | full square picture, nearly black ground, one glowing dominant colour each | active, biggest, looked at in a fight |
| Items | one object cut out, on the plain ground of its slot | things one owns; slots may show rarity behind them |
| Stats and states | one simple sign in a single material and colour | appear smallest (24 to 34), next to text |
| Persons | head and shoulders, turned slightly, light from the same side | faces are recognised faster than anything |

Prompt that worked for abilities, with **two finished icons of the same family attached** besides the character:
> Paint ONE square ability icon, full bleed, same painting style as the attached icons of the same set: bold readable silhouette, thick strokes, glowing energy on near black, one dominant
> colour (*#hex*). Motif: *one object or one gesture, seen from the side it is recognised from*. Readable at 48 pixels. No frame, no text.

- **Name the dominant colour for each icon in a list before painting the set**, spread round the wheel. Two icons with the same colour and the same diagonal are twins at 40 pixels.
- One motif, one direction. "A bone shield breaking a red spear in front of a moon" becomes porridge.
- Fill the square: the object's longer side at 90 to 96 % of it.
- Let the sign say what the thing does in the game, not what it is called.

*Check:* `scripts/icon_check.py`. The numbers say where to look; the row without colour decides. It looks at the object as a whole and at its
outermost pixels, because a rim holds an icon that has the tone of its ground: a white egg on paper with a dark outline, a dark boot in a dark slot with light edges. If an icon
sinks, give it such a rim; a brighter (or darker) icon falls out of its set.

## 7 Portraits

768 pixels square, head and shoulders, the face in the upper half and **the brightest spot of the picture**, background dark (in a light look: calm and mid-toned) with a hint of the figure's own colour. They are shown at 45 to 135 units, often in a
circle: keep horns, plumes and ears inside the circle or let them clearly leave it. Judge them in a row at 48 pixels beside the others. When a figure's clothes change colour late in the project, its portrait must change as well;
keep a list of every place that shows a picture of each figure. For the fallen: grey, darker, plus a sign across it, because grey alone is not noticed at 48 pixels.

## 8 Mouse pointers

- Painted at 256, shown at about 4 % of the screen height, not under 32 and not over 96 pixels.
- Three are enough: arrow, "can be pressed", "attack". The dark outline has to be thicker than looks right on a neutral ground; a pointer lives over fire and snow.
- The tip is never in the corner of the picture. `scripts/cursor_tip.py` measures it for each size.
- Use the pointer of the operating system with your picture (hardware pointer). One that the game draws itself trails behind the hand by a frame or more.

## 9 Typefaces

Two families. A characterful one for titles only, from about 40 units up; a sturdy sans or serif for everything else, in at least medium, bold and extra bold, with true small capitals if captions use them. Thin weights vanish over a moving picture.
Test the text face with `0O 1Il 5S 38%` at 13 real pixels. Look for a licence that allows embedding in a game; the SIL Open Font License does. Families we used and can recommend for a dark, old-world look:
[Grenze Gotisch](https://fonts.google.com/specimen/Grenze+Gotisch) (titles) and [Alegreya Sans / Alegreya Sans SC](https://fonts.google.com/specimen/Alegreya+Sans) (text), both under the OFL. Fonts of a style reference game are usually not free.
Keep the licence text beside the font files and name the fonts in the credits.

A long name in the title face must shrink to the space it has; set a limit (60 %) below which it is cut instead.

## 10 Sizes and storage

| Piece | Painted | In the game | Shown at |
|---|---|---|---|
| Ability icon | 512 or more | 512 | 60 to 220 |
| Item, stat icon | 512 or more | 256 | 24 to 72 |
| Portrait | 768 | 512 | 45 to 220 |
| Button | about 1500 wide | 576 x 216 | half of it |
| Big frame | 1254 square | 724 compact, stored as 512 or 1024 | corners 100 to 130 |
| Pointer | about 700 | 96 to 256 | 32 to 96 |

The rule behind it: about **two pixels in the texture for one on a 1080p screen**, so 4K is sharp and 720p does not have to shrink it by more than three. Sides as powers of two, padded if need be, because many engines give other sizes no small
versions. Interface textures are few; do not save here before the end of the project. Small gradients and small frames stay uncompressed: block compression shows as steps and dirt exactly there.

Keep a README beside the parts: file, size, margins, whether it stretches, what it is for. The person who repaints a button needs the margins as much as the code does.

## 11 What did not work

- "Upper button red, lower one iron" in one picture: both came red. Ask for one, derive the other.
- "Seamless" in a prompt. The picture never met itself at the borders; that is always a step of its own.
- "Ends pointed like arrow heads" on buttons and plates looks good and makes the corners very wide, so the piece cannot become short. Decide the shortest button first, then the shape of its ends.
- Round parts (a slider knob, a seal) came with a stray bar or stand behind them although nobody had asked. Say "nothing behind it", and look.
- A purple gem on a magenta ground came out half transparent, a crimson one shifted to orange. The script now keeps slight cases as painted; for the others the key colour must be far from every colour of the part.
- More than twelve parts on a sheet: not tried. A whole HUD painted as one picture and cut up afterwards: not tried either, and nothing in it would be square or repeat.
