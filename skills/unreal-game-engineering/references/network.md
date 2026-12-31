# Network

Read before the first test with two computers, and before anything is sent that a player should not know.

Contents: who hosts · what is sent, and how · the guest's screen · leaving and coming back · what comes in is hostile · how friends find each other · tests · traps · what we do not know

Used for a real-time arena with up to eight players, one of them hosting, in Unreal 5.9. Tested between processes on one computer and with bad connections simulated; not yet
with strangers over the internet.

## Who hosts

One player's game runs the match, the others are guests. No server costs, works in a living room, and is right for a game among friends. Its price: when the host leaves, the match is over (moving a
running match to another computer is a project of its own), and a host who wants to cheat can. Ranked play with strangers needs a server of yours.

**One path for all.** Solo, host and guest use the same client class; alone, the messages simply go to the same process. Whatever you try alone has then already been through the code of the network game.
The one difference: alone, no port is opened, so the system's firewall does not ask somebody who only wants to play against bots.

## What is sent, and how

| Message | Channel | How often |
|---|---|---|
| Input (direction, aim, buttons) | may get lost; each packet repeats the last 3 | 30 a second |
| Command (buy, cast, ready) | reliable, limited: 20 a second, 40 at once | on request |
| Snapshot (units in this place, own state) | may get lost, the next one is newer | every step of the rules, 30 a second |
| Events (hit, shot, warning on the ground) | reliable, in order, with time and serial number of the place | when there are any |
| Room, own purse, notices | reliable | on change |

- **Repeat inputs instead of confirming them.** Three in a packet cost a few bytes and hide the loss of two packets in a row.
- **Snapshots whole, not as differences**, as long as they are small: ours were 166 bytes on average and 617 for the fullest place with 40 units, written by hand into a compact form. Then a lost packet costs nothing
  and somebody who joins late needs no special case. Compute it for your game: bytes x 30 x guests is what the host has to upload.
- **Send each player only what that player may know.** Decide it where the message is written (`Flush(seat)`), not in the interface: what arrives on a computer can be read there.
- **A version number for the protocol**, raised with every change of a message. A guest with another version gets a sentence, not a strange fault.
  **Do not trust yourself to raise it.** We handed out two versions with different messages and the same number. Now the hand-over script compares: it takes the declarations of all remote calls, sent structs and the length of tables whose positions are sent, without comments, and stops if they differ from an earlier package that bears the same number.
- The engine's replicated actors are a fair choice for a few dozen objects that change now and then. For many small units with a common clock, one hand-written snapshot was smaller and much easier to test.

## The guest's screen

- Draw everybody else between two snapshots, never at the newest one alone, or they stutter with the packets.
- Start the own swing or cast at the press, mark it as a guess, and stretch it to the host's timing when the answer comes; let it fade out if the host says no.
- Move the own figure at once with the **same movement function the rules use**, and correct it softly by what the snapshot says. It needs the same obstacles and limits: ours was once held back by a ring that in the rules only burns.
- **Hold events back until the first snapshot of their place has arrived.** Reliable events overtake snapshots after a change of place; without this an explosion plays in the old room.

## Leaving and coming back

A seat is not a connection. The seat belongs to a random token that the player's game keeps in its save file.

- Gone for 3 seconds: a bot takes over. Back again, also after a crash or a restart of the computer: same token, same figure, and the game offers it by itself at the start.
- Decide and write down what happens to somebody who is away when the next match begins, or who leaves on the result screen. These cases come up on the first evening.
- The token travels unencrypted unless you encrypt it. Fine among friends; say so in the notes, because it is no protection against somebody who listens.

## What comes in is hostile

Not because friends cheat, but because one broken packet must not end the evening for eight people.

- Check length, range of every enumeration, not-a-number and infinity, seat, phase and rate **before** the rules see it.
- Test the reader with random bytes, cut-off packets and packets with one changed byte, many thousands of them. The junk test of the rules does not cover it. (Ours checks limits and rates; the test with random bytes on the packet reader is what we would add first.)
- In Unreal: `FArchive::SerializeIntPacked` and friends trust their input and raise an ensure on rubbish. Use a small reader of your own with a limit for every count.

## How friends find each other

| Where | What works without any service | Needs |
|---|---|---|
| same home | a four-letter code, answered by broadcast (UDP) | the firewall must allow the game |
| two homes, same virtual network (Tailscale and the like) | the address that the waiting room shows | that program on both computers |
| two homes | the host's public address | a port forwarded in the host's router; many people cannot do that |
| anywhere, by code | nothing | a relay service: Steam, Epic Online Services |

Hide "code -> address" behind one small interface from the first day, so that the service can be added later without touching rooms, seats or messages. An account with such a service is the owner's decision and signature, not yours.

- Show the address in the waiting room, sorted by what works: virtual network first, then cards with a gateway. Leave out the virtual cards of Linux subsystems and virtual machines; friends cannot reach them.
- The firewall asks once **per copy of the program**, and the question may lie behind a full-screen game. Then the game "hangs". Write it into the read-me, together with the way to allow it later. Never change the owner's firewall yourself.

## Tests

One script starts several copies without picture and sound, lets a simple pilot press the buttons through the real messages, and prints PASS or FAIL. Ours in the order in which they earned their keep:

`lan` (a whole match, two to eight) · `rejoin` (kill one, start it again, same figure?) · `loss` (5 % lost, 120 ms round trip) · `full` (a ninth wants in) · `refuse` (other version) · `silent` (a guest hangs while the match ends and wakes up in the next room) ·
`again` (three matches in a row, everybody keeps the seat) · `resume` (back into the match after a crash).

- Give each copy a save file of its own, otherwise they fight for one seat.
- The order of starting must not matter: the guest keeps trying for some minutes.
- A faster clock is fine for the rules, but numbers about the network mean nothing then.
- Let the last test run on the **packaged** program, with a user profile folder of its own, so that it never touches what the owner has saved.
- In Unreal: `-PktLoss=5 -PktLag=60 -PktLagVariance=15`. Each process delays what it sends, so 60 are 120 ms there and back. Shipping builds ignore these.
- Showing every player's ping: the host measures it anyway (`AvgLag` of each connection, in seconds) and sends all of them about once a second, unreliable. `AvgLag` is **0 until the first measurement**, not a large number, so 0 has to be shown as "not known yet" and not as a perfect line. Test it with one guest delayed and one not, and compare what all sides show.

## Traps

| What one sees | What it was | What helps |
|---|---|---|
| An explosion plays in the place one has just left | reliable events overtake the first snapshot of the new place | hold events until it is there; drop those of a place already left |
| A guest cannot join, no message on either side | the firewall's question lies behind the game, or the room shows the address of a virtual network card | sort and filter addresses, give up after a time with a sentence that names both reasons |
| The firewall asks although nobody plays with friends | development builds open a port for tools (TCP 1985 in Unreal), at the first start of every copy | the release build does not; keep test copies in one fixed folder |
| Two copies on one computer cannot both host | the port is taken | take the next free one and show it with the address |
| After a crash the same person is a new player | the seat hung on the connection | the token above |

## What we do not know

How it feels at 100 ms and more with a person at the controls (only bots have played there); whether this kind of prediction is good enough for a shooter; anything about cheating by strangers.
