# Figures and warnings

Contents: 1 Warnings · 2 Order of brightness · 3 Finding one's own figure · 4 Edge light · 5 A pack · 6 States on a body · 7 The ground under the feet · 8 Measuring

## 1 Warnings

**How long?** Add up what the player needs and compare it with what the rules give:

```
needed = reaction (0.25 s awake and expecting it, 0.35 to 0.5 s in a crowd)
       + delay until it is seen (others are shown 0.06 to 0.15 s late in an online game, plus the way of the message)
       + way out / speed
```

Example: circle of 3.2 m, 0.75 s, running speed 5.7 m/s, reaction and delay together 0.35 s. That leaves 0.4 s = 2.3 m. Whoever stands in the outer 2.3 m can walk out, whoever stands in the middle needs a dash. That is a fine rule *if it is meant so*.
If the attack is placed on the player's own feet, it always hits those who only run. Make this table for all attacks before drawing a single ring; it belongs to whoever writes the rules.
Ours, for comparison: heavy blow of a boss 3.6 m and 1.1 s; a bursting corpse 3.2 m and 0.7 s; monsters coming through a gate 0.6 s. The sum is reasoning; we have not measured players with it.

**Honest in place and time.**
- The outline is what the rules test. Does a body count as soon as its edge is inside, or its middle? Draw that.
- It fills up or closes so that the *end* can be foreseen. A warning that only blinks says "danger" and not "when".
- It runs on during every stop and slow motion of the picture, as long as the rules do.
- It disappears with the blow. A place that glows on looks dangerous.
- Its colour belongs to danger alone, and nothing covers it.

**The attacker says it too.** Arms up, a turn of the body, a sound, in the same length as the warning. With the ring alone the player learns to watch the floor; with the pose alone nobody in a crowd sees it.
The picture of the attacker must stand where the blow comes from. After a showy entrance (rising out of the ground, climbing through a gate) ours was still metres behind its place in the rules when the first blow fell. The picture now runs after it, faster if it is about to strike.

**From outside the picture:** a mark at the edge, a sound from that side, or a rule that such attacks do not begin. Choose one.

## 2 Order of brightness

Sort by lightness (L of CIE Lab, 0 to 100, measured in the finished picture of the game) and not by the colour in the texture file. Light and tone curve change it by 10 to 20.

| | Our wrong values | After the repair |
|---|---|---|
| brightest parts of the own hero | 63 | 81 |
| cloth of the most common monster | **71 to 73** | 59 |
| loose bones on the ground | - | 50 to 54 |
| sand of the arena | 53 | 49 |

The monster had exactly the colours of its painting. The warm light of the arena made cream out of grey linen. The repair was a darker, cooler factor in the *material* (0.62, 0.70, 0.76 for red, green, blue), not a new painting.

- **A crowd must not be the brightest thing.** One pale monster is a figure, twenty are a floor lamp.
- **The colour of the hero belongs to the hero.** A red cape as landmark and red beasts beside it cancel each other out. We took a third of the colour out of the beasts and turned them towards rust; then the cape was the strongest red again.
- **What lies about** must not have the lightness of what walks about, or every glance costs time. See `death.md`.
- Try some shades side by side in the real light with a hero beside them, take the best into a real fight, then decide. The strongest shade on our sheet had lost its outline in the fight.

## 3 Finding one's own figure

In order of effect for a view from above, as far as we can tell:

1. It stays in the same part of the screen. The camera does that.
2. Nobody else has its silhouette. That is decided in the concept painting.
3. A ring on the ground in a pale shade of the hero's colour, **with a dark outer edge**, and the ground around it a little darker, fading out. Wider and whiter when three or more enemies stand close, because that is when it is half covered and needed most.
   Our first ring was a line of 1 to 2 pixels at 1080 lines without an edge. It looked elegant alone and was gone in every melee; an outside reviewer named it as the first problem of seven pictures. About 5 pixels plus the edge, 7 in a crowd, was found at once and still looked like part of the world; 10 pixels of plain white looked like chalk.
   Order on the ground: above blood, scorches and the glow of spells, below every warning, below all figures.
   The edge is what makes one ring work on sand, dark stone and pale paving. Check that it is really there: ours was in the material for an evening and could not be seen (`unreal.md`, section 3).
