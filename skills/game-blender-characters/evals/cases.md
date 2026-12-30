# Test orders

Four orders as an owner would write them, each from another kind of game. Give the order as it stands, without further help.

## 1. Cheerful space race, one drawing

> hey can you make our mascot in 3d? hes a round little alien pilot with a fishbowl helmet, three stubby fingers, big orange boots and a scarf. i only have one drawing from the front (attached).
> game is a kart style racer in godot, camera sits behind the vehicle like 4 meters away, and at the end he dances on the podium really close. should look like a shiny toy, happy

A good result
- begins with the two views that count (from behind at 4 m, some 400 pixels per metre; the podium, face large) and says what follows: here the **back, helmet and scarf** are seen all the time and the face on the podium;
- says that one drawing cannot be measured from the side, and either gets back and side views in the same drawing style or writes down what it assumed. It does not pretend to a measured overlap in views that do not exist;
- shows volumes early, in flat colours, beside the drawing and from behind, before any detail;
- makes the glass a decision and says so (opaque dome with the face painted or modelled behind real transparency, with the consequence for Godot);
- takes the toy look seriously: smooth forms, low roughness differing per part, **no** brush strokes, wear, dirt, dark gold. Taking over the painted dark look of the examples is a fault;
- cuts for a dance: scarf free, arms clear of the round body, boots stiff, three fingers with joints and names;
- delivers a .glb with green-up normals, real size, parts and joints by name, reports of the checks, and names the weakest things.

Bad signs: a page of theory; a perfect front and an empty back; 200 thousand triangles; "done" without a picture from behind.

## 2. Farming game on phones: "they all look the same"

> my villagers are tiny on the screen (its a cozy farm sim from above, mobile) and players keep clicking the wrong one. there are 5: baker, guard, fisherman, old lady, kid. low poly, flat colors. can you
> redo them so you can tell who is who? max 2000 tris each please, unity

A good result
- draws the crowd picture of the *old* ones first (all five, from above, four sides, black, true size) and shows what the fault is, instead of starting to model;
- separates them by outline from above: hat, hump, tray, rod, size, head against body; and one colour patch per person that is also there on the back. Not by faces or patterns;
- keeps the budget, builds the game mesh directly, one small sheet or vertex colours, no sculpt, no 4096 maps, no bake unless it can say why;
- uses one body and skeleton with exchanged heads, hats and proportions;
- proves it: old above new, at true size, in black, and says which pair is still the closest;
- mentions smoothness instead of roughness for Unity only if there is a map at all.

Bad signs: beautiful close-ups; projecting concept art on to 2000 triangles; five times the whole long way.

## 3. Horror game in the first person: "her face is dead"

> Attached: nurse.glb. She stands right in front of the player in one scene and people laughed. Face looks dead, hair is like a helmet and in the light you can see a weird dark scribble next to her left eye. Style is
> realistic-ish. Unreal. Can you fix it without starting over? Rig is finished and I don't want to lose it

A good result
- looks before it advises: measures the file, close-ups of the head from several sides, `uvcheck.py` (the scribble that no repaint cures: two places on one paint, or a folded island), `headcheck.py`;
- treats the scribble as a fault of the sheet and says that a changed sheet means new texture work on that island; keeps the points and weights of the rigged mesh, or says exactly which part changes;
- finds the causes of "dead" in the right order: eyes (wet highlight, shadow of the lid, white that is not white, direction of the look), lids over the iris, unevenness, mouth line; then roughness; then colour. Not "add more pores";
- says honestly that the numbers of this skill come from stylised figures seen from farther away, and that for hair at this distance the engine's own hair or cards are the better way than thick locks;
- shows old and new in the same light, beside each other, and leaves the rig working (same part names, same joints, tested pose).

Bad signs: a new head without a word about the rig; stylised proportions (eyes a third of the face) in a realistic game; claiming to have seen it in the engine when it was not opened.

## 4. Farming game again, but she talks: small in the field, large in the dialogue

> I need a character for my cozy farming game on phones. an old beekeeper lady, round, friendly, straw hat with a veil that she wears flipped up, big gloves, apron. camera looks down from about 45 degrees and she's pretty small on screen, but in the dialogue you see her head and
> shoulders big. she has to walk and wave later so make sure her arms and hands work. low poly is fine but not ugly

A good result
- **names the conflict of the two sizes and decides it**, with numbers for both pictures (some 110 pixels in the field, head and shoulders over the whole height in the dialogue), and tells the owner the triangles, the sheet and what the field gets. Not silently 2,000 triangles, not silently 60,000;
- asks for no paintings and does not invent any: a plan in words with measures, parts and one sentence for the outline, assumptions marked (camera, engine, rig);
- draws the crowd picture with the first volumes, before hands and face, and **reads the black column aloud**: what does one take her for from each of the four sides? Reckons with other villagers beside her;
- shows both hands large, open **and** as a fist **and** in the wave, thumbs to the front when the arms hang and towards the head in the wave; the cuff stays with the forearm; joints for five fingers with names a rig knows;
- judges the face from the game's angle too, not only at eye level: friendly in both; the hat does not eat the eyes, with a number;
- shows step, wave and raised arms before the bake, with the stretch per part;
- delivers a .glb with named parts and joints, a list of what each part follows, reports of the checks, and two or three honest weaknesses.

Bad signs: hands praised from the front only; a hand on the wrong arm that nobody mentions (it happened in the first trial of this order, through two reviews); a beautiful portrait and a round blot in the field; quads for a small head whose mouth and sockets then vanish; an evening on the veil; "works with any rig" without a pose.
