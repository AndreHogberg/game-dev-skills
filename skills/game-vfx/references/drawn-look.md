# Effects that look drawn: flat colours, ink, brush

For games whose figures and ground are painted, inked, cel-shaded. Contents: what changes · the vocabulary · one shape, three tones · blow · hit · warning · fire and fog · checks

We rebuilt some 250 effects from a soft, glowing style into this one in one go. They were judged in the game's own pictures and films, on four floors of different colour; the owner said of the whole game "it feels amazing", and nothing about effects by themselves.

## What changes

A soft glow on an inked picture looks like a lamp held in front of a page. So:

| Soft look | Drawn look |
|---|---|
| fades in opacity | **shrinks, tears into strokes, breaks up**; the edge stays hard until the end |
| many layers of light | one flat shape with two or three tones |
| additive | painted over (normal blending); added light only for the lamp |
| noise moves over it | the next *drawing*: shapes go through a row of 4 to 8 drawings, blended, at the full rate of the picture |
| fog and haze | none. It greys the black, and the black is the style |
| bloom | nearly none |

**Drawn does not mean stepped.** The style may show new *shapes* at 12 to 20 a second, but place, size and turning go on in every picture of the game. Effects that hop at 12 a second make a game at 200 pictures a second feel broken.

## The vocabulary

Decide on some twenty drawn shapes first and build everything from them: crescent, splinter star, long shard, brush streak, splash with a direction, tongue of flame, round cloud, ring as a stroke of uneven thickness, crack, hatching, crystal, bolt, feather. Paint them large in black on white, turn them into *distance fields* (one channel: how far inside), and let the shader choose edge, thickness of the line and tones. Then one sheet serves every colour and size with a hard edge, and "eaten from the edge" is one number.

## One shape, three tones

White-hot edge or core, the colour, a dark version of the colour (a fifth to a third as bright). The dark tone does what the outline does for the figures: it holds the shape against a pale floor. Where the ground is as dark as the ink, the hot edge does it.

## Blow

A thick flat crescent **at the point of the real blade**, hot on the outside, dark at the tail. It appears with the blade, not before; when the blade is gone it tears into streaks within 0.13 to 0.16 s. Its size tells the weight: the crowd 0.8, a light blow 1, a heavy one 1.2, a kill 1.3, a critical one 1.4 and turning to gold.

## Hit

A star of 5 to 9 splinters laid along the blow, one white picture or two (0.06 s), then thrown shards. Nothing longer than 0.2 s. Critical: a gold star *in front of* one in the colour of the attacker.

## Warning

The one shape that is never coloured by its owner. A thick **white line with danger-coloured rims and a black outline**, exactly on the edge of the area; hatching inside, solid where the time has passed. On our wine-red floor the red warning was the weakest thing in the picture: the white line and the black outline are what carries it there. Test every warning on the floor that is nearest to its colour.

Areas of one's own side are hatched in the colour of the ability, thin.

A field that lies for seconds breaks out bright and then **calms down**, so that it never outshines a warning.

## Fire and fog

Flames are tongues in three tones that change into one another all the time; coals are cells with bright seams. A wall or ring of fire has a white line at its foot: that line is the border that the rules test. Smoke: a few round clouds in two warm tones that shrink. Fog of the level: leave it out.

## Checks

- A sheet on **every** floor of the game, cut out at 100 %.
- A film at full rate: does anything hop?
- Five of them on one spot. Each alone is clear, together they are a heap of white strokes. Turn down the *hot* tone of fields and of big area spells first.
- The ruler of `readability.md`. Hard flat shapes hide more than transparent ones: keep the middle of rings and whirls open.
