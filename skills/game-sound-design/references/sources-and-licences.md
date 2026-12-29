# Where recordings come from, and what may be sold

State: December 2026. Terms change; read the page again on the day you download, and keep a copy with the date. None of this is legal advice.
"Read" below means we read the terms ourselves; "not read" means the site refused our reader, so open it yourself.

## Which licence is safe for a game that is sold

| Licence | Sold game | What it asks |
|---|---|---|
| Your own recording | yes | nothing; write down when and where |
| CC0, public domain | yes | nothing. Do not claim to be the author |
| Royalty-free bundle or purchase | yes, inside the game | do not pass the sounds on as sounds; keep licence text and receipt |
| CC BY 3.0, 4.0 | yes, with credit | name, title, link, licence, "changes were made". And see the box on copy protection |
| CC BY-SA | avoid | your edit may have to go under the same licence |
| CC BY-ND | no | an edit is not allowed, and every game sound is an edit |
| CC BY-NC | no | not for commercial use; a free game with advertising or purchases counts too |
| Sampling+ (old Freesound files) | no | retired. Freesound reads it as non-commercial plus no advertising |
| "Free for personal use", "educational", "editorial" | no | |
| Nothing written | no | no licence means all rights reserved |

**CC BY and copy protection.** The licence forbids "legal terms or technological measures that legally restrict others from doing anything the license permits". OpenGameArt warns in its FAQ that
this can clash with stores that wrap games in copy protection, and names consoles and app stores. Many games ship CC BY material there anyway; we found no ruling. If a console or phone release is planned, prefer
CC0 and royalty-free for new sounds, and let the owner decide about the rest while it is still cheap to swap. The register makes that a search, not an investigation.

**Fair use is no source.** Audio cut from a film, a game, a trailer or a video belongs to somebody even if it is one second long and pitched down. What you may do is listen, measure and rebuild
(`checking-without-ears.md`).

## What a program may fetch by itself

Licence and door are two things: a sound may be free for everybody, and its site may still ask programs to stay away. Most sound sites do by now. Respect that also where a single request would go through; they are often
run by one person. Then the work is shared: you search and choose, the owner downloads. State of December 2026, from each site's `robots.txt` or `ai.txt`; look again on the day.

| Site | What it says to programs | So |
|---|---|---|
| FSD50K: the list at Zenodo, single clips from a copy at huggingface.co (`Fhrozen/FSD50k`) | allowed (at Zenodo the files, not the search; 10 s between requests) | `scripts/fsd50k.py index`, `find`, `get`: 19,873 clips CC0, 23,506 more under CC BY, papers written along. The best start without an account |
| US National Park Service | allowed except its search | single files by their link |
| VSCO 2 CE at GitHub | the raw pages of github.com are barred, `git clone` is the way meant for it | clone it, or single files from raw.githubusercontent.com |
| incompetech.com | allowed | single pieces; CC BY |
| Freesound | names Claude's crawler among those kept out, and bars everybody from search and interface paths | give the owner search words and what to listen for; the owner downloads (account needed) |
| BigSoundBank | "please do not fetch the audio files, even slowly"; searching its pages for a user is welcome | make a list of sound pages; with a free account the owner puts them among the favourites and gets one zip. CC0 where the page says "Free and Royalty Free", a few are not |
| Kenney, OpenGameArt, Pixabay | keep AI agents out by name | the owner downloads |
| Sonniss | nothing against it in robots.txt, but the site refused our program | the owner downloads |

Fetch one file at a time, with a pause, under a plain program name, without the name of the owner or the project in it. Never sign in for somebody.

What FSD50K is good for: single things (coins, corks, cans, tools, motors, animals, voices without words) at 44.1 kHz, mono, up to 30 s. What it lacks: wide ambiences, 96 kHz, and evenness; look at five clips for each one you use.

## Choosing the recording

- **Dry and close.** A room can be added, never removed. Outdoors at night is better than a hall.
- **Clean start.** Handling noise 50 ms before the hit cannot be edited out of a fast sound.
- **Several takes in one file.** Six takes from one microphone make a set of variations; six files from six people do not.
- **High sample rate** for everything that will be pitched down.
- **Natural, not "designed".** Bundles contain finished effects. They are quick, and they are one reason why games sound alike; some are computed. We used some, as a third or fourth layer, not as the leader.
- **Search by behaviour.** Something that starts hard and dies in 100 ms; something that swells and flutters. What ended up in our game: dominoes, dice and Scrabble tiles as bones, a snapped leek and frozen celery as a fracture,
  camels and pigs as monsters, a swung torch as a fire spell, a vacuum hose as the breath before a blast, a pint glass in the ice, wind in a chimney as a haunted street.

