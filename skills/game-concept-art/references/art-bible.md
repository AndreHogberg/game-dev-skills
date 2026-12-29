# The art bible: how twenty makers make one game

Contents: 1 choosing the style with the owner · 2 what makes a rule work · 3 template · 4 example, filled in · 5 keeping it alive

## 1. Choosing the style with the owner

1. **Collect what is fixed.** Does a game or prototype exist, does it have texts, characters, colours the owner loves? Read
   the jokes, names and ability texts; the best design ideas stand there. A design idea that comes from the text ("he
   counts everything") is worth more than one that comes from the genre ("he has a hood").
2. **Choose the test piece.** A figure in the middle of the cast: with a face, cloth, one hard and one soft material. The most
   spectacular one is a bad test, since a dragon looks good in every style.
3. **Three samples**, same pose and background, really different: for example (a) nearly realistic, (b) one step towards
   cartoon, (c) clearly simplified. Each one large, and beside it at game size on the floor colour of the game.
4. **Let the owner point and talk.** Write down their words exactly, then translate each into something visible:

   | The owner says | It can mean | How you ask with a picture |
   |---|---|---|
   | "a bit more cartoony" | larger head and hands, fewer details, rounder edges, stronger colour | the same figure at 7.5, 6.5 and 5 heads |
   | "next level" | materials one can tell apart, better light, more care, not more details | the same figure with calm and with busy surfaces |
   | "too dark" | values too low, colour too dull, or the mood | the same picture, only brightened / only more saturated |
   | "too childish" | proportions, colours, or expression of the face | change one of the three |

5. **One round of correction, then freeze.** Save the accepted picture with its prompt under a name that says so
   (`style/anchor.png`). If the game has very different things (figures, rooms, icons), one anchor per kind, painted from the first.

Do not show the owner a style that nobody in the project can build. A look made of loose strands, smoke and thin lace is a
nice picture and a year of work.

## 2. What makes a rule work

- **It can be checked.** "Accent colour on 5 to 10 % of the surface, near the head" can be checked. "Strong colours" cannot.
- **It has its reason beside it.** With the reason a maker decides the case nobody thought of; without it they obey or do not.
- **It carries a number where opinions differ:** heads tall, percent exaggeration, pixels on screen.
- **It says what is reserved.** A colour, a glow, a shape that means one thing only (danger, loot, friend).
- **It says where calm is.** Makers add. Almost no picture comes back too simple.
- **There are at most ten.** We had seven rules and a table; people could recite them.

Rows for each thing: *big idea in silhouette* + *two or three details* + *accent colour* + *one joke or flaw* + *what it holds* (a
separate thing). No row longer than three lines. Everything the row leaves open is freedom for the painter, and it is right so.

## 3. Template

```
# Art bible: <game>

One line: <mood and tone in one sentence, including the humour>
Anchor: style/anchor.png. Attach it to every order. If a new picture does not look as if it came from the same game, redo it.
Camera: <distance, field of view, pitch>. A person is <n> pixels high at 1080p. One sees mostly <what>.

## Rules
1. Shape first.  <one big idea per thing, exaggerated by .. %, recognisable in black at .. pixels>
2. Proportions.  <heads tall, size of hands, thickness of edges and blades compared with real ones>
3. Surface.      <painted or photographic, what wears, where calm surfaces stay>
4. Values.       <light places where the camera looks; how a thing stands off the floor>
5. Colour.       <world palette; accent rule; reserved colours and what they mean>
6. Buildable.    <pose, gaps, no thin parts, split skirts, separate hand-held things>
7. Tone.         <what is funny here; what is never shown>

## Things          (one row each)
| Key | Design | Holds / comes with | Accent |

## Places
<name>: <what it is, light by day or night, three materials, one landmark>

## Interface
<materials of frames, lettering, icon family, the one colour of the main button>

## Before you accept
1. Black, <n> pixels: does one know who it is?
2. Beside the anchor: same hand, same amount of detail, same proportions?
3. Would a builder know every shape? Look at hands, face, feet, fastenings.
4. Is the accent there, in the right amount and place?
5. Where is the one clever idea?
6. Can it do what the game asks of it (run, sit in the car, open)?
```

## 4. Example, filled in (made up: a cheerful space race)

```
One line: a village fête in orbit; everybody cheats a little and nobody gets hurt.
Camera: behind the racer, 7 m, 65 degrees vertical, slightly from above. A vehicle is about 250 pixels wide. One sees its rear and the driver's back.

1. Shape first. Each vehicle is one household object with rockets (teapot, bathtub, hoover). From behind, in black, at 120 pixels
   one knows which. Therefore the idea sits in the REAR, not in the nose.
2. Proportions. Drivers 3.5 heads tall, gloves as large as the face. Edges are round like enamelled pots.
3. Surface. Glossy enamel, chipped at the edges only. Two materials per vehicle, one of them calm.
4. Values. The track is dark blue: no vehicle has a dark blue or black rear.
5. Colour. One main colour per racer on 60 % of the vehicle. Yellow-black stripes are reserved for obstacles, pink glow for the boost.
6. Buildable. Wheels and rockets are separate parts. Drivers sit; they are painted standing AND in the seat, from behind.
7. Tone. Things break comically (steam, springs, soup). No weapons that look real.

| gran_teapot | Teapot, spout = exhaust, lid rattles, crocheted tea cosy as roll bar | knitting bag | mint |
| bath_duke   | Bathtub with lion feet as skids, shower curtain as a parachute         | back brush   | coral |
```

Note what changed against a game seen from above: the back view is ordered first, the front is only for the menu. The rule about
arms and A-pose applies to the driver alone; vehicles need rear, side, three-quarter and top.

## 5. Keeping it alive

- **One owner of the file**, the art director or lead. Makers propose, one person writes.
- **New rules come from finished work.** When a critic says the same for the third time, it is a missing rule.
- **Say what changed** at the top (one line with date), otherwise people work with the version in their head.
- **Exceptions are written down** ("the last boss may have red eyes"), or the next maker takes them for the rule.
- If something accepted breaks a rule, change the rule or the thing. Both lying side by side teaches everybody that rules are decoration.
