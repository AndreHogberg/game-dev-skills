# Services, sizes, cost, caps

State of names and prices: December 2026. Models are replaced every few months, so read the current page before you order:
[OpenAI image guide](https://developers.openai.com/api/docs/guides/image-generation), [its prompting guide](https://developers.openai.com/api/docs/guides/image-prompting),
[OpenRouter image guide](https://openrouter.ai/docs/guides/overview/multimodal/image-generation). A list of all models behind the router with what each accepts:
`https://openrouter.ai/api/v1/images/models`.

Contents: 1 what we paid · 2 which model for what · 3 size and quality · 4 edit or new · 5 the cap · 6 when an order fails · 7 local models

## 1. What we paid

| Kind of order | Size | Price of one picture | How many |
|---|---|---|---|
| Views, props, weapons with 2 to 3 references (GPT image model, quality high) | 1024 x 1536 | 0.047 to 0.050 dollars | 177 orders of this group |
| the same | 1536 x 1536 | 0.084 to 0.093 | in the same 177 |
| Paint-overs, height maps, close-ups, plates (Gemini image model through a router) | 2K | 0.056 to 0.058 | 323 orders of this group |
| the same | 1K | 0.038 to 0.040 | in the same 323 |

The size decides the price; the prompt costs nothing worth mentioning. A reference costs around 800 input tokens when you shrink it to 1024
pixels, that is 0.006 dollars, and that was enough for views (full size never tried). Exception: height maps and sharpened crops, which have to lie exactly on the original: 1536.

Subscriptions with a picture allowance (some command line tools of the model makers have one) made more than half of our accepted pictures without extra cost. They
stop in the middle when the allowance is used up, so the order list has to survive that: existing files are skipped, missing ones made next time.

Published output prices of the GPT image models at that time, without references, 1024 x 1536: low 0.005 to 0.02, medium 0.01 to 0.04, high 0.04 (model 2: 0.165),
xhigh 0.074, max 0.165. "High" of one generation is not "high" of the next. Test low for searching ideas, high for what will be built.

## 2. Which model for what

We used two families and never ran the same order through both on purpose. These are impressions:

- **GPT image models**: followed long orders with many conditions (pose, size in the frame, background), kept a design well over
  several views, took masks and several references. Version 2.6 can return a transparent background; ask for it in the prompt **and** in the request
  (`"extra": {"background": "transparent"}`).
- **Gemini image models**: stayed exactly on the original in repaints ("same positions, only sharper") and in height maps. That exactness was worth more there than anything else.
- **Others**: the router lists dozens. Before choosing: does it take reference images (how many), which sizes, what does it cost per picture, are its terms fit for selling the result?

**How to compare**: the same three orders (a front view, a back view from it, one correction) at both, look for the picture you would *accept*, and
divide price by accepted pictures. The cheaper model that needs three attempts is the dearer one, and your looking is the largest cost of all.

## 3. Size and quality

- Figures upright 2:3, wide creatures and winged ones square, vehicles from the side 3:2. A figure in a square picture wastes half the pixels.
- 1536 pixels of height were enough for a model that is 110 to 400 pixels high on screen. Colour that is projected straight onto a large hero for close-ups needs more, or a close-up of the head.
- 4K was never tried by us. Before paying for it, look at one picture's hands at full size: is it more drawing, or only more paint texture?
- Keep the PNG as it came. Everything after it (resize, cut-out) is done on copies.

## 4. Edit or new

| Situation | Order |
|---|---|
| Design is right, one thing is wrong | Edit: the picture itself as image 1, name the change, list what stays |
| Pose cannot be built from | Edit with the pose described anew. It worked nearly always, with a somewhat wider canvas |
| Idea is weak | New prompt. No edit makes a dull idea good |
| Two edits brought no improvement | New prompt, and first ask what in the *design* makes it hard |
| Only one region may change | Mask or marked overlay if the service offers it. The model may still touch the rest; if the rest has to stay pixel for pixel, lay the edited region into the original yourself |

Every edit paints the whole picture anew, so small losses add up. We stopped after two in a row, went back to the best earlier state and
put all accepted changes into **one** order.

## 5. The cap

- **Total and per name.** The total protects the owner; the cap per name keeps one hard figure from eating the money of the other twenty.
- **The script checks before each order**, with a reserve for each one in flight. A cap that is only checked afterwards is passed by the number of parallel orders.
- **Set the reserve above the dearest single picture** (0.25 covers the prices above up to 2K). With little money left use `--threads 1`, otherwise reserves block each other.
- **Set a limit at the service as well** if it offers one. The script does not protect against somebody using the key elsewhere.
- Tell the owner before starting: number of pictures x attempts x price, and how much of it is reserve. Our rule of thumb: number of wanted pictures x 1.5.

## 6. When an order fails

| Message | Meaning | Do |
|---|---|---|
| 429, 5xx | busy | wait, repeat (the script does, five times) |
| 401, 403 | key wrong or limited | stop, tell the owner |
| 402, insufficient quota | money or allowance used up | stop, everything finished stays |
| blocked by moderation | the content, or only a word in it | say plainly and harmlessly what one sees; if the content itself is over the line, change the design. The script does not repeat such an order |
| answer without a picture | the model talked instead | usually paid; say "return one image" in the prompt |
| connection breaks | unknown whether paid | the reserve stays booked until you compare with the bill |

## 7. Local models

Possible with a graphics card, and free per picture. Then the time goes into installing, licences (many weights forbid commercial use, read them) and
finding settings, and the card is busy while the engine or the 3D program want it. For our views we took the services; for a game that needs a thousand variants or whose
owner does not want to send anything out, the calculation can turn. We have no result of our own to report.
