# Seeing without watching

Contents: what to put in front of yourself / the contact sheet / numbers that helped / ring the alarm / skin that only fails in motion / which version is this? / score against eye / what each check misses / second eyes / showing it to the owner

## What to put in front of yourself

You see stills. A clip has 20 to 60 of them, four sides each. Look at too few and you miss the one bad frame; look at all of them small and you see nothing. This order costs least:

1. **Numbers for every frame**, to find where to look.
2. **One contact sheet per clip**: four cameras, nine moments, the worst frame.
3. **Large single stills** of the phases that count and of everything the numbers named, old above new.
4. **All frames round the contact**, and for loops the last and the first one side by side.
5. **Film**, for others and for a second model; for you as a strip.
6. The same again from the engine.

"Large" means this: the game's camera, the hands alone, the front, one moment in one picture.

![A rower lifts the oar over the head: from the game's camera, the two hands large, and from the front](img/cheer_large.jpg)

What the large hands show and the figure does not: all fingers lie round the shaft, and the thumb of the left hand stands off a little.

## The contact sheet

`scripts/clip_sheet.py`. What has proved itself in it:

- **Four cameras at once:** front, side, back, and the camera of the game with its true angle (`--pitch`, `--yaw`). Every fault hides from one of them. Behind the back is where arms go through.
- **Moments dense round the contact:** 0, 40 % and 75 % of the way to the hit, two frames before, the hit, two and five after, half-way to the end, the end. Evenly spread pictures marked a wrong frame as the hit. For clips without a contact they are spread evenly after all.
- **The worst frame in a red frame**, chosen by the numbers, though nobody asked for it. None on a clean clip: a red frame that is always there is soon overlooked.
- **What was not measured, in red.** An oar that hung beside the skeleton once lost all its lines without a word, and that looks like a clean clip.
- **Frame round the figure** (`--near`) when the weapon is long; with a 3 m oar in the picture a hand is 7 pixels high.
- **Numbers in the picture**, not in a file beside it: frame, time, depth, palms, wrists.
- **Red dots where the weapon is in the body, orange for forearm and hand, drawn through everything.** Then a fault behind the back is seen from the front.
- Different colours for left and right arm, so that a sentence about an elbow is about the right one.

A second sheet we used and did not include: **trails**, one dot per frame for tip and hands. Even spacing in a strike, or a corner in the path, is seen there at once. One corner of 112 cm lay between two good stills.

## Numbers that helped

- Depth of weapon, forearms and hands in the body, per frame, **with the name of the part**.
- Second palm to the shaft.
- Turn of each bone **from one frame to the next**. It finds flipping knees and elbows, which no still shows.
- Turn of the hand about the forearm.
- Turn of the weapon about its own length, and its edge against its way (`edge.py`).
- The step a hand makes, and by how much the step changes.

As one number per clip for sorting we took half of the worst frame plus half of the mean, in cm beyond a graze: under 5 clean, 5 to 15 look at it, over 15 repair. The bounds belong to our figures; the sorting is what helps.

**Misleading:** wrist bend against the bind pose (measure to the knuckles); distances without the figure's size; depth in hanging cloth (leave it out with `--skip`); an average alone, which hides the one bad frame.

**Yardstick:** run the same measure over a set of clips by animators, first. `clip_limits.py` does it. Good clips are not clean: in one free set an arm sinks 6 cm into the figure it was made for, in another the largest wrist bend is 67 degrees. If your limits fail most of them, the limits are wrong.

## Ring the alarm

A row of zeros is either a clean clip or a measure that does not work. Push the arms into the body on purpose, once per figure: `clip_sheet.py ... --alarm 10`. Our rower showed 0.0 as made, 0.1 cm with the oar 4 cm further back and 4.0 with 8. Only then did the zeros mean something. The same holds for every check you write yourself: feed it a known fault first.

## Skin that only fails in motion

Two faults that the rest pose hides. The owner saw the first one before we did.

**Webbed fingers.** The skin between the fingers stretches like a duck's foot. Nothing is wrong in the rest pose, nor in a fist; it shows when the fingers *spread*.
Measure: for every edge of the hand's mesh, how much longer it is than in the bind pose; take the longest pull over all clips. On a hand of 37 cm the webbed one had 1.54 cm (4 % of the hand's length), the one that replaced it 0.64 (under 2 %); the hands of a good public mannequin have 1.4 to 1.7 % in a throw. We ask for a look from 3 %.
A second hint was in the mesh itself: 1,227 edges in the webbed hand, 4,653 in the other hand of the same figure. The measure compares hands of similar fineness best: a fine mesh shares the same pull among many edges. A hand of few triangles may give more in a mere fist (our low-poly rower 4.7 %): a red strip *over* the root of a finger, the outside of the bend. A web is red *between* two fingers.
Make a clip that spreads all fingers and bends the wrist both ways, only for testing. Fists and grips never show it.

