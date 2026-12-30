# The mix in the running game

For any engine; what is special in Unreal stands in `unreal.md`. Numbers are from an arena game seen from above, 10 to 35 fighters on screen, distances of 3 to 25 m.

Contents: 1 Order of loudness · 2 Buses and ducking · 3 Who may speak · 4 Lines and the picture · 5 Subtitles · 6 Too many sounds · 7 Doubled and missing sounds · 8 Distance and direction · 9 Room ·
10 Slow motion, death, pause · 11 Music · 12 Loading · 13 Measuring · 14 In Unity · 15 What we do not know

## 1 Order of loudness

Decide it once, write it down, and settle every quarrel with it. Ours, from top to bottom: the biggest event of the scene (a boss slam may drown even the announcer, for half a second) → announcer → what the player does and
suffers → warnings → boss → other players → monsters and crowd → music → ambience.

Ask for every new sound: what does the player do differently because of it? If nothing, it belongs in the lower half.

## 2 Buses and ducking

One bus each for: music, ambience, *mine* (what the local player does or suffers), other players, crowd, wordless cries, interface, speech, reverb, and the master with a limiter at about −1.5 dBTP. "Mine" is the one most often forgotten;
it lets the player's own hits stay clear among thirty others.

| While ... | music | ambience | mine | others, crowd | cries | down / back |
|---|---|---|---|---|---|---|
| the announcer speaks | −8 | −7 | −8 | −8 | −8 | 80 / 400 ms |
| a boss speaks | −4 | −3 | −4 | −5 | −4 | 80 / 500 ms |
| a character or shopkeeper speaks | −3 | 0 | −2 | −3 | −2 | 80 / 400 ms |
| gong, horn, stinger | −6 | −6 | 0 | −1 | 0 | 30 / 900 ms |
| a boss slams | −5 | −6 | 0 | −3 | −2 | 30 / 600 ms |
| a big explosion | −3 | −2 | 0 | 0 | 0 | 10 / 350 ms |
| an own blow, or a blow on me | 0 | 0 | 0 | −3 | −1.5 | 5 / 150 ms |

All in dB, on top of the level of the bus.

- The announcer's row began with −4 for blows and crowd. In the most crowded round he then lay 2.3 dB above everything else; with −8 and firmer takes it was 4.1 dB, and the whole was not softer. Measure it with his lines in the loudest scene.
- When several duck at once, ours add up, with a floor of −12 dB per bus. Without a floor the music vanishes in a busy fight; taking only the deepest would be the other way, which we did not try.
- Come back slowly. Under about 200 ms one hears the music pump, and the gap between two sentences should not let it up. Only the own blow is that quick, because it must be over before the next one.
- Interface sounds step back by 4 dB for the announcer and for nobody else: the player has just pressed something and waits for the answer.
- While a boss is being introduced, his stinger drops by 10 dB as long as somebody talks. The stinger and the name belong together, but they cannot both be on top.
- Whoever is out and only watches wants to hear the others: others +4 dB, crowd +3 dB, music −2 dB.
- The table lives in one place in the code, as does the level of every bus. Ours were found by measuring, not by feeling.

## 3 Who may speak

Read this before the rule table is written (step 4 of the way). `scripts/director.py` is this section as a readable class, without the scenes of rule 5, the entrances (8) and the picture (section 4). Each line in a table:

| Field | Meaning | Examples |
|---|---|---|
| importance | 0 to 100 | victory 90, sudden death 80, "one life left" 75, boss name 75, own kill 48, start of round 45, ability bark 25 |
| chance | not every time | 1 for news, .8 for openers, .12 for barks |
| cooldown | s | 10 to 30; "with the fewest kills" once per match |
| delay | s after the event | 0 for warnings, .1 for greetings, 1.4 to 2.2 for openers and verdicts: the bang, the gong, the picture first |
| wait | s for which it stays true once it is due | "ten seconds left" 1.5; verdict of a match 10; bark .2 |
| urgent | may cut short what others are saying | orders, dangers, clocks ("ten seconds") |
| others | chance factor for characters who are not the player's own | .5 for an ability; without it they keep quiet |
| waits for the picture | | openers only |

And the rules between the lines:

