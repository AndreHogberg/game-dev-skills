# Writing lines that are heard, understood and heard again

## The shape of a line

- **News first, character second.** "Last lap. No pressure." The first words are heard even when the rest drowns or is cut short, and the joke
  never hides what happened. The other way round ("No pressure, but this is the last lap") the player learns it too late.
- **5 words in the middle, 12 to 13 at most.** Our 430 lines take 1.2 s plus 0.29 s per word, so 3 words are 2.1 s, 5 are 2.6 s and 12 are 4.7 s. The world goes
  on meanwhile. How long a line may be depends on how long its moment lasts: 3 to 5 words during a fight or a race, up to 12 between rounds. A warning is over in two or three words ("Grenade! Get down!").
- **One thought.** Two thoughts in a line are two lines.
- **At least three words where you can.** Speech services say one-word and two-word lines twice, or overact them. "Kneel!" and "Hah!" worked, but needed
  the most checking.
- **Write for the mouth.** Read it aloud at the speed of the character. Two sentences with a full stop give a pause for the twist; a comma does not.
- **Sound words out:** "forty-one", not "41"; "versus", not "vs."; no &, %, #. Words with two pronunciations (lead, wind, tear, live, read) are a
  lottery: choose another word.

## Voices one can tell apart on paper

Cover the names and read: is it clear who speaks? Give every character

- a **grammar**: one never uses "I", one speaks in questions, one in orders, one never finishes;
- a **subject** they come back to: money, tidiness, the weather, their mother;
- an **attitude to the player**: the announcer is fond of nobody, the shopkeeper is fond of your purse.

One sentence each for these three, at the top of the character's lines, helps more than a page of biography. An accent is not a character, and a
character that is only an accent is soon a caricature.

## Against tiring

What wears out first is the line that is both frequent and clever. So:

1. **Count.** `plays per hour / takes = how often each take is heard in an hour`. We have no proof for a limit; `check_script.py` and `director.py` warn
   from 4. Correct it with your owner after an hour of real play.
2. **The more frequent, the plainer.** A plain "Ten seconds" can be heard a hundred times; a good joke five times. Put the best jokes on rare cues, and **none on the most frequent one**: "Last lap! My tea is getting cold"
   is charming in the first race and unbearable in the fifteenth.
3. **Say it less often, and write more.** More takes are the cheap half: a generated line costs about one cent, so a pool of six instead of three is a matter of writing. Saying it less often is the half that helps the peace. A chance (0.8 for the start of a round, 0.12 for a bark on an ability), a cooldown, and
   "at most three times in a match" for comments on something the player does all the time. Silence is a variant and costs nothing.
4. **Shuffle like cards, not like dice.** Every take once before any comes again, and never the last one first. With three takes,
   dice say the same line twice running every third time, and that is what the player remembers. Save the rest of the pack with the settings, otherwise every evening begins with a new shuffle, and short matches
   repeat what the last one had.
5. **Takes of one cue begin differently.** The ear recognises a line by its first two words and stops listening.
6. **No reference to the last time** ("Not again!") unless the game checks it.

Numbers that felt right in our tables: frequent announcer cues (start and end of a round) 3 to 4 takes, rare ones 1; shop greeting 3, purchase 3,
refusal 2; a character's bark on an ability 3, everything else 1 to 2. In busy phases that gave 6 to 12 lines a minute, everybody together. Nobody has
judged it over hours.

## Cheerful games

Our own lines are dry and rather dark, because the game is, and so are most examples here. Do not inherit that. What changes in a bright game, for families or for a party (thought out, not tried by us):

- **The joy is the news, the joke is small and silly.** Things instead of irony: bumpers, socks, soup, geese. "Ouch! The bumper says hello!", not "How unexpected."
- **Laugh with the player, never at the one who loses.** Last place gets the kindest line of all: "Home at last! Biggest cheer for you!"
- **The most frequent cue is one or two bright, plain words:** "Past them!", "Lovely move!", "New leader!" The nonsense goes to what happens once in a while: "By a nose! Whose nose was that?"
- **The direction is bright as well:** "delighted, smiling, quick, clear words" instead of "dry, amused". Say it for every speaker, or half of the dryness comes back through the acting.
- Would a child of six understand it, and may it hear it?

**Two players on one screen.** "You" no longer means anybody. The announcer names the character or the colour ("Red takes the lead!"), and no line in a general pool says "you". Both characters are "the player's own",
so halve their chances; results are told once for each, with the name.

## Lines that hold a fact

The most embarrassing fault, because the voice is certain and wrong. We had "You came second" in the pool for defeat, and it was said to
places three to seven as well.

- Any line with a number, a place, a leader or winner, first, last, new, next, another, only, still, again, back, everybody, nobody states a fact.
- Give each fact a cue of its own (`place_second`), whose trigger proves it. General pools hold opinions: "The house thanks you."
- `check_script.py` lists all lines with such words: of ours more than a third, because it would rather ask too often. It knows words and not meanings, so "Mind the paint!" about a crash that nobody had passes.
  Go through the list with the trigger code open, not from memory, and through the general pools without the list.
- The same for the picture: "Look at that flame!" needs a flame in every version of the effect.

## Text for the actor or the service

A tag in square brackets at the start says how this line is meant: `[relieved] That was my good bumper.` Give the mood, not the emotion's whole
history; one or two words. What is true for all lines of a person (age, distance, pace, accent) belongs into the `direction` of the speaker,
because each line is generated alone and knows nothing of the others. More in `generating-and-licences.md`.

## Subtitles

- The text is what was really said, without brackets. If a take was cut or a word changed, the manifest knows; the script does not.
- Two lines of about 40 characters are read in 2.5 s. Our lines run at 10 characters a second, a reader manages 15 to 17, so
  short lines are never a problem; a fast talker with long words is.
- Name before the text, one colour or portrait per speaker, never colour alone.
- Tell, too, what the player hears without words if it matters: "[gate closes]".

## Other languages

We never did it. What we would keep in mind: jokes that live on one word do not travel, German needs about a third more room, tags stay in English in some
services, the recogniser needs a model for the language, and every number for length and pace here is for English.