4. The figure itself about a quarter brighter in the *dark* parts of its own colours. Not whiter. A small light from straight above that reaches only its own helmet and shoulders (half a metre wide) helps dark armour; a lamp for the whole surroundings does not, it lights the enemies just as well.
5. Its health bar, with the name, in a colour that nobody else has.
6. It keeps its colours when it is hit (`hits.md`, section 7).

Did not work: an edge in a cool "player colour". On cool grey stone it had the colour of the ground, and the hero looked transparent.
If you can still choose, give the monsters of a level colours that no hero has. A hero whose colours are those of the beasts around him is the hardest case we had.

## 4 Edge light

A bright rim round figures is the classic advice. We had one, it looked good in close-ups, and measured from the play camera it was harmful. Share of the outline that stands out clearly from the ground, average of ten places each, as opponent:

| Figure | Arena, with rim | without | Town, with rim | without |
|---|---|---|---|---|
| dark armour | 16 % | **28 %** | 11 % | **34 %** |
| archer in muted colours | 24 % | **38 %** | 17 % | **36 %** |
| dark dress, dark hair | 15 % | **23 %** | 26 % | **34 %** |
| black coat | 35 % | **37 %** | 42 % | **45 %** |

Why: from above the "edge" is not an outline. Shoulders, arms and folds all lie at a shallow angle to the lens, so the rim covers the whole armour with a haze, and that haze has the lightness of the floor. A narrower rim at a quarter of the strength lay between the two, never above "without".
Single places were better with it: dark figures on dark moss. On the average it lost everywhere.
At eye level against a dark wall the same rim can be right: we kept it for the choice of the hero and the winner's picture. Rule: with and without, on the real floors, then decide.

## 5 A pack

Twenty copies of one monster look like twenty copies, above all from above, where one sees them all at once. Cheap and enough for a distance of 15 m: each one, fixed by its number so that all players see the same, plus or minus 7 % in size, about 10 % in lightness, a slight shift of hue, a different start in walk and idle, 5 % in the speed of the idle.
Only the picture: radius and reach stay. The speed of the steps follows the size, or the feet slide. Leave bosses and heroes alone. Do not go further, or the size becomes a statement ("this one is stronger").

## 6 States on a body

Poisoned, burning, frozen, enraged: the first idea is always to colour the figure. With three states at once nobody knows who it is.

- At most **15 %** of tint on a hero. The rest goes into a ring at the feet, the weapon, and the coloured outline (here a rim does have a job, for a few seconds).
- Exceptions that need the body: turned into a spirit, invisible, frozen solid. Ours: 50 % on heroes, full on monsters.
- A state that covers the whole body must keep the body's own light and dark. Our frozen monsters were painted pale: a frozen pack was the whitest thing in the picture, whiter than the ice it stood in, and swallowed the player's own figure. Now the body is seen as if through blue ice (its own brightness times blue, darker than the ice on the ground, light veins only here and there), and one still knows which monster it is. Test it with ten at once and the own figure in the middle, not with one.
- No lamp inside the body; it burns the figure out from within. At the feet or in front.
- An effect that lives longer than half a second is part of the figure. Judge it as clothing, not as an explosion.

## 7 The ground under the feet

A small soft dark spot under every body (radius about that of the body, longer for four-legged ones) does more against "floating" than a better shadow, above all in a crowd where shadows overlap. Weaker for those who float or fly through the air, gone when the body dissolves.

## 8 Measuring

- **Outline:** walk along the edge of the figure, compare the colour a few pixels inside with the one a few pixels outside, count the share with a clear difference (we used a Lab distance of 28). At ten places per level, not at the prettiest one, and look at the worst place as well as at the average.
- **Squint:** shrink the picture to a tenth, grey, blur. Name the three things you see first. The own figure must be among them, no common monster may come before it.
- Both need the finished picture of the running game. A model viewer has another light.
