# What owners see at once: shoulder, wrist, speed, cloth

Contents: shoulder · wrist and grip · between two poses · blows that feel fast · cape and skirt · which view hides which fault · order of work

An owner looked at finished figures for a few seconds each and said, in this order: "the shoulder looks dislocated", "the wrist is broken or something", "the swings feel slow", "they still don't feel fast", "the cape is moving a bit too much, even just standing still". All of it was true, none of it had been reported by our checks. This page is what cured it. The first, second and last were accepted or not mentioned again; on the last version of the blows we have no answer yet.

## Shoulder

What looks dislocated is nearly always one of three things:

1. **The collarbone stays while the arm goes up.** In life it goes along. Read off some 3,000 poses of motion capture: upper arm 15 to 30 degrees from hanging, collarbone up by 3; at 75 to 90 degrees, up by 20. Add it as a rule after the arm is solved, then solve the arm again from the new shoulder.
2. **The elbow is too high while standing.** The upper arm hangs 25 to 30 degrees from the vertical, also with something in the hand. An elbow near the height of the shoulder reads as an injury, even if the hand is where it should be.
3. **The arm bends like a hose.** Automatic weights spread the bend of an elbow over 25 cm. The change from one bone to the next should take 6 to 8 cm at an elbow and about 10 at a knee (body of 1.80 m). Stiff parts, a gauntlet, a greave, end before the joint; shorten the part and not the bend.

Twist bones follow the roll of the hand as the last step of all, always, or the forearm wrings.

## Wrist and grip

Before anything is solved, look at **photographs of people** holding this very thing. We did it last, when the owner suggested it.

- A handle does not stand at 90 degrees in the fist, as we had it; that is a hammer. It runs **diagonally over the palm**, from the ball of the little finger to the first joint of the index finger. So blade and forearm make some 130 to 150 degrees and the hand simply goes on from the forearm. Ours was tilted by 40 degrees from the side of the thumb towards the forearm, with 8 degrees of lean.
- With the handle at 90 degrees the wrist has to break whenever the blade points forward or down: 43 degrees standing, 47 to 64 in casts. No solver can cure that, it does what the grip demands.
- **Order of the joints:** the hand goes straight on from the forearm; the forearm *rolls* (to 95 degrees at most) to bring blade and edge about where they are wanted; only then the wrist bends by what is left, 16 degrees at most, 26 in a long relaxed pose, 34 as the last way out. The wish for the blade gives way before the wrist does.
- **Turning a blade by 180 degrees within a few pictures** (twirls, up to down) turns the hand by 40 to 60 degrees in one picture, whatever the solver does. Lead it round *one* axis, edge first, low, up, forward, low. Leave the twirls out.

*Check:* bend of the wrist per clip, and how far forearm and hand turn from one picture to the next: blows may, nothing else above 20 degrees. Then the hand large, in the game, from four sides.

## Between two poses

A clip has 30 poses a second, the game draws 60 to 240 pictures. A blade can be behind the back in one pose and before the chest in the next: both are clean, and in the game it goes through the body. Test **five places between every two poses**, as the engine mixes them. Where it hops, solve that clip at a third of its speed and keep the result only if it is better, the places between included.

## Blows that feel fast

Counting blows per second does not measure it. We made the same blows quicker once and still heard "slow". What reads as slow is **every moment in which the blade hardly moves**: a wind-up that is held, a rest between two blows, a freeze on the hit, a soft return to the standing pose.

What we did in the end, for a light one-handed weapon in a quick game from above:

- **Two cuts form one closed loop.** The end of the first is the wind-up of the second, and the other way round. No return to the stance while the button is held.
- **Even pace.** Lay the poses out along the way of the tip and not along time: the tip moves at 17 to 40 m/s and nowhere below 5. Plot the speed of the tip over the loop; each dip near zero is a place where it feels slow.
- **No stop on contact.** Flash, sparks, push, flinch and sound stay, because they are what tells the hit. Only the standing still goes. See `game-combat-feel`.
- **Body and legs go on.** Hips lead by two or three pictures, the feet walk underneath, nobody is nailed to the ground during a blow.
- Upgrades that raise the speed play the same loop faster; look at it at the highest speed there is as well (ours: 3.3 blows a second at the start, 6.6 at the end).
- The same for casts and dashes: start on the frame of the key, throw, and flow back into the run.

This is a taste, not a law. A heavy hammer, a slow duel, a fighting game live on the held wind-up. Ask which one the owner means by showing two films, and believe "slow" when it comes: then look for places that stand still before you raise any number.

An edge that leads still counts at this speed, because the trail shows the way of the blade: below 15 degrees at the hit.

## Cape and skirt

- Standing: nearly still. A small slow breath, no wind that never ends. The motion of a cape is an answer to the body; when the body rests, so does the cape. If somebody notices it while the figure stands, halve it.
- A chain of bones collides at its joints only. When the chest turns ahead of the hips, belt, bags and the hem of a coat come out between them. Give the back of the hips a shape of its own (two lying capsules at hip and waist, measured from the mesh) and keep the cloth outside *along* each piece, and in the middle between two chains.
- What no simulation catches: let the outside of the hanging cloth win in depth. Move those points some 10 cm along the line of sight in the shader, the trousers under a skirt some 7 cm back. The picture stays, the poking through is gone. Works for a fixed camera from above; not tried close up.
- Look at winner's poses and big wind-ups from the front: a cape swings before the knees and becomes a dress.

## Which view hides which fault

| Fault | Seen from | Hidden from |
|---|---|---|
| raised or sunken shoulder | front and back, standing, large | the game's camera above |
| broken wrist | the side of that hand, large | the front |
| arm or blade through the back | behind, **in a film at full rate** | any single pose |
| cape before the legs | front, in the greatest wind-up | behind |
| slow places in a blow | the curve of the tip's speed; a film at full rate | contact sheets, which show each pose equally long |
| step-wise movement, snapping turns | only a film at the full rate of the game | every still picture |

The last row cost us a whole demo: it looked right in every picture, and the owner called it "5 frames a second".

## Order of work

Photographs, grip, standing pose large from four sides, wrist and shoulder in numbers, blows as a loop, speed of the tip, places between poses, cloth, then a film in the game from the right, from the front and from behind. Only now show it to the owner.
