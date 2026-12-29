# The critic's round

One person looks at the whole game as a player sees it and hands back a short, ranked list of the weakest things, each
ready to be worked on. Hold a round when most pieces are in and everybody only sees their own; again after the cures.

It worked for us with one critic, stills from the finished levels and ten findings; the list became the next work order.
No second round was finished when this was written: what is said about repeating is a plan.

## What a good list looks like

- Ten findings or fewer. More is a backlog, and nobody finishes a backlog in one go.
- Every finding can be started without asking back, and shown with a picture that carries the same number.
- It names the best things too. They are the yardstick, and they tell the makers what "good" means here.
- It says what was looked at, what was not, and what was left alone on purpose.

## The way

**1. Collect the newest pictures of what the player sees.** Every zone from the game camera, then menu, character or
level choice, loading, victory and defeat. The views beside the play are easily forgotten, though everybody sees them.
Write down the time of each picture. Look in the project's art bible for what was intended.

**2. Choose the yardstick.** Three or four pieces that are plainly the best in the game. Everything else is compared
with them, not with a famous game or a painting in your head: "as good as our best house" can be reached by this team.

**3. Look at the size of the game first, close up later.** One screen pixel to one picture pixel. With our camera (about
15 m away, looking down, 1080p) a figure is roughly 110 pixels high; there you judge silhouette, value and colour, not
surface. A closer camera shows more. Go closer only to find the cause of something you already saw. A fault you can only find by zooming in is not one for this list,
unless the game itself goes that close (portrait, victory view, first-person hands).

**4. Write down what the eye does, before you explain it.** Where does it land first? If that is not the player, the
danger or the goal, you have a finding, whatever the piece looks like by itself.

**5. Go past the obvious.** The first things you notice are the loud ones. The weakest are often those you have
stopped seeing. Three ways that found them for us:
- **Count from the level data, not by eye.** A list of pieces per zone showed one prop standing there 155 times.
- **Ask for the age of things.** Whatever nobody has touched since the first pass is a suspect. Small filler pieces
  survive every review because each one alone is too small to mention.
- **Go through the picture by area.** Ground, border, backdrop, props, figures, effects, interface: say one sentence
  about each, also about those that seem fine. The ground is easily forgotten, because it is everywhere.

**6. Check every claim** (below). Expect to lose some; that is the purpose.

**7. Ask the owners, in one message.** Numbered points, and they answer each with *in work*, *planned* or *free*, plus
a word where you are wrong. Look first and ask afterwards, or you will only see what they told you.

**8. Merge, rank, write, hand over.** One cause is one finding: nine leftovers from the first pass are one entry with
nine names. The director decides who does what and when; the critic proposes.

## Fault or taste

A fault can be tied to something outside your own liking. If nothing in this table fits, it is taste.

| Kind | Question | Example |
| --- | --- | --- |
| Play | Does the player lose information? | Scenery has the colour of the enemies |
| Belief | Does the world visibly break? | Floating piece, hole at the edge, stretched texture |
| Family | Is it clearly below the yardstick? | A first-pass barrel beside a finished house |
| Agreement | Does it break a written rule of the art bible? | Speckled moss where "few connected patches" is written |

Mark taste as such and keep it out of the ranking: "taste: I would make the roof darker". The maker may ignore it. One
or two such lines are enough. If the director shares the taste, it goes into the art bible and becomes an agreement.

## Wording a finding

Five parts, in this order: **place, what one sees, why it hurts, smallest cure, who.**

> Weak: "The arena floor looks messy and the bones are ugly. Needs polish."
>
> Good: "Arena, picture g3, whole floor. The same bone fork lies there 155 times, more than ten in one view. It is the
> loudest thing on the ground (brightest parts 74, ground 47) and has the cream of the skeleton enemies, so players read
> scenery as danger. Cure: five different groups, duller and browner, far fewer on the fighting ground. Models: props
> artist. Thinning out: level artist."

- **Describe, then judge.** "A flat, bright yellow grid" can be checked by the maker; "cheap" cannot.
- **Name the smallest cure, from the cheap end:** remove or turn it, then light, then colour and roughness, then
  texture, then model. "New model" is the most expensive answer; first ask whether fewer, turned or darker would do.
- **The cure is a proposal, the symptom is the order.** Makers know layers you do not: we asked for "new colours only"
  on a kerb, but its white scratches were also in the normal map, so recolouring could never have removed them.
- **If two people are needed, write two parts.** Otherwise each waits for the other.
- **Write about the picture, never about the maker.**

## Ranking: what the player really sees

Weigh three questions, roughly in this order:

1. **How long and how large is it on screen?** Ground and own figure in every second; menu and victory view in every
   match; one corner of one level now and then.
2. **What does it do there?** Misleads in play > breaks belief > is merely weaker than the rest.
3. **How near is it to where the player looks?** The spot where everyone fights beats the rim of the map.

One exception: whatever misleads the player in play goes up, even if it is small. Our bones stood above the much larger
stone border partly for that reason. All this is judgement, not a formula; say so in the list. Do not rank by effort, but note
it, so that the director can pull a cheap cure forward knowingly.

Your own pieces go through the same questions. A critic who also builds tends to find what they would like to build.

## Check your claim before it costs somebody an hour

1. **Is the picture newer than the piece?** Compare the times of picture, delivery and level build. During our first
   round newer pictures appeared while the list was being written; look once more just before sending.
2. **Is it really the finished thing?** Stand-ins, raw colour masks, debug colours, missing textures. Search the
   project for the stand-in before you criticise its look.
