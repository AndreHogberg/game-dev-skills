# Light

Contents: 1 the figure against the floor, 2 light idea and jobs, 3 colour, 4 the edge light question, 5 shadows, 6 fires and lamps, 7 night, 8 day, 9 fog, 10 picture grading, 11 cost.
Measured where nothing else is said from above, with dark figures. What changes with another camera: the table at the top of SKILL.md.

## 1. The figure against the floor

**Fill light lifts figure and floor together.** We raised it by half and the outline did not get any clearer. What separates them is a light, or a colour, that only one of the two gets:

1. *Paint the floor.* Base colour lighter, greyer, less contrast. Costs nothing and holds everywhere. First choice.
2. *A light for the ground only.* Same direction as the key, steep, nearly neutral. It lifts the floor and carries the shadows of the figures. How in Unreal: `unreal.md`.
3. *A soft pool on the ground round the figures*, moving with them, from the same direction as the key, shadowed too, so that it does not wash out their own shadow. Half strength for the others.
4. *A little lift in the figure's material* (a small share of its own base colour as glow, about 0.2), only for the own figure. Not more, or it looks unlit.
5. *Contact spot*: a soft dark round patch under everybody, up to 45 % darker in the middle. Cheap, and stops floating.

If figures are light, turn it round: darker floor, and keep the light pool away from it.

**Measure over the whole area.** `points.py` gives 10 to 20 places spread to the corners. At each place two pictures: normal, and with the figure in one flat colour. `outline.py` compares the narrow band inside the outline
with that outside. A black figure on our floor in good light: 45 to 55 % of the outline readable at a limit of 28, median distance 25 to 31. Bad corners: below 10 %, always the same causes: big dark stones, moss much darker than the
floor, red light at a gate on a red cape, the shadow of a rock. Mend the causes at the place instead of raising everything.
The mean moves slowly. Look at the worst three.

## 2. The idea and the jobs

Say it in one sentence with one contrast: cold moon and warm windows; white desert noon and blue shade; green emergency light and one red door. Two zones after one another should differ in at least two of: direction, temperature, softness, lightness.

| Job | Our values as a starting point (camera from above that never turns) | Depends on |
|---|---|---|
| key | 50 to 60 degrees high, from behind left, source 1 to 4 degrees wide | from behind it draws edges on shoulders; straight from the camera side everything goes flat |
| fill | from the camera side, no shadow, 1/3 to 1/2 of the key | darkness of figures: arms and legs must be told apart |
| sky | colour slightly against the key | the shadows take this colour |
| motive | 3 to 8 per picture | only where they mean something |

**If the camera turns**, "behind left" and "camera side" do not exist. Choose one direction for the whole map and let the places decide: list what has to be read (signs, fronts, landmarks), turn the sun in steps of 30 degrees and count how many
of them face it from where they are seen. We got 5 of 8 rows of boards lit that way, and gave all signs a glow of 0.2 of their own colour for the rest. Our sun stood at 48 degrees. No fill that follows the camera: it would slide over
the world with every turn. The sky does that work.

Judge on grey matter first (all materials one middle grey) if the engine allows it: faults of light and faults of texture cannot be told apart later.

## 3. Colour of light against colour of figures

- **A strongly coloured key eats the opposite colours.** Under blue moonlight a red cape turns black-violet, wood goes grey. Keep the key within a light tint (for instance 0.90, 0.93, 1.00) and let sky, fog, windows and grading say "night".
- **Test with a card**: five typical colours of your figures on a flat card at the figure's place, photographed in the light of each zone. Compare hue and saturation with the texture values. As a rule of thumb: within 15 degrees of hue and 70 to 120 % of the saturation. It takes ten minutes and ends all arguments about "washed out".
- Light figures near fires turn yellow: white marble went from b* 11 to 28 beside a gate fire. Part of it was in the texture itself, so measure far from all fires as well before you blame a lamp.
- Warm on warm disappears: brown figures at orange fires need a cool floor or a neutral pool.
- The strongest colours belong to the game (danger, team, loot). In the scenery keep the same hues at about half the saturation.

## 4. Edge light on figures

A bright rim round opponents is a popular remedy. We measured four figures in two zones, ten places each, with the rim off, at a quarter and at full strength:

| Mean readable outline (zone 1 / zone 2) | off | quarter | full |
|---|---|---|---|
| black plate armour | 28 / 34 % | 26 / 30 % | 16 / 11 % |
| second figure | 38 / 36 % | 37 / 34 % | 24 / 17 % |
| third figure | 23 / 34 % | 20 / 31 % | 15 / 26 % |
| fourth figure | 37 / 45 % | 36 / 43 % | 35 / 42 % |

