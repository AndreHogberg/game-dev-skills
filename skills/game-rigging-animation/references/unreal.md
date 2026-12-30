# In Unreal (seen in 5.9)

Contents: what the game does after your clip / sockets / second hand / solved clips / turning to the aim / timing / import / trial copy / looking in the engine

## What the game does after your clip

Write this list for your game, in order, and let your test bench do the same. Ours:

1. clip, blended with others, sometimes the upper body only
2. time warp to the moment of the hit
3. lean, breathing, turn of the spine to the aim
4. added hit reaction
5. arms and shaft pushed out of the body (see below)
6. second hand to the shaft, two-bone IK
7. toes, ankles, legs to the ground
8. swinging parts

A pose is right when it is right after step 8. Anything after your check can spoil it. A change in 5 or 6 changes all clips at once: film all families again.

This list exists in any engine under other names.

## Sockets

`weapon_r` and `weapon_l` on the hand bones: Z out of the thumb side along the shaft, X to the edge. The weapon mesh has its zero point in the palm and hangs there with an identity transform. Unreal flips Y on import from right-handed tools; check with something that is not symmetrical.

## Second hand

The Mannequin has the helper bones `ik_hand_gun` (on the right hand) and `ik_hand_l` below it: the place of the left hand relative to the right, stored in every clip. As weight we use the X of the unused bone `interaction`, since a bone blends through every layer by itself; an animation curve does it too.

```
weight = interaction.x
t      = local(ik_hand_l).translation;  shaft = direction of the shaft in the space of hand_r
along  = shaft * dot(t, shaft)
t      = along + (t - along) * K        K = size of this hand / size of the source's hand
target = (local(ik_hand_l).rotation, t) * component(hand_r)
two-bone IK on upperarm_l, lowerarm_l, hand_l, by weight
```

## Solved clips

A clip solved for one figure carries a mark (we use the Z of the same bone). On marked clips the game leaves the first arm alone and only closes small gaps of the second. A clip solved for one body lies in a family of its own and falls back to the common one for what it lacks. When the clip below has changed since, the solved one is stale: store a checksum of what it was made from and refuse it.

## Turning to the aim

A solved clip is right while the figure looks straight ahead. When spine bones turn to the aim, the shaft goes into the hip again. We keep forearms and shaft out of three lying capsules (hips, belly, chest) fitted to the real body, by moving the arms at most 10 cm, never swinging them, and not from 80 ms before a hit until 50 ms after. It takes away 0 to 4 cm, not everything. A clip whose hands are already deep in the body cannot be saved by it.

## Timing

The game stretches the wind-up to what the rules ask for. For that every clip needs its moment of contact in a table that game and animator both read. The strongest wind-up 0.15 to 0.2 s before it, two to four frames of strike, a follow-through that settles into the idle. Runs in place, one full cycle, ground speed measured from the feet.

## Import

- One skeleton asset for all clips with the reference pose of the common skeleton, a copy per figure with its hanging bones. With the same reference turns remapping changes nothing. A single shared asset was held open by every running game, and imports could not save.
- Translation from the skeleton for all bones except root, pelvis (scaled) and helpers.
- Store source, licence and a hash of the content in each asset's metadata; skip unchanged ones.
- An import can fail without anybody noticing, for instance while a running game holds the file: read the saved asset back and compare a pose before you say it is in.

## Trial copy

A second small project beside the real one: real copies of the figures and clips in question, links for the rest. New grip, weapon, sockets and clips go in there first and are filmed there. When all of it is right, the whole family goes into the game in one go: a clip made for the old grip looks broken on the new one, and the other way round.

## Looking in the engine

A start of the game that plays given clips of a figure from given cameras with a fixed time step, writes pictures, and ends by itself. The same command makes the pictures "before". Ask for: close, side, back, game camera; then a run in all directions, the aim turned to both sides, a hit during a blow. Compare with the sheet from the bench: if they differ, one of the eight steps is missing there.