1. **Two mouths:** the announcer has one, everybody else shares the other, and they never speak at the same time. Nobody can follow two voices in a fight.
2. A line cuts another short only if it is 25 points more important, and normally only within the same mouth. The announcer lets a character finish; characters wait for him. **The exception is the urgent line:** it ends the other mouth as well
   (fade 0.1 s, subtitle too), if that is only chatter or 25 points less important. Without the exception politeness kills warnings. In a made-up two minutes of a squad with a radio, "Grenade! Get down!" waited behind "Reloading!" and went stale: 1.5 of 3 dangers and
   10.5 of 12 orders were heard; with it 3 of 3 and 12 of 12.
   Which lines need it follows from one comparison: **the wait of the line against the longest line it may have to wait for.** Ours wait 5 to 8 s for the great moments and hardly anybody talks that long: none was lost in 34 recorded matches, though they come up to 3 s late behind a cry. "Ten seconds left" waits
   1.5 s, because after that it is false: in our market somebody else had more than that still to say 15 % of the time, in a fight 5 %.
3. Lines under 50 are chatter: they need a breath of 1.5 to 2.5 s after the last voice, no matter whose it was; a character who starts 0.05 s after the announcer sounds like a cut. In a fight at most one character line in 4 s, a shopkeeper once in 6 s.
4. News of the same kind replaces the older in the queue. The queue holds six; the least important goes.
5. A line whose time is over is thrown away, silently. Late news is worse than none. Time alone is not enough: number the scenes (market, fight, result), write the number on the line when it is asked for, and drop it as soon as
   the scene is another. Mark the few lines that are news (somebody is out, you lost a life, the result); they may come one scene later. In our old logs a line about the coming finale was spoken ten times while the finale was already running.
   And a line that is running when the scene ends: the announcer may finish, a shopkeeper fades within half a second, and near the end of a scene nobody starts what no longer fits (length of the line against the time left).
6. Takes come from a shuffled bag (see `writing-lines.md`).
7. Other people's characters say only three kinds of things (using an ability, beating somebody, taunting), half as often as the own one, 4 dB lower and only within hearing distance, 17 m with us. In `rules.json`: `"others": 0.5` for these three,
   nothing for the rest, `"hearing": 17`. With eight players this decides more than all other rules together: there are seven times as many others.
8. **Entrances are a small play with an order:** stinger → 0.6 s → the announcer names him → the boss says his own line. While both wait in the queue, nothing else gets in between.
9. Wordless cries (effort, pain) are effects, not speech, and do not go through the queue; one grunt for every three blows is enough.

**A switch for the player:** announcer *all / important only / off*, characters the same, apart from the volume slider. "Important only" is a line in this section: nothing below 50. Off needs the subtitle and a sound for every fact that only
he tells. We have the volume and voices on or off, not the middle position; every sports game has it, because after ten evenings somebody wants it.

What a shopkeeper taught us: his greeting belongs to his gesture. It starts 0.1 s after the wave or not at all; if somebody else was speaking, he greets when the shop opens. Once per visit, not again within 30 s.

## 4 Lines and the picture

The rules of a game know the result before the picture shows it. Three clocks: the event in the rules, the moment it is visible, the moment the line fits.

- Hang sound effects on the visible event (the blow lands), speech on the event plus its delay, and openers on "there is a picture": their delay does not run while the screen is black or loading.
- The last blow of a match, the photo finish: nothing starts, a running line fades in 0.25 s. After the cut the winner shouts at 0.3 s, the announcer speaks at 2.2 s.
- Clear the queue at the end of a round. "Ten seconds left" after the bell is the kind of fault players make videos of.

## 5 Subtitles

- The speech system sends them, nobody else: start with the first sample, name, text as spoken, seconds = words + 0.5, at least 1.2 s.
- When a line is cut short, send an end signal as well. A subtitle that stands for three seconds after the voice has stopped looks like a hang.
- With voices switched off in the settings, decide consciously: subtitles stay or go too. With a missing file, the subtitle still appears for the estimated time; that way the game is playable before anything is recorded.
- One line at a time follows by itself from the rule of two mouths.

## 6 Too many sounds

More than about 40 at once are noise, and each costs time. We used 48 voices, and three brakes in this order:

1. **Per kind:** every sound has its own limit of voices at once (3 to 6 for most), and at most two of the same kind of cry, blow or fall start within 0.15 s; of the own blows three within 0.1 s. Thirty monsters that die at once sound like one big crumble, not like thirty.
2. **Same thing, same place:** the same sound within 1.5 m inside its cooldown is dropped.
3. **Stealing:** when all voices are busy, the one with the lowest score goes (rank of the kind minus distance, plus a lot for "mine"), faded over 40 ms so that it does not click. If the newcomer has the lowest score, it is not played.