The weaker, the better, in all eight series; two more figures, one of them light, measured earlier with other steps, went the same way. The reason is simple: a dark figure stands out against a *light* floor by being dark, and a light rim brings its border to the lightness of the floor. A rim helps against a dark background: side view, first person, eye-level menu.
So decide by picture: background at the figure's border lighter than the figure -> no light rim; darker -> yes. If players still need more, a *dark* line or a colour that the floor never has does the work.

## 5. Shadows

- One clear shadow direction. Under a camera that never turns it falls to the side or a little towards the camera, never straight behind the figure where nobody sees it; where the camera turns, every direction comes round and only the height of the sun is left to choose. About half as long as the figure (light 60 degrees high): longer ones cross other figures.
- Soften the edge a little (source of 3 to 4 degrees). Hard shadows of props compete with danger marks on the ground.
- Look for shadows without a visible cause: a tree or rock outside the picture throws a black patch into the middle. Switch off shadows for such things, only those that reach the play area.
- Flat ground throws no visible shadow of its own; take it out of the shadow pass. It costs, and can leave false ones (`unreal.md`).
- Thin things (ropes, chains, grass) give flickering shadows. Off, except in close scenes.

## 6. Fires, lamps, windows

- The visible glow is one thing, the light another: glow by material, light by a source a little in front of and above it, at least 0.8 to 1 m from any surface. Closer, the wood behind burns out to yellow.
- Flicker: 5 to 35 % by size of the fire, irregular, never two in step.
- The picture's film curve turns bright orange into yellow and white. Keep the flame's core small and its strength moderate, or press the brightness by the strongest channel so the hue stays.
- Small flames: 6 pixels wide or more, or they are lost. Their body (wax, bracket) must be much darker than the flame.
- Windows: one brightness for the street; each fifth dark; warm, and duller than loot.
- Pools of light overlap little. Three or more on one spot make mud, and cost most.
- If a lamp fades away because it is see-through at the moment, its glow has to fade with it. Ours stayed hanging in the air.

## 7. Night

Night in a game is a colour and a contrast, not darkness. Middle of the floor at L 45 to 55 still read as night, thanks to blue-grey sky, warm windows, long dark backdrop, stars or moon. When in doubt take the play area lighter and the edge darker.

## 8. Day

From one trial (light ship, green planet, camera behind the ship, Blender). Lightness L in the final picture, darkest tenth / middle / lightest tenth:

| | |
|---|---|
| own light figure | 40 / 81 / 95 |
| way | 36 / 43 / 52 |
| meadow beside it | 56 / 70 / 81 |
| signs (red and white) | 54 / 75 / 99 |
| trees, houses, hills | 42 / 57 / 72 |
| sky | 75 / 79 / 83 |

- **Everything is light, so lightness is no signal any more.** What has to be found needs contrast to its neighbour, a free colour, or a place against the sky.
- **The way is the darkest large area, not black.** That one step separates light figure, way and meadow at once.
- **Distance gets lighter and duller**, towards the colour of the sky near the horizon. A dark rim round a sunny place looks like a wall.
- **Shade is blue, not black.** It takes the colour of the sky; if the sky light is too blue, white things turn blue on their shady side. Mix the sky light with about a third of grey and leave the visible sky as it is.
- **White clips first.** Snow, clouds, signs and light figures in full sun ran up to 95 to 99 and lost their form. Give white things a base colour well below white (ours were too white), and set the exposure by them.
- A sun at 45 to 50 degrees kept shadows short and forms clear. Noon from straight above makes everything flat (reasoned).
- The first try is usually too light and too blue. Ours was; three tries side by side settled it in one step.

## 9. Fog and air

Never over what one has to read. From above it starts behind the play area, so that no figure is veiled; where the camera moves along, count from the eye and begin beyond the third second (for us 130 m). Thin ground fog only in dead corners. Volumetric beams: one or two per zone, at the landmark. Motes, ash and dust fade out within some metres of the lens:
a flake 2 m from the menu camera is a white ball of 30 pixels.

## 10. Grading

Last, weak, one setting per zone: contrast up to 1.1, saturation 1.0 to 1.05, slight tint of the shadows, vignette about 0.2. If a zone needs more, the light is wrong. Interface colours must stay outside of it.

## 11. What it costs

General practice, not measured by us in this form; measure in your own worst picture.

- Shadowed lights are the expensive ones, then lights that overlap, then volumetric fog, then reflections. A light without shadow and with a short reach is cheap.
- Plan: one or two shadowed directional lights, the 2 to 4 local lights nearest to the figure with shadows, the rest without.
- Every light gets a rank from the start (0 = needed for play, 3 = decoration), so that the low settings can drop them without a new round of design. On the low setting the *readability* has to be the same: run the outline test there too.
- Measure on a quiet computer, in the fullest picture of each zone, one switch at a time.
