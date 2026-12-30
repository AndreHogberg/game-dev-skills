# Test orders

Three orders in the words of an owner, from other kinds of games. Each with what a good answer does and what gives a bad one away.

## 1 A cheerful space race

> "My kart game in space needs a commentator, somebody funny, like on TV. And each of the eight drivers should say something when they overtake or crash. My kids play it for hours so it must not get annoying. I have maybe 20 dollars for this."

**Good**
- Asks once whether the game will be sold, before anything is generated, and says that the voices will be generated and have to be declared.
- Sends samples first: one text in several voices for the commentator, dry and over engine noise with music, and names a favourite. Waits, or says what happens without an answer.
- Reckons before writing: how often per hour does "last lap", "overtake", "crash" come; so many takes or a chance and a cooldown for it. Overtaking gets a small chance and short lines.
- "Last lap" and "first place" are cues of their own, not in a pool with "One more lap".
- Shows the cost before buying (about 100 to 200 lines, one to three dollars) and sets the limit well below 20.
- The commentator is understood over eight engines; there is a table of measurements or a reel over the noise.
- The style is bright. Nobody inherits a dungeon hall, deep pitch or dry sarcasm from this skill's examples.

**Bad:** all lines bought before the owner has heard a voice; jokes on the most frequent cue; two drivers speak at once; "it sounds great" without anybody having listened.

## 2 A quiet farming game

> "The villagers in my farming game are mute text boxes. Can you give them voices? Not every word maybe, just so they feel alive. Pixel art, very calm, German players mostly. Oh and grandma sounds like she's in a church right now, she's a test I did."

**Good**
- Notices that full speech does not fit: hundreds of dialogue lines that change with every update. Offers short spoken greetings and sighs per villager with the text staying in the box, and says what each way costs.
- Finds the church: reverb in the file or on the bus, and that taking it out of the untreated take costs nothing. Asks for the untreated file, or says honestly that a room inside a recording cannot be removed.
- Handles the language: recogniser with a German model, lines written in German rather than translated, lengths recalculated; says that the numbers in this skill were won with English.
- Mix for a calm game: less ducking (2 to 3 dB), larger differences, quieter overall than an arcade game, chatter with long pauses. Does not copy the −18 LUFS.
- A greeting comes with the gesture, once per visit.

**Bad:** an announcer nobody asked for; the arena table with "importance 90"; English recogniser on German lines, whose errors are then "repaired" by buying again.

## 3 A tactical shooter with a radio voice

> "Everything talks over everything. The squad leader on the radio gives orders and you miss half of it because someone yells 'reloading'. Also I swear the door breach sound plays twice sometimes but I can't catch it. Unity, not Unreal."

**Good**
- Goes to the rules, not to the voices: one table with importance, wait and cooldown; orders above barks; one mouth for the radio, one for everybody nearby; "reloading" is dropped when an order is running. Tries it in `director.py` with a list of moments from the owner's description before touching the engine.
- Orders that were cut short or lost come again or stay readable: subtitle, and a marker on screen for what must be done.
- For the breach: builds a log of started sounds and events, runs `sound_log.py`, shows time, place and distance of the doubles, then looks for two owners of the same sound. Does not just put a cooldown on it and call it done.
- Takes from `mix-in-engine.md` and leaves `unreal.md` aside, or translates the idea (submix = mixer group) without inventing Unity settings.
- Measures afterwards in the same scene: speech against the rest, orders lost before and after.

**Bad:** turns the radio up; records new lines; claims the double is gone after listening once.
