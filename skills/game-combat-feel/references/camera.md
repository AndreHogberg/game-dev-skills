# Camera

Contents: 1 Framing · 2 Following · 3 Shake and knock · 4 Things in front · 5 A boss enters · 6 The last blow and the winner · 7 Watching others · 8 Close pictures after the game camera · 9 Other views

## 1 Framing

Choose distance, angle and field of view first, with grey boxes, and then freeze them: sizes of figures, thickness of lines, detail of models and strength of reactions all depend on them. For ours (15.6 m, 53 degrees down,
36 degrees vertical) a 1.8 m hero has about 77 pixels of upright height at 720 lines, more with the depth of the body. A narrow angle from further away keeps figures at the edge of the picture as large as in the middle and makes
distances readable; a wide angle from close by gives drama and distorts both.

Give the field of view **vertically** and work out the horizontal one from the window. Otherwise players with a wide screen see less from top to bottom.
Zoom by the player: 0.72 to 1.35 of the distance was plenty; closer goes a little flatter.

## 2 Following

- The place the camera looks at follows the figure with a soft delay, short enough not to be noticed, and leads a little in the direction of aim (ours: 10 % of the way to the pointer, 1.6 m at most). More lead shows more, and makes aiming swim.
- Follow the *unpushed* position. If the camera follows the flinch, the flinch is invisible: the figure stays in the middle and the world twitches instead.
- After a jump (new level, revived, teleported) cut hard. A camera that flies there shows things nobody should see.
- The conversion from pointer to ground asks the camera of this very frame. Then no lean, zoom or shake needs a special case in aiming.

## 3 Shake and knock

Two different tools:

```
shake   0..1, falls by 1.7 per second; way = shake^2 * 34 cm (at 15.6 m) with SMOOTH noise, slightly turned as well
        adding: shake = min(1, shake + new * (1 - 0.55 * shake))       it saturates by itself
knock   one push along the blow into a damped spring (stiffness 260, damping 24): out in about 50 ms, back in 200
```

A knock has a direction and tells where the force went; shake only tells that something happened. For blows take knock with a little shake, for explosions and heavy steps shake that falls with the distance from the middle of the picture.

| Event | shake | knock |
|---|---|---|
| own ordinary hit | 0.13 | 0 |
| own special hit | 0.30 | 8 |
| own kill, small / big | 0.16 / 0.40 | 5 / 16 |
| hit oneself | 0.16 to 0.62 with the share of health | 4 to 26 |

(The unit of the knock is chosen so that 26 is about 14 cm at the target.)

- **Limit: about 10 pixels at 720 lines** while somebody aims with a pointer. At 40 pixels the thing they click on is somewhere else.
- **Per swing, not per victim.** Collect what happens within 0.1 s: the strongest counts, every further one adds a little, then the limit. Without it a blow on four moved our picture by 25 to 40 pixels. Cropped sheets of the figures cannot show that; `scripts/hit_meter.py` did.
- Only for one's own blows and wounds, and for events of the place. Somebody else's critical at the edge of the picture is nobody's business.
- A slider from 0 to 1 for the player, and it governs *all* camera movement that they did not ask for, leaning included. Some people get sick.

## 4 Things in front

A camera from above looks past whatever stands between it and the figure. In this order:

1. **Nothing high on the camera's side** of the play area. That is a rule for the level, free of charge.
2. What cannot be avoided turns see-through round the figure: dither pattern in the material, a soft circle, only for parts *nearer* to the camera than the figure. Keep the shadow, or it blinks.
3. Look at every object once in that state. A reviewer found the bright inner shell of a hollow stump, and a glowing pane floating where a lamp post had vanished: *all* parts of an object, glass and glow included, need the same treatment, and hollow objects show their inside.
4. Cutting away with the near plane is a rough tool, for a special moment only (we use it while the camera tilts at a boss entrance).

A silhouette drawn through walls is an alternative for games in houses. We have not tried it.

## 5 A boss enters

He came through a gate outside the picture; players would have heard him and seen nothing. The camera now leans towards him for about 2.5 s: 0.5 s there, hold while he rises and roars, 0.7 s back.

- The own figure stays in the picture, above the panel of the interface; if both do not fit, the *boss* goes out and not the player.
- Smallest change that shows both: first up to a quarter further away, then flatter, then a narrower field of view, which makes him larger without moving the player out.
- He does nothing dangerous in that time, and the player can move all the while.
- Interface: the parts at the top step back while he stands there, his health bar comes afterwards. Tell the interface with one number from 0 to 1.
- The slider for camera movement at 0 switches it off.

## 6 The last blow and the winner

The end of a match was a title that fell over the picture in the moment of the last blow. What helped, in this order: nothing at all for one second (no title, no subtitle, no sound of victory); the first half of that second at 0.3 speed, for the world and *not* for the camera, or it arrives late;
the camera turns to the one who fell; all rings, burning grounds and warnings go out at once. Then a cut, exactly when the winner raises the weapon, with title, music and bell on the same frame. Count from the moment when the blow is *seen*, not from the message.

Winner: whole figure in one third of the picture, the table on the other side. Leave room for a raised weapon; ours left the picture at the top in the first versions. Choose an angle with no wall or pillar in front of the figure by testing a few, and light it apart from the level: warm from the front, cool edge from behind.
Put out hazards in the *rules* as well when the match is over. Reading the code showed that the winner would have burnt to death during the applause.

## 7 Watching others

After one's own last death: stay 2 to 3 s with the body, then go to a living player, a little further away than normal. Follow the fight, change at most every 3 s and only to a clearly hotter one, let the player choose with a click, and always write who it is.

## 8 Close pictures after the game camera

Choice of the hero, shop, winner: the same figures suddenly fill the screen. Look for weapon tips cut off, boots under the panel, light made for the far camera, hands that do not touch what they hold. Judge each figure there once, standing and moving.
Frame for the tallest and the widest one, not for the favourite.

## 9 Other views (reasoned, not tried by us)

- **First person:** never turn the view by force. Knock the *weapon* and the edge of the screen instead of the horizon, roll below 1 degree. The slider matters twice as much.
- **Over the shoulder:** the camera collides with walls; pull it in fast and let it out slowly. Sideways shake is worse than up and down.
- **Side view:** shake in whole pixels, no turning. Lead by speed of running, and do not follow small jumps.
- **Phone:** half the strength; the hand shakes as well, and thumbs cover the lower corners.
- **Virtual reality:** no shake, no knock, no lean. Everything goes into figures, sound and vibration.