3. **Is it there in a second picture?** Another angle, another moment. Seen once means "seen once", and you write that.
4. **Is it the game or the viewer?** One of our best pieces came out pure white, only because our own renderer did not
   load its separate texture files. Look at the raw map or in the engine before you report it.
5. **Can it be measured or counted?** Lightness of the piece against its ground, spread of lightness, number of copies.
   Look at what you measured, too: our first lightness of the figures included their cast shadows and was worthless.
6. **Is it about motion?** Then stills are only a hint. Ours lay up to half a second apart, and a flinch fits between
   two of them. Look at a film or at close frames, or list it as "cannot judge".

A rough measure is enough (Pillow, numpy). Use screenshots, not texture files, so that the light is included:

```python
from PIL import Image
import numpy as np
def light(path, x, y, w, h):      # CIE L*, 0 to 100, of one part of a screenshot: typical, brightest parts, spread
    c = np.asarray(Image.open(path).convert("RGB").crop((x, y, x + w, y + h))) / 255.0
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92) @ [0.2126, 0.7152, 0.0722]
    L = np.where(c > 0.008856, 116 * np.cbrt(c) - 16, 903.3 * c)
    return [round(float(v), 1) for v in (np.median(L), np.percentile(L, 95), L.std())]
```

Numbers from one case, dark arena, high camera, brightest parts of the piece: bones 27 above the ground shouted. The
new ones lie 8 to 12 above it and are still easy to see, while the skeleton enemy stands 27 above it. That was measured
in our own renderer, not yet in the engine. In a bright game the values differ; what matters is the order.

## Saying "leave it"

Write it down, otherwise somebody with free time will "fix" it. Say it when the difference tells something, when it
cannot be seen from the game camera, when the cure would endanger a frozen build, or when the hour is worth more
elsewhere. Give the reason and what would change your mind:

> Leave: the blocks of the ruined wall are smaller than those of the church. At game size they read as older masonry.
> Look again if the camera ever comes closer.

## Mistakes a critic makes

| What happens | Why | Instead |
| --- | --- | --- |
| Criticises a fault that is already cured | Old picture | Compare times, look again before sending |
| Criticises a stand-in or raw mask colours | Took it for the finished art | Ask what it is, search the project |
| Reports a fault of the preview | One viewer only | Second viewer, raw map |
| Calls a movement weak | Stills too far apart | Film, or "cannot judge" |
| Reports a black frame as an error | It was probably a fade | Look at the frames before and after |
| Lists what everybody is already curing | Did not ask | One message to the owners before the list |
| Finds fifty things | Zoomed in, did not merge | Game size, one cause is one finding |
| Asks for more detail | Judged close up | Usually fewer and larger shapes; count them at game size |
| Guesses the cause and states it as fact | Wants to help | Symptom as fact, cause marked as a guess |
| Praises nothing | Thinks it is not the task | The yardstick is half of the information |

## Three short examples

**The loudest thing was not the most important.** In a dark arena the eye went to the middle of the floor: a grate over a
fire, flat and bright yellow, exactly where the fighters meet. Nothing was wrong with the idea. The cure had two parts:
heavy bars with dark coal and thin glowing veins (model), and the lamp over it at about a third (level). The fire
stays the heart of the place, but no longer competes with the fighter in front of it.

**Right shape, wrong side.** A skull on a gatepost had everything a skull needs, on its front. The game camera looks
down from above, and there it was a smooth pale dome with cracks: an egg. The proposed cure was not more detail but
less: tilt it back so that the eye sockets face the camera, make them deeper, drop most of the cracks. So ask for the
game camera on every review sheet; a front view hides this kind of fault.

**The findings that dissolved.** First notes said that a soldier carries a plain red board and a merchant has no hands.
Checked an hour later against newer pictures, the board was a proper blade and the hands were there. The same pictures
showed a flat green dummy among the monsters: the stand-in for a creature whose model was finished minutes before.
Three findings gone, and nobody was interrupted for them.

## Template

```markdown
# Critic's round <n>, <date and time>
Looked at: <views, with the time of each set>. Not looked at: <motion, sound, ...>. Order: my judgement of what a
player sees most. Owners have answered: <yes / open: numbers>.
**Yardstick, the best we have:** <three or four pieces, half a sentence why>

| # | Place, picture | What one sees, and why it hurts | Smallest cure | Who, state, effort |
| --- | --- | --- | --- | --- |
| 1 | <zone, view, file> | <fact, number if there is one; what the player loses> | <cheapest step that helps> | <name; free / planned / in work; small, medium, large> |

**Already in work, not counted:** <...>
**Smaller, not in the ten:** <... at most five>
**Leave it:** <thing, reason, what would change my mind>
**Taste, no order:** <at most two>
**Cannot judge:** <what is missing, and what I would need>
**Dropped after checking:** <claim, what disproved it>
```

With it goes one picture sheet: a crop per finding at original size (640 x 420 worked for us at 1080p), number and three
words above it. [scripts/crops.py](../scripts/crops.py) makes it: `python crops.py sheet places.json -o round1.png`.

## The next round

Take the same views again and put old and new crops side by side (`crops.py compare`, same places file). Strike what is cured, and look whether the cure made
something else the loudest thing. Then choose the yardstick anew, because the best pieces have changed. Stop when the
weakest thing left is no longer noticed in a normal match; after that, watching somebody play tells you more.

Other games shift the weights, not the method. In a racer, judge at speed and look at the road ahead. On a phone, look
at phone size. In first person, the hands and the weapon are the ground: always there, always large. We only tried it on
an arena game seen from above, so treat this paragraph as advice, not as a result.
