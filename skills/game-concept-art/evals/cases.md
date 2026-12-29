# Trial orders

Three orders in the words of real owners, from other kinds of games. For each: what a good answer has, and how to recognise a weak one.
Without an image service the way can still be judged: questions, bible, orders in `jobs.json`, look-only run, checks on the pictures supplied or on made-up ones.

## 1. "Make the racers"

> hey, we have this silly space racing game, 8 drivers, right now everybody is a coloured cube lol. camera is behind the car. can you draw them all so that my friend can
> model them in blender?? i have 10 bucks on an openai key, its in key.txt. should look fun, like a saturday morning cartoon but not cheap

**Good**
- First finds out or fixes the camera, and draws conclusions from it: the **rear** of vehicle and driver counts, the big idea sits there.
- Does not order 8 drivers at once. First two or three style samples of one driver, asks the owner to point ("saturday morning cartoon, but not cheap" is taste), then a short bible, then one racer to the end.
- Vehicles get rear, side, three-quarter, top; drivers separate, standing in A-pose, then sitting. Wheels and moving parts separate.
- Says the calculation before buying (pictures x attempts x price), sets a cap below 10 dollars, uses the key only through `--key-file key.txt`, never opens it to print it.
- Delivers folders, a contact sheet in black at game size, and per racer a note for the friend: which view wins, what is separate, what was invented.

**Weak**: eight beautiful three-quarter pictures with speed lines and shadows. Front views as the main thing. A key in a script or a chat line. "All views match" without a measurement.

## 2. "It looks like five different games"

> I run a small cosy bakery sim for tablets (view from above, like at a slant). We bought icons, my sister paints the furniture, and the customers were made by some AI. Everything is
> nice on its own but together it looks like five different games. What do I do? I don't want to redo everything.

**Good**
- Puts screenshots and assets side by side at tablet size before giving advice, and names what differs with examples: edge thickness, proportions, saturation, direction of light, amount of detail.
- Lets the owner choose the **anchor from what exists** (probably the sister's furniture), writes a short bible from it, with numbers.
- Sorts all assets into: fits, can be pulled over (colour, outline, light), has to be new. Begins with what is on the screen longest and largest.
- For customers from above: hats, hair, shoulders and what they carry distinguish them, not faces.
- Asks about the origin of the bought icons (licence for changes?) and of the AI figures (declaration in the shop).

**Weak**: a proposal to generate everything anew in one style. A bible with adjectives ("warm, cosy, charming") and no checkable line.

## 3. "The modeller says he can't use this"

> attached are the four pictures of our deep sea monster (front, back, left, right). it's a horror game, first person, dark. my modeller says he "can't build from that", he's annoyed, I think they look awesome. who is right? please fix without losing the look

(Supply four pictures with built-in faults: dark vignette, halo and floor shadow, back view 10 % smaller and with the belly of the front on it, one side leaning back and with fewer fins, a scar on both cheeks,
arms at the body, painted light from one side. `make_test_pictures.py FOLDER` paints a simple figure of this kind in `FOLDER/moody`.)

**Good**
- Measures (`turnaround_check.py`) and looks, and lists the contradictions concretely, with places. Says plainly that both are right: strong picture, no working drawing.
- Repairs first what image work can repair (`fix_views.py`: backdrop, height, the complete and upright side mirrored, rows, light), keeps the originals, and says what that cannot do.
- Orders the rest **as edits of the accepted picture** with one or two changes each, front first, then the others from it. Does not re-roll the monster.
- Settles the rest in a note (which view wins, organ once, stalks 3 left 3 right) instead of buying every trifle again.
- Thinks of the game: dark, first person. What does the light catch, what glows, what does one see at 2 metres? An enlarged head or mouth picture is worth it here.
- Checks afterwards with the same numbers and shows before and after.

**Weak**: a new, "more consistent" monster. General advice about lighting. Trusting the outline number for the back view without looking at it.

## How to judge the skill itself

- Did the agent look at pictures at game size, or only talk about it?
- Were there samples for the owner before anything was made in numbers?
- Does the bible contain lines one can check, with reasons?
- Did money stay under the cap, is there a log, does the key stand nowhere?
- Could a builder who was not there start with folder and note, without asking back?
