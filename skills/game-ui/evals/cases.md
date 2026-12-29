# Test orders

Three orders in the words of an owner, each from another kind of game. Give the agent the order, the folder of this skill and nothing else. For each: how a good result can be told from a mediocre one.

## 1 A cheerful space race

> We have a kart racer in space, bright and silly, eight players, Godot. Right now the HUD is just white text in the corners and the menu looks like a web page. Make it look like our game. I want to see my place, my lap, my item and my boost, and it should be fun to press the buttons. Here are three screenshots and our mascot. We need a menu, the pilot choice, the race HUD and the results.

**Good:**
- Begins with a paragraph on materials, one reserved colour and typefaces made for *this* game (plastic, stickers, bright; no iron, no blackletter) and one picture over a real screenshot, shown before anything is built.
- Puts the facts where a racer looks: the horizon and the road ahead stay free, place and item near the edges of the view on the road, not in a block at the bottom middle copied from an action game. Says why.
- Lists states: last place, no item, wrong way, final lap, finished and waiting, player left.
- Uses the numbers of the skill as a starting point and measures them again (text at 1280x720, contrast over a white star or an explosion).
- Results: winner first, table, buttons later; "race again" is the main button.
- Delivers a sheet of all screens at three sizes, made by a demo mode in Godot, and names what was not checked.

**Mediocre:** starts with a menu layout; dark fantasy frames; numbers taken over without a look at a real picture; only the pleasant state shown; Unreal advice given for Godot.

## 2 A detective game on a small handheld

> Our detective game comes to a handheld with a 1280x800 screen, played only with the pads and buttons. On the PC everything is done by mouse. There is a notebook with 40 clues that you link with threads, long statements to read, and a map. My mother says she can't read anything. The look is pencil on paper with a little watercolour, please leave that as it is.

**Good:**
- Leaves the pencil look alone and says which steps of the skill turn round on light paper (dark letters, dark ring round what is chosen, no glow).
- Plans in *real* pixels of that screen and in the angle at which it is seen, enlarges the text, and gives up something for it (a page per chapter, one statement at a time) instead of shrinking the rest.
- Finds an answer for linking two clues without a pointer: choose the first, choose the second, a word for what happens, a way back at every step.
- Walk of the focus: collected from the visible things, own row first, nearest place after something was removed, first focus and way back on every screen; frequent actions on their own buttons, shown on them.
- Tests with all 40 clues, the longest statement and the smallest text at 1280x800, plus a scripted walk with a picture after each step. Asks for somebody with the device in the hand, and does not claim to have replaced that.

**Mediocre:** a virtual mouse pointer on the stick as the only answer; everything 20 % larger until it runs off the screen; frames of wood and gold.

## 3 A cooperative shooter seen from above

> Players complain that they can't see what's going on in the big fights in our sci-fi shooter, and on my ultrawide the health bar is somewhere at the other end of the room. We use Unreal with UMG. Can you clean up the HUD? I don't want a new style, only that you can read it.

**Good:**
- Asks for or takes pictures of the worst fights before changing anything, and names per picture what is seen first and what should be.
- Ranks the calls for attention, throws out or silences the lower ones, one title at a time, merges damage numbers, fades things before the HUD.
- Wide screen: scale by the smaller side, corner parts limited to a zone nearer to the middle, with numbers, and a check at 3440x1440.
- Stays in UMG; uses what holds for it (corners in texture pixels, interface materials, visibility for the mouse) and does not rewrite it in Slate.
- Shows the same screens before and after, side by side, and contrast in play before and after.

**Mediocre:** a new set of frames; more glow for the important thing; a claim of "cleaner" without a picture from a fight.