For large collections, make a text index first (file name, folder, description, length, rate) and search that; opening 7,000 files is hopeless. Then `takes.py` and `sheet.py` on the 20 best hits.

## Where else to look

| Source | Terms | Good for | Notes |
|---|---|---|---|
| Sonniss "GameAudioGDC" bundles, https://gdc.sonniss.com | royalty-free, unlimited projects, no credit asked (read, editions 2016 to 2026) | almost everything; professional, often 96 kHz | large (tens of GB per year). May not be sold on as sounds, may not be claimed as own, **may not be used to train AI** (newer editions say so). The site refuses automatic downloads: the owner downloads it once by hand and keeps the licence PDF |
| Freesound, https://freesound.org | per file: CC0, CC BY, CC BY-NC, old Sampling+ (FAQ read) | odd things, real places, animals, crowds | needs an account for originals. Filter by licence *before* searching |
| BigSoundBank, https://bigsoundbank.com | CC0 for all pages marked "Free and Royalty Free" (read) | everyday things, places, machines; about 3,500 | one recordist, honest descriptions |
| Kenney, https://kenney.nl | CC0 (read) | interface, casual and arcade | widely used, so players may recognise them; check whether a sound is recorded or computed |
| US National Park Service, https://www.nps.gov/subjects/sound/gallery.htm | public domain, credit asked for politely (read) | animals, weather, water | |
| VSCO 2 Community Edition, https://github.com/sgossner/VSCO-2-CE | CC0 (read) | single notes of a real orchestra: horn calls, bells, drums, bass plucks for menus | play short motifs from samples instead of synthesising them |
| Kevin MacLeod, https://incompetech.com/music/royalty-free/licenses/ | CC BY 4.0, or a paid licence without credit (read) | complete music | known from thousands of videos |
| OpenGameArt, https://opengameart.org | per file, also GPL and share-alike | music loops, retro | check who really made it |
| Pixabay, https://pixabay.com/service/license-summary/ | own licence: commercial yes, not alone as a sound (not read directly) | filler | anybody uploads; look at who made it, and whether it is marked as generated |
| ZapSplat, https://www.zapsplat.com | own licence, free tier with credit (not read) | broad | read the terms |
| BBC Sound Effects, https://sound-effects.bbcrewind.co.uk | free only for personal, educational and research use; commercial use needs a paid licence | reference | looks free and is not, for a game that is sold |
| A phone and a kitchen | yours | gravel, cloth, vegetables, tools, doors | 48 kHz, no automatic level, 20 cm away, ten takes of each. Beats a search for simple things |

Marks of a file that will cause trouble: the uploader has 4,000 files in every style; the title names a film or a game; "remix of" without a link; the licence on the page differs from the one in the zip.

## The paper trail

One entry per recording, at the moment of downloading:

```
python scripts/sources.py add raw/rain_tin.flac --title "Rain on tin roof" --author "J. Doe" \
    --url https://example.org/sounds/123 --licence "CC BY 4.0" --licence-url https://creativecommons.org/licenses/by/4.0/
python scripts/sources.py check
```

- `check` finds files without papers and licences that forbid sale. `build.py` marks a finished file that contains a recording without papers, and ends with an error.
- The credits are written from the render log, not from the register. Of our 1,265 collected recordings 608 are in the game; crediting the others would be wrong, too.
- For a royalty-free source write what it is: `--licence "royalty-free, GameAudioGDC bundle 2023"`. For your own: `--licence "own recording"`.
- What the credits screen has to say is written into `CREDITS_AUDIO.md`; if no recording asks for a credit, it says that instead.
- Keep the licence texts beside the register, with date.
- `raw/` stays out of a public repository and out of the shipped build. Bundles forbid passing on the originals, and a public repository does exactly that.
- Put the credits text into the game's credits screen. A file in the folder of the game that no player sees is thin for CC BY.

What the script cannot see: whether the uploader had the right to upload. When a "CC0" sound is too good to be true (a famous scream, a start-up sound everybody knows), assume it is not true.

## Tools and their licences

What you edit with does not infect the result, but it matters if you ship the tool. pedalboard is GPL: fine for making files, not for building into a closed game. The listening models used in
`ears.py` only judge and leave no trace in the files.