Every further sound of a burst 2 dB lower keeps the sum steady. Loops count too and never get cut by one-shots; give each its owner, who must end it.

**The trap in it:** a stolen voice needs its 40 ms to fade and still occupies a place. In a crush dozens fade at once, the pool looks full, and the newcomer is refused although it is the most important sound of the match. A boss died silently that way, after
many recordings in which it had never shown. So keep a reserve that only important sounds may use (ours: 42 sounding, 46 with the fading ones, 54 for own deeds, bosses, deaths and combinations, 64 channels in the engine), and count for every sound how often no voice was free.
For the important ones this count must be 0; that crowd steps and distant cries are refused is the purpose.

Speech has reserved voices as well. Test with the most crowded scene the game can make, not with an average one.

## 7 Doubled and missing sounds

These were our most frequent faults, and by ear one finds only a few. Causes, most frequent first:

| Heard | Cause | Cure |
|---|---|---|
| two cries at one death | hurt and death on the same hit | the cry of pain waits 0.05 s and is dropped if the hit killed |
| a bell twice | it is played once per affected player or thing | sounds without a place start only once within 0.04 s; a match-wide event plays once per event |
| thin, hollow, "phasey" | two systems play the same file a few milliseconds apart (animation and audio code) | one owner for each sound, written down; everybody else asks for it |
| missing now and then | tied to a side condition | tie it to the event; the log shows events without a sound |
| missing at the start | not loaded | section 12 |
| whole crowd in step | footsteps or loops of many start together | start loops at a random place, vary pitch by 1 to 6 percent |

**Write a log line for every sound that starts**, with time, name, place, and one for every event that ought to have one; then `scripts/sound_log.py` finds doubled, missing and late ones in seconds, for matches of any length.
Our numbers before the cure: 125 of 381 kills with two cries. After it 20 of 485, all of them a neighbour in the crowd being hit at the same moment. So look at the first five before you repair the rest.

## 8 Distance and direction

- **With a camera above or behind the player, the ear belongs where the camera looks**, not in the camera. From the camera everything is equally far and equally soft.
- Fall-off by radius per kind: full up to 15 % of it, −42 dB at the edge, highs dull from a third of the way. Steps 14 to 17 m, blows 18 to 25 m, crowd about 26 m, abilities about 32 m, bosses the whole arena (60 m). These depend on the picture: what one can see one should hear faintly.
- What happens off screen: 4 dB softer and nothing above 5 kHz. It stays information ("somebody is behind me") and leaves room for what can be seen. Exception: warnings.
- Close to the ear, sounds go to the middle; otherwise a step to the left makes a blow jump from one loudspeaker into the other.
- **Measure what a mono file weighs against a stereo file.** Engines differ, and so does every device: with linear panning a mono sound in the middle comes out 6 dB below a stereo file of the same level on each side, with equal power 3 dB.
  Near sounds can be spread over all eight channels of a surround device and lose another 3 dB. A reel mixed outside the engine shows nothing of this, and the owner says yes to a balance that the game does not have. The test takes ten minutes: play a tone of known level
  as a stereo file, as a mono file without a place, and as a mono file near, far, in front and at the side; record, compare, once with a two-channel device and once with a surround one. Ours came to −3.0 dB everywhere (−1.7 to −4.8 at some angles on eight channels) after two settings.
  When the mono half of the game becomes louder that way, take it back from the crowd, and check that the announcer still lies as far above everything as before.
- The player's own voice and the announcer have no place.
- A character who talks is as loud as his importance, not as his distance, until he is out of hearing.

## 9 Room

One small reverb, sends of −18 dB in stone rooms, −24 dB outside, none at all for speech, interface, money, blows, steps. Recordings bring their own room, and two rooms make mud. If somebody says "it sounds far away" or
"washed out", look here first.

## 10 Slow motion, death, pause

- **Slow motion:** sounds of the world drop in pitch by the *root* of the speed (at 0.3 of the speed to 0.55; the speed itself would be a growl) and lose what is above 4 kHz, music −6 dB, ambience −4 dB. Voices and interface keep their pitch:
  a slowed voice is a joke. Whatever reckons with the length of a sound must reckon with the longer one, otherwise the voices are given away too early.
