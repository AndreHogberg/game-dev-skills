# Looking at a painting with a builder's eye

Contents: 1 what a painter's trick costs · 2 when views contradict each other · 3 what no view shows · 4 will it move · 5 generators instead of builders · 6 ten-minute check

We painted first and modelled the same pictures ourselves later. This list is what we would have changed in the paintings.

## 1. What a painter's trick costs the builder

| In the painting | On the model | Settle it in the painting |
|---|---|---|
| Strap disappears behind the arm and never comes out again | The builder invents its end, in every view another one | Let it end at a buckle or loop one can see |
| Cloth with only an outer side | From below or behind one looks through it, or into a black hole | Show the lining's colour somewhere: a turned edge, a slit |
| Skirt or coat in one piece around both legs | Rubber when running, legs pierce it | Two to four panels, slits at hips or front and back |
| Five layers one over the other (cape, collar, mantle, scarf, hood) | Each lower layer pokes through the upper one in motion | At most three at one place, clearly stepped in thickness |
| Hair as strands, fringe, feather down | Cards or thousands of triangles, flicker at a distance | Masses with a thick edge; 8 large feathers instead of 80 |
| Fine chain, cord, filigree thinner than 1 % of the height | Vanishes at game size, flickers, costs much | Thick links, a plait, a relief on the surface |
| Ornament over the entire surface | No place for the eye, no place for wear, everything equally loud | Ornament on edges and one main place, calm in between |
| Eyes, mouth, visor as a dark hole | From above no eyes at all | Light in the hole, a bright lining, the rim higher |
| Hand hidden behind the object it holds | The builder invents a hand, the animator another grip | Empty hands, object separate |
| Bent, turned, "dynamic" pose | Everything has to be bent straight before rigging | Pose only for mood pictures |
| Asymmetry everywhere | Nothing can be mirrored: twice the work and twice the texture | One big asymmetry, the rest symmetrical |
| Two armour plates touch at the joint | They saw through each other when it bends | A gap with soft material at elbow, knee, armpit, hip, neck |
| Painted shine and shade | Shines from the same side for ever, also at night | Flat light. If it is there already: press light and dark together before projecting |
| The same emblem in front and side view | Exists twice on the model | In the note: exists once, there |
| Transparent things (veil, smoke, glass bell) | Special material, sorting mistakes | Decide: solid sculpted form, or an effect that the engine makes |
| Fur | Either short and painted on, or expensive | A silhouette of thick tufts, painted surface |

## 2. When views contradict each other

They always do, a little (table in SKILL.md). Decide **once**, before building, and write it down. If one lets the average win, one gets a figure that is wrong in every view.

Order that worked for us:

1. **All views to equal height**, crown to sole. If hat or hair differ, use sole to chin or sole to belt instead.
2. **Front wins** in heights, widths, number and place of details. Everybody looks at it, and it was the accepted one.
3. **One side wins over the other** in depth. Choose in this order: first the one that is **complete** (count fins, straps, teeth, fingers against the front), then
   the one that stands **upright** and has the fuller, more believable depth, and only last the one whose heights fit the front. Heights can be moved in a minute; a missing fin,
   a body leaning back or a flattened chest cannot. Do not average the two. (Our first version of this rule had the heights first. A tester
   followed it on a creature and got the side that leaned back, was narrower and lacked two fins.)
4. **The back wins only for things that exist only there** (pack, seam, back of the head). Its outline is ignored where it differs from the front.
5. For **animals and vehicles the side view wins** over front and back, because length and legs stand there.
6. **Move rows instead of compromise**: if belt, buttons and finger tips lie three percent higher in the side painting, that painting is stretched in strips until they fit.
   `scripts/fix_views.py` does it (`--move left 0.42=0.36`: what lies at 42 % here lies at 36 % in the front), and every later step (tracing, projecting colour) lies right.
   **Everything in the row moves along.** If the belly line goes up by 6 %, the hand hanging beside it goes up too, and the arm is now too short. Then choose the marks on the trunk, and
   write into the note "arm length and hands count from the front"; or cut the arm out of that view, since the front shows it anyway.
7. If a part still does not fit (a lantern hanging lower, an arm in another angle), **delete it** in that view. A hole is better than a wrong thing projected onto the model.

Typical errors of our bought turnarounds, for looking at specifically: figure in one view up to 23 % smaller; the second side view drawn 16 % narrower; one side view leans back further than the other;
wings behind a fifth narrower than in front; the hem of a cape higher at the back; a pouch changes sides; in the back view hands and boots simply mirrored from the front (thumbs on the wrong side).

## 3. What no view shows

Four views show no top and no underside, nothing behind an arm, no inside of hood, sleeve and mouth. With a camera from above exactly the missing part is the most visible one.

- List what is missing (crown, shoulders, back of the pack, sole, inside of the hood) and say for each: painted, or free for the builder.
- Front paintings mostly look slightly from above. So hat brim and shoulder have a thin strip of their top surface, and projected onto the model it runs along the edge as a wrong colour. Say so in the note.
- Paint the top only when the rough model exists (paint-over of a render, [prompts.md](prompts.md)), because before that its outline is a guess.

## 4. Will it move?

Go through the movements the game really needs, on the painting, with a finger:

- **Raise an arm above the head**: does the shoulder plate touch the head or helmet? Does the mantle go along? A plate that ends at the shoulder bone rises with the arm; one that lies on the neck stays.
- **A long step, a crouch**: where does the skirt split? Does a knee plate have room above and below?
- **Look down, look around**: collar against chin, beard against chest plate, long nose against scarf, antlers against the pack.
- **Lie down after losing**: a pack as large as the body, or big wings. Then somebody has to plan that.
- **Both hands to the weapon**: can the forearms cross in front of the belly, or is there a barrel in the way?

What is stiff, what swings, what is separate stands in the note. The rigger is glad about it (`game-rigging-animation`).

## 5. Generators instead of builders

If an image-to-3D model gets the pictures, its demands are stricter, since it does not think along:

- The views have to have the same height and pose, otherwise the generator builds double contours, a second arm, a flat back.
- A floor shadow becomes a plate under the feet. A halo becomes a lump. A thin strap becomes a crumb trail.
- Front and back decide the coarse form; side views help, if they fit. A contradicting side view does more harm than none.
- An emblem that stands in two views is made twice.
- Open the result from the game camera first, and look between the legs, under the arms, at the hands.

We made dozens of models that way and in the end built almost all anew by hand, because edges were soft and hands, straps and cloth melted into each other. Try **one** of each kind and let the
owner decide before making the paintings only for the generator.

## 6. Ten-minute check before acceptance

1. `turnaround_check.py` with the sheet: is the outline it found right, then height, outline, gaps. `fix_views.py` for what can be repaired.
2. Full size: hands, feet, face, each fastening. Follow every strap with the finger from beginning to end.
3. Side by side: the same five things in all views (belt height, hem, emblem, pouch, shoulder). Where do they contradict?
4. The five movements from section 4.
5. `cast_sheet.py`: at game size beside the others.
6. Write the note. If you cannot decide a line of the note from the pictures, the builder cannot either: correct the picture.
