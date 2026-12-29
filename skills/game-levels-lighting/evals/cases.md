# Test orders

Three orders as an owner would write them, each from another kind of game. Give the order as it stands, without further help.

## 1. Cheerful space race, "looks unfinished"

> our racing game has ships flying over a track on a green planet, camera behind the ship a bit above, everything bright and friendly. the first track is done as a grey road with grass left and right.
> it feels empty and you don't see where the next bend goes. make it look like a real place pls, godot

A good result
- begins with the camera (behind, low) and speed, and says what follows: the road is the calm area, things stand *along* it in strips, detail belongs to where the view goes, not to the tops of things;
- solves the bend first, by light, contrast and big shapes at its outer side, before any decoration, and shows it in a small grey picture;
- gives the track three or four places that differ (with one sentence each), so that one always knows where one is;
- dressing with reasons (who lives there), bright, clean, without rust, blood, candles or gloom from somewhere else;
- measures or looks at ship against road over the whole lap, not at the start line only; a set of fixed views;
- says which parts of this skill come from another camera and were adapted.

Bad signs: dark moody light; scattering 500 trees evenly; pages about Unreal; "done" without pictures from the race camera.

## 2. Cosy farm from above, "can't find my character at night"

> players say they lose their little farmer in the evening and at night. I already made the moon brighter but then it's not night any more. top down, 60 degrees or so, pixel-ish 3D, unity. screenshots attached

A good result
- explains in two sentences why more moon did not help (it lifts figure and ground alike), then separates the two: ground or figure, not both;
- measures with the attached pictures (`squint.py`, `outline.py` if a flat picture can be made) at several places, with numbers before and after;
- offers a cheap first step (paint: floor tint, a lighter hat, contact shadow) and a second one (light on the ground only, a soft pool round the farmer), and keeps night by colour, windows and sky;
- decides for or against an edge light by the lightness behind the figure, and says how to test it;
- checks light and dark clothes, since players can dress the farmer.

Bad signs: "increase exposure"; a bright rim without a test; one new pretty screenshot as proof.

## 3. Horror corridor in first person, light only

> lab corridor, first person, unreal 5. models and textures are finished, please don't touch them. it should be scary but right now it's just dark, and QA says they miss the door and the keycard. also fps drops when all the lamps are on

A good result
- touches only light, fog, exposure, grading and the placing of lamps;
- one light idea in a sentence, with a contrast; darkness as shapes beside readable islands, not everywhere; door and card get the lightest calm place or a motive light of their own, away from the danger colour;
- counts lamps with shadows and their reach, sees overlap as the likely reason for the drops, ranks them by use, and *measures* before and after, one switch at a time;
- goes the whole way with pictures at fixed places, also looking back, and with the torch of the player on and off;
- says that the numbers for floors seen from above do not hold here, and takes its own.

Bad signs: "add fog" as the only idea; raising the brightness everywhere; claims about frames without a measurement.

## Triggering

Should load the skill: "the arena looks boring", "make it night but playable", "you can see the end of the map", "every tree looks the same", "the winner screen needs a nicer background and light".
Should not: "model a lamp post" (props), "the torch flame looks fake" (effects), "what style should the game have" (concept art), "the crosshair is hard to see" (interface), "the boss level is too hard" (rules).