- **Hit stop** of a few frames: leave the sound alone.
- **Pause** (we have none, so this is only thought out): the world stops, interface sounds go on. Speech stops and goes on afterwards, or is dropped with its subtitle.
- **Low health:** a heartbeat, music and ambience 2 dB down and dull (low-pass falling to 900 Hz). Blows, warnings and the announcer stay clear, because now they matter most.

**A death in two beats.** If the picture has a second moment (the body sinks, then light and souls go up), the sound needs one as well: the cry with the blow, and a second recording that rises for exactly one second and then opens. Start it so
that its peak falls on the picture: `start = moment − peak time in the file`, with the moment read from the same function that the effect uses. Then both move together when somebody changes it.

## 11 Music

Into another piece: crossfade of 1.5 s; quicker where the scene turns (boss in 0.6 s, old piece out in 1 s), and almost a cut for victory and defeat (0.12 s). Within a piece (the boss gets angry: same tempo, harder version) wait for the next
bar line, then 0.02 s in and 0.2 s out; there one hears every inaccuracy. What the music needs from its files: tempo, places where one may enter, exact loop length. Layers by number of
enemies or by position in the race, all from the same clock. Pieces that take turns by round keep a long evening bearable. The design of the pieces belongs to game-sound-design.

## 12 Loading

- **All one-shots and all speech are loaded before the first match**, in the background, announcer first. 430 lines are about 15 MB compressed. We saw 30 hitches in a match when sounds were loaded at first use.
- Never wait for a file on the game's thread.
- If a line is due and its file is not there: important lines (64 and more) wait up to 1.5 s and jump the loading queue; the others wait only as long as they are fresh. Count both cases in the log.
- The case that shows it: start the program and be in a match three seconds later, as after a lost connection.

## 13 Measuring

Build a switch into the game that records what leaves the mixer into a file, writes the level of every bus once a second, and logs every sound; the loudspeakers may stay silent. Nothing else in this skill paid for itself so quickly. Then:

- `check_mix.py`: we landed at −18 to −20 LUFS over a match and −1.6 dBTP. That suits a loud arcade game; a quiet exploration game with great differences should lie lower (−23 is a common broadcast value).
- Speech against the rest: ours lay 3 to 8 dB above everything else, and the recogniser wrote down the announcer's lines correctly from the finished mix.
- `sound_log.py` for doubled, missing, late.
- **Every line once, by itself**: a console command that says all lines of a speaker one after another, with subtitles, while the game records and takes a picture every three seconds. Then find each file in the recording by its waveform: is its first and its last quarter of a second there, is the subtitle
  right and long enough? 84 lines take four minutes and end every discussion about lines that are cut off.
- **A busy machine loses pieces of the recording.** Compare the length of the recording with the clock; if it is seconds behind, a hole is not a fault of the game.
- **Standard moments**, always the same: first round, most crowded round, each boss, duel or finish, lowest health, menu. Otherwise you compare apples with pears.
- A list of sounds that never played in all recordings together. Behind each stands a dead trigger or a file nobody needs.

Measure on a quiet machine. A computer that is compiling at the same time makes holes in the recording which are not in the game.

## 14 In Unity

From its manual, not tried by us; the rest of this file holds there as well.

- One component decides who speaks, and only it touches the audio sources with speech: one for the announcer without a place, one for the other mouth. The table is an asset (ScriptableObject).
- The buses are groups of the Audio Mixer. Duck through exposed parameters with `SetFloat`, but not in `Awake` or `OnEnable`. Once a parameter is set from code, snapshots no longer move it: choose one way.
- 32 real voices by default (project settings, audio); who is dropped is decided by priority, 0 the most important, 256 the least, and by volume. Speech gets 0.
- *Preload Audio Data* on for speech and short effects.
- The ground is x and **z** there: write these two into the log for `sound_log.py`.
- Sounds start in many places: `Play`, `PlayOneShot`, `PlayClipAtPoint`, `PlayScheduled`, *Play On Awake*, animation events. All of them have to go through the class that writes the log, or the double stays invisible.

## 15 What we do not know

- Nobody has judged the finished mix by ear over a long session. The numbers say that nothing is broken, not that it is beautiful.
- Headphones, television loudspeakers and surround systems were not compared.
- Voice chat of players and speech at the same time were never tried, nor two players at one screen.
- The limits (two in 0.15 s, 48 voices, 17 m) worked for us and come from trying, not from a theory.