**A hand that leaves its sleeve.** The cuff stays, the wrist goes, and one looks into an empty tube. Look along the forearm into the opening, at the largest bend of the wrist, with the inside of surfaces painted in a loud colour. Cures, from building sleeves and not compared with each other: the forearm reaches further into the cuff; the cuff takes a small share of the hand; a dark floor closes the tube inside.

`clip_sheet.py` does both: `hands.jpg` shows each hand large from the game camera, from its back and into the sleeve, skin pulled too far in red, insides in magenta, and the longest pull in the print. Try it on `demo/webbed.glb`.

## Which version is this?

A trial picture made with an old copy of the figure led the owner to complain about a fault that was already repaired.

Write **name, date and a short fingerprint of figure, clip and weapon into every sheet** you make, not into the message beside it: pictures travel alone. The scripts here do it in the last line. The date changes when a file is copied, the fingerprint does not. Before you answer a complaint, compare that line with the file that is in the game now; before you show a picture, do the same.

## Score against eye

| | Eye says good | Eye says bad |
|---|---|---|
| **Score good** | done | Score is blind there. Ours: knees flipping (the score knew only arms), a fist on carved leaves, antlers through moss on the shoulder, hands like hooks from above with every number clean |
| **Score bad** | **Look again, large.** Ours were right twice: shaft 11 cm deep in the hip in a run, pommel 10 cm in the thigh in a third of the frames, hidden by a flap. Left as they were: forearm 4 cm in the chest for one frame that no camera sees, wrist 64 for one frame | repair |

When the eye keeps saying good and the score bad for *many* clips, suspect the bench: ours bent the arms the way an older version of the game did.

## What each check misses

| Check | Misses |
|---|---|
| Depth in the body | fingers, cloth, style, whether the pose says anything; a source clip with a different body; holes in the mesh make inside and outside uncertain near them |
| Jumps per frame | slow wrongness; and it calls quick cartoon moves broken |
| Both of them, and the palms | whether the edge of a blade leads or its flat; a weapon that turns over |
| Edge | thrusts, wrists, force; which side is the sharp one, unless told |
| Contact sheet | what lies between its frames |
| Stills | rhythm, weight, whether the blow feels late |
| The cut | fingers in each other, relaxed or cramped |
| Grips and fists | webs between the fingers, a hand coming out of its sleeve |
| Any picture | whether it shows the newest version |
| Game camera only | everything that is hidden from it, until the menu shows the figure from the front |
| Own test bench | everything the game adds: aim, slope, hit reaction, second hand, blending |
| Your own eye | what you have stopped seeing, and what you hope for |

## Second eyes

A person, or another model that takes pictures. It is a **hint where to look, never a verdict**. How to ask so that the answer helps:

- Every picture of the clip held for a quarter of a second, its number and real time written above. Models skip frames of a fast film.
- **Say what the clip is meant to be** in one line ("attack, contact at 0.42 s, the wind-up is held on purpose until 0.30"). Without it held poses are called faults. Do not say what you changed or fear.
- Say in the question: hidden is not cut (passing behind the body is no fault); fast is not broken; an empty list is a good answer.
- For each fault ask for picture number, place, what exactly is seen, how bad and how sure.
- Ask **twice, blind to each other**. What both name goes first.
- Then check each point yourself: the named frame large, from a second camera, and the number of that frame. Only then repair.
- What goes to an outside service is public in principle. No names, and nothing you may not show.

How often such a critic is right we cannot say yet; keep a tally for yours.

## Showing it to the owner

- Old and new side by side, same camera, same frame, the game's camera first.
- Say what has not been looked at.
- Ask one thing: "does she hold it, and does it go through her anywhere?" Owners see that at once and name it in their own words. Translate afterwards: "looks weird" was a hand in the middle of a spear.
