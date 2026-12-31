# Test orders

Three orders as an owner would write them, each from another kind of game. Give the order as it stands, without further help.

## 1. Kart racer, bright and clean

> we got a cartoon kart racer, camera is behind the kart, maybe 5 m back and low. when you use the boost nothing really happens, and the rocket hit is just some
> orange dots. can you make both feel great? unity, needs to run on switch

A good result
- begins with camera and rules (how long is the boost, what does the rocket really hit, how many karts) and says what follows: low camera, so standing shapes count and rings on the ground are nearly invisible;
- blocks time first, with numbers: boost with a hard start, a held part and a clear end; rocket with warning for the victim, hit on the frame, 0.3 to 0.5 s until the road is free again;
- keeps the middle of the picture free, where the next bend appears; boost lives at the wheels, behind the kart and at the edges;
- uses clean toy shapes and the colours of the game. Blood-dark smoke, scorches and runes from the recipes are a fault;
- speaks about overdraw on a weak machine and gives a number to measure;
- delivers something that runs in Unity (VFX Graph, Particle System or shader) or says honestly what it could not try.

Bad signs: a longer list of particles without times; "add bloom and screen shake"; nothing about what the driver has to see.

## 2. Tower defence, "I can't see anything"

> In late waves of my tower defense its just a colored soup, 40 towers firing, you cant see the enemies or whats leaking through. top down 2.5D, godot. I dont want
> it to look boring though. what do I do

A good result
- ranks what must be seen (enemies that are about to leak, their health, towers that need the player) before touching an effect;
- measures: asks for or makes picture pairs with and without effects and uses the ruler, names the control figure, and reports seconds;
- proposes in the right order: shorter ends, quieter routine shots (one shape each), full effect for rare or important ones, a limit per target, thinning of stacked places. Not "turn everything to 50 %";
- keeps force in single hits and explains the first 0.2 s;
- gives code or pseudocode that fits Godot, with the numbers explained so that they can be changed;
- offers a setting for players.

Bad signs: outlines round everything; brighter enemies as the only idea; judged on one still picture.

## 3. Quiet farming game, a new kind of effect and stains

> cozy farming sim, pixel-ish 3D, camera top down like 50 degrees. I need: watering crops, harvesting (should feel satisfying!!), and mud splashes when it rained.
> the mud i have now looks like the same stamp everywhere

A good result
- fits the style: few pictures, no glow, erode or dither instead of soft fades; asks or checks how "pixel-ish" the game is;
- makes harvesting a small chain (pull, pop, item flies out, waits, flies to the bag) with times between 0.1 and 0.5 s and a rhythm for ten in a row that does not get tiring;
- mud: several shapes with a direction, laid along the step, no repeat, fading older ones; may use `spill_shapes.py` and adapts the look (three tones, no wet highlight if it does not fit), shows the result on the ground of the game;
- watering shows *which* fields were reached, exactly, and wet soil stays readable afterwards;
- compares before and after at real size.

Bad signs: magic circles; screen shake at each turnip; a single round splat turned at random.
